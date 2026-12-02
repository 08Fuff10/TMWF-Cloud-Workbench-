"""SSH-operated jobs that survive a disconnected phone; no listening server."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import uuid
import zipfile

from repair_cycle import write_json
from workbench_runner import parser as runner_parser, run


def boot_id():
    path = Path('/proc/sys/kernel/random/boot_id')
    return path.read_text().strip() if path.is_file() else None


def job_directory(args, job_id):
    if not re.fullmatch('[a-f0-9]{32}', job_id):
        raise ValueError('Job ID must be 32 lowercase hex characters')
    target = args.output/'jobs'/job_id
    target.resolve().relative_to(args.output.resolve())
    return target


def status(args, job_id):
    directory = job_directory(args, job_id)
    state = json.loads((directory/'state.json').read_text(encoding='utf-8'))
    report_file = directory/'report.json'
    if report_file.is_file():
        return {'job_id': job_id, 'state': 'finished', 'report': json.loads(report_file.read_text(encoding='utf-8'))}
    if state.get('boot_id') != boot_id():
        return {'job_id': job_id, 'state': 'interrupted_by_host_restart'}
    try:
        os.kill(state['pid'], 0)
    except (OSError, KeyError):
        return {'job_id': job_id, 'state': 'interrupted_or_not_started'}
    return {'job_id': job_id, 'state': 'process_present', 'note': 'Process presence is not proof of compiler progress.'}


def start(settings):
    args = runner_parser(['--settings', str(settings)])
    job_id = uuid.uuid4().hex
    directory = job_directory(args, job_id)
    directory.mkdir(parents=True, exist_ok=False)
    with (directory/'worker.log').open('wb') as log:
        proc = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), 'work', '--settings', str(Path(settings).resolve()), '--job', job_id],
                                stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                start_new_session=True, close_fds=True)
    write_json(directory/'state.json', {'pid': proc.pid, 'boot_id': boot_id(), 'job_id': job_id})
    return {'job_id': job_id, 'state': 'submitted', 'job_directory': str(directory)}


def bundle(args, job_id):
    directory = job_directory(args, job_id)
    report_file = directory/'report.json'
    if not report_file.is_file():
        raise ValueError('Wait until the job has a final report')
    report = json.loads(report_file.read_text(encoding='utf-8'))
    archive_path = directory/'evidence.zip'
    with zipfile.ZipFile(archive_path, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        archive.write(report_file, 'report.json')
        if report.get('run_directory'):
            source = Path(report['run_directory']).resolve()
            source.relative_to(args.output.resolve())
            names = ['report.json'] + report.get('log_files', []) + [item['path'] for item in report.get('artifacts', [])]
            for name in dict.fromkeys(names):
                path = source/name
                path.resolve().relative_to(source)
                if path.is_file() and not path.is_symlink():
                    archive.write(path, 'run/'+str(path.relative_to(source)))
    return archive_path


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['start', 'work', 'status', 'download'])
    p.add_argument('--settings', type=Path, required=True)
    p.add_argument('--job')
    a = p.parse_args(argv)
    args = runner_parser(['--settings', str(a.settings)])
    if a.action == 'start':
        result = start(a.settings)
    elif not a.job:
        p.error('--job is required for this action')
    elif a.action == 'work':
        result = run(args)
        write_json(job_directory(args, a.job)/'report.json', result)
    elif a.action == 'status':
        result = status(args, a.job)
    else:
        archive = bundle(args, a.job)
        with archive.open('rb') as stream:
            for chunk in iter(lambda: stream.read(1024*1024), b''):
                sys.stdout.buffer.write(chunk)
        return 0
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
