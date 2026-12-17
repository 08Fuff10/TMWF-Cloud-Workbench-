"""Exact, operator-reviewed compiler corrections. Only for disposable Enforce copies."""
import hashlib
from pathlib import Path
import re

from .catalog import Stop, parse, read, require, symbol

PATH = re.compile(r"Scripts/Game/TMWF/(?:[A-Za-z0-9_]+/)*TMWF_[A-Za-z0-9_]+\.c")
SCRIPT_ERROR = re.compile(r"\bSCRIPT\s*\(E\)", re.I)


def load_fixes(path, approval=None):
    raw = Path(path).read_bytes() if Path(path).stat().st_size <= 100_000 else b""
    require(0 < len(raw) <= 100_000, "fix_size")
    fingerprint = hashlib.sha256(raw).hexdigest()
    if approval is not None:
        require(approval == fingerprint, "fix_review_required")
    rules = parse(raw.decode("utf-8-sig"))
    require(isinstance(rules, list) and 1 <= len(rules) <= 32, "fix_list")
    by_id = {}
    for rule in rules:
        require(isinstance(rule, dict) and set(rule) ==
                {"id", "file", "before_sha256", "diagnostic", "old", "new"}
                and all(isinstance(s, str) for s in rule.values()), "fix_schema")
        key = symbol(rule["id"])
        require(key not in by_id and PATH.fullmatch(rule["file"]) and
                re.fullmatch(r"[a-f0-9]{64}", rule["before_sha256"]), "fix_identity")
        require(8 <= len(rule["diagnostic"]) <= 200 and rule["diagnostic"].isprintable()
                and 0 < len(rule["old"]) <= 512 and len(rule["new"]) <= 512
                and rule["old"] != rule["new"] and
                all("\x00" not in rule[k] and rule[k].count("\n") <= 6 for k in ("old", "new")),
                "fix_scope")
        by_id[key] = rule
    return by_id, fingerprint


def matching(rules, used, code, logs):
    # Never match on an exit code alone, a generic startup error or an ambiguous set.
    if code not in (-1, 4294967295):
        return None
    lines = set(line.replace("\\", "/").lower() for line in logs.splitlines()
                if SCRIPT_ERROR.search(line))
    hits = set()
    for line in lines:
        for key, rule in rules.items():
            if rule["file"].lower() in line and rule["diagnostic"].lower() in line:
                hits.add(key)
    if not hits:
        return None
    require(len(hits) == 1, "ambiguous_compiler_fix")
    key = hits.pop()
    require(key not in used, "repeated_compiler_fix")
    return key


def apply(addon, rule):
    rel = rule["file"]
    require(PATH.fullmatch(rel), "fix_identity")
    path = addon / rel
    require(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(addon.resolve()),
            "fix_target")
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == rule["before_sha256"], "fix_source_changed")
    old, new = rule["old"].encode(), rule["new"].encode()
    require(data.count(old) == 1, "fix_not_unique")
    result = data.replace(old, new, 1)
    path.write_bytes(result)
    return hashlib.sha256(result).hexdigest()
