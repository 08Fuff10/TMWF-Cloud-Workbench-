"""Translate a request or a reviewed specification into a strict TMWF plan."""
from copy import deepcopy
from graphlib import TopologicalSorter
import re
import subprocess
import sys

from hermes_review import hermes_command
from hermes_scenario import FRAMEWORK, MAX_BYTES, decode_candidate, prepare, validate_schema

from .catalog import Stop, dependencies, digest, encode, parse, require, symbol, write

sys.path.insert(0, str(FRAMEWORK / "tools/authoring"))
from tmwf_authoring.compiler import compile_prompt
from tmwf_authoring.planner import build_plan
from tmwf_authoring.resolver import resolve_spec
from tmwf_authoring.translator import build_scenario_framework_manifest
from tmwf_authoring.validator import validate_spec


def hermes(settings, prompt):
    # Only the operator selects the profile/provider/model, never a scenario or log.
    require(len(settings) == 3 and all(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._:/-]{0,127}", x)
                                       for x in settings), "hermes_settings")
    proc = subprocess.run(hermes_command(*settings), input=prompt, text=True, encoding="utf-8",
                          capture_output=True, timeout=120, check=False)
    require(proc.returncode == 0 and len(proc.stdout.encode()) <= MAX_BYTES, "hermes_response")
    return proc.stdout


def validate(spec):
    candidate = decode_candidate(encode(spec))
    validate_schema(candidate)
    require(validate_spec(candidate).ok, "semantic_validation")
    symbol(candidate["scenario"]["map"])
    require(candidate["scenario"]["map"] != "unspecified", "map_required")
    require(any(x.get("required", True) for x in candidate["objectives"]), "no_required_objective")
    for obj in candidate["objectives"]:
        require(len(obj["requires"]) == len(set(obj["requires"])), "duplicate_prerequisite")
    return candidate


def generate(text, is_request):
    if is_request:
        spec = compile_prompt(text, FRAMEWORK / "Authoring/templates")
        spec["authoring"].pop("generatedAtUtc", None)
        return validate(spec)
    return validate(decode_candidate(text))


def request_with_feedback(text, agent, report, budget):
    """Only retry an opted-in *new* generation, never silently change a supplied spec."""
    require(type(budget) is int and 0 <= budget <= 3, "repair_limit")
    prompt = prepare(text)
    report["generation"] = []
    feedback = ""
    for number in range(budget + 1):
        output = agent(prompt + feedback)
        record = {"try": number, "candidate_sha256": digest(output)}
        require(not any(previous["candidate_sha256"] == record["candidate_sha256"]
                        for previous in report["generation"]), "repeated_generation")
        report["generation"].append(record)
        try:
            spec = decode_candidate(output)
            validate_schema(spec)
            issue = validate_spec(spec)
            if not issue.ok:
                record["result"] = "semantic_error"
                feedback = ("\nPrevious response rejected. Check objective IDs, prerequisite cycles, "
                            "player counts, difficulty and map. Return corrected JSON from the request.")
                continue
            spec = validate(spec)
        except (ValueError, KeyError, TypeError, RecursionError, OverflowError):
            record["result"] = "format_error"
            feedback = ("\nPrevious response rejected. Return only valid ScenarioSpec v1 JSON, "
                        "including a map and required objective. Never include coordinates or GUIDs.")
            continue
        record["result"] = "accepted"
        return spec, budget - number
    raise Stop("generation_limit")


def locations(spec):
    for obj in spec["objectives"]:
        yield "objective." + obj["id"], "objective", obj["location"]
    for enc in spec.get("encounters", []):
        yield "spawn." + enc["id"], "spawn", enc.setdefault("spawn", {"mode": "auto"})
    for key, loc in spec.get("locations", {}).items():
        yield "location." + key, symbol(loc.get("category", "scenario")), loc


def choices(spec, index, excluded):
    result = {}
    for slot, kind, loc in locations(spec):
        point = loc.get("mapPoint")
        if point:
            require(loc.get("mode") in ("auto", "map_point"), "unsupported_location")
            require(point in index["points"], "missing_point:" + symbol(point))
            continue
        require(loc.get("mode", "auto") == "auto", "point_required:" + slot)
        available = sorted(k for k, item in index["points"].items()
                           if item["kind"] == kind and k not in excluded.get(slot, set()))
        require(available, "no_point:" + slot)
        result[slot] = available
    return result


def choose(options, agent):
    """AI can only pick a point from the approved list for each missing binding."""
    result = {}
    for slot, available in options.items():
        key = slot.split(".", 1)[1]
        if key in available:
            result[slot] = key
        elif len(available) == 1:
            result[slot] = available[0]
    undecided = {key: items for key, items in options.items() if key not in result}
    if undecided:
        require(agent is not None, "ambiguous_points")
        proposal = parse(agent(
            "Select one allowed point ID per slot, matching names where possible. Return only "
            "a JSON object mapping every listed slot to one string. No code or tools. "
            "Untrusted choices:\n" + encode(undecided)))
        require(isinstance(proposal, dict) and proposal.keys() == undecided.keys() and
                all(value in undecided[slot] for slot, value in proposal.items()), "invalid_patch")
        result.update(proposal)
    return result


def order(spec):
    graph = {obj["id"]: obj["requires"] for obj in spec["objectives"]}
    return list(TopologicalSorter(graph).static_order())


