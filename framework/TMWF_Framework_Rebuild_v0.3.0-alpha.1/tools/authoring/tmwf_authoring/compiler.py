from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .common import slugify
from .templates import load_template

FACTION_ALIASES = {
    "us": "US", "usa": "US", "american": "US", "americans": "US", "u.s.": "US",
    "soviet": "USSR", "soviets": "USSR", "ussr": "USSR", "russian": "USSR", "russians": "USSR",
    "fia": "FIA", "rebel": "FIA", "rebels": "FIA", "resistance": "FIA",
}

OBJECTIVE_KEYWORDS = [
    ("destroy", "destroy"), ("sabotage", "destroy"), ("demolish", "destroy"),
    ("rescue", "rescue"), ("free the prisoner", "rescue"), ("free prisoners", "rescue"),
    ("defend", "hold"), ("hold", "hold"), ("capture", "capture"), ("seize", "capture"),
    ("retrieve", "retrieve"), ("recover", "retrieve"), ("escort", "escort"), ("convoy", "convoy"),
    ("search", "search"), ("find", "search"), ("patrol", "search"), ("extract", "custom"), ("exfil", "custom"),
]


def compile_prompt(prompt: str, template_dir: Path, explicit_template: str | None = None) -> dict[str, Any]:
    if not prompt or not prompt.strip():
        raise ValueError("Prompt is empty")
    normalized = " ".join(prompt.strip().split())
    low = normalized.lower()
    template_name = explicit_template or _detect_template(low)
    spec = load_template(template_dir, template_name)

    scenario_id = slugify(_extract_title(normalized) or f"{template_name}_mission")
    title = _extract_title(normalized) or _title_from_id(scenario_id)
    spec["schemaVersion"] = 1
    spec["scenario"].update({"id": scenario_id, "title": title, "template": template_name, "description": normalized[:600], "map": _detect_map(low)})

    pmin, pmax = _detect_players(low)
    spec["players"]["min"] = pmin
    spec["players"]["max"] = pmax
    friendly, enemy = _detect_factions(low)
    spec["players"]["faction"] = friendly
    spec["content"]["enemyFaction"] = enemy
    spec["environment"]["time"] = _detect_time(low)
    spec["environment"]["weather"] = _detect_weather(low)

    difficulty = _detect_difficulty(low)
    spec["difficulty"]["preset"] = difficulty
    spec["difficulty"].update(_difficulty_values(difficulty))

    no_respawn = bool(re.search(r"\b(no|without|disable(?:d)?)\s+respawns?\b", low))
    if no_respawn:
        spec["players"]["respawn"] = {"mode": "disabled", "tickets": 0, "delaySeconds": 0}
    elif "limited respawn" in low or "limited respawns" in low:
        tickets = _extract_nearby_number(low, "respawn", 10)
        spec["players"]["respawn"] = {"mode": "tickets", "tickets": tickets, "delaySeconds": 15}

    if "medic required" in low or "medic is required" in low or "require a medic" in low:
        spec["rules"]["medicRequired"] = True
    if "low ammo" in low or "low ammunition" in low or "limited ammo" in low or "limited ammunition" in low or "little ammunition" in low:
        spec["rules"]["logisticsPreset"] = "scarce"
    if "stealth" in low:
        spec["rules"]["stealthPreferred"] = True
    if "random" in low or "randomized" in low or "randomised" in low:
        spec["authoring"]["randomizeLocations"] = True

    objectives = _extract_objectives(normalized, friendly)
    if objectives:
        spec["objectives"] = objectives
    encounter = _extract_counterattack(low, enemy)
    if encounter:
        spec.setdefault("encounters", []).append(encounter)

    if "helicopter" in low or re.search(r"\bheli\b", low):
        spec.setdefault("requestedCapabilities", []).append("helicopter")
    if "night vision" in low or "nvg" in low:
        spec.setdefault("requestedCapabilities", []).append("night_vision")

    spec["authoring"].update({
        "source": "natural_language_prompt",
        "compiler": "tmwf-heuristic-v1",
        "sourcePrompt": normalized,
        "generatedAtUtc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    })
    _chain_objectives(spec["objectives"])
    return spec


def _detect_template(low: str) -> str:
    if "convoy" in low or "escort" in low: return "convoy"
    if "defend" in low or "hold the" in low: return "defend"
    if "rescue" in low or "prisoner" in low or "hostage" in low: return "rescue"
    if "patrol" in low or "search" in low: return "patrol"
    if "sabotage" in low or "destroy" in low or "demolish" in low: return "sabotage"
    return "raid"


def _extract_title(prompt: str) -> str | None:
    m = re.search(r"(?:called|named|title(?:d)?)[\s:\"']+([A-Za-z0-9 _\-]{3,60})", prompt, re.I)
    if not m: return None
    title = re.split(r"[.;,]", m.group(1))[0].strip(" \"'")
    return title or None


def _title_from_id(value: str) -> str:
    return " ".join(p.capitalize() for p in value.split("_"))


def _detect_map(low: str) -> str:
    for name in ("everon", "arland"):
        if re.search(rf"\b{name}\b", low): return name
    return "unspecified"


def _detect_players(low: str) -> tuple[int, int]:
    m = re.search(r"\b(\d{1,2})\s*(?:-|to)\s*(\d{1,2})\s*players?\b", low)
    if m:
        a, b = int(m.group(1)), int(m.group(2)); return max(1, min(a,b)), max(a,b)
    m = re.search(r"\b(?:for\s+)?(\d{1,2})\s*(?:-|\s)\s*players?\b", low)
    if m:
        n=max(1,int(m.group(1))); return 1,n
    return 1,8


def _detect_factions(low: str) -> tuple[str, str]:
    friendly, enemy = "US", "USSR"
    if any(x in low for x in ("fia troops", "fia forces", "rebels start", "resistance troops")): friendly="FIA"
    if any(x in low for x in ("soviet troops start", "soviet players", "ussr troops start")): friendly,enemy="USSR","US"
    if any(x in low for x in ("against americans", "against us troops", "enemy americans")): enemy="US"
    if any(x in low for x in ("against fia", "enemy rebels", "against rebels")): enemy="FIA"
    return friendly,enemy


def _detect_time(low: str) -> str:
    m=re.search(r"\b([01]?\d|2[0-3]):([0-5]\d)\b", low)
    if m: return f"{int(m.group(1)):02d}:{m.group(2)}"
    if "dawn" in low or "sunrise" in low: return "05:30"
    if "dusk" in low or "sunset" in low: return "20:30"
    if "night" in low: return "02:00"
    if "evening" in low: return "19:00"
    return "12:00"


def _detect_weather(low: str) -> str:
    for key in ("storm","rain","fog","overcast","clear"):
        if key in low: return key
    return "dynamic"


def _detect_difficulty(low: str) -> str:
    if any(x in low for x in ("extreme","brutal","very hard")): return "extreme"
    if any(x in low for x in ("hard","difficult","hardcore")): return "hard"
    if any(x in low for x in ("easy","beginner")): return "easy"
    return "normal"


def _difficulty_values(preset: str) -> dict[str, Any]:
    return {
        "easy":{"enemyMultiplier":0.75,"reinforcementMultiplier":0.7,"aiBudgetMultiplier":0.75},
        "normal":{"enemyMultiplier":1.0,"reinforcementMultiplier":1.0,"aiBudgetMultiplier":1.0},
        "hard":{"enemyMultiplier":1.3,"reinforcementMultiplier":1.25,"aiBudgetMultiplier":1.25},
        "extreme":{"enemyMultiplier":1.6,"reinforcementMultiplier":1.5,"aiBudgetMultiplier":1.5},
    }[preset]


def _extract_objectives(prompt: str, friendly: str) -> list[dict[str, Any]]:
    low=prompt.lower(); hits=[]; seen=[]
    for keyword,otype in OBJECTIVE_KEYWORDS:
        for match in re.finditer(rf"\b{re.escape(keyword)}\b", low):
            pos=match.start()
            prefix=low[max(0,pos-20):pos]
            if re.search(r"(?:after|after the|following|once)\s+$",prefix):
                continue
            if any(abs(pos-p)<14 for p in seen): continue
            seen.append(pos); hits.append((pos,keyword,otype))
    hits.sort(key=lambda x:x[0]); objectives=[]
    for index,(pos,keyword,otype) in enumerate(hits[:8],1):
        fragment=_sentence_fragment(prompt,pos)
        noun=_noun_hint(fragment)
        oid=slugify(f"{otype}_{noun}_{index}",f"objective_{index}")
        target_asset=_target_asset_hint(otype,noun)
        objectives.append({
            "id":oid,"type":otype,"title":_objective_title(keyword,fragment),"description":fragment[:240],
            "ownerFaction":friendly,"required":True,"requires":[],
            "location":{"mode":"auto","mapPoint":"","radius":30},
            "target":{"asset":target_asset,"count":1} if target_asset else {},
            "completion":{"mode":"framework_default"},
        })
    return objectives


def _sentence_fragment(prompt: str, pos: int) -> str:
    # Start at the actual action word. Stop at "then", a comma, semicolon, newline or period.
    ends=[]
    lower=prompt.lower()
    for token in (", then ", " then ", ",", ";", "\n", "."):
        i=lower.find(token,pos+1)
        if i>=0: ends.append(i)
    end=min(ends) if ends else len(prompt)
    frag=prompt[pos:end].strip(" ,:-")
    return frag or prompt[max(0,pos-20):pos+100].strip()


def _noun_hint(fragment: str) -> str:
    low=fragment.lower()
    for noun in ("radio station","radio","prisoner","hostage","bridge","depot","base","outpost","convoy","vehicle","cache","officer","village","hill","airfield"):
        if noun in low: return slugify(noun)
    words=re.findall(r"[a-zA-Z]{4,}",fragment)
    stop={"destroy","sabotage","rescue","defend","capture","retrieve","escort","search","patrol","objective","then","after","with","from","into","against","enemy"}
    for word in words:
        if word.lower() not in stop: return slugify(word)
    return "target"


def _target_asset_hint(otype: str, noun: str) -> str:
    if otype in {"destroy","retrieve","rescue","escort","convoy"}: return f"objective.{noun}"
    return ""


def _objective_title(keyword: str, fragment: str) -> str:
    text=fragment.strip()
    return text[0].upper()+text[1:] if text else keyword.capitalize()


def _chain_objectives(objectives: list[dict[str, Any]]) -> None:
    previous=None
    for objective in objectives:
        objective["requires"]=[previous] if previous else []
        previous=objective["id"]


def _extract_counterattack(low: str, enemy: str) -> dict[str, Any] | None:
    if not any(k in low for k in ("counterattack","counter-attack","reinforcement","reinforcements")): return None
    return {
        "id":"enemy_counterattack","type":"reinforcement","faction":enemy,
        "trigger":{"event":"after_last_objective"},
        "groups":max(1,_extract_nearby_number(low,"group",2)),"vehicles":max(0,_extract_nearby_number(low,"vehicle",0)),
        "aiProfile":"enemy_assault","spawn":{"mode":"auto","mapPoint":"","radius":100},
    }


def _extract_nearby_number(low: str, word: str, default: int) -> int:
    for pattern in (rf"(\d+)\s+{word}s?",rf"{word}s?\s*[:=]?\s*(\d+)"):
        m=re.search(pattern,low)
        if m: return int(m.group(1))
    words={"one":1,"two":2,"three":3,"four":4,"five":5,"six":6}
    for text,value in words.items():
        if re.search(rf"\b{text}\s+{word}s?\b",low): return value
    return default
