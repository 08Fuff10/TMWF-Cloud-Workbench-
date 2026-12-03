import json
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from phone_remote import remote_command
from remote_jobs import bundle, status
from workbench_runner import parser


class RemoteTests(unittest.TestCase):
    def test_detached_worker_persists_blocked_report_after_submitter_exits(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            settings = root/'settings.json'
            settings.write_text(json.dumps({'exe': str(root/'missing.exe'), 'project': str(root/'missing.gproj'), 'game': str(root/'game'), 'output': str(root/'runs')}))
            # A real submitter process exits; the worker independently writes evidence.
            submit = subprocess.run([sys.executable, str(Path(__file__).parent/'remote_jobs.py'), 'start', '--settings', str(settings)],
                                    capture_output=True, text=True, timeout=10)
            self.assertEqual(submit.returncode, 0, submit.stderr)
            job = json.loads(submit.stdout)
            report_path = Path(job['job_directory'])/'report.json'
            # Wait via a worker process, bounded to three seconds, without retaining its parent.
            waiter = subprocess.run([sys.executable, '-c',
                'import pathlib,sys,time\np=pathlib.Path(sys.argv[1])\nend=time.monotonic()+3\nwhile not p.exists() and time.monotonic()<end: time.sleep(0.02)\nsys.exit(0 if p.exists() else 1)', str(report_path)], timeout=5)
            self.assertEqual(waiter.returncode, 0)
            self.assertEqual(json.loads(report_path.read_text())['status'], 'preflight_failed')

    def test_remote_paths_are_quoted_as_single_arguments(self):
        command = remote_command('/srv/My Project', '/srv/Settings With Spaces/config.json', 'start')
        self.assertEqual(shlex.split(command), ['python3', '/srv/My Project/remote_jobs.py', 'start', '--settings', '/srv/Settings With Spaces/config.json'])

    def test_remote_command_substitution_is_literal(self):
        path = '/srv/$(touch unwanted)/config.json'
        command = remote_command('/srv/project', path, 'start')
        self.assertEqual(shlex.split(command)[-1], path)
        self.assertIn("'/srv/$(touch unwanted)/config.json'", command)

    def test_invalid_job_id_is_rejected(self):
        with self.assertRaises(ValueError):
            remote_command('/srv/project', '/srv/config.json', 'download', '../../bad')

    def test_reboot_status_is_not_running(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            job = 'a'*32
            directory = root/'jobs'/job
            directory.mkdir(parents=True)
            (directory/'state.json').write_text('{"boot_id":"old-boot","pid":1}')
            args = parser(['--exe', str(root/'WB.exe'), '--project', str(root/'Test.gproj'), '--game', str(root/'game'), '--output', str(root)])
            with patch('remote_jobs.boot_id', return_value='new-boot'):
                self.assertEqual(status(args, job)['state'], 'interrupted_by_host_restart')

    def test_bundle_contains_evidence_not_unrelated_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            job = 'b'*32
            directory = root/'jobs'/job
            directory.mkdir(parents=True)
            run = root/'run'
            run.mkdir()
            (run/'stdout-stderr.log').write_text('synthetic evidence')
            (run/'secret.env').write_text('not evidence')
            (directory/'report.json').write_text(json.dumps({'run_directory': str(run), 'log_files': ['stdout-stderr.log'], 'native_acceptance_confirmed': False}))
            args = parser(['--exe', str(root/'WB.exe'), '--project', str(root/'Test.gproj'), '--game', str(root/'game'), '--output', str(root)])
            with zipfile.ZipFile(bundle(args, job)) as archive:
                self.assertIn('run/stdout-stderr.log', archive.namelist())
                self.assertNotIn('run/secret.env', archive.namelist())


if __name__ == '__main__':
    unittest.main()
