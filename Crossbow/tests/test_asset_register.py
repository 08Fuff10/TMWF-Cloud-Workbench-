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
        self.register = {"schema_version": 2, "scope": "Crossbow/Art/", "assets": []}
        self.path = "Crossbow/Art/example.png"

    def test_empty_clean_snapshot(self):
        self.assertEqual(AUDIT.review(self.register, {"framework/example.png"}), [])

    def test_unregistered_art(self):
        self.assertTrue(AUDIT.review(self.register, {self.path}))

    def test_legacy_content(self):
        self.assertTrue(AUDIT.review(self.register, {"Models/example.glb"}))

    def test_unapproved_art(self):
        self.register["assets"] = [{"path": self.path}]
        self.assertTrue(AUDIT.review(self.register, {self.path}))

    def test_outside_scope(self):
        self.register["assets"] = [{"path": "example.png"}]
        self.assertTrue(AUDIT.review(self.register, set()))

    def test_complete_metadata(self):
        entry = dict.fromkeys(("creator", "origin", "creation_date", "permitted_use",
                             "evidence_id", "reviewer", "review_date"), "test value")
        entry.update(path=self.path, rights_review="approved")
        self.register["assets"] = [entry]
        self.assertEqual(AUDIT.review(self.register, {self.path}), [])

    def test_duplicate_entry(self):
        self.register["assets"] = [{"path": self.path}, {"path": self.path}]
        self.assertTrue(AUDIT.review(self.register, {self.path}))


if __name__ == "__main__":
    unittest.main()
