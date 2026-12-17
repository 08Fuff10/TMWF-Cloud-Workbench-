"""Local-only Workbench exports, version comparison and dependency preflight."""
import hashlib
import json
import math
import re
from pathlib import Path

from hermes_scenario import SYMBOL, reject_constant, unique_object


class Stop(ValueError):
    """Stable diagnostic codes only. No raw model output, file paths or logs."""


def require(condition, reason):
    if not condition:
        raise Stop(reason)


def parse(text):
    return json.loads(text, object_pairs_hook=unique_object, parse_constant=reject_constant)


def read(path, size=4_000_000):
    with Path(path).open("rb") as stream:
        raw = stream.read(size + 1)
    require(len(raw) <= size, "input_size")
    return raw.decode("utf-8-sig")


def encode(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, ensure_ascii=True, indent=2) + "\n"


def write(path, text):
    with Path(path).open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(text)


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def symbol(value):
    require(isinstance(value, str) and len(value) <= 96 and SYMBOL.fullmatch(value),
            "invalid_symbol")
    return value


def resource(name, extension):
    # Safe also in a quoted Enforce ResourceName literal. No drive names or escapes.
    require(isinstance(name, str) and len(name) <= 240 and
            re.fullmatch(r"\{[0-9A-Fa-f]{16}\}[A-Za-z0-9_][A-Za-z0-9_./ -]*\." + extension, name)
            and all(part not in ("", ".", "..") and part == part.strip()
                    for part in name[18:].split("/")), "invalid_resource")
    return name


def version(value):
    require(isinstance(value, str) and re.fullmatch(r"[0-9]+(?:\.[0-9]+){1,4}", value),
            "invalid_version")
    return value


def check(index):
    require(isinstance(index, dict) and set(index) == {
        "format", "game", "tools", "map", "world", "packs", "capabilities",
        "assets", "points"
    } and index["format"] == "tmwf-index-1", "index_format")
    for field in ("game", "tools"):
        version(index[field])
    symbol(index["map"])
    require(index["map"] != "unspecified", "map_required")
    resource(index["world"], "ent")
    for key in ("packs", "assets", "points"):
        require(isinstance(index[key], dict), "index_object")
    require(isinstance(index["capabilities"], list), "capabilities")
    for capability in index["capabilities"]:
        symbol(capability)
    guids = {"58D0FB3206B6F859", "C4BC27F3F44E3E43"}
    for key, pack in index["packs"].items():
        symbol(key)
        require(key != "vanilla" and isinstance(pack, dict)
                and set(pack) == {"guid", "installed", "required"}, "pack_format")
        guid = pack["guid"]
        require(isinstance(guid, str) and re.fullmatch(r"[A-F0-9]{16}", guid)
                and guid not in guids, "pack_guid")
        guids.add(guid)
        version(pack["installed"])
        version(pack["required"])
    for key, asset in index["assets"].items():
        symbol(key)
        require(isinstance(asset, dict) and set(asset) == {"kind", "pack", "resource"},
                "asset_format")
        symbol(asset["kind"])
        symbol(asset["pack"])
        resource(asset["resource"], "et")
    for key, point in index["points"].items():
        symbol(key)
        require(isinstance(point, dict) and set(point) == {"kind", "coordinates"},
                "point_format")
        symbol(point["kind"])
        coords = point["coordinates"]
        require(isinstance(coords, list) and len(coords) == 3 and
                all(type(v) in (float, int) and math.isfinite(v) and abs(v) <= 1_000_000
                    for v in coords), "coordinates")
    return index


def rows(path, fields):
    if path:
        for line in read(path).splitlines():
            if line.strip():
                parts = line.split("|")
                require(len(parts) == fields, "export_columns")
                yield parts


def from_exports(metadata, points, assets=None):
    require(isinstance(metadata, dict) and not {"assets", "points", "format"} & metadata.keys(),
            "metadata_keys")
    result = dict(metadata, format="tmwf-index-1", points={}, assets={})
    for key, kind, coords in rows(points, 3):
        require(key not in result["points"], "duplicate_point")
        result["points"][key] = {"kind": kind, "coordinates": [float(x) for x in coords.split(",")]}
    for key, kind, pack, name, _private_path in rows(assets, 5):
        require(key not in result["assets"], "duplicate_asset")
        result["assets"][key] = {"kind": kind, "pack": pack, "resource": name}
    return check(result)


def differences(before, after):
    check(before)
    check(after)
    changes = []
    for field in sorted(before):
        if isinstance(before[field], dict):
            for key in sorted(before[field].keys() | after[field].keys()):
                if before[field].get(key) != after[field].get(key):
                    action = "added" if key not in before[field] else (
                        "removed" if key not in after[field] else "changed")
                    changes.append([field, key, action])
        elif before[field] != after[field]:
            changes.append([field, "changed"])
    return changes


def dependencies(spec, index):
    check(index)
    require(index["map"] == spec["scenario"]["map"], "wrong_map")
    require(index["game"] == index["tools"], "tools_game_mismatch")
    for key, pack in index["packs"].items():
        require(pack["required"] == pack["installed"], "pack_version:" + key)
    for key in spec["content"].get("requiredPacks", []):
        require(symbol(key) in index["packs"] or key == "vanilla", "missing_pack:" + key)
    for key in spec.get("requestedCapabilities", []):
        require(symbol(key) in index["capabilities"], "missing_capability:" + key)
    for asset in index["assets"].values():
        key = asset["pack"]
        require(key == "vanilla" or key in index["packs"], "missing_provider:" + key)
    requested = set()
    for obj in spec["objectives"]:
        target = obj.get("target", {})
        if target.get("asset"):
            requested.add(target["asset"])
            require(type(target.get("count", 1)) is int and target.get("count", 1) == 1,
                    "unsupported_target_count")
        elif obj["type"] in {"destroy", "rescue", "retrieve", "escort", "convoy"}:
            raise Stop("target_required:" + symbol(obj["id"]))
    for enc in spec.get("encounters", []):
        for count, field in (("groups", "groupAsset"), ("vehicles", "vehicleAsset")):
            if enc.get(count) and not enc.get(field):
                raise Stop("encounter_asset_required:" + field)
            if enc.get(field):
                requested.add(enc[field])
    missing = requested - index["assets"].keys()
    require(not missing, "missing_assets:" + ",".join(sorted(missing)))
    return sorted(requested)
