#!/usr/bin/env python3
"""Verify the visual asset register against tracked file metadata only."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
ROOT_MATERIALS = {"material.mtl", "material_0.png"}
SHA = re.compile(r"[0-9a-f]{40}")


def in_scope(path):
    return path.startswith("Models/") or path in ROOT_MATERIALS


def check_register(register, tracked):
    errors = []
    if not isinstance(register, dict) or register.get("schema_version") != 1:
        return ["unsupported register schema"]
    if register.get("review_status") != "pending":
        errors.append("review status must accurately remain pending in this register")
    baseline = register.get("baseline_commit")
    if not isinstance(baseline, str) or not SHA.fullmatch(baseline):
        errors.append("invalid baseline commit")
    assets = register.get("assets")
    if not isinstance(assets, list) or not assets:
        return errors + ["asset register must contain entries"]
    seen = set()
    for entry in assets:
        if not isinstance(entry, dict):
            errors.append("invalid asset entry")
            continue
        path = entry.get("path")
        if not isinstance(path, str) or not in_scope(path) or ".." in path.split("/"):
            errors.append("invalid asset path")
            continue
        if path in seen:
            errors.append(f"duplicate entry: {path}")
        seen.add(path)
        blob = entry.get("git_blob")
        if not isinstance(blob, str) or not SHA.fullmatch(blob):
            errors.append(f"invalid Git identity: {path}")
        elif tracked.get(path) != blob:
            errors.append(f"tracked identity missing or changed: {path}")
        size = entry.get("bytes")
        if type(size) is not int or size <= 0:
            errors.append(f"invalid recorded size: {path}")
        if entry.get("provenance") != "unverified":
            errors.append(f"unverified provenance must be recorded explicitly: {path}")
        if entry.get("visual_review") != "not_performed":
            errors.append(f"visual review evidence is not established: {path}")
    for path in sorted(p for p in tracked if in_scope(p) and p not in seen):
        errors.append(f"missing register entry: {path}")
    return errors


def tracked_blobs(root):
    data = subprocess.check_output(
        ["git", "-C", str(root), "ls-files", "--stage", "-z"]
    )
    result = {}
    for item in data.split(b"\0"):
        if not item:
            continue
        metadata, raw_path = item.split(b"\t", 1)
        mode, sha, stage = metadata.decode("ascii").split()
        path = raw_path.decode("utf-8")
        if not in_scope(path):
            continue
        if stage != "0" or mode not in {"100644", "100755"}:
            raise ValueError(f"unmerged or non-regular asset entry: {path}")
        result[path] = sha
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=ROOT)
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        register = json.loads((root / "Crossbow/asset-register.json").read_text(encoding="utf-8"))
        errors = check_register(register, tracked_blobs(root))
    except (OSError, ValueError, UnicodeError, subprocess.CalledProcessError) as exc:
        print(f"Metadata audit failed: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({
        "result": "FAIL" if errors else "PASS",
        "scope": "tracked metadata only",
        "visual_review": "NOT RUN",
        "native_workbench_test": "NOT RUN",
        "errors": errors,
    }, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
