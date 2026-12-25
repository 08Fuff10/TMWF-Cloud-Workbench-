#!/usr/bin/env python3
"""Read-only inventory of Crossbow assets; no Workbench required."""
from pathlib import Path
import json
import sys

EXTENSIONS = {".blend", ".fbx", ".obj", ".gltf", ".glb", ".dae", ".png", ".tga", ".dds", ".emat", ".xob", ".et", ".prefab", ".gproj", ".c", ".wav", ".ogg"}
CATEGORIES = {
    "source_models": {".blend", ".fbx", ".obj", ".gltf", ".glb", ".dae"},
    "textures_materials": {".png", ".tga", ".dds", ".emat"},
    "engine_assets": {".xob", ".et", ".prefab", ".gproj"},
    "scripts": {".c"},
    "audio": {".wav", ".ogg"},
}
SKIP = {".git", ".venv", "node_modules", "__pycache__", "runs"}
def inventory(root: Path):
    found = {k: [] for k in CATEGORIES}
    for path in root.rglob("*"):
        if not path.is_file() or any(p in SKIP for p in path.relative_to(root).parts):
            continue
        suffix = path.suffix.lower()
        for category, extensions in CATEGORIES.items():
            if suffix in extensions:
                found[category].append(path.relative_to(root).as_posix())
    for paths in found.values():
        paths.sort()
    return {
        "root": str(root),
        "files": found,
        "warnings": [
            "No .gproj found: native Workbench addon project not identified." if not any(x.endswith(".gproj") for x in found["engine_assets"]) else "",
            "No source model found: Blender/mesh export cannot be validated." if not found["source_models"] else "",
            "No prefab found: playable weapon prefab not evidenced." if not any(x.endswith(".prefab") for x in found["engine_assets"]) else "",
        ],
        "native_workbench_test": "NOT RUN",
    }
if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    if not root.is_dir():
        sys.exit(f"Not a directory: {root}")
    result = inventory(root)
    result["warnings"] = [w for w in result["warnings"] if w]
    print(json.dumps(result, indent=2, ensure_ascii=False))
