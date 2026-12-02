from __future__ import annotations
import re
from typing import Any
from .common import deep_copy,set_by_path,remove_by_path,get_by_path

DIFF_ORDER=["easy","normal","hard","extreme"]
DIFF_VALUES={"easy":(0.75,0.7,0.75),"normal":(1.0,1.0,1.0),"hard":(1.3,1.25,1.25),"extreme":(1.6,1.5,1.5)}

def apply_natural_patch(spec:dict[str,Any], instruction:str)->dict[str,Any]:
    result=deep_copy(spec); low=instruction.lower().strip()
    if any(x in low for x in ("make it harder","make harder","increase difficulty")): _step_difficulty(result,1)
    if any(x in low for x in ("make it easier","make easier","decrease difficulty")): _step_difficulty(result,-1)
    if "disable respawn" in low or "no respawn" in low: result["players"]["respawn"]={"mode":"disabled","tickets":0,"delaySeconds":0}
    if "enable respawn" in low: result["players"]["respawn"]={"mode":"unlimited","tickets":0,"delaySeconds":10}
    m=re.search(r"(?:max(?:imum)?|up to)\s+(\d{1,2})\s+players",low)
    if m: result["players"]["max"]=int(m.group(1))
    if "double patrols" in low or "double the patrols" in low:
        for enc in result.get("encounters",[]): enc["groups"]=min(100,max(1,int(enc.get("groups",1))*2))
    if "half the patrols" in low or "halve the patrols" in low:
        for enc in result.get("encounters",[]): enc["groups"]=max(1,int(enc.get("groups",1))//2)
    result.setdefault("authoring",{})["lastPatchInstruction"]=instruction.strip()
    return result

def apply_operations(spec:dict[str,Any], operations:list[dict[str,Any]])->dict[str,Any]:
    result=deep_copy(spec)
    for op in operations:
        kind=op.get("op"); path=op.get("path","")
        if not path: raise ValueError("Patch operation path is required")
        if kind=="set": set_by_path(result,path,op.get("value"))
        elif kind=="remove": remove_by_path(result,path)
        elif kind=="append":
            target=get_by_path(result,path)
            if not isinstance(target,list): raise ValueError(f"append target is not an array: {path}")
            target.append(op.get("value"))
        else: raise ValueError(f"Unsupported patch operation: {kind}")
    return result

def _step_difficulty(spec:dict[str,Any],delta:int)->None:
    current=spec.setdefault("difficulty",{}).get("preset","normal"); idx=DIFF_ORDER.index(current) if current in DIFF_ORDER else 1
    idx=max(0,min(len(DIFF_ORDER)-1,idx+delta)); preset=DIFF_ORDER[idx]; e,r,a=DIFF_VALUES[preset]
    spec["difficulty"].update({"preset":preset,"enemyMultiplier":e,"reinforcementMultiplier":r,"aiBudgetMultiplier":a})
