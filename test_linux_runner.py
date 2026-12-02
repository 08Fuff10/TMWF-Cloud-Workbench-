"""Synthetic launcher/process tests; these do NOT compile Enforce Script."""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import workbench_runner as runner


class CoreTests(unittest.TestCase):
    def test_generic_startup_compile_is_not_validation(self):
        self.assertEqual(runner.assess(0, 'Scripts compiled successfully')[0], 'unconfirmed')

    def test_padded_engine_error_overrides_success(self):
        status, errors = runner.assess(0, 'Script validation successful\nSCRIPT    ( E ): bad input')
        self.assertEqual(status, 'errors_in_log')
        self.assertEqual(len(errors), 1)

    def test_packing_has_no_silent_or_validation_flags(self):
        args = runner.command('WB.exe', 'project.gproj', 'profile', 'PC', False, action='pack', pack_dir='packed')
        self.assertNotIn('-wbSilent', args)
        self.assertNotIn('-validate', args)
        self.assertEqual(args[-2:], ['-packAddonDir', 'packed'])

    def test_globals_precede_module(self):
        args = runner.command('WB.exe', 'project.gproj', 'profile', 'PC', True, addons='game/addons')
        module = args.index('-wbModule=ScriptEditor')
        self.assertLess(args.index('-enableWARP'), module)
        self.assertLess(args.index('-addonsDir'), module)

    def test_utf16_log(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'compiler.log'
            path.write_bytes('SCRIPT (E): fixture error'.encode('utf-16'))
            self.assertIn('fixture error', runner.read_log(path))

    def test_relative_settings_paths_are_config_relative(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'config.json'
            path.write_text(json.dumps({'project': 'My Mod/Test.gproj'}))
            self.assertEqual(Path(runner.load_settings(path)['project']), Path(temp).resolve()/'My Mod/Test.gproj')

    def test_unknown_setting_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'config.json'
            path.write_text('{"shell_command": "unapproved"}')
            with self.assertRaises(ValueError):
                runner.load_settings(path)

    def test_nonfinite_timeout_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'config.json'
            path.write_text('{"timeout": NaN}')
            with self.assertRaises(ValueError):
                runner.load_settings(path)

    def test_build_manifest_id(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'appmanifest.acf'
            path.write_text('"AppState" { "buildid" "123456" }')
            self.assertEqual(runner.build_id(path), '123456')

    def test_launch_environment_rejects_arbitrary_injected_variables(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'config.json'
            path.write_text('{"launch_env": {"LD_PRELOAD": "/tmp/unapproved.so"}}')
            with self.assertRaises(ValueError):
                runner.load_settings(path)

    def test_failed_process_never_reports_success(self):
        self.assertEqual(runner.assess(7, 'Script validation successful')[0], 'process_error')


@unittest.skipUnless(sys.platform == 'linux', 'Proton/process-group tests require Linux')
class LinuxTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='tmwf synthetic ')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.exe = self.root/'Steam/steamapps/common/Tools With Spaces/WB.exe'
        self.exe.parent.mkdir(parents=True)
        self.exe.write_bytes(b'SYNTHETIC TEST FILE, NOT WORKBENCH')
        self.game = self.root/'Steam/steamapps/common/Arma Reforger'
        (self.game/'addons').mkdir(parents=True)
        self.project = self.root/'My Mod/Test.gproj'
        self.project.parent.mkdir()
        self.project.write_text('synthetic fixture')
        self.script = self.project.parent/'probe.c'
        self.script.write_text('GOOD')
        self.prefix = self.root/'Steam/steamapps/compatdata/1874910'
        (self.prefix/'pfx').mkdir(parents=True)
        self.proton = self.root/'Proton Fake/proton'
        self.proton.parent.mkdir()
        self.proton.write_text('#!'+sys.executable+'\nimport pathlib, sys\n'
            'def unix(p): return pathlib.Path(p[2:].replace(chr(92), "/"))\n'
            'a = sys.argv\n'
            'project = unix(a[a.index("-gproj")+1])\n'
            'if "-packAddonDir" in a:\n'
            '    (unix(a[a.index("-packAddonDir")+1])/"synthetic.pak").write_bytes(b"not a real pak")\n'
            'elif "BAD" in (project.parent/"probe.c").read_text():\n'
            '    print("SCRIPT (E): probe.c: synthetic error")\n'
            'else:\n'
            '    print("SCRIPT : Script validation successful.")\n')
        self.proton.chmod(0o755)
        self.argv = ['--exe', str(self.exe), '--game', str(self.game), '--project', str(self.project),
                     '--proton', str(self.proton), '--steam-root', str(self.root/'Steam'),
                     '--prefix', str(self.prefix), '--output', str(self.root/'runs')]

    def args(self, *extra):
        return runner.parser(self.argv+list(extra))

    def test_proton_plan_has_tools_cwd_and_unquoted_space_arguments(self):
        plan = runner.make_plan(self.args(), self.root/'run')
        self.assertEqual(plan['cwd'], str(self.exe.parent))
        self.assertEqual(plan['argv'][:3], [str(self.proton), 'run', str(self.exe)])
        self.assertIn(runner.winpath(self.project), plan['argv'])
        self.assertEqual(plan['env']['SteamAppId'], '1874910')

    def test_desktop_environment_survives_remote_configuration(self):
        args = self.args()
        args.launch_env = {'DISPLAY': ':1', 'XDG_RUNTIME_DIR': '/run/user/1000'}
        plan = runner.make_plan(args, self.root/'run')
        self.assertEqual(plan['env']['DISPLAY'], ':1')
        self.assertEqual(plan['env']['SteamAppId'], '1874910')

    def test_valid_invalid_fixed_synthetic_process(self):
        valid = runner.run(self.args())
        self.script.write_text('BAD')
        bad = runner.run(self.args())
        self.script.write_text('GOOD')
        fixed = runner.run(self.args())
        self.assertEqual([r['status'] for r in (valid, bad, fixed)],
                         ['validation_reported_success', 'errors_in_log', 'validation_reported_success'])
        self.assertTrue(all(not r['native_acceptance_confirmed'] for r in (valid, bad, fixed)))
        self.assertEqual(len({r['run_directory'] for r in (valid, bad, fixed)}), 3)
        self.assertTrue((Path(bad['run_directory'])/'report.json').is_file())

    def test_synthetic_pack_requires_fresh_artifact(self):
        result = runner.run(self.args('--action', 'pack'))
        self.assertEqual(result['status'], 'pack_artifacts_created')
        self.assertEqual(len(result['artifacts']), 1)
        self.assertFalse(result['native_acceptance_confirmed'])

    def test_zero_exit_without_artifacts_is_unconfirmed_pack(self):
        self.proton.write_text('#!'+sys.executable+'\nprint("nothing packed")\n')
        self.assertEqual(runner.run(self.args('--action', 'pack'))['status'], 'unconfirmed')

    def test_dry_run_does_not_create_output(self):
        self.assertEqual(runner.run(self.args('--dry-run'))['status'], 'dry_run')
        self.assertFalse((self.root/'runs').exists())

    def test_missing_exe_fails_before_launch(self):
        self.exe.unlink()
        with patch.object(runner, 'execute_process') as launch:
            result = runner.run(self.args())
        launch.assert_not_called()
        self.assertEqual(result['status'], 'preflight_failed')

    def test_uninitialized_prefix_rejected(self):
        (self.prefix/'pfx').rmdir()
        self.assertEqual(runner.run(self.args())['status'], 'preflight_failed')

    def test_warp_on_proton_rejected(self):
        self.assertEqual(runner.run(self.args('--warp'))['status'], 'preflight_failed')

    def test_native_exe_on_linux_rejected(self):
        self.assertEqual(runner.run(self.args('--launcher', 'native'))['status'], 'preflight_failed')

    def test_same_prefix_concurrent_run_is_busy(self):
        with runner.run_lock(self.prefix/'.tmwf-runner.lock'):
            self.assertEqual(runner.run(self.args())['status'], 'busy')
        self.assertEqual(runner.run(self.args())['status'], 'validation_reported_success')

    def external(self):
        path = self.prefix/'pfx/drive_c/users/steamuser/Documents/My Games/ArmaReforgerWorkbench/logs/console.log'
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def test_old_fallback_success_is_not_reused(self):
        path = self.external()
        path.write_text('Script validation successful\n')
        self.proton.write_text('#!'+sys.executable+'\nprint("no current validation evidence")\n')
        self.assertEqual(runner.run(self.args())['status'], 'unconfirmed')

    def test_only_appended_utf16_fallback_bytes_are_assessed(self):
        path = self.external()
        path.write_bytes('Script validation successful\n'.encode('utf-16'))
        before = runner.snapshot_logs([path])
        with path.open('ab') as stream:
            stream.write('SCRIPT (E): new error\n'.encode('utf-16-le'))
        run = self.root/'collection'
        run.mkdir()
        text, files, issues = runner.collect_logs(run, {'prefix': str(self.prefix)}, before)
        self.assertNotIn('validation successful', text)
        self.assertIn('new error', text)
        self.assertFalse(issues)

    def test_large_log_fails_closed(self):
        run = self.root/'collection'
        run.mkdir()
        (run/'large.log').write_text('Script validation successful'+'x'*500)
        with patch.object(runner, 'MAX_LOG_BYTES', 100):
            text, files, issues = runner.collect_logs(run, {'prefix': str(self.prefix)}, {})
        self.assertTrue(issues)
        self.assertEqual(text, '')

    def test_launch_oserror_is_reported(self):
        result = runner.execute_process(['/nonexistent/tmwf-launcher'], self.root, {}, self.root/'launch.log', 1)
        self.assertIsNone(result[0])
        self.assertIsNotNone(result[2])

    def test_timeout_kills_descendant_process(self):
        pidfile = self.root/'child.pid'
        body = 'import pathlib, subprocess, sys, time\np = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])\npathlib.Path(sys.argv[1]).write_text(str(p.pid))\ntime.sleep(60)'
        code, timed_out, error, cancelled = runner.execute_process(
            [sys.executable, '-c', body, str(pidfile)], self.root, {}, self.root/'timeout.log', 0.6)
        self.assertTrue(timed_out)
        self.assertFalse(cancelled)
        self.assertIsNone(error)
        child = int(pidfile.read_text())
        stat = Path(f'/proc/{child}/stat')
        if stat.exists():
            self.assertEqual(stat.read_text().split()[2], 'Z')


if __name__ == '__main__':
    unittest.main()
