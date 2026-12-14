import copy
import subprocess
import sys
import json
from pathlib import Path
import tempfile
import unittest

import hermes_scenario as h


class ScenarioBridgeTests(unittest.TestCase):
    def setUp(self):
        path = h.FRAMEWORK / "Authoring/examples/specs/night_raid.scenario.json"
        self.spec = json.loads(path.read_text(encoding="utf-8"))

    def test_real_accept_cli_schema_regressions(self):
        cases = [
            ("control", None, None),
            ("time", ("environment", "time"), 200),
            ("delay", ("players", "respawn", "delaySeconds"), -1),
            ("respawn", ("players", "respawn"), "unlimited"),
        ]
        with tempfile.TemporaryDirectory() as folder:
            for name, keys, value in cases:
                with self.subTest(case=name):
                    spec = copy.deepcopy(self.spec)
                    if keys:
                        target = spec
                        for key in keys[:-1]:
                            target = target[key]
                        target[keys[-1]] = value
                    candidate = Path(folder) / (name + ".json")
                    output = Path(folder) / (name + ".out.json")
                    candidate.write_text(json.dumps(spec), encoding="utf-8")
                    result = subprocess.run(
                        [sys.executable, str(h.ROOT / "hermes_scenario.py"),
                         "accept", str(candidate), "--out", str(output)],
                        capture_output=True, text=True, timeout=30)
                    if keys:
                        self.assertNotEqual(result.returncode, 0)
                        self.assertFalse(output.exists())
                    else:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(output.read_text()), spec)

    def test_prepare_uses_framework_schema(self):
        prompt = h.prepare("Create a night mission")
        self.assertIn("TMWF ScenarioSpec", prompt)
        self.assertIn("Create a night mission", prompt)

    def test_valid_existing_example(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "candidate.json"
            h.accept(json.dumps(self.spec), out)
            self.assertEqual(json.loads(out.read_text()), self.spec)
            with self.assertRaises(FileExistsError):
                h.accept(json.dumps(self.spec), out)

    def test_reject_coordinates(self):
        self.spec["objectives"][0]["location"] = {"mode": "coordinates", "coordinates": [1, 2, 3]}
        with self.assertRaises(ValueError):
            h.decode_candidate(json.dumps(self.spec))

    def test_reject_direct_resource(self):
        self.spec["objectives"][0]["target"]["asset"] = "{1234567890ABCDEF}Prefabs/Foo.et"
        with self.assertRaises(ValueError):
            h.decode_candidate(json.dumps(self.spec))

    def test_reject_duplicate_keys(self):
        with self.assertRaises(ValueError):
            h.decode_candidate('{"schemaVersion":1,"schemaVersion":1}')

    def test_reject_cyclic_objectives(self):
        self.spec["objectives"][0]["requires"] = [self.spec["objectives"][1]["id"]]
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "candidate.json"
            with self.assertRaises(ValueError):
                h.accept(json.dumps(self.spec), out)
            self.assertFalse(out.exists())

    def test_reject_non_json(self):
        with self.assertRaises(ValueError):
            h.decode_candidate("Here is your mission")


if __name__ == "__main__":
    unittest.main()
