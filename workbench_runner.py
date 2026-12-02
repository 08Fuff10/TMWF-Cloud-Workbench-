"""Original Enfusion Workbench runner; Python 3.10+, no third-party packages.

Linux uses an installed, initialized Steam Proton prefix. Nothing is downloaded,
published or provisioned. Successful text is evidence to inspect, not a claim
that the host/version combination has passed native acceptance.
"""
import argparse
from contextlib import contextmanager
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
import signal
import subprocess
import sys
import time
import uuid

VERSION = '0.2.0-dev'
ERROR = re.compile(r'\b(?:SCRIPT|ENGINE|RESOURCE|INIT)\s*\(\s*E\s*\)|\bscript validation failed\b|\b(?:cannot|can.t|failed to) compile\b|\bfatal error\b', re.I)
SUCCESS = re.compile(r'\bscript validation (?:successful|succeeded|passed|finished successfully)\b', re.I)
MAX_LOG_BYTES = 16 * 1024 * 1024
MAX_TOTAL_LOG_BYTES = 64 * 1024 * 1024
PATH_KEYS = {'exe', 'project', 'game', 'output', 'proton', 'steam_root', 'prefix'}
SETTING_KEYS = PATH_KEYS | {'schema_version', 'launcher', 'config', 'timeout', 'warp', 'tools_build'}
LAUNCH_ENV_KEYS = {'DISPLAY', 'WAYLAND_DISPLAY', 'XAUTHORITY', 'DBUS_SESSION_BUS_ADDRESS', 'XDG_RUNTIME_DIR', 'VK_ICD_FILENAMES', 'VK_DRIVER_FILES'}
SETTING_KEYS.add('launch_env')


def command(exe, project, profile, config, warp, addons=None, action='validate', pack_dir=None):
    """All global arguments precede the module; packing is a separate operation."""
    args = [str(exe), '-gproj', str(project), '-profile', str(profile), '-noThrow']
    if addons is not None:
        args += ['-addonsDir', str(addons)]
    if warp:
        args.append('-enableWARP')
    if action == 'validate':
        args += ['-wbSilent', '-wbModule=ScriptEditor', '-validate', config]
    elif action == 'pack':
        if pack_dir is None:
            raise ValueError('Packing requires a new output directory')
        if config != 'ALL':
            args += ['-gprojConfig', config]
        args += ['-wbModule=ResourceManager', '-packAddon', '-packAddonDir', str(pack_dir)]
    else:
        raise ValueError('Unsupported action')
    return args


def assess(code, logs, timed_out=False):
    errors = [line for line in logs.splitlines() if ERROR.search(line)]
    if timed_out:
        status = 'timeout'
    elif code is None:
        status = 'launch_error'
    elif code in (-1, 4294967295, 255):
        status = 'validation_failed_or_engine_error'
    elif code != 0:
        status = 'process_error'
    elif errors:
        status = 'errors_in_log'
    elif not SUCCESS.search(logs):
        status = 'unconfirmed'
    else:
        status = 'validation_reported_success'
    return status, errors


def read_log(path):
    raw = Path(path).read_bytes()
    return raw.decode('utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig', errors='replace')


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def winpath(path):
    return 'Z:' + str(Path(path).resolve()).replace('/', '\\')


def steam_root():
    for candidate in (Path.home()/'.local/share/Steam', Path.home()/'.steam/steam',
                      Path.home()/'.var/app/com.valvesoftware.Steam/.local/share/Steam'):
        if candidate.is_dir():
            return candidate.resolve()
    return None


def find_proton(root):
    if root is None:
        return None
    common = root/'steamapps/common'
    candidates = sorted(common.glob('Proton*'), key=lambda p: p.name, reverse=True)
    experimental = common/'Proton - Experimental'
    if experimental in candidates:
        candidates.remove(experimental)
        candidates.insert(0, experimental)
    return next((p/'proton' for p in candidates if (p/'proton').is_file()), None)


