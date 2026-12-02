from __future__ import annotations

from pathlib import Path
from typing import Any

from .common import read_json, write_json


def import_asset_candidates(tsv_path: str | Path, catalog_path: str | Path, *, catalog_id: str = "verified_assets", provider: str = "verified", target_game_version: str = "1.9.0.42") -> dict[str, Any]:
    path = Path(catalog_path)
    if path.exists():
        catalog = read_json(path)
    else:
        catalog = {
            "catalogVersion": 1,
            "id": catalog_id,
            "provider": provider,
            "targetGameVersion": target_game_version,
            "notes": "Generated from Workbench-exported ResourceNames.",
            "assets": [],
        }
    assets = {item.get("id", ""): item for item in catalog.setdefault("assets", []) if item.get("id")}
    imported = 0
    for raw in Path(tsv_path).read_text(encoding="utf-8").splitlines():
        raw = raw.strip()
        if not raw or raw.startswith("#"):
            continue
        parts = raw.split("|")
        if len(parts) < 4:
            raise ValueError(f"Invalid asset candidate row: {raw}")
        symbolic_id, kind, row_provider, resource_name = parts[:4]
        source_path = parts[4] if len(parts) > 4 else ""
        if not symbolic_id or not resource_name:
            raise ValueError(f"Asset candidate must include id and ResourceName: {raw}")
        item = assets.get(symbolic_id)
        if item is None:
            item = {"id": symbolic_id, "kind": kind or "generic", "resourceName": resource_name, "enabled": True, "tags": []}
            catalog["assets"].append(item)
            assets[symbolic_id] = item
        else:
            item.update({"kind": kind or item.get("kind", "generic"), "resourceName": resource_name, "enabled": True})
        item["provider"] = row_provider or provider
        if source_path:
            item["sourcePath"] = source_path
        imported += 1
    catalog["assets"] = sorted(catalog["assets"], key=lambda x: x.get("id", ""))
    write_json(path, catalog)
    return {"imported": imported, "catalog": str(path), "assets": len(catalog["assets"])}


def import_map_points(tsv_path: str | Path, catalog_path: str | Path, map_id: str, *, display_name: str | None = None) -> dict[str, Any]:
    path = Path(catalog_path)
    if path.exists():
        catalog = read_json(path)
    else:
        catalog = {"catalogVersion": 1, "maps": []}
    maps = catalog.setdefault("maps", [])
    entry = next((m for m in maps if m.get("id") == map_id), None)
    if entry is None:
        entry = {"id": map_id, "displayName": display_name or map_id, "worldResource": "", "points": [], "notes": "Generated from Workbench-captured map points."}
        maps.append(entry)
    points = {p.get("id", ""): p for p in entry.setdefault("points", []) if p.get("id")}
    imported = 0
    for raw in Path(tsv_path).read_text(encoding="utf-8").splitlines():
        raw = raw.strip()
        if not raw or raw.startswith("#"):
            continue
        parts = raw.split("|")
        if len(parts) != 3:
            raise ValueError(f"Invalid map point row: {raw}")
        point_id, category, vector_text = parts
        coords = [float(v) for v in vector_text.split(",")]
        if len(coords) != 3:
            raise ValueError(f"Map point requires three coordinates: {raw}")
        item = points.get(point_id)
        if item is None:
            item = {"id": point_id, "category": category or "scenario", "coordinates": coords}
            entry["points"].append(item)
            points[point_id] = item
        else:
            item.update({"category": category or item.get("category", "scenario"), "coordinates": coords})
        imported += 1
    entry["points"] = sorted(entry["points"], key=lambda x: x.get("id", ""))
    maps.sort(key=lambda x: x.get("id", ""))
    write_json(path, catalog)
    return {"imported": imported, "catalog": str(path), "map": map_id, "points": len(entry["points"])}
