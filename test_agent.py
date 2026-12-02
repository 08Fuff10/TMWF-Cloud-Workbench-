"""Synthetic protocol and repair tests, without a model or original compiler."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import acceptance_control
from repair_cycle import advance_session, create_session, safe_script
from tmwf_mcp import Server


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.project = self.root/'original/Test.gproj'
        self.project.parent.mkdir()
        self.project.write_text('synthetic project')
        self.script = self.project.parent/'Scripts/Game/Probe.c'
        self.script.parent.mkdir(parents=True)
        self.script.write_text('original')
        self.settings = self.root/'settings.json'
        self.settings.write_text(json.dumps({'exe': str(self.root/'WB.exe'), 'project': str(self.project),
                                           'game': str(self.root/'game'), 'output': str(self.root/'runs')}))

    def test_read_traversal_is_rejected(self):
        server = Server(self.settings, self.root/'sessions')
        for path in ('../settings.json', '/etc/passwd', 'Scripts/../../secret.c'):
            with self.subTest(path=path), self.assertRaises(ValueError):
                server.call('project_read', {'path': path})

    def test_project_read(self):
        server = Server(self.settings, self.root/'sessions')
        self.assertEqual(server.call('project_read', {'path': 'Scripts/Game/Probe.c'})['text'], 'original')

    def test_session_copy_preserves_original(self):
        destination = self.root/'session'
        create_session(self.settings, destination)
        fail = {'status': 'errors_in_log', 'error_line_count': 1}
        with patch('repair_cycle.run', return_value=fail):
            advance_session(destination)
            advance_session(destination, [{'path': 'Scripts/Game/Probe.c', 'content': 'edited'}])
        self.assertEqual(self.script.read_text(), 'original')
        self.assertEqual((destination/'project/Scripts/Game/Probe.c').read_text(), 'edited')
        self.assertIn('+edited', (destination/'changes.diff').read_text())

    def test_three_attempt_limit_survives_reload(self):
        destination = self.root/'session'
        create_session(self.settings, destination)
        fail = {'status': 'errors_in_log', 'error_line_count': 1}
        with patch('repair_cycle.run', return_value=fail):
            advance_session(destination)
            for attempt in range(3):
                result = advance_session(destination, [{'path': 'Scripts/Game/Probe.c', 'content': f'edit {attempt}'}])
            with self.assertRaises(ValueError):
                advance_session(destination, [{'path': 'Scripts/Game/Probe.c', 'content': 'fourth'}])
        self.assertEqual(result['session']['status'], 'attempt_limit_reached')
        self.assertEqual(result['session']['attempts'], 3)

    def test_unconfirmed_baseline_stops_without_editing(self):
        destination = self.root/'session'
        create_session(self.settings, destination)
        with patch('repair_cycle.run', return_value={'status': 'unconfirmed'}):
            result = advance_session(destination)
        self.assertEqual(result['session']['status'], 'stopped_unconfirmed')
        with self.assertRaises(ValueError):
            advance_session(destination, [{'path': 'Scripts/Game/Probe.c', 'content': 'must not apply'}])

    def test_dependency_error_stops_before_repairs(self):
        destination = self.root/'session'
        create_session(self.settings, destination)
        failure = {'status': 'errors_in_log', 'error_line_count': 1, 'error_lines': ["INIT (E): Game addon '58D0FB3206B6F859' not found"]}
        with patch('repair_cycle.run', return_value=failure):
            result = advance_session(destination)
        self.assertEqual(result['session']['status'], 'stopped_dependency_issue')
        self.assertEqual(result['session']['attempts'], 0)
        with self.assertRaises(ValueError):
            advance_session(destination, [{'path': 'Scripts/Game/Probe.c', 'content': 'do not guess'}])

    def test_repair_rejects_non_script_or_traversal(self):
        for name in ('../out.c', 'runner.local.json', 'Scripts/../../out.c', 'Scripts/Game/Probe.py'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                safe_script(self.project.parent, name)

    @unittest.skipUnless(sys.platform == 'linux', 'Symlink test requires Linux')
    def test_repair_rejects_symlink(self):
        (self.project.parent/'Scripts/link').symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ValueError):
            safe_script(self.project.parent, 'Scripts/link/out.c')

    def test_session_cannot_be_created_inside_project(self):
        with self.assertRaises(ValueError):
            create_session(self.settings, self.project.parent/'nested')

    def test_protocol_requires_initialization(self):
        server = Server(self.settings, self.root/'sessions')
        response = server.dispatch({'jsonrpc': '2.0', 'id': 1, 'method': 'tools/list'})
        self.assertEqual(response['error']['code'], -32002)

    def test_stdio_protocol_process_emits_json_only(self):
        messages = [
            {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'synthetic-test', 'version': '1'}}},
            {'jsonrpc': '2.0', 'method': 'notifications/initialized'},
            {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'},
            {'jsonrpc': '2.0', 'id': 3, 'method': 'tools/call', 'params': {'name': 'project_read', 'arguments': {'path': 'Scripts/Game/Probe.c'}}}]
        result = subprocess.run([sys.executable, str(Path(__file__).parent/'tmwf_mcp.py'), '--settings', str(self.settings), '--sessions', str(self.root/'sessions')],
                                input='\n'.join(json.dumps(m) for m in messages)+'\n', text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        responses = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual([r['id'] for r in responses], [1, 2, 3])
        self.assertEqual(len(responses[1]['result']['tools']), 6)
        self.assertIn('original', responses[2]['result']['content'][0]['text'])

    def test_blocked_compile_is_a_tool_error(self):
        server = Server(self.settings, self.root/'sessions')
        server.ready = True
        response = server.dispatch({'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call', 'params': {'name': 'compile_project'}})
        self.assertTrue(response['result']['isError'])

    def test_acceptance_fixture_is_explicitly_unvalidated(self):
        result = acceptance_control.controls(None, self.root/'fixture')
        self.assertEqual(result['status'], 'prepared_unvalidated')
        self.assertFalse(result['native_acceptance_confirmed'])
        self.assertFalse(result['control_sequence_passed'])

    def test_controls_require_error_from_probe_file(self):
        reports = [{'status': 'validation_reported_success', 'compiler_sha256': 'fixture'},
                   {'status': 'errors_in_log', 'compiler_sha256': 'fixture', 'error_lines': ['SCRIPT (E): unrelated.c']},
                   {'status': 'validation_reported_success', 'compiler_sha256': 'fixture'}]
        with patch('acceptance_control.run', side_effect=reports):
            result = acceptance_control.controls(self.settings, self.root/'controls', True)
        self.assertFalse(result['control_sequence_passed'])
        self.assertEqual((self.root/'controls/Scripts/Game'/acceptance_control.SCRIPT_NAME).read_text(), acceptance_control.GOOD_SCRIPT)

    def test_successful_output_controls_do_not_claim_native_acceptance(self):
        reports = [{'status': 'validation_reported_success', 'compiler_sha256': 'fixture'},
                   {'status': 'errors_in_log', 'compiler_sha256': 'fixture', 'error_lines': ['SCRIPT (E): TMWF_CompileProbe.c: fixture error']},
                   {'status': 'validation_reported_success', 'compiler_sha256': 'fixture'}]
        with patch('acceptance_control.run', side_effect=reports):
            result = acceptance_control.controls(self.settings, self.root/'controls', True)
        self.assertTrue(result['control_sequence_passed'])
        self.assertFalse(result['native_acceptance_confirmed'])
        hashes = [item['script_sha256'] for item in result['stages']]
        self.assertEqual(hashes[0], hashes[2])
        self.assertNotEqual(hashes[0], hashes[1])

    def test_all_edits_are_validated_before_any_file_changes(self):
        destination = self.root/'session'
        create_session(self.settings, destination)
        with patch('repair_cycle.run', return_value={'status': 'errors_in_log', 'error_line_count': 1}):
            advance_session(destination)
        with self.assertRaises(ValueError):
            advance_session(destination, [{'path': 'Scripts/Game/Probe.c', 'content': 'edited'}, {'path': '../outside.c', 'content': 'bad'}])
        self.assertEqual((destination/'project/Scripts/Game/Probe.c').read_text(), 'original')
        self.assertEqual(json.loads((destination/'session.json').read_text())['attempts'], 0)


if __name__ == '__main__':
    unittest.main()