def load_settings(path):
    path = Path(path).expanduser().resolve()
    settings = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(settings, dict) or set(settings) - SETTING_KEYS:
        raise ValueError('Settings must be an object with documented keys only')
    if settings.get('schema_version', 1) != 1:
        raise ValueError('Unsupported settings schema_version')
    settings.pop('schema_version', None)
    for key in PATH_KEYS & settings.keys():
        if not isinstance(settings[key], str) or not settings[key]:
            raise ValueError(f'{key} must be a nonempty path string')
        item = Path(settings[key]).expanduser()
        settings[key] = str(item if item.is_absolute() else path.parent/item)
    if 'warp' in settings and not isinstance(settings['warp'], bool):
        raise ValueError('warp must be a boolean')
    if 'timeout' in settings and (isinstance(settings['timeout'], bool) or not isinstance(settings['timeout'], (int, float)) or not math.isfinite(settings['timeout']) or not 0 < settings['timeout'] <= 86400):
        raise ValueError('timeout must be positive and at most 86400 seconds')
    if settings.get('launcher', 'auto') not in {'auto', 'native', 'proton'}:
        raise ValueError('Unsupported launcher')
    if settings.get('config', 'PC') not in {'ALL', 'PC', 'XBOX_SERIES', 'PS5', 'HEADLESS'}:
        raise ValueError('Unsupported validation configuration')
    environment = settings.get('launch_env', {})
    if not isinstance(environment, dict) or set(environment) - LAUNCH_ENV_KEYS or any(not isinstance(value, str) or not value or len(value) > 4096 for value in environment.values()):
        raise ValueError('launch_env only accepts documented desktop/Vulkan variables')
    return settings


def parser(argv=None, required=True):
    initial = argparse.ArgumentParser(add_help=False)
    initial.add_argument('--settings', type=Path)
    known, _ = initial.parse_known_args(argv)
    p = argparse.ArgumentParser(description=__doc__)
    try:
        defaults = load_settings(known.settings) if known.settings else {}
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    p.add_argument('--settings', type=Path)
    for key in ('exe', 'project', 'game'):
        p.add_argument('--'+key, type=Path, required=required and key not in defaults)
    p.add_argument('--output', type=Path, default=Path('runs'))
    p.add_argument('--launcher', choices=['auto', 'native', 'proton'], default='auto')
    p.add_argument('--proton', type=Path, help='Proton script, or directory containing it')
    p.add_argument('--steam-root', type=Path)
    p.add_argument('--prefix', type=Path, help='Initialized Steam compatdata/1874910 directory, NOT pfx')
    p.add_argument('--config', default='PC', choices=['ALL', 'PC', 'XBOX_SERIES', 'PS5', 'HEADLESS'])
    p.add_argument('--warp', action='store_true', help='Windows-native only')
    p.add_argument('--timeout', type=float, default=600)
    p.add_argument('--tools-build', default='unknown', help='Installed Tools build ID')
    p.add_argument('--action', choices=['validate', 'pack'], default='validate')
    p.add_argument('--dry-run', action='store_true')
    p.set_defaults(launch_env={})
    p.set_defaults(**defaults)
    args = p.parse_args(argv)
    if not math.isfinite(args.timeout) or args.timeout <= 0 or args.timeout > 86400:
        p.error('Timeout must be positive and at most 86400 seconds')
    for key in PATH_KEYS:
        value = getattr(args, key, None)
        if value is not None:
            setattr(args, key, Path(value).expanduser().resolve())
    return args


def make_plan(a, run, host=None):
    host = host or sys.platform
    launcher = a.launcher
    if launcher == 'auto':
        launcher = 'native' if host == 'win32' else 'proton'
    if launcher == 'native' and host != 'win32':
        raise ValueError('Native .exe execution requires Windows; use --launcher proton on Linux')
    if launcher == 'proton' and host != 'linux':
        raise ValueError('The Proton backend currently targets Linux only')
    if launcher == 'proton' and a.warp:
        raise ValueError('--warp is Windows-native only; test the Linux graphics backend separately')
    profile, pack_dir = run/'profile-root', run/'packed'
    root = (a.steam_root or steam_root()) if launcher == 'proton' else None
    prefix = a.prefix or (root/'steamapps/compatdata/1874910' if root else None)
    proton = a.proton or find_proton(root)
    if proton and proton.is_dir():
        proton = proton/'proton'
    convert = winpath if launcher == 'proton' else str
    argv = command(a.exe, convert(a.project), convert(profile), a.config, a.warp,
                   addons=convert(a.game/'addons'), action=a.action, pack_dir=convert(pack_dir))
    env = dict(a.launch_env)
    if launcher == 'proton':
        if not all((root, prefix, proton)):
            raise ValueError('Linux requires --steam-root, --prefix and --proton (or detectable installations)')
        argv = [str(proton), 'run', str(a.exe)] + argv[1:]
        env.update({'STEAM_COMPAT_DATA_PATH': str(prefix), 'STEAM_COMPAT_CLIENT_INSTALL_PATH': str(root),
               'SteamAppId': '1874910', 'SteamGameId': '1874910',
               'PROTON_LOG': '1', 'PROTON_LOG_DIR': str(run)})
    return {'launcher': launcher, 'argv': argv, 'cwd': str(a.exe.parent), 'env': env,
            'prefix': str(prefix) if prefix else None, 'proton': str(proton) if proton else None,
            'profile': str(profile), 'pack_dir': str(pack_dir)}


