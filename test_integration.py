"""Integrated repair flow with a real subprocess acting as a SYNTHETIC compiler."""
import json
from pathlib import Path
import sys
import unittest

import test_linux_runner
from tmwf_mcp import Server


@unittest.skipUnless(sys.platform == 'linux', 'Synthetic Proton process requires Linux')
class WorkflowIntegration(unittest.TestCase):
    def test_isolated_repair_runs_fake_subprocess_and_retains_original(self):
        fixture = test_linux_runner.LinuxTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        script = fixture.project.parent/'Scripts/Game/Probe.c'
        script.parent.mkdir(parents=True)
        script.write_text('BAD')
        body = fixture.proton.read_text().replace('project.parent/"probe.c"', 'project.parent/"Scripts/Game/Probe.c"')
        fixture.proton.write_text(body)
        settings = fixture.root/'runner.local.json'
        args = fixture.args()
        config = {key: str(getattr(args, key)) for key in ('exe', 'project', 'game', 'output', 'proton', 'steam_root', 'prefix')}
        settings.write_text(json.dumps(config))
        server = Server(settings, fixture.root/'sessions')
        baseline = server.call('repair_start', {})
        self.assertEqual(baseline['session']['status'], 'awaiting_patch')
        fixed = server.call('repair_apply', {'session_id': baseline['session_id'], 'edits': [{'path': 'Scripts/Game/Probe.c', 'content': 'GOOD'}]})
        self.assertEqual(fixed['session']['status'], 'completed_output_reported')
        self.assertEqual(fixed['session']['attempts'], 1)
        self.assertFalse(fixed['report']['native_acceptance_confirmed'])
        self.assertEqual(script.read_text(), 'BAD')
        self.assertIn('+GOOD', Path(fixed['diff']).read_text())


if __name__ == '__main__':
    unittest.main()
