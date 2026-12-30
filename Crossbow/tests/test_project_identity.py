"""Tests for the public working name and documented project status."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ProjectIdentityTests(unittest.TestCase):
    def setUp(self):
        self.project = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))

    def test_identity(self):
        self.assertEqual(self.project["display_name"], "TMWF Crossbow RapidCycle")
        self.assertEqual(self.project["project_id"], "TMWF_Crossbow_RapidCycle")
        self.assertEqual(self.project["short_name"], "RapidCycle")

    def test_document_names(self):
        for name in ("README.md", "DEVELOPMENT_PLAN.md", "PROVENANCE.md", "VERIFICATION.md"):
            with self.subTest(name=name):
                self.assertIn(self.project["display_name"], (ROOT / name).read_text(encoding="utf-8"))

    def test_status_matches_evidence(self):
        self.assertEqual(self.project["native_validation"], "not_run")
        self.assertEqual(self.project["reference_rights"], "unverified")
        self.assertEqual(self.project["release_status"], "not_ready")
        self.assertEqual(self.project["brand_status"], "working_name_not_trademark_clearance")
        self.assertEqual(self.project["asset_status"], "no_approved_art_assets")


if __name__ == "__main__":
    unittest.main()
