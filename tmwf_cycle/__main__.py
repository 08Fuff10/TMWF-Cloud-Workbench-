"""Run from the repository root with python -m tmwf_cycle."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import uuid

from hermes_scenario import MAX_BYTES
from .fixes import load_fixes
from .author import cycle, generate, hermes, request_with_feedback
from .catalog import (Stop, check, differences, digest, encode, from_exports,
                      parse, read, require, write)

SMOKE = "For 4 players on Everon, capture the outpost, then defend the base."


def arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    index = commands.add_parser("index", help="Convert reviewed local plugin exports")
    index.add_argument("--metadata", type=Path, required=True)
    index.add_argument("--points", type=Path, required=True)
    index.add_argument("--assets", type=Path)
    index.add_argument("--out", type=Path, required=True)
    diff = commands.add_parser("diff", help="Compare indexes; exit 3 if changed")
    diff.add_argument("old", type=Path)
    diff.add_argument("new", type=Path)
    inspect = commands.add_parser("inspect-fixes", help="Validate a local repair list and print its exact file hash")
    inspect.add_argument("file", type=Path)
    smoke = commands.add_parser("smoke", help="Bundled two-objective logic control")
    run = commands.add_parser("run", help="Resolve and test a scenario")
    source = run.add_mutually_exclusive_group(required=True)
    source.add_argument("--spec", type=Path)
    source.add_argument("--request", type=Path)
    run.add_argument("--index", type=Path, required=True)
    run.add_argument("--approve-index", metavar="SHA256", help="Required for native scenario tests")
    run.add_argument("--pack-dir", type=Path, help="Local addon directory for reviewed packs")
    run.add_argument("--hermes", nargs=3, metavar=("PROFILE", "PROVIDER", "MODEL"),
                     help="Opt in to live generation/point selection. Provider charges possible.")
    for sub in (run, smoke):
        sub.add_argument("--fixes", type=Path, help="Local pre-reviewed correction list")
        sub.add_argument("--approve-fixes", metavar="SHA256")
        sub.add_argument("--repairs", type=int, choices=range(4), default=3)
        sub.add_argument("--out", type=Path, help="New run directory only")
        host = sub.add_mutually_exclusive_group()
        host.add_argument("--steam-common", type=Path, help="Execute using the selected Steam common directory")
        host.add_argument("--native", nargs=2, type=Path, metavar=("WORKBENCH_EXE", "GAME_EXE"),
                         help="Execute on this licensed Windows host in disposable profiles")
        sub.add_argument("--timeout", type=int, default=600, help="Seconds per native stage")
    return parser.parse_args(argv)


def execute(args, folder, report):
    logic = args.action == "smoke"
    remaining = args.repairs
    if args.steam_common:
        from .native import installed
        args.native = installed(args.steam_common)
    agent = index = native = rules = None
    if args.fixes or args.approve_fixes:
        require(args.fixes and args.approve_fixes and args.native, "fix_review_required")
        rules, report["fixes_sha256"] = load_fixes(args.fixes, args.approve_fixes)
    if logic:
        spec = generate(SMOKE, True)
        require(len(spec["objectives"]) == 2, "smoke_fixture")
    else:
        index = check(parse(read(args.index)))
        report["index_sha256"] = digest(encode(index))
        if args.native:
            require(report["index_sha256"] == args.approve_index, "index_review_required")
        if args.hermes:
            def agent(prompt):
                return hermes(args.hermes, prompt)
        text = read(args.request or args.spec, MAX_BYTES)
        if args.request and agent:
            spec, remaining = request_with_feedback(text, agent, report, remaining)
        else:
            spec = generate(text, bool(args.request))
    if args.native:
        from .native import Native
        native = Native(*args.native, args.timeout, getattr(args, "pack_dir", None), rules)
    return cycle(spec, index, folder, report, agent=agent, native=native, logic=logic,
                 limit=remaining)


def main(argv=None):
    args = arguments(argv)
    folder = None
    report = {"format": "tmwf-cycle-1", "release_ready": False, "status": "blocked"}
    try:
        if args.action == "inspect-fixes":
            rules, sha = load_fixes(args.file)
            print(encode({"fixes": sorted(rules), "sha256": sha}))
            return 0
        if args.action == "index":
            result = from_exports(parse(read(args.metadata)), args.points, args.assets)
            write(args.out, encode(result))
            print(encode({"index_sha256": digest(encode(result)), "assets": len(result["assets"]),
                          "points": len(result["points"])}))
            return 0
        if args.action == "diff":
            changes = differences(parse(read(args.old)), parse(read(args.new)))
            print(encode({"changes": changes, "retest_required": bool(changes)}))
            return 3 if changes else 0
        target = args.out or Path("runs") / ("cycle-" + uuid.uuid4().hex)
        target.mkdir(parents=True, exist_ok=False)
        folder = target
        report.update(native_requested=bool(args.native or args.steam_common), hermes_requested=bool(getattr(args, "hermes", None)))
        report["status"] = execute(args, folder, report)
    except Stop as exc:
        report["reason"] = str(exc)
    except (ValueError, KeyError, TypeError, RecursionError, OSError, OverflowError,
            subprocess.SubprocessError) as exc:
        report["reason"] = type(exc).__name__
    if folder:
        try:
            write(folder / "report.json", encode(report))
        except OSError:
            print("Unable to persist report", file=sys.stderr)
            return 2
        print("Local output:", folder)
    print(json.dumps(report, indent=2))
    return 0 if report["status"] in ("offline_pass", "native_smoke_pass") else 2


if __name__ == "__main__":
    sys.exit(main())
