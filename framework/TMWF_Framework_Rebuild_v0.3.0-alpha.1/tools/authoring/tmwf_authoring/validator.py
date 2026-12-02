from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .common import ID_RE

VALID_OBJECTIVE_TYPES = {"capture","attack_defend","destroy","escort","retrieve","hold","search","rescue","convoy","custom"}
VALID_RESPAWN_MODES = {"disabled","unlimited","tickets"}
VALID_DIFFICULTY = {"easy","normal","hard","extreme","custom"}
VALID_LOCATION_MODES = {"auto","map_point","coordinates","relative"}

@dataclass
class ValidationResult:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors

    def require(self, condition: bool, message: str) -> None:
        if not condition:
            self.errors.append(message)


def validate_spec(spec: dict[str, Any]) -> ValidationResult:
    r=ValidationResult()
    r.require(isinstance(spec,dict),"ScenarioSpec must be a JSON object")
    if not isinstance(spec,dict): return r
    r.require(spec.get("schemaVersion")==1,"schemaVersion must be 1")
    scenario=spec.get("scenario")
    r.require(isinstance(scenario,dict),"scenario object is required")
    if isinstance(scenario,dict):
        sid=scenario.get("id","")
        r.require(isinstance(sid,str) and bool(ID_RE.match(sid)),"scenario.id must be a lowercase stable identifier")
        r.require(bool(str(scenario.get("title","")).strip()),"scenario.title is required")
        r.require(bool(str(scenario.get("map","")).strip()),"scenario.map is required")
    players=spec.get("players")
    r.require(isinstance(players,dict),"players object is required")
    if isinstance(players,dict):
        pmin,pmax=players.get("min"),players.get("max")
        r.require(isinstance(pmin,int) and 1<=pmin<=128,"players.min must be 1..128")
        r.require(isinstance(pmax,int) and 1<=pmax<=128,"players.max must be 1..128")
        if isinstance(pmin,int) and isinstance(pmax,int): r.require(pmin<=pmax,"players.min cannot exceed players.max")
        r.require(bool(str(players.get("faction","")).strip()),"players.faction is required")
        respawn=players.get("respawn",{})
        if isinstance(respawn,dict):
            mode=respawn.get("mode","")
            r.require(mode in VALID_RESPAWN_MODES,f"players.respawn.mode must be one of {sorted(VALID_RESPAWN_MODES)}")
            if mode=="tickets": r.require(isinstance(respawn.get("tickets"),int) and respawn.get("tickets",-1)>=0,"ticket respawn requires non-negative tickets")
    difficulty=spec.get("difficulty",{})
    if isinstance(difficulty,dict):
        r.require(difficulty.get("preset") in VALID_DIFFICULTY,f"difficulty.preset must be one of {sorted(VALID_DIFFICULTY)}")
        for key in ("enemyMultiplier","reinforcementMultiplier","aiBudgetMultiplier"):
            value=difficulty.get(key,1.0)
            r.require(isinstance(value,(int,float)) and 0.1<=float(value)<=5.0,f"difficulty.{key} must be 0.1..5.0")
    objectives=spec.get("objectives",[])
    r.require(isinstance(objectives,list) and len(objectives)>0,"at least one objective is required")
    ids=set()
    if isinstance(objectives,list):
        for i,obj in enumerate(objectives):
            path=f"objectives[{i}]"
            if not isinstance(obj,dict): r.errors.append(f"{path} must be an object"); continue
            oid=obj.get("id","")
            r.require(isinstance(oid,str) and bool(ID_RE.match(oid)),f"{path}.id is invalid")
            if oid in ids: r.errors.append(f"duplicate objective id: {oid}")
            ids.add(oid)
            r.require(obj.get("type") in VALID_OBJECTIVE_TYPES,f"{path}.type is unsupported")
            r.require(bool(str(obj.get("title","")).strip()),f"{path}.title is required")
            r.require(isinstance(obj.get("requires",[]),list),f"{path}.requires must be an array")
            _validate_location(obj.get("location",{}),r,f"{path}.location")
        for i,obj in enumerate(objectives):
            if not isinstance(obj,dict): continue
            for dep in obj.get("requires",[]):
                if dep not in ids: r.errors.append(f"objectives[{i}] requires unknown objective: {dep}")
        _detect_objective_cycles(objectives,r)
    encounters=spec.get("encounters",[])
    if encounters is not None:
        r.require(isinstance(encounters,list),"encounters must be an array")
        if isinstance(encounters,list):
            encounter_ids=set()
            for i,enc in enumerate(encounters):
                path=f"encounters[{i}]"
                if not isinstance(enc,dict): r.errors.append(f"{path} must be an object"); continue
                eid=enc.get("id","")
                r.require(isinstance(eid,str) and bool(ID_RE.match(eid)),f"{path}.id is invalid")
                if eid in encounter_ids: r.errors.append(f"duplicate encounter id: {eid}")
                encounter_ids.add(eid)
                for key in ("groups","vehicles"):
                    value=enc.get(key,0)
                    r.require(isinstance(value,int) and 0<=value<=100,f"{path}.{key} must be 0..100")
                _validate_location(enc.get("spawn",{}),r,f"{path}.spawn")
    locations=spec.get("locations",{})
    if locations is not None:
        r.require(isinstance(locations,dict),"locations must be an object")
        if isinstance(locations,dict):
            for lid,loc in locations.items():
                if not ID_RE.match(str(lid)): r.errors.append(f"location id is invalid: {lid}")
                _validate_location(loc,r,f"locations.{lid}")
    authoring=spec.get("authoring",{})
    if isinstance(authoring,dict):
        seed=authoring.get("seed",0)
        r.require(isinstance(seed,int) and 0<=seed<=2147483647,"authoring.seed must be a non-negative 32-bit integer")
    return r


def _validate_location(loc: Any, r: ValidationResult, path: str) -> None:
    if loc in (None,{}): return
    if not isinstance(loc,dict): r.errors.append(f"{path} must be an object"); return
    mode=loc.get("mode","auto")
    if mode not in VALID_LOCATION_MODES: r.errors.append(f"{path}.mode is unsupported: {mode}")
    coords=loc.get("coordinates")
    if coords is not None and not (isinstance(coords,list) and len(coords)==3 and all(isinstance(v,(int,float)) for v in coords)):
        r.errors.append(f"{path}.coordinates must be [x,y,z]")
    radius=loc.get("radius",0)
    if not isinstance(radius,(int,float)) or float(radius)<0 or float(radius)>10000: r.errors.append(f"{path}.radius must be 0..10000")


def _detect_objective_cycles(objectives: list[dict[str,Any]], r: ValidationResult) -> None:
    graph={obj.get("id"):list(obj.get("requires",[])) for obj in objectives if isinstance(obj,dict) and obj.get("id")}
    visiting=set(); visited=set()
    def visit(node: str) -> None:
        if node in visiting: r.errors.append(f"objective dependency cycle detected at: {node}"); return
        if node in visited: return
        visiting.add(node)
        for dep in graph.get(node,[]):
            if dep in graph: visit(dep)
        visiting.remove(node); visited.add(node)
    for node in graph: visit(node)
