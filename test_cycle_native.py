"""Host contract and real file staging, with simulated Workbench/game processes only."""
from pathlib import Path
import hashlib
import os
import shutil
import sys
import venv
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from tmwf_cycle.__main__ import SMOKE
from tmwf_cycle.author import cycle, generate
from tmwf_cycle.catalog import Stop, digest, encode, read, write
from tmwf_cycle import fixes
from hermes_scenario import FRAMEWORK
from tmwf_cycle.native import (Native, control, directories, evaluate_receipt,
                               fingerprint, installed, launch, render)
from test_cycle import fixture


class HostContract(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.spec = generate(SMOKE, True)
        self.report = {}
        # Instantiate the real command builder without running its Windows host precondition.
        self.runner = object.__new__(Native)
        self.runner.rules = {}
        self.runner.game = self.root / "ArmaReforgerSteamDiag.exe"
        self.runner.wb = self.root / "ArmaReforgerWorkbenchSteamDiag.exe"
        self.runner.timeout, self.runner.pack_dir = 5, None

    def simulate(self, args, cwd, folder, timeout, state):
        self.assertEqual(cwd, self.root)
        self.assertEqual(timeout, 5)
        self.assertEqual(args[args.index("-profile") + 1], str(folder))
        self.assertEqual(args[args.index("-addonsDir") + 1], str(folder.parent / "addons"))
        state["stages"].append({"stage": folder.name})
        token = state["run"]
        addon = folder.parent / "addons/TMWFFramework"
        broken = list((addon / "Scripts/Game").glob("TMWF_Negative_*.c"))
        script = read(addon / "Scripts/Game/TMWF_CycleCase.c")
        self.assertIn("TMWF_CycleCase_" + token, script)
        self.assertIn(state["plan_sha256"], script)
        self.assertNotIn("@RUN@", script)
        if folder.name == "negative":
            self.assertEqual(len(broken), 1)
            return 4294967295, "SCRIPT (E): " + broken[0].name + " syntax"
        self.assertFalse(broken)
        self.assertEqual(fingerprint(addon), state["source_sha256"])
        if folder.name in ("compile", "recompile"):
            self.assertIn("-validate", args)
            self.assertEqual(Path(args[args.index("-gproj") + 1]), addon / "addon.gproj")
            return 0, "OK"
        plan = read(folder / "profile/TMWF/Scenarios/current.tmwfplan")
        self.assertEqual(digest(plan), state["plan_sha256"])
        if folder.name == "import_check":
            self.assertEqual(args[args.index("-tmwfDryRun") + 1], "1")
            return 0, ("TMWF Scenario Import | DRY RUN passed | directives=" +
                       str(len(plan.splitlines()) - 1) + " | entities=0 | unresolved=0")
        self.assertEqual(folder.name, "runtime")
        self.assertEqual(args[args.index("-autotest") + 1], "TMWF_CycleCase_" + token)
        write(folder / "profile" / ("tmwf_" + token + ".result"),
              token + "|" + digest(plan) + "|pass|1.9.0.42\n")
        return 0, "TMWF_CYCLE_" + token + " pass"

    def test_simulated_five_stage_run(self):
        with patch("tmwf_cycle.native.launch", side_effect=self.simulate) as mock:
            self.assertEqual(cycle(self.spec, None, self.root, self.report,
                                   native=self.runner, logic=True), "native_smoke_pass")
            self.assertEqual(mock.call_count, 5)
        self.assertEqual([s["status"] for s in self.report["attempts"][0]["stages"]],
                         ["pass", "expected_failure", "pass", "dry_run_pass", "pass"])
        self.assertFalse(self.report["release_ready"])

    def test_simulated_indexed_run(self):
        with patch("tmwf_cycle.native.launch", side_effect=self.simulate):
            self.assertEqual(cycle(self.spec, fixture(), self.root, self.report,
                                   native=self.runner), "native_smoke_pass")
        code = read(self.root / "attempt-1/addons/TMWFFramework/Scripts/Game/TMWF_CycleCase.c")
        self.assertIn("GetWorldFile()", code)
        self.assertNotIn(SMOKE, code)

    def test_missing_result_cannot_pass(self):
        with self.assertRaisesRegex(Stop, "unconfirmed_native_result"):
            cycle(self.spec, None, self.root, self.report, native=lambda *args: None, logic=True)

    def test_missing_negative_evidence_stops_and_removes_only_probe(self):
        with patch("tmwf_cycle.native.launch", return_value=(0, "")) as mock:
            # Provide a stage entry as the real launcher would.
            def empty(args, cwd, folder, timeout, state):
                state["stages"].append({"stage": folder.name})
                return 0, ""
            mock.side_effect = empty
            with self.assertRaisesRegex(Stop, "negative_control_unconfirmed"):
                cycle(self.spec, None, self.root, self.report, native=self.runner, logic=True)
            self.assertEqual(mock.call_count, 2)
        self.assertFalse(list(self.root.rglob("TMWF_Negative_*.c")))
        self.assertEqual(self.report["attempts"][0]["engine"], "unconfirmed")

    def test_control_requires_specific_failure(self):
        for code, log in [(0, "SCRIPT (E) broken.c"), (-1, "other.c error"),
                          (1, "broken.c syntax"), (-1, "loaded broken.c")]:
            with self.assertRaises(Stop):
                control(code, log, "broken.c")
        control(-1, "SCRIPT (E) broken.c", "broken.c")
        with self.assertRaises(Stop):
            control(0, "SCRIPT (E) error")

    def test_old_ambiguous_failed_and_inconsistent_receipts(self):
        line = "run|hash|pass|1.9.0.42"
        logs = "TMWF_CYCLE_run pass"
        for value, output, exit_code in [(line, "", 0), (line, logs, 1),
                                       (line, logs + "\nENGINE (E)", 0),
                                       (line, logs + "\nTMWF_CYCLE_run fail", 0),
                                       (line.replace("hash", "old"), logs, 0),
                                       (line.replace("run", "old"), logs, 0),
                                       (line.replace("42", "45"), logs, 0),
                                       (line, logs + "\ntest case failed", 0)]:
            with self.assertRaises(Stop):
                evaluate_receipt(value, "run", "hash", output, exit_code, fixture(), [])
        self.assertEqual(evaluate_receipt(line, "run", "hash", logs, 0, fixture(), [])[0], "pass")

    def test_exact_placement_diagnostic_only(self):
        for key in ["unknown", "alpha"]:
            with self.subTest(key=key):
                args = ("run|hash|placement:" + key + "|1.9.0.42", "run", "hash",
                        "TMWF_CYCLE_run placement:" + key, 1, fixture(), ["alpha"])
                if key == "alpha":
                    self.assertEqual(evaluate_receipt(*args)[0], "placement:alpha")
                else:
                    with self.assertRaises(Stop):
                        evaluate_receipt(*args)

    def test_refuse_untrusted_template_substitution(self):
        with self.assertRaisesRegex(Stop, "run_token"):
            render("invalid", self.spec, None, None)

    def test_pack_identity(self):
        pack_dir = self.root / "packs"
        (pack_dir / "sample").mkdir(parents=True)
        index = fixture()
        index["packs"]["sample"] = dict(guid="0000000000000002", required="1.0", installed="1.0")
        with self.assertRaisesRegex(Stop, "pack_directory_mismatch"):
            directories(self.root, index, pack_dir)
        write(pack_dir / "sample/addon.gproj", 'GameProject {\n GUID "0000000000000002"\n}\n')
        self.assertIn(str(pack_dir.resolve()), directories(self.root, index, pack_dir))

    def test_timeout_is_blocking(self):
        state = {"stages": []}
        with patch("subprocess.run", side_effect=subprocess.TimeoutExpired("synthetic", 5)):
            with self.assertRaisesRegex(Stop, "stage_timeout"):
                launch(["synthetic"], self.root, self.root, 5, state)
        self.assertEqual(state["stages"][0]["status"], "timeout")

    def test_exact_correction_then_full_retest_on_fresh_copy(self):
        rel = "Scripts/Game/TMWF/Scenario/TMWF_ScenarioPlan.c"
        source = (FRAMEWORK / rel).read_bytes()
        rule = {"id": "test_only", "file": rel, "diagnostic": "test diagnostic",
                "before_sha256": hashlib.sha256(source).hexdigest(),
                "old": "class TMWF_ScenarioPlan", "new": "/* test */ class TMWF_ScenarioPlan"}
        path = self.root / "fixes.json"
        write(path, encode([rule]))
        with self.assertRaisesRegex(Stop, "fix_review_required"):
            fixes.load_fixes(path, "0" * 64)
        self.runner.rules, _ = fixes.load_fixes(path, digest(encode([rule])))

        def compiler_diagnostic(args, cwd, folder, timeout, state):
            if folder.parent.name == "attempt-0":
                state["stages"].append({"stage": folder.name})
                return -1, "SCRIPT (E): " + rel + "(1): test diagnostic"
            return self.simulate(args, cwd, folder, timeout, state)

        with patch("tmwf_cycle.native.launch", side_effect=compiler_diagnostic) as mock:
            self.assertEqual(cycle(self.spec, None, self.root, self.report,
                                   native=self.runner, logic=True), "native_smoke_pass")
            self.assertEqual(mock.call_count, 6)
        self.assertEqual((FRAMEWORK / rel).read_bytes(), source)
        self.assertEqual((self.root / "attempt-0/addons/TMWFFramework" / rel).read_bytes(), source)
        self.assertIn(b"/* test */", (self.root / "attempt-1/addons/TMWFFramework" / rel).read_bytes())
        self.assertEqual(self.report["attempts"][1]["fixes"], ["test_only"])

    def test_unmatched_stale_and_ambiguous_fixes_block(self):
        rel = "Scripts/Game/TMWF/Scenario/TMWF_ScenarioPlan.c"
        rule = {"id": "patch", "file": rel, "diagnostic": "test diagnostic",
                "before_sha256": "0"*64, "old": "x", "new": "y"}
        line = "SCRIPT (E): " + rel + "(1): test diagnostic"
        self.assertIsNone(fixes.matching({"patch": rule}, [], 1, line))
        self.assertIsNone(fixes.matching({"patch": rule}, [], -1, "SCRIPT (E): other"))
        with self.assertRaisesRegex(Stop, "ambiguous_compiler_fix"):
            fixes.matching({"patch": rule, "another": rule}, [], -1, line)
        with self.assertRaisesRegex(Stop, "repeated_compiler_fix"):
            fixes.matching({"patch": rule}, ["patch"], -1, line)
        with self.assertRaisesRegex(Stop, "fix_identity"):
            fixes.apply(self.root, dict(rule, file="../original.c"))
        target = self.root / rel
        target.parent.mkdir(parents=True)
        write(target, "x")
        with self.assertRaisesRegex(Stop, "fix_source_changed"):
            fixes.apply(self.root, rule)
        self.assertEqual(read(target), "x")

    def test_steam_common_layout(self):
        tools = self.root / "Arma Reforger Tools/Workbench"
        game = self.root / "Arma Reforger"
        tools.mkdir(parents=True)
        game.mkdir()
        wb = tools / "ArmaReforgerWorkbenchSteamDiag.exe"
        diag = game / "ArmaReforgerSteamDiag.exe"
        wb.touch()
        diag.touch()
        with patch("tmwf_cycle.native.os") as system:
            system.name = "nt"
            self.assertEqual(installed(self.root), (wb.resolve(), diag.resolve()))
            (tools.parent / wb.name).touch()
            with self.assertRaisesRegex(Stop, "provide_explicit_native_paths"):
                installed(self.root)

    @unittest.skipUnless(os.name == "nt", "Windows launcher")
    def test_windows_launcher_offline(self):
        repo = Path(__file__).resolve().parent
        shutil.copyfile(repo / "Test-TMWF.cmd", self.root / "Test-TMWF.cmd")
        venv.EnvBuilder(system_site_packages=True, with_pip=False).create(self.root / ".venv")
        env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(repo), *sys.path]))
        result = subprocess.run(["cmd.exe", "/d", "/c", "Test-TMWF.cmd", "offline"],
                                cwd=self.root, timeout=60, capture_output=True, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(b"offline_pass", result.stdout)
