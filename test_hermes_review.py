import contextlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import hermes_review as h


class HermesReviewTests(unittest.TestCase):
    def setUp(self):
        self.report = {"status": "errors_in_log", "exit_code": 0,
                       "timed_out": False, "error_line_count": 1,
                       "error_lines": ["SCRIPT (E) example"],
                       "project": "PRIVATE_PATH", "argv": ["PRIVATE_ARG"]}

    def test_default_omits_diagnostics_and_paths(self):
        prompt = h.build_prompt(self.report)
        for value in ("PRIVATE_PATH", "PRIVATE_ARG", "SCRIPT (E)"):
            self.assertNotIn(value, prompt)

    def test_opt_in_errors_bounded(self):
        self.report["error_lines"] = ["x" * 900] * 100
        data = json.loads(h.build_prompt(self.report, True).split("REPORT DATA (JSON):\n")[1])
        self.assertEqual(len(data["error_lines"]), h.MAX_ERRORS)
        self.assertEqual(len(data["error_lines"][0]), h.MAX_LINE)

    def test_invalid_status(self):
        self.report["status"] = "made_up"
        with self.assertRaises(ValueError):
            h.build_prompt(self.report)

    def test_invalid_count(self):
        self.report["error_line_count"] = True
        with self.assertRaises(ValueError):
            h.build_prompt(self.report)

    def test_default_never_launches_hermes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.json"
            path.write_text(json.dumps(self.report), encoding="utf-8")
            with patch.object(h.subprocess, "run") as run, contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(h.main([str(path)]), 0)
                run.assert_not_called()

    def test_explicit_run_uses_stdin_and_limited_tools(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.json"
            path.write_text(json.dumps(self.report), encoding="utf-8")
            with patch.object(h.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "Review", "")) as run:
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(h.main([str(path), "--execute", "--profile", "tmwf", "--provider", "test", "--model", "test"]), 0)
                args, kwargs = run.call_args
                self.assertIn("todo,no_mcp", args[0])
                self.assertIn("--query-file", args[0])
                self.assertIn("REPORT DATA", kwargs["input"])
                self.assertNotIn("--yolo", args[0])

    def test_failure_does_not_retry(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.json"
            path.write_text(json.dumps(self.report), encoding="utf-8")
            with patch.object(h.subprocess, "run", side_effect=subprocess.TimeoutExpired("hermes", 1)) as run:
                with contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(h.main([str(path), "--execute", "--profile", "tmwf", "--provider", "test", "--model", "test"]), 1)
                run.assert_called_once()


if __name__ == "__main__":
    unittest.main()