def preflight(a, plan):
    errors = []
    for path, label in ((a.exe, 'Workbench executable'), (a.project, 'Project .gproj')):
        if not path.is_file():
            errors.append(f'{label} not found: {path}')
    if a.exe.suffix.lower() != '.exe' or a.project.suffix.lower() != '.gproj':
        errors.append('Expected .exe and .gproj paths')
    if not (a.game/'addons').is_dir():
        errors.append(f'Game addons directory not found: {a.game / "addons"}')
    if plan['launcher'] == 'proton':
        if not Path(plan['proton']).is_file() or not os.access(plan['proton'], os.X_OK):
            errors.append('Proton script is missing or not executable')
        if not Path(plan['env']['STEAM_COMPAT_CLIENT_INSTALL_PATH']).is_dir():
            errors.append('Steam installation directory not found')
        if not (Path(plan['prefix'])/'pfx').is_dir():
            errors.append('Proton prefix is not initialized; launch the Tools through Steam once')
    return errors


def build_id(path):
    try:
        match = re.search(r'"buildid"\s+"(\d+)"', path.read_text(encoding='utf-8'))
        return match.group(1) if match else 'unknown'
    except OSError:
        return 'unknown'


@contextmanager
def run_lock(path):
    """OS-held lock is automatically released after a crash or reboot."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a+b') as handle:
        if os.name == 'nt':
            import msvcrt
            handle.seek(0, 2)
            if handle.tell() == 0:
                handle.write(b'0')
                handle.flush()
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            if os.name == 'nt':
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle, fcntl.LOCK_UN)


def terminate_tree(proc):
    if os.name == 'nt':
        subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        proc.wait(timeout=10)
        return
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        proc.wait(timeout=2)
    except subprocess.TimeoutExpired:
        pass
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    proc.wait(timeout=10)


def execute_process(argv, cwd, env, log, timeout):
    code, timed_out, error, cancelled = None, False, None, False
    with log.open('wb') as stream:
        try:
            proc = subprocess.Popen(argv, cwd=cwd, env={**os.environ, **env}, stdout=stream,
                                    stderr=subprocess.STDOUT, start_new_session=os.name != 'nt')
            try:
                code = proc.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                timed_out = True
                terminate_tree(proc)
                code = proc.returncode
            except KeyboardInterrupt:
                cancelled = True
                terminate_tree(proc)
                code = proc.returncode
        except OSError as exc:
            error = str(exc)
    return code, timed_out, error, cancelled


def external_logs(plan):
    if plan['prefix']:
        return list((Path(plan['prefix'])/'pfx/drive_c/users').glob('*/Documents/My Games/ArmaReforgerWorkbench/logs/**/*.log'))
    return list((Path.home()/'Documents/My Games/ArmaReforgerWorkbench/logs').glob('**/*.log'))


def snapshot_logs(paths):
    return {str(p): (p.stat().st_size, p.stat().st_mtime_ns) for p in paths if p.is_file()}


def collect_logs(run, plan, before):
    """Only new bytes from fallback logs; never count a previous run's success."""
    problems = []
    for index, path in enumerate(external_logs(plan)):
        try:
            size, modified = path.stat().st_size, path.stat().st_mtime_ns
            previous = before.get(str(path))
            if previous == (size, modified):
                continue
            offset = previous[0] if previous and size > previous[0] else 0
            if size - offset > MAX_LOG_BYTES:
                problems.append(f'External log too large: {path.name}')
                continue
            with path.open('rb') as stream:
                bom = stream.read(2)
                stream.seek(offset)
                raw = stream.read(MAX_LOG_BYTES + 1)
            if offset and bom in (b'\xff\xfe', b'\xfe\xff'):
                raw = bom + raw
            (run/f'external-{index:04d}.log').write_bytes(raw)
        except OSError as exc:
            problems.append(f'External log collection failed: {exc}')
    text, files, total = [], [], 0
    for path in sorted(run.rglob('*.log')):
        if path.is_symlink():
            problems.append('Symlinked log ignored')
            continue
        size = path.stat().st_size
        if size > MAX_LOG_BYTES or total + size > MAX_TOTAL_LOG_BYTES:
            problems.append(f'Log limit exceeded: {path.name}')
            continue
        total += size
        try:
            text.append(read_log(path))
            files.append(str(path.relative_to(run)))
        except OSError as exc:
            problems.append(f'Log read failed: {exc}')
    return '\n'.join(text), files, problems


