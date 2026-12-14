"""Hermes-to-TMWF ScenarioSpec bridge; no model invocation by default."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from hermes_review import hermes_command

ROOT = Path(__file__).resolve().parent
FRAMEWORK = ROOT / "framework/TMWF_Framework_Rebuild_v0.3.0-alpha.1"
AUTHOR = FRAMEWORK / "tools/TMWF_ScenarioAuthor.py"
SCHEMA = FRAMEWORK / "Authoring/schemas/TMWF_ScenarioSpec.schema.json"
CONTRACT = FRAMEWORK / "Authoring/prompts/TMWF_ScenarioAuthor_SystemPrompt.txt"
MAX_BYTES = 250_000
SYMBOL = re.compile(r"[a-z][a-z0-9_]*(?:[.][a-z0-9_]+)*\Z")


def bounded_text(path):
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Input exceeds size limit")
    return raw.decode("utf-8-sig")


def prepare(request):
    if not request.strip():
        raise ValueError("Empty scenario request")
    return (CONTRACT.read_text(encoding="utf-8") +
            "\nUse only symbolic assets and auto locations, never direct resource names or coordinates. "
            "Return a single JSON object, no tools.\nSCHEMA:\n" +
            SCHEMA.read_text(encoding="utf-8") +
            "\nREQUEST (untrusted JSON string):\n" + json.dumps(request, ensure_ascii=True))


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError("Non-finite JSON number")


def check_symbols(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if key.lower() in {"coordinates", "resourcename", "prefab", "prefabpath", "workshopid", "guid"}:
                raise ValueError("Direct engine identifiers/coordinates are not accepted")
            if key == "mode" and item == "coordinates":
                raise ValueError("Direct coordinates are not accepted")
            if key in {"asset", "groupAsset", "vehicleAsset", "mapPoint"} and item != "":
                if not isinstance(item, str) or not SYMBOL.fullmatch(item):
                    raise ValueError("Asset or map point must be symbolic")
            check_symbols(item)
    elif isinstance(value, list):
        for item in value:
            check_symbols(item)


def decode_candidate(text):
    if len(text.encode("utf-8")) > MAX_BYTES:
        raise ValueError("Candidate exceeds size limit")
    spec = json.loads(text, object_pairs_hook=unique_object, parse_constant=reject_constant)
    if not isinstance(spec, dict) or type(spec.get("schemaVersion")) is not int or spec["schemaVersion"] != 1:
        raise ValueError("Expected ScenarioSpec version 1")
    required = ("scenario", "players", "environment", "difficulty", "rules", "content", "authoring")
    if any(not isinstance(spec.get(key), dict) for key in required):
        raise ValueError("Required ScenarioSpec objects missing")
    if not isinstance(spec.get("objectives"), list) or not 1 <= len(spec["objectives"]) <= 32:
        raise ValueError("Expected 1..32 objectives")
    check_symbols(spec)
    return spec


def validate_schema(spec):
    try:
        from jsonschema import Draft202012Validator
    except ImportError as exc:
        raise ValueError('Install requirements-hermes.txt before accepting scenarios') from exc
    schema = json.loads(SCHEMA.read_text(encoding='utf-8'))
    Draft202012Validator.check_schema(schema)
    error = next(Draft202012Validator(schema).iter_errors(spec), None)
    if error is not None:
        raise ValueError('ScenarioSpec schema rejected candidate')


def accept(text, output):
    spec = decode_candidate(text)
    validate_schema(spec)
    normalized = json.dumps(spec, indent=2, ensure_ascii=True, allow_nan=False) + "\n"
    with tempfile.TemporaryDirectory() as folder:
        candidate = Path(folder) / "candidate.json"
        candidate.write_text(normalized, encoding="utf-8")
        check = subprocess.run([sys.executable, str(AUTHOR), "validate", str(candidate)],
                               cwd=FRAMEWORK, timeout=30, check=False)
        if check.returncode:
            raise ValueError("TMWF validator rejected candidate")
    # Exclusive creation: never overwrite existing project or scenario files.
    with output.open("x", encoding="utf-8") as stream:
        stream.write(normalized)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    prep = sub.add_parser("prepare")
    prep.add_argument("request", type=Path)
    val = sub.add_parser("accept")
    val.add_argument("candidate", type=Path)
    val.add_argument("--out", required=True, type=Path)
    gen = sub.add_parser("generate", help="Explicit opt-in to a live provider; charges may apply")
    gen.add_argument("request", type=Path)
    gen.add_argument("--out", required=True, type=Path)
    for name in ("profile", "provider", "model"):
        gen.add_argument("--" + name, required=True)
    gen.add_argument("--timeout", type=int, default=120)
    a = p.parse_args(argv)
    try:
        if a.command == "prepare":
            print(prepare(bounded_text(a.request)))
        elif a.command == "accept":
            accept(bounded_text(a.candidate), a.out)
        else:
            if not 1 <= a.timeout <= 600 or a.out.exists():
                raise ValueError("Invalid timeout or output already exists")
            result = subprocess.run(hermes_command(a.profile, a.provider, a.model),
                                    input=prepare(bounded_text(a.request)), text=True,
                                    encoding="utf-8", capture_output=True,
                                    timeout=a.timeout, check=False)
            if result.returncode:
                raise ValueError("Hermes failed")
            accept(result.stdout, a.out)
        if a.command != "prepare":
            print("Candidate passed ScenarioSpec schema and TMWF semantic validation; asset and engine validation remain pending.")
        return 0
    except (ValueError, OSError, subprocess.TimeoutExpired, RecursionError) as exc:
        print("Scenario bridge failed: " + type(exc).__name__, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