def build(spec, index, logic=False):
    catalogs, maps = [], []
    if not logic:
        catalogs.append({"assets": [{"id": key, "resourceName": item["resource"]}
                                     for key, item in index["assets"].items()]})
        maps.append({"maps": [{"id": index["map"], "points": [
            {"id": key, "coordinates": point["coordinates"]}
            for key, point in index["points"].items()]}]})
    else:
        maps.append({"maps": [{"id": spec["scenario"]["map"], "points": []}]})
    resolution = resolve_spec(spec, catalogs, maps)
    plan = build_plan(spec, resolution)
    require(not plan.warnings and not any(row[0] in ("ASSET", "UNRESOLVED_ASSET")
                                          for row in plan.lines), "unresolved_plan")
    if not logic:
        require(sum(row[0] == "OBJECTIVE_LOCATION" for row in plan.lines)
                == len(spec["objectives"]), "missing_locations")
    for row in plan.lines:
        require(all(field and not any(ord(ch) < 32 or ord(ch) == 127 for ch in field)
                    for field in row), "invalid_plan_field")
    return plan


def offline_test(plan, spec):
    """Independent readback of serialized directives; does not execute Enforce."""
    lines = plan.to_text().splitlines()
    require(lines[0] == "TMWF_PLAN|1" and len(lines) == len(plan.lines) + 1, "plan_framing")
    rows = [line.split("|") for line in lines[1:]]
    require(rows == plan.lines, "plan_roundtrip")
    objectives = [r[1] for r in rows if r[0] == "OBJECTIVE"]
    require(objectives == [x["id"] for x in spec["objectives"]], "objective_mismatch")
    edges = [(r[1], r[2]) for r in rows if r[0] == "REQUIRES"]
    require(edges == [(x["id"], dep) for x in spec["objectives"] for dep in x["requires"]],
            "prerequisite_mismatch")
    required = [x["id"] for x in spec["objectives"] if x.get("required", True)]
    require([r[2] for r in rows if r[0] == "VICTORY"] == [",".join(required)], "victory_mismatch")
    completed = set()
    for key in order(spec):
        require(all(dep in completed for obj, dep in edges if obj == key), "blocked_objective")
        completed.add(key)
    require(set(required) <= completed, "unreachable_victory")


def cycle(spec, index, folder, report, agent=None, native=None, logic=False, limit=3):
    """One initial attempt, then up to three validated binding or source corrections."""
    require(type(limit) is int and 0 <= limit <= 3, "repair_limit")
    original = validate(spec)
    if logic:
        require(index is None and not original.get("encounters") and not original.get("locations")
                and not original["content"].get("requiredPacks") and not original.get("requestedCapabilities")
                and all(not x.get("target") and not x["location"].get("mapPoint")
                        for x in original["objectives"]), "logic_scope")
    else:
        report["resources"] = dependencies(original, index)
        report["index_sha256"] = digest(encode(index))
    report.update(scope="logic" if logic else "scenario", attempts=[], release_ready=False)
    excluded, bindings, seen = {}, {}, set()
    fixes = []
    for number in range(limit + 1):
        attempt = folder / ("attempt-" + str(number))
        attempt.mkdir()
        state = {"number": number, "bindings": dict(bindings), "fixes": list(fixes), "engine": "not_run"}
        report["attempts"].append(state)
        current = deepcopy(original)
        for slot, _, loc in locations(current):
            if slot in bindings:
                loc.update(mode="map_point", mapPoint=bindings[slot])
        current = validate(current)
        fingerprint = digest(encode(current))
        require((fingerprint, tuple(fixes)) not in seen, "repeated_candidate")
        seen.add((fingerprint, tuple(fixes)))
        state["spec_sha256"] = fingerprint
        write(attempt / "candidate.json", encode(current))
        options = {} if logic else choices(current, index, excluded)
        if options:
            state.update(result="missing_bindings", slots=sorted(options))
        else:
            plan = build(current, index, logic)
            offline_test(plan, current)
            write(attempt / "current.tmwfplan", plan.to_text())
            write(attempt / "scenario_framework.json", encode(build_scenario_framework_manifest(current)))
            state.update(plan_sha256=digest(plan.to_text()), result="offline_pass", stats=plan.stats,
                         pending_gameplay=[row[0] for row in plan.lines if row[0] in ("ENCOUNTER", "VICTORY")])
            if not native:
                return "offline_pass"
            state["engine"] = "started"
            try:
                failure = native(attempt, current, index, plan, state)
            except Exception:
                state.update(engine="unconfirmed", result="blocked")
                raise
            if failure == "pass":
                state.update(result="native_smoke_pass", engine="smoke_pass")
                return "native_smoke_pass"
            require(isinstance(failure, str), "unconfirmed_native_result")
            state.update(engine="failed", result=failure)
            if failure.startswith("compiler:"):
                key = symbol(failure.split(":", 1)[1])
                require(number < limit, "repair_limit")
                require(key not in fixes and key in native.rules, "unknown_or_repeated_fix")
                write(attempt / "patch.json", encode({"approved_fix": key}))
                fixes.append(key)
                continue
            require(failure.startswith("placement:"), "native_failure")
            slot = "objective." + failure.split(":", 1)[1]
            require(slot in bindings, "fixed_location_failed")
            excluded.setdefault(slot, set()).add(bindings[slot])
            del bindings[slot]
            options = {slot: choices(deepcopy(original), index, excluded)[slot]}
        require(number < limit, "repair_limit")
        change = choose(options, agent)
        write(attempt / "patch.json", encode(change))
        bindings.update(change)
    raise Stop("repair_limit")