def run(a):
    run_dir = a.output/(dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:8])
    started = time.monotonic()
    report = {'schema_version': 1, 'runner_version': VERSION, 'action': a.action,
              'started_at': dt.datetime.now(dt.timezone.utc).isoformat(),
              'project': str(a.project), 'tools_build': a.tools_build,
              'host': {'system': platform.system(), 'machine': platform.machine(), 'python': platform.python_version()},
              'native_acceptance_confirmed': False,
              'note': 'Output assessment is heuristic. Genuine valid/invalid/fixed Workbench controls and runtime acceptance are still required.'}
    try:
        plan = make_plan(a, run_dir)
    except ValueError as exc:
        report.update(status='preflight_failed', preflight_errors=[str(exc)])
        if a.dry_run:
            return report
        plan = None
    if plan:
        report['plan'] = plan
        report['preflight_errors'] = preflight(a, plan)
        if a.dry_run:
            report.update(status='dry_run', ready_to_attempt=not report['preflight_errors'])
            return report
    run_dir.mkdir(parents=True, exist_ok=False)
    report['run_directory'] = str(run_dir)
    if plan and not report['preflight_errors']:
        Path(plan['profile']).mkdir()
        if a.action == 'pack':
            Path(plan['pack_dir']).mkdir()
        report['compiler_sha256'] = digest(a.exe)
        report['project_sha256'] = digest(a.project)
        if a.tools_build == 'unknown':
            report['tools_build'] = build_id(a.exe.parent.parent.parent/'appmanifest_1874910.acf')
        report['game_build'] = build_id(a.game.parent.parent/'appmanifest_1874880.acf')
        if plan['proton']:
            report['proton_launcher_sha256'] = digest(plan['proton'])
        lock_path = Path(plan['prefix'])/'.tmwf-runner.lock' if plan['prefix'] else a.exe.parent/'.tmwf-runner.lock'
        try:
            with run_lock(lock_path):
                before = snapshot_logs(external_logs(plan))
                code, timed_out, error, cancelled = execute_process(
                    plan['argv'], plan['cwd'], plan['env'], run_dir/'stdout-stderr.log', a.timeout)
                logs, files, issues = collect_logs(run_dir, plan, before)
                status, errors = assess(code, logs, timed_out)
                artifacts = []
                if a.action == 'pack':
                    artifacts = [{'path': str(p.relative_to(run_dir)), 'bytes': p.stat().st_size, 'sha256': digest(p)}
                                 for p in Path(plan['pack_dir']).rglob('*.pak') if p.is_file() and not p.is_symlink() and p.stat().st_size > 0]
                    if code == 0 and not errors and not timed_out:
                        status = 'pack_artifacts_created' if artifacts else 'unconfirmed'
                if issues:
                    status = 'log_collection_incomplete'
                if cancelled:
                    status = 'cancelled'
                report.update(status=status, exit_code=code, timed_out=timed_out, launch_error=error,
                              error_lines=errors[:200], error_line_count=len(errors), log_files=files,
                              log_collection_issues=issues, artifacts=artifacts)
        except BlockingIOError:
            report.update(status='busy', launch_error='Another runner holds this Workbench/prefix lock')
        except OSError as exc:
            report.update(status='runner_error', launch_error=str(exc))
    else:
        report['status'] = 'preflight_failed'
    report['duration_seconds'] = round(time.monotonic()-started, 3)
    report['finished_at'] = dt.datetime.now(dt.timezone.utc).isoformat()
    (run_dir/'report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    return report


def main(argv=None):
    a = parser(argv)
    report = run(a)
    print(json.dumps(report, indent=2, ensure_ascii=True))
    return 0 if report['status'] in {'validation_reported_success', 'pack_artifacts_created', 'dry_run'} else 1


if __name__ == '__main__':
    sys.exit(main())
