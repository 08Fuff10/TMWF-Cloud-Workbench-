"""Static integration tests. Every catalogue entry and native callback here is synthetic."""
import contextlib
import copy
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tmwf_cycle.__main__ import SMOKE, main
from tmwf_cycle.author import cycle, generate, request_with_feedback, validate
from tmwf_cycle.catalog import (Stop, check, dependencies, differences, digest, encode,
                                from_exports, parse, read, write)


def fixture():
    # Test strings only, never used as a live example or default.
    return dict(format="tmwf-index-1", map="everon", game="1.9.0.42", tools="1.9.0.42",
                world="{0000000000000000}Tests/Synthetic.ent", packs={}, capabilities=[],
                points={"alpha": {"kind": "objective", "coordinates": [10, 20, 30]}}, assets={})


class CycleTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.index = fixture()
        self.spec = generate(SMOKE, True)
        self.report = {}

    def cli(self, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            return main(list(map(str, args)))

    def run_cycle(self, **kwargs):
        return cycle(self.spec, self.index, self.root, self.report, **kwargs)

    def test_smoke_cli_without_external_process(self):
        out = self.root / "job"
        with patch("subprocess.run", side_effect=AssertionError), patch(
                "socket.create_connection", side_effect=AssertionError):
            self.assertEqual(self.cli("smoke", "--out", out), 0)
        report = parse(read(out / "report.json"))
        self.assertEqual(report["status"], "offline_pass")
        self.assertEqual(report["attempts"][0]["engine"], "not_run")
        self.assertEqual(report["attempts"][0]["stats"]["objectives"], 2)
        self.assertFalse(report["release_ready"])
        self.assertEqual(self.cli("smoke", "--out", out), 2)
        self.assertEqual(parse(read(out / "report.json")), report)

    def test_export_and_cli_roundtrip(self):
        meta = {k: v for k, v in self.index.items() if k not in ("format", "assets", "points")}
        for name, value in [("meta", encode(meta)), ("points", "alpha|objective|1,2.25,3\n"),
                            ("assets", "tower|prop|vanilla|{0000000000000001}Tests/Tower.et|PRIVATE\n"),
                            ("request", "On Everon, destroy the tower.")]:
            write(self.root / name, value)
        path = self.root / "index"
        self.assertEqual(self.cli("index", "--metadata", self.root / "meta", "--points",
                                  self.root / "points", "--assets", self.root / "assets", "--out", path), 0)
        self.assertNotIn("PRIVATE", read(path))
        self.assertEqual(self.cli("diff", path, path), 0)
        spec = copy.deepcopy(self.spec)
        spec["objectives"][0]["target"] = {"asset": "tower"}
        write(self.root / "spec", encode(spec))
        out = self.root / "out"
        self.assertEqual(self.cli("run", "--spec", self.root / "spec", "--index", path, "--out", out), 0)
        plan = read(out / "attempt-1/current.tmwfplan")
        self.assertIn("ENTITY|target_", plan)
        self.assertIn("1.000,2.250,3.000", plan)
        self.assertEqual(parse(read(out / "report.json"))["attempts"][-1]["plan_sha256"], digest(plan))

    def test_binding_and_retry_no_input_mutation(self):
        original = copy.deepcopy(self.spec)
        self.assertEqual(self.run_cycle(), "offline_pass")
        self.assertEqual(self.spec, original)
        self.assertEqual(len(self.report["attempts"]), 2)
        self.assertEqual(self.report["attempts"][0]["result"], "missing_bindings")
        self.assertTrue((self.root / "attempt-0/patch.json").is_file())
        self.assertFalse((self.root / "attempt-0/current.tmwfplan").exists())

    def test_schema_semantics_and_untrusted_inputs(self):
        for text in ['{"x":1,"x":2}', '{"x":NaN}']:
            with self.assertRaises(ValueError):
                parse(text)
        for key, value in [("min", 0), ("min", 5), ("max", True)]:
            spec = copy.deepcopy(self.spec)
            spec["players"][key] = value
            with self.assertRaises(ValueError):
                validate(spec)
        self.spec["objectives"][0]["requires"] = [self.spec["objectives"][1]["id"]]
        with self.assertRaises(ValueError):
            self.run_cycle()

    def test_duplicate_exports_and_invalid_coordinates(self):
        path = self.root / "points"
        write(path, "a|objective|1,2,3\na|objective|4,5,6\n")
        with self.assertRaisesRegex(Stop, "duplicate_point"):
            from_exports({}, path)
        self.index["points"]["alpha"]["coordinates"][0] = float("inf")
        with self.assertRaisesRegex(Stop, "coordinates"):
            check(self.index)

    def test_no_injection_from_world_or_point(self):
        for value in ["{0000000000000000}Map/../X.ent", "{0000000000000000}Map/x\".ent",
                      "{0000000000000000}Map/x|y.ent", "file:///test.ent"]:
            with self.assertRaises(Stop):
                check(dict(self.index, world=value))
        self.spec["objectives"][0]["location"]["coordinates"] = [1, 2, 3]
        with self.assertRaises(ValueError):
            validate(self.spec)

    def test_dependences_and_version_diff(self):
        other = copy.deepcopy(self.index)
        other["game"] = "1.9.1.0"
        other["points"]["alpha"]["coordinates"][1] = 4
        self.assertEqual(differences(self.index, other),
                         [["game", "changed"], ["points", "alpha", "changed"]])
        with self.assertRaisesRegex(Stop, "tools_game_mismatch"):
            dependencies(self.spec, other)
        self.spec["content"]["requiredPacks"] = ["sample"]
        with self.assertRaisesRegex(Stop, "missing_pack"):
            dependencies(self.spec, self.index)
        self.index["packs"]["sample"] = dict(guid="0000000000000002", required="1.0", installed="1.1")
        with self.assertRaisesRegex(Stop, "pack_version"):
            dependencies(self.spec, self.index)

    def test_unresolved_target_never_reaches_host(self):
        self.spec["objectives"][0]["target"] = {"asset": "objective.radio_station"}
        with self.assertRaisesRegex(Stop, "missing_assets"):
            self.run_cycle(native=lambda *a: self.fail())

    def test_no_unapproved_choices(self):
        self.index["points"]["bravo"] = dict(kind="objective", coordinates=[4, 5, 6])
        with self.assertRaisesRegex(Stop, "invalid_patch"):
            self.run_cycle(agent=lambda prompt: '{"commands":"run"}')

    def test_bounded_repair_and_rebuild_after_simulated_placement_failure(self):
        self.index["points"]["bravo"] = dict(kind="objective", coordinates=[4, 5, 6])
        seen = []

        def simulated(folder, current, index, plan, state):
            seen.append(plan.to_text())
            if len(seen) == 1:
                return "placement:" + self.spec["objectives"][0]["id"]
            return "pass"

        def pick(prompt):
            self.assertNotIn("Synthetic.ent", prompt)
            return encode({"objective." + obj["id"]: "alpha" for obj in self.spec["objectives"]})

        self.assertEqual(self.run_cycle(agent=pick, native=simulated), "native_smoke_pass")
        self.assertEqual(len(seen), 2)
        self.assertNotEqual(seen[0], seen[1])
        self.assertEqual(len(self.report["attempts"]), 3)
        self.assertFalse(self.report["release_ready"])

    def test_limits_and_explicit_locations(self):
        for n in (-1, 4):
            with self.assertRaisesRegex(Stop, "repair_limit"):
                self.run_cycle(limit=n)
        self.spec["objectives"][0]["location"].update(mode="map_point", mapPoint="unknown")
        with self.assertRaisesRegex(Stop, "missing_point"):
            self.run_cycle()

    def test_limit_zero(self):
        with self.assertRaisesRegex(Stop, "repair_limit"):
            self.run_cycle(limit=0)
        self.assertEqual(len(self.report["attempts"]), 1)

    def test_no_silent_fallback_after_host_failure(self):
        with self.assertRaisesRegex(Stop, "native_failure"):
            self.run_cycle(native=lambda *args: "unconfirmed")
        self.assertEqual(self.report["attempts"][-1]["engine"], "failed")

    def test_approval_is_bound_to_index(self):
        write(self.root / "index", encode(self.index))
        write(self.root / "request", SMOKE)
        out = self.root / "job"
        with patch("subprocess.run", side_effect=AssertionError):
            self.assertEqual(self.cli("run", "--request", self.root / "request", "--index", self.root / "index",
                                      "--out", out, "--native", "wb", "game", "--approve-index", "0"*64), 2)
        self.assertEqual(parse(read(out / "report.json"))["reason"], "index_review_required")

    def test_hermes_retry_debits_shared_budget(self):
        responses = iter(["bad format", encode(self.spec)])
        prompts = []

        def agent(prompt):
            prompts.append(prompt)
            return next(responses)

        spec, remaining = request_with_feedback(SMOKE, agent, self.report, 1)
        self.assertIn("Previous response rejected", prompts[1])
        self.assertEqual(remaining, 0)
        self.assertEqual(spec, self.spec)
        with self.assertRaisesRegex(Stop, "repair_limit"):
            cycle(spec, self.index, self.root, self.report, limit=remaining)

    def test_repeat_and_three_repair_ceiling(self):
        with self.assertRaisesRegex(Stop, "repeated_generation"):
            request_with_feedback(SMOKE, lambda prompt: "same", self.report, 3)
        responses = iter(["bad", "bad2", "bad3", "bad4"])
        with self.assertRaisesRegex(Stop, "generation_limit"):
            request_with_feedback(SMOKE, lambda prompt: next(responses), self.report, 3)
        self.assertEqual(len(self.report["generation"]), 4)

    def test_generated_candidate_to_ready_plan_using_simulated_provider(self):
        write(self.root / "request", SMOKE)
        write(self.root / "index", encode(self.index))
        out = self.root / "output"
        bad = copy.deepcopy(self.spec)
        bad["players"]["min"] = bad["players"]["max"] + 1
        with patch("tmwf_cycle.__main__.hermes", side_effect=[encode(bad), encode(self.spec)]) as agent:
            code = self.cli("run", "--request", self.root / "request", "--index", self.root / "index",
                            "--hermes", "tmwf", "local", "sample", "--out", out)
            self.assertEqual(agent.call_count, 2)
        self.assertEqual(code, 0)
        report = parse(read(out / "report.json"))
        self.assertEqual([x["result"] for x in report["generation"]], ["semantic_error", "accepted"])
        self.assertEqual(report["status"], "offline_pass")
        self.assertEqual(report["attempts"][-1]["engine"], "not_run")
