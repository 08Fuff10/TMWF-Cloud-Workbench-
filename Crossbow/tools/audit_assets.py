#!/usr/bin/env python3
"""Read-only asset register and repository snapshot checks."""
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
PREFIX = "Crossbow/Art/"
LEGACY = {"material.mtl", "material_0.png", ".github/workflows/blender-export.yml",
          "mechanism_reference.py", "Tools/check_fbx_exports.py",
          "Tools/convert_obj_to_fbx_blender.py", "Tools/prepare_enfusion_fbx.py"}


def review(register, paths):
    if not isinstance(register, dict) or register.get("schema_version") != 2:
        return ["unsupported register schema"]
    if register.get("scope") != PREFIX or not isinstance(register.get("assets"), list):
        return ["invalid art register scope or entries"]
    errors = []
    actual = {p for p in paths if p.startswith(PREFIX)}
    seen = set()
    for entry in register["assets"]:
        if not isinstance(entry, dict):
            errors.append("invalid asset entry")
            continue
        path = entry.get("path")
        if not isinstance(path, str) or not path.startswith(PREFIX) or ".." in path.split("/"):
            errors.append("asset path outside scope")
            continue
        if path in seen:
            errors.append("duplicate asset entry")
        seen.add(path)
        fields = ("creator", "origin", "creation_date", "permitted_use", "evidence_id",
                  "reviewer", "review_date")
        if any(not isinstance(entry.get(k), str) or not entry[k].strip() for k in fields):
            errors.append(f"incomplete provenance record: {path}")
        if entry.get("rights_review") != "approved":
            errors.append(f"rights review missing: {path}")
    if actual != seen:
        errors.append("tracked art and registered art differ")
    if any(p.startswith("Models/") or p in LEGACY for p in paths):
        errors.append("legacy project content remains in snapshot")
    return errors


def main():
    try:
        reg = json.loads((ROOT / "Crossbow/asset-register.json").read_text(encoding="utf-8"))
        raw = subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "-z"])
        paths = {p.decode("utf-8") for p in raw.split(b"\0") if p}
        errors = review(reg, paths)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps({"result": "FAIL" if errors else "PASS",
                      "registered_art": len(reg["assets"]), "errors": errors,
                      "legal_clearance": "NOT CERTIFIED", "native_validation": "NOT RUN"}, indent=2))
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())
