from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .common import read_json

@dataclass
class ResolutionResult:
    assets: dict[str,str] = field(default_factory=dict)
    points: dict[str,list[float]] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


def load_catalogs(paths: list[str|Path]) -> list[dict[str,Any]]:
    return [read_json(p) for p in paths if Path(p).exists()]


def resolve_spec(spec: dict[str,Any], asset_catalogs: list[dict[str,Any]], map_catalogs: list[dict[str,Any]]) -> ResolutionResult:
    result=ResolutionResult(); asset_index={}
    for catalog in asset_catalogs:
        for asset in catalog.get("assets",[]):
            aid=asset.get("id",""); resource=asset.get("resourceName",""); enabled=asset.get("enabled",True)
            if aid and resource and enabled: asset_index[aid]=resource
    requested=set()
    for obj in spec.get("objectives",[]):
        target=obj.get("target",{}) if isinstance(obj,dict) else {}
        aid=target.get("asset","") if isinstance(target,dict) else ""
        if aid: requested.add(aid)
    for enc in spec.get("encounters",[]):
        if isinstance(enc,dict):
            for key in ("groupAsset","vehicleAsset"):
                if enc.get(key): requested.add(enc[key])
    for aid in sorted(requested):
        if aid in asset_index: result.assets[aid]=asset_index[aid]
        else: result.warnings.append(f"Unresolved asset: {aid}")
    map_id=spec.get("scenario",{}).get("map",""); map_entry=None
    for catalog in map_catalogs:
        for entry in catalog.get("maps",[]):
            if entry.get("id")==map_id: map_entry=entry; break
        if map_entry: break
    point_index={}
    if map_entry:
        for point in map_entry.get("points",[]):
            coords=point.get("coordinates")
            if point.get("id") and isinstance(coords,list) and len(coords)==3:
                point_index[point["id"]]=[float(coords[0]),float(coords[1]),float(coords[2])]
    elif map_id and map_id!="unspecified": result.warnings.append(f"No map catalog entry for: {map_id}")
    refs=set()
    for loc in spec.get("locations",{}).values():
        if isinstance(loc,dict) and loc.get("mapPoint"): refs.add(loc["mapPoint"])
    for obj in spec.get("objectives",[]):
        loc=obj.get("location",{}) if isinstance(obj,dict) else {}
        if isinstance(loc,dict) and loc.get("mapPoint"): refs.add(loc["mapPoint"])
    for enc in spec.get("encounters",[]):
        loc=enc.get("spawn",{}) if isinstance(enc,dict) else {}
        if isinstance(loc,dict) and loc.get("mapPoint"): refs.add(loc["mapPoint"])
    for ref in sorted(refs):
        if ref in point_index: result.points[ref]=point_index[ref]
        else: result.warnings.append(f"Unresolved map point: {ref}")
    return result


def resolve_location(location: dict[str,Any]|None, resolution: ResolutionResult) -> list[float]|None:
    if not location: return None
    coords=location.get("coordinates")
    if isinstance(coords,list) and len(coords)==3: return [float(coords[0]),float(coords[1]),float(coords[2])]
    point=location.get("mapPoint","")
    if point and point in resolution.points: return resolution.points[point]
    return None
