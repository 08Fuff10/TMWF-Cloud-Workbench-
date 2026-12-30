import copy
import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location(
    "audit_assets", Path(__file__).resolve().parents[1] / "tools/audit_assets.py"
)
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


class RegisterTests(unittest.TestCase):
    def setUp(self):
        self.path = "Models/example.glb"
        self.sha = "a" * 40
        self.register = {
            "schema_version": 1,
            "baseline_commit": "b" * 40,
            "review_status": "pending",
            "assets": [{
                "path": self.path, "git_blob": self.sha, "bytes": 12,
                "provenance": "unverified", "visual_review": "not_performed",
            }],
        }
        self.tracked = {self.path: self.sha, "framework/example.glb": "c" * 40}

    def test_valid_and_framework_excluded(self):
        self.assertEqual(AUDIT.check_register(self.register, self.tracked), [])

    def test_changed_identity(self):
        self.tracked[self.path] = "d" * 40
        self.assertTrue(AUDIT.check_register(self.register, self.tracked))

    def test_missing_source(self):
        del self.tracked[self.path]
        self.assertTrue(AUDIT.check_register(self.register, self.tracked))

    def test_unregistered_source(self):
        self.tracked["Models/extra.obj"] = self.sha
        self.assertTrue(AUDIT.check_register(self.register, self.tracked))

    def test_duplicate_entry(self):
        self.register["assets"].append(copy.deepcopy(self.register["assets"][0]))
        self.assertTrue(AUDIT.check_register(self.register, self.tracked))

    def test_unsubstantiated_status(self):
        self.register["assets"][0]["provenance"] = "approved"
        self.assertTrue(AUDIT.check_register(self.register, self.tracked))

    def test_empty_manifest(self):
        self.register["assets"] = []
        self.assertTrue(AUDIT.check_register(self.register, self.tracked))

    def test_invalid_path(self):
        self.register["assets"][0]["path"] = "Models/../notes.txt"
        self.assertTrue(AUDIT.check_register(self.register, self.tracked))


if __name__ == "__main__":
    unittest.main()
