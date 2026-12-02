from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .common import safe_text
from .resolver import ResolutionResult, resolve_location

OBJECTIVE_ENUM={
    "capture":"CAPTURE","attack_defend":"ATTACK_DEFEND","destroy":"DESTROY","escort":"ESCORT",
    "retrieve":"RETRIEVE","hold":"HOLD","search":"SEARCH","rescue":"RESCUE","convoy":"CONVOY","custom":"CUSTOM",
}

@dataclass
class BuildPlan:
    version:int=1
    lines:list[list[str]]=field(default_factory=list)
    warnings:list[str]=field(default_factory=list)
    stats:dict[str,int]=field(default_factory=dict)
    def add(self,*fields:Any)->None: self.lines.append([safe_text(v) for v in fields])
    def to_text(self)->str:
        return "\n".join([f"TMWF_PLAN|{self.version}"]+["|".join(line) for line in self.lines])+"\n"


def build_plan(spec:dict[str,Any], resolution:ResolutionResult)->BuildPlan:
    p=BuildPlan(); scenario=spec["scenario"]; players=spec["players"]; diff=spec.get("difficulty",{}); authoring=spec.get("authoring",{})
    p.add("SCENARIO",scenario["id"],scenario["title"],scenario.get("map",""),scenario.get("template",""),diff.get("preset","normal"),authoring.get("seed",0))
    p.add("MAP",scenario.get("map",""))
    respawn=players.get("respawn",{})
    p.add("RULE","RESPAWN_MODE",respawn.get("mode","unlimited")); p.add("RULE","RESPAWN_TICKETS",respawn.get("tickets",0)); p.add("RULE","RESPAWN_DELAY",respawn.get("delaySeconds",0))
    p.add("RULE","MEDIC_REQUIRED",1 if spec.get("rules",{}).get("medicRequired") else 0)
    p.add("RULE","LOGISTICS_PRESET",spec.get("rules",{}).get("logisticsPreset","normal"))
    p.add("FACTION","players",players.get("faction","US"),"Player Faction",1,players.get("max",8))
    p.add("FACTION","enemy",spec.get("content",{}).get("enemyFaction","USSR"),"Enemy Faction",0,0)
    p.add("ROLE","rifleman","Rifleman",0,0)
    if spec.get("rules",{}).get("medicRequired"): p.add("ROLE","medic","Medic",2,0)
    for lid,loc in spec.get("locations",{}).items():
        coords=resolve_location(loc,resolution)
        if coords: p.add("MAPPOINT",lid,_vec(coords),loc.get("category","scenario"))
        else: p.warnings.append(f"Location not resolved: {lid}")
    objectives=spec.get("objectives",[])
    player_engine_faction=players.get("faction","US")
    enemy_engine_faction=spec.get("content",{}).get("enemyFaction","USSR")
    for obj in objectives:
        state="AVAILABLE" if not obj.get("requires") else "LOCKED"
        owner=obj.get("ownerFaction","players")
        if owner == player_engine_faction: owner="players"
        elif owner == enemy_engine_faction: owner="enemy"
        p.add("OBJECTIVE",obj["id"],OBJECTIVE_ENUM.get(obj["type"],"CUSTOM"),obj.get("title",obj["id"]),owner,state)
        for dep in obj.get("requires",[]): p.add("REQUIRES",obj["id"],dep)
        coords=resolve_location(obj.get("location"),resolution)
        if coords: p.add("OBJECTIVE_LOCATION",obj["id"],_vec(coords),obj.get("location",{}).get("radius",30))
        target=obj.get("target",{}); aid=target.get("asset","") if isinstance(target,dict) else ""
        if aid:
            resource=resolution.assets.get(aid,"")
            if resource and coords: p.add("ENTITY",f"target_{obj['id']}",resource,_vec(coords),"0,0,0","TMWF/Objectives",obj["id"])
            elif resource:
                p.add("ASSET",obj["id"],aid,resource); p.warnings.append(f"Objective asset resolved but location is unresolved: {obj['id']}")
            else: p.add("UNRESOLVED_ASSET",obj["id"],aid)
    ai_cost=max(1,round(8*float(diff.get("aiBudgetMultiplier",1.0))))
    p.add("AIPROFILE","enemy_patrol","enemy",1,"Patrol"); p.add("AIPROFILE","enemy_assault","enemy",1,"Assault")
    for enc in spec.get("encounters",[]):
        coords=resolve_location(enc.get("spawn"),resolution)
        p.add("DIRECTOR",enc["id"],1,300,ai_cost,1.0)
        p.add("ENCOUNTER",enc["id"],enc.get("type","reinforcement"),enc.get("faction","enemy"),enc.get("groups",0),enc.get("vehicles",0),enc.get("aiProfile","enemy_assault"),_vec(coords) if coords else "")
    required=[obj["id"] for obj in objectives if obj.get("required",True)]
    if required: p.add("VICTORY","ALL_REQUIRED_OBJECTIVES",",".join(required))
    p.warnings.extend(resolution.warnings)
    p.stats={"objectives":len(objectives),"encounters":len(spec.get("encounters",[])),"resolvedAssets":len(resolution.assets),"resolvedMapPoints":len(resolution.points),"directives":len(p.lines)}
    return p


def _vec(coords:list[float]|None)->str:
    if not coords: return ""
    return f"{coords[0]:.3f},{coords[1]:.3f},{coords[2]:.3f}"
