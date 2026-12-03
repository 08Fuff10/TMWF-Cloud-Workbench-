"""Small local stdio MCP adapter (protocol 2025-06-18), with no network listener."""
import argparse
import json
from pathlib import Path
import re
import sys
import uuid

from enfusion_api import search as api_search
from repair_cycle import advance_session, create_session
from workbench_doctor import inventory
from workbench_runner import parser as runner_parser, run

PROTOCOL = '2025-06-18'
MAX_MESSAGE = 1024 * 1024


def tool(name, description, properties=None, required=None):
    return {'name': name, 'description': description, 'inputSchema': {
        'type': 'object', 'properties': properties or {}, 'required': required or [], 'additionalProperties': False}}


TOOLS = [
    tool('host_doctor', 'Read-only host inventory; does not prove native Workbench operation.'),
    tool('api_search', 'Search installed, unpacked Workbench API documentation; bounded local lookup.', {'query': {'type': 'string'}}, ['query']),
    tool('project_read', 'Read a text file inside the configured project.', {'path': {'type': 'string'}}, ['path']),
    tool('compile_project', 'Run the configured validator. A reported success remains uncalibrated.'),
    tool('repair_start', 'Create an isolated copy and run a baseline; no model/API is called.'),
    tool('repair_apply', 'Apply script edits to the isolated session and validate; at most three attempts.', {
        'session_id': {'type': 'string'}, 'edits': {'type': 'array', 'minItems': 1, 'maxItems': 12, 'items': {
            'type': 'object', 'properties': {'path': {'type': 'string'}, 'content': {'type': 'string'}},
            'required': ['path', 'content'], 'additionalProperties': False}}}, ['session_id', 'edits'])]


class Server:
    def __init__(self, settings, sessions, api_root=None):
        self.settings = Path(settings).resolve()
        self.args = runner_parser(['--settings', str(self.settings)])
        self.project_root = self.args.project.parent.resolve()
        self.sessions = Path(sessions).resolve()
        self.api_root = Path(api_root).resolve() if api_root else None
        self.initialized = False
        self.ready = False

    def call(self, name, args):
        definitions = {item['name']: item for item in TOOLS}
        if name not in definitions:
            raise ValueError('Unknown tool')
        schema = definitions[name]['inputSchema']
        if not isinstance(args, dict) or set(args) - set(schema['properties']) or not set(schema['required']) <= set(args):
            raise ValueError('Invalid tool arguments')
        if name == 'host_doctor':
            return inventory(self.args)
        if name == 'api_search':
            return api_search(self.api_root, args['query'])
        if name == 'project_read':
            relative = args['path']
            if not isinstance(relative, str) or Path(relative).is_absolute() or '\\' in relative or '..' in Path(relative).parts:
                raise ValueError('Expected relative project file path')
            target = (self.project_root/relative).resolve()
            target.relative_to(self.project_root)
            if target.suffix.lower() not in {'.c', '.gproj', '.conf', '.et', '.layout', '.md'} or target.stat().st_size > 128_000:
                raise ValueError('File type or size is not allowed')
            return {'path': relative, 'text': target.read_text(encoding='utf-8')}
        if name == 'compile_project':
            return run(self.args)
        if name == 'repair_start':
            session_id = uuid.uuid4().hex
            destination = self.sessions/session_id
            create_session(self.settings, destination)
            result = advance_session(destination)
            return {'session_id': session_id, **result}
        session_id = args['session_id']
        if not isinstance(session_id, str) or not re.fullmatch('[a-f0-9]{32}', session_id):
            raise ValueError('Invalid session ID')
        destination = self.sessions/session_id
        destination.resolve().relative_to(self.sessions)
        return {'session_id': session_id, **advance_session(destination, args['edits'])}

    def dispatch(self, message):
        if not isinstance(message, dict) or message.get('jsonrpc') != '2.0' or not isinstance(message.get('method'), str):
            return {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32600, 'message': 'Invalid request'}}
        request_id = message.get('id')
        method, params = message['method'], message.get('params', {})
        if 'id' not in message:
            if method == 'notifications/initialized' and self.initialized:
                self.ready = True
            return None
        if not isinstance(params, dict):
            return self.error(request_id, -32602, 'params must be an object')
        if method == 'initialize':
            if self.initialized:
                return self.error(request_id, -32600, 'Already initialized')
            self.initialized = True
            result = {'protocolVersion': PROTOCOL, 'capabilities': {'tools': {'listChanged': False}},
                      'serverInfo': {'name': 'tmwf-local-runner', 'version': '0.2.0-dev'},
                      'instructions': 'Reports distinguish output assessment from native acceptance. Repairs edit isolated copies only.'}
        elif method == 'ping':
            result = {}
        elif not self.ready:
            return self.error(request_id, -32002, 'Initialize and send notifications/initialized first')
        elif method == 'tools/list':
            result = {'tools': TOOLS}
        elif method == 'tools/call':
            try:
                value = self.call(params.get('name'), params.get('arguments', {}))
                status = value.get('status', value.get('report', {}).get('status'))
                failed = status in {'preflight_failed', 'launch_error', 'runner_error', 'timeout', 'unconfirmed', 'errors_in_log', 'process_error', 'validation_failed_or_engine_error', 'log_collection_incomplete', 'busy', 'cancelled'}
                result = {'content': [{'type': 'text', 'text': json.dumps(value, ensure_ascii=True)}], 'isError': failed}
            except (OSError, ValueError, TypeError, KeyError) as exc:
                result = {'content': [{'type': 'text', 'text': str(exc)}], 'isError': True}
        else:
            return self.error(request_id, -32601, 'Method not found')
        return {'jsonrpc': '2.0', 'id': request_id, 'result': result}

    @staticmethod
    def error(request_id, code, message):
        return {'jsonrpc': '2.0', 'id': request_id, 'error': {'code': code, 'message': message}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--settings', type=Path, required=True)
    p.add_argument('--sessions', type=Path, required=True)
    p.add_argument('--api-root', type=Path)
    args = p.parse_args()
    server = Server(args.settings, args.sessions, args.api_root)
    while True:
        line = sys.stdin.buffer.readline(MAX_MESSAGE+1)
        if not line:
            break
        try:
            if len(line) > MAX_MESSAGE:
                while line and not line.endswith(b'\n'):
                    line = sys.stdin.buffer.readline(MAX_MESSAGE+1)
                raise ValueError('Message exceeds 1 MiB')
            message = json.loads(line.decode('utf-8'), parse_constant=lambda value: (_ for _ in ()).throw(ValueError('Invalid JSON constant')))
            response = server.dispatch(message)
        except (ValueError, UnicodeDecodeError):
            response = Server.error(None, -32700, 'Invalid JSON message')
        if response is not None:
            print(json.dumps(response, ensure_ascii=True, allow_nan=False), flush=True)


if __name__ == '__main__':
    main()
