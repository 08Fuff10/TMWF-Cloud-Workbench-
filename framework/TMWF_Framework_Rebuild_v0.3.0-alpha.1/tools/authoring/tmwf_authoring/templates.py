from __future__ import annotations

from pathlib import Path
from typing import Any

from .common import read_json, deep_copy


def load_template(template_dir: Path, name: str) -> dict[str, Any]:
    path = template_dir / f"{name}.json"
    if not path.exists():
        raise FileNotFoundError(f"Unknown scenario template: {name}")
    return deep_copy(read_json(path))


def merge_template(base: dict[str, Any], overlay: dict[str, Any]) -> dict[str, Any]:
    result = deep_copy(base)
    _merge(result, overlay)
    return result


def _merge(target: dict[str, Any], overlay: dict[str, Any]) -> None:
    for key, value in overlay.items():
        if isinstance(value, dict) and isinstance(target.get(key), dict):
            _merge(target[key], value)
        else:
            target[key] = deep_copy(value)
