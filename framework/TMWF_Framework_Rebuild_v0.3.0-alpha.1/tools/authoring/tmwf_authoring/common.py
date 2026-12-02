from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any, Iterable

ID_RE = re.compile(r"^[a-z][a-z0-9_]{1,63}$")


def slugify(value: str, fallback: str = "scenario") -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "_", value).strip("_")
    if not value:
        value = fallback
    if value[0].isdigit():
        value = f"s_{value}"
    return value[:64]


def safe_text(value: Any) -> str:
    text = str(value if value is not None else "")
    return text.replace("|", "/").replace("\r", " ").replace("\n", " ").strip()


def deep_copy(value: Any) -> Any:
    return copy.deepcopy(value)


def read_json(path: str | Path) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path: str | Path, data: Any) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def get_by_path(data: Any, path: str) -> Any:
    node = data
    for part in path.split("."):
        if isinstance(node, list):
            node = node[int(part)]
        else:
            node = node[part]
    return node


def set_by_path(data: Any, path: str, value: Any) -> None:
    parts = path.split(".")
    node = data
    for part in parts[:-1]:
        if isinstance(node, list):
            node = node[int(part)]
        else:
            node = node.setdefault(part, {})
    last = parts[-1]
    if isinstance(node, list):
        node[int(last)] = value
    else:
        node[last] = value


def remove_by_path(data: Any, path: str) -> None:
    parts = path.split(".")
    node = data
    for part in parts[:-1]:
        node = node[int(part)] if isinstance(node, list) else node[part]
    last = parts[-1]
    if isinstance(node, list):
        node.pop(int(last))
    else:
        node.pop(last, None)


def first_present(mapping: dict[str, Any], keys: Iterable[str], default: Any = None) -> Any:
    for key in keys:
        if key in mapping:
            return mapping[key]
    return default
