"""Termux/desktop SSH client for a preconfigured host. No passwords are stored."""
import argparse
from pathlib import Path, PurePosixPath
import re
import shlex
import subprocess
import sys


def remote_command(remote_dir, settings, action, job_id=None):
    if not PurePosixPath(remote_dir).is_absolute() or not PurePosixPath(settings).is_absolute():
        raise ValueError('Remote repository and settings paths must be absolute')
    if action == 'doctor':
        argv = ['python3', str(PurePosixPath(remote_dir)/'workbench_doctor.py'), '--settings', settings]
    else:
        argv = ['python3', str(PurePosixPath(remote_dir)/'remote_jobs.py'), action, '--settings', settings]
        if action in {'status', 'download'}:
            if not job_id or not re.fullmatch('[a-f0-9]{32}', job_id):
                raise ValueError('A valid --job ID is required')
            argv += ['--job', job_id]
    return shlex.join(argv)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['doctor', 'start', 'status', 'download'])
    p.add_argument('--host', required=True, help='Existing SSH host or user@host')
    p.add_argument('--remote-dir', required=True)
    p.add_argument('--settings', required=True)
    p.add_argument('--job')
    p.add_argument('--output', type=Path)
    a = p.parse_args(argv)
    if a.host.startswith('-') or not re.fullmatch(r'[A-Za-z0-9_.@:\[\]-]+', a.host):
        p.error('Invalid SSH host')
    try:
        command = remote_command(a.remote_dir, a.settings, a.action, a.job)
    except ValueError as exc:
        p.error(str(exc))
    ssh = ['ssh', '-o', 'BatchMode=yes', a.host, command]
    if a.action == 'download':
        if a.output is None:
            p.error('download requires --output')
        target = a.output.expanduser().resolve()
        # Exclusive create prevents an accidental overwrite on the phone.
        with target.open('xb') as stream:
            result = subprocess.run(ssh, stdout=stream, check=False)
        if result.returncode:
            print(f'Download incomplete; inspect or remove {target}', file=sys.stderr)
        return result.returncode
    return subprocess.run(ssh, check=False).returncode


if __name__ == '__main__':
    sys.exit(main())
