"""Persisted, three-attempt repair sessions on isolated project copies.

An external AI client supplies edits; this module does not contain an LLM or
call a paid API. The original project is never edited by a repair session.
"""
import difflib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import uuid

from workbench_runner import parser, run, run_lock

MAX_ATTEMPTS = 3
MAX_EDIT_BYTES = 100_000
DEPENDENCY_ERROR = re.compile(r'(?:addon|dependenc\w*).*(?:not found|missing|conflict|version mismatch)|(?:not found|missing).*(?:addon|dependenc\w*)', re.I)


def write_json(path, value):
    tmp = path.with_name(path.name+'.'+uuid.uuid4().hex+'.tmp')
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    os.replace(tmp, path)


def safe_script(root, relative):
    if not isinstance(relative, str) or '\\' in relative:
        raise ValueError('Use a relative POSIX script path')
    item = PurePosixPath(relative)
    if item.is_absolute() or '..' in item.parts or len(item.parts) < 2 or item.parts[0] != 'Scripts' or item.suffix != '.c':
        raise ValueError('Edits must target .c files below Scripts/')
    target = root.joinpath(*item.parts)
    target.resolve().relative_to(root.resolve())
    for ancestor in [target, *target.parents]:
        if ancestor == root:
            break
        if ancestor.is_symlink():
            raise ValueError('Symlinked script paths are not editable')
    return target


def create_session(settings, destination):
    args = parser(['--settings', str(settings)])
    original = args.project.parent
    destination = Path(destination).resolve()
    if destination == original or original in destination.parents:
        raise ValueError('Repair destination must be outside the original project')
    if not args.project.is_file():
        raise ValueError('Original project not found')
    if any(p.is_symlink() for p in original.rglob('*')):
        raise ValueError('Use a project copy without symlinks for repair sessions')
    destination.mkdir(parents=True, exist_ok=False)
    shutil.copytree(original, destination/'project', ignore=shutil.ignore_patterns('.git', 'runs', '__pycache__', '.env', '.env.*'))
    # Serialize the already resolved, approved runner configuration for this copy.
    config = {key: str(getattr(args, key)) for key in ('exe', 'game', 'output', 'proton', 'steam_root', 'prefix') if getattr(args, key, None) is not None}
    config.update(schema_version=1, project=str(destination/'project'/args.project.name), output=str(destination/'runs'),
                  launcher=args.launcher, config=args.config, timeout=args.timeout, warp=args.warp, tools_build=args.tools_build, launch_env=args.launch_env)
    write_json(destination/'runner.local.json', config)
    state = {'schema_version': 1, 'attempts': 0, 'max_attempts': MAX_ATTEMPTS, 'status': 'ready_for_baseline',
             'project': str(destination/'project'/args.project.name), 'original_project': str(args.project),
             'original_text': {}, 'history': [], 'native_acceptance_confirmed': False}
    write_json(destination/'session.json', state)
    return state


def advance_session(destination, edits=None):
    destination = Path(destination).resolve()
    with run_lock(destination/'.repair.lock'):
        state = json.loads((destination/'session.json').read_text(encoding='utf-8'))
        baseline = state['status'] == 'ready_for_baseline'
        if not baseline and state['status'] != 'awaiting_patch':
            raise ValueError(f'Session cannot continue from {state["status"]}')
        if state['attempts'] >= MAX_ATTEMPTS:
            raise ValueError('The three-attempt limit has been reached')
        if baseline and edits:
            raise ValueError('Baseline must run before applying edits')
        if not baseline and (not isinstance(edits, list) or not 1 <= len(edits) <= 12):
            raise ValueError('Supply between 1 and 12 script edits')
        root = destination/'project'
        pending, seen, size = [], set(), 0
        for edit in edits or []:
            if not isinstance(edit, dict) or set(edit) != {'path', 'content'} or not isinstance(edit['content'], str):
                raise ValueError('Each edit requires only path and content strings')
            path = safe_script(root, edit['path'])
            size += len(edit['content'].encode('utf-8'))
            if path in seen or size > MAX_EDIT_BYTES:
                raise ValueError('Duplicate paths or excessive edit size')
            seen.add(path)
            if path.exists() and path.stat().st_size > MAX_EDIT_BYTES:
                raise ValueError('Existing script is too large for a bounded repair')
            old = path.read_text(encoding='utf-8') if path.exists() else ''
            pending.append((edit, path, old))
        # Reserve the attempt before mutation. Interrupted runs require review.
        if not baseline:
            state['attempts'] += 1
        state['status'] = 'running'
        write_json(destination/'session.json', state)
        for edit, path, old in pending:
            state['original_text'].setdefault(edit['path'], old)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(edit['content'], encoding='utf-8')
        changes = []
        for name, old in state['original_text'].items():
            new = safe_script(root, name).read_text(encoding='utf-8')
            changes += list(difflib.unified_diff(old.splitlines(keepends=True), new.splitlines(keepends=True), fromfile='a/'+name, tofile='b/'+name))
        (destination/'changes.diff').write_text(''.join(changes), encoding='utf-8')
        report = run(parser(['--settings', str(destination/'runner.local.json')]))
        state['history'].append({'attempt': state['attempts'], 'status': report['status'], 'run_directory': report.get('run_directory')})
        if report['status'] == 'validation_reported_success':
            state['status'] = 'completed_output_reported'
        elif any(DEPENDENCY_ERROR.search(line) for line in report.get('error_lines', [])):
            state['status'] = 'stopped_dependency_issue'
        elif report['status'] in {'errors_in_log', 'validation_failed_or_engine_error'} and report.get('error_line_count', 0) > 0:
            state['status'] = 'awaiting_patch' if state['attempts'] < MAX_ATTEMPTS else 'attempt_limit_reached'
        elif report['status'] == 'preflight_failed':
            state['status'] = 'blocked'
        else:
            state['status'] = 'stopped_unconfirmed'
        write_json(destination/'session.json', state)
        return {'session': {key: value for key, value in state.items() if key != 'original_text'}, 'report': report,
                'diff': str(destination/'changes.diff')}
