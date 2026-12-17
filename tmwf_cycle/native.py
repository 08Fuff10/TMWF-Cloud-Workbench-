"""Opt-in Windows host. One copied addon, a fresh profile per stage and no network listener."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import uuid

import cloud_compile
from hermes_scenario import FRAMEWORK

from . import fixes
from .author import order
from .catalog import Stop, check, digest, read, require, symbol, write

TEMPLATE = Path(__file__).with_name("TMWF_CycleTest.c.in")
PROJECT_ID = "C4BC27F3F44E3E43"
BASE_GAME = "58D0FB3206B6F859"
GUID = re.compile(r'(?m)^\s*GUID\s+"([A-Fa-f0-9]{16})"\s*$')
ERROR = re.compile(r"\b(?:SCRIPT|ENGINE|RESOURCE|INIT|WORLD|ADDON|PLATFORM|TEST)\s*\(E\)"
                   r"|fatal error|unhandled exception|script validation failed|cannot compile", re.I)


def installed(common):
    """Only conventional Steam paths. No registry queries, downloads or broad disk search."""
    require(os.name == "nt", "windows_host_required")
    root = Path(common).resolve()
    tools = root / "Arma Reforger Tools"
    game = root / "Arma Reforger"
    workbenches = [folder / "ArmaReforgerWorkbenchSteamDiag.exe"
                   for folder in (tools, tools / "Workbench")]
    games = [game / name for name in ("ArmaReforgerSteamDiag.exe", "ArmaReforgerSteam.exe")]
    wb = [path for path in workbenches if path.is_file()]
    available = [path for path in games if path.is_file()]
    require(len(wb) == 1 and available, "provide_explicit_native_paths")
    return wb[0], available[0]


def render(run, spec, index, plan):
    require(re.fullmatch(r"[a-f0-9]{32}", run), "run_token")
    world = ""
    if index is not None:
        check(index)
        world = '    override ResourceName GetWorldFile() { return "' + index["world"] + '"; }'
    substitutions = {
        "RUN": run, "HASH": digest(plan.to_text()), "WORLD": world,
        "ORDER": ", ".join('"' + symbol(key) + '"' for key in order(spec)),
        "ENTITIES": str(sum(row[0] == "ENTITY" for row in plan.lines)),
        "DIRECTIVES": str(len(plan.lines)), "SCENARIO": symbol(spec["scenario"]["id"]),
        "MAP": symbol(spec["scenario"]["map"]),
    }
    # No prompt, user text, model output code or arbitrary paths are interpolated.
    return re.sub(r"@([A-Z]+)@", lambda m: substitutions[m[1]], read(TEMPLATE))


def stage(attempt, run, spec, index, plan):
    addon = attempt / "addons" / "TMWFFramework"
    addon.mkdir(parents=True)
    scripts = FRAMEWORK / "Scripts"
    require(not scripts.is_symlink() and not any(p.is_symlink() for p in scripts.rglob("*")),
            "linked_scripts")
    shutil.copytree(scripts, addon / "Scripts")
    project = read(FRAMEWORK / "addon.gproj")
    require(GUID.findall(project) == [PROJECT_ID] and project.count('"' + BASE_GAME + '"') == 1,
            "project_identity")
    if index:
        check(index)
        extra = "".join('\n  "' + p["guid"] + '"' for p in index["packs"].values())
        project = project.replace('"' + BASE_GAME + '"', '"' + BASE_GAME + '"' + extra)
    write(addon / "addon.gproj", project)
    write(addon / "Scripts/Game/TMWF_CycleCase.c", render(run, spec, index, plan))
    return addon


def fingerprint(addon):
    hasher = hashlib.sha256()
    for path in sorted([addon / "addon.gproj", *(addon / "Scripts").rglob("*.c")]):
        hasher.update(path.relative_to(addon).as_posix().encode() + b"\0")
        hasher.update(hashlib.sha256(path.read_bytes()).digest())
    return hasher.hexdigest()


def directories(addon, index, pack_dir):
    roots = [addon.parent.resolve()]
    if index and index["packs"]:
        require(pack_dir and pack_dir.is_dir(), "pack_dir_required")
        roots.append(pack_dir.resolve())
        found = []
        for project in pack_dir.glob("*/addon.gproj"):
            found.extend(key.upper() for key in GUID.findall(read(project)))
        require(sorted(found) == sorted(p["guid"] for p in index["packs"].values()),
                "pack_directory_mismatch")
    require(all("," not in str(path) for path in roots), "comma_in_addon_path")
    return ",".join(map(str, roots))


def evaluate_receipt(value, run, plan_hash, logs, code, index, objectives):
    fields = value.strip().split("|")
    require(len(fields) == 4 and fields[0] == run and fields[1] == plan_hash,
            "unconfirmed_receipt")
    result, build = fields[2:]
    require(re.fullmatch(r"[0-9]+(?:\.[0-9]+){1,4}", build), "unconfirmed_build")
    require(not index or build == index["game"], "runtime_version_mismatch")
    markers = re.findall(r"TMWF_CYCLE_" + run + r" ([^\s]+)", logs)
    require(markers and set(markers) == {result}, "unconfirmed_runtime_log")
    require(not ERROR.search(logs), "runtime_errors")
    if result.startswith("placement:"):
        require(result.partition(":")[2] in objectives and code in (0, 1), "unconfirmed_placement")
        return result, build
    require(result == "pass" and code == 0 and not re.search(
        r"(?i)\b(?:autotest|test case|test suite|assertion)\b[^\r\n]*\bfailed\b", logs),
        "autotest_failed")
    return result, build


def launch(args, cwd, folder, timeout, state):
    entry = {"stage": folder.name, "status": "started"}
    state["stages"].append(entry)
    log = folder / "stdout.log"
    with log.open("xb") as stream:
        try:
            proc = subprocess.run(args, cwd=cwd, stdout=stream, stderr=subprocess.STDOUT,
                                  timeout=timeout, check=False)
        except subprocess.TimeoutExpired:
            entry["status"] = "timeout"
            raise Stop("stage_timeout") from None
    files = sorted(folder.rglob("*.log"))
    require(sum(p.stat().st_size for p in files) <= 64_000_000, "log_size")
    output = "\n".join(cloud_compile.read_log(p) for p in files)
    entry.update(exit_code=proc.returncode, log_sha256=digest(output), status="exited")
    return proc.returncode, output


def control(code, logs, broken_name=None):
    if broken_name:
        require(code in (-1, 4294967295) and any(
            broken_name.lower() in line.lower() and re.search(r"\(E\)|error|syntax", line, re.I)
            for line in logs.splitlines()), "negative_control_unconfirmed")
    else:
        require(code == 0 and not ERROR.search(logs), "compile_failed")


class Native:
    def __init__(self, workbench, game, timeout, pack_dir=None, rules=None):
        self.rules = rules or {}
        require(os.name == "nt", "windows_host_required")
        self.wb, self.game = workbench.resolve(), game.resolve()
        require(self.wb.name.lower() == "armareforgerworkbenchsteamdiag.exe" and self.wb.is_file(),
                "workbench_exe")
        require(self.game.name.lower() in ("armareforgersteamdiag.exe", "armareforgersteam.exe")
                and self.game.is_file(), "game_exe")
        require(1 <= timeout <= 1800, "timeout_range")
        self.timeout, self.pack_dir = timeout, pack_dir

    def __call__(self, attempt, spec, index, plan, state):
        attempt = attempt.resolve()
        token = uuid.uuid4().hex
        state.update(stages=[], run=token)
        addon = stage(attempt, token, spec, index, plan)
        project = addon / "addon.gproj"
        for key in state["fixes"]:
            require(key in self.rules, "unknown_fix")
            state.setdefault("patched_files", {})[key] = fixes.apply(addon, self.rules[key])
        state["source_sha256"] = fingerprint(addon)
        roots = directories(addon, index, self.pack_dir)
        expected = digest(plan.to_text())
        require(expected == state["plan_sha256"], "plan_mismatch")

        def execute(stage_name, command, with_plan=False):
            folder = attempt / stage_name
            profile = folder / "profile"
            profile.mkdir(parents=True)
            path = profile / "TMWF/Scenarios/current.tmwfplan"
            if with_plan:
                path.parent.mkdir(parents=True)
                write(path, plan.to_text())
            args = command(folder) + ["-addonsDir", roots]
            code, logs = launch(args, self.game.parent, folder, self.timeout, state)
            if with_plan:
                require(digest(read(path)) == expected, "changed_plan")
            return code, logs

        def compiler(folder):
            return cloud_compile.command(self.wb, project, folder, "PC", False)

        code, logs = execute("compile", compiler)
        rule = fixes.matching(self.rules, state["fixes"], code, logs)
        if rule:
            state["stages"][-1]["status"] = "compiler_diagnostic"
            return "compiler:" + rule
        control(code, logs)
        state["stages"][-1]["status"] = "pass"
        broken = addon / "Scripts/Game" / ("TMWF_Negative_" + token + ".c")
        write(broken, "class TMWF_Negative_" + token + " { int invalid = ; }\n")
        try:
            control(*execute("negative", compiler), broken.name)
            state["stages"][-1]["status"] = "expected_failure"
        finally:
            broken.unlink()
        control(*execute("recompile", compiler))
        state["stages"][-1]["status"] = "pass"
        require(fingerprint(addon) == state["source_sha256"], "changed_source")

        def importer(folder):
            return [str(self.wb), "-gproj", str(project), "-profile", str(folder),
                    "-wbModule=WorldEditor", "-plugin=TMWF_ScenarioPlanImportPlugin",
                    "-tmwfPlan", "$profile:TMWF/Scenarios/current.tmwfplan", "-tmwfDryRun", "1",
                    "-autoclose", "1", "-noThrow"]

        code, logs = execute("import_check", importer, True)
        counts = (str(len(plan.lines)), str(sum(row[0] == "ENTITY" for row in plan.lines)), "0")
        messages = re.findall(r"TMWF Scenario Import \| DRY RUN passed \| directives=(\d+) "
                              r"\| entities=(\d+) \| unresolved=(\d+)", logs)
        require(code == 0 and messages and set(messages) == {counts} and not ERROR.search(logs),
                "import_unconfirmed")
        state["stages"][-1]["status"] = "dry_run_pass"

        def runtime(folder):
            return [str(self.game), "-profile", str(folder), "-addons", PROJECT_ID, "-noBackend",
                    "-noThrow", "-autotest", "TMWF_CycleCase_" + token]

        code, logs = execute("runtime", runtime, True)
        receipt = attempt / "runtime/profile" / ("tmwf_" + token + ".result")
        require(receipt.is_file() and not receipt.is_symlink(), "missing_receipt")
        require(fingerprint(addon) == state["source_sha256"], "changed_source")
        result, build = evaluate_receipt(read(receipt, 512), token, expected, logs, code,
                                         index, order(spec))
        state["stages"][-1].update(status=result, game_build=build)
        return result
