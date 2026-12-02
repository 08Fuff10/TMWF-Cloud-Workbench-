"""Generate and optionally run disposable valid/invalid/fixed compiler controls.

The scaffold is a candidate until checked by the installed original Workbench.
It contains no Bohemia binaries, assets or copied engine source.
"""
import argparse
import json
from pathlib import Path
import sys
import uuid

from workbench_runner import digest, parser as runner_parser, run

SCRIPT_NAME = 'TMWF_CompileProbe.c'
GOOD_SCRIPT = 'class TMWF_CompileProbe\n{\n\tstatic int Value()\n\t{\n\t\treturn 7;\n\t}\n}\n'
BAD_SCRIPT = GOOD_SCRIPT.replace('return 7;', 'return 7 + ;')


def prepare(destination):
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=False)
    guid = uuid.uuid4().hex[:16].upper()
    project = destination/'TMWF_CompileProbe.gproj'
    project.write_text('GameProject {\n ID "TMWF_CompileProbe"\n GUID "'+guid+'"\n TITLE "TMWF compiler controls"\n Dependencies {\n  "58D0FB3206B6F859"\n }\n Configurations {\n  GameProjectConfig PC {}\n  GameProjectConfig HEADLESS {}\n }\n}\n', encoding='utf-8')
    script = destination/'Scripts/Game'/SCRIPT_NAME
    script.parent.mkdir(parents=True)
    script.write_text(GOOD_SCRIPT, encoding='utf-8')
    return project, script


def controls(settings, destination, execute=False):
    project, script = prepare(destination)
    result = {'schema_version': 1, 'fixture_project': str(project), 'control_sequence_passed': False,
              'native_acceptance_confirmed': False, 'stages': [], 'status': 'prepared_unvalidated',
              'note': 'Output control checks are not a claim of authentic compiler provenance, editor usability or game runtime acceptance.'}
    if execute:
        args = runner_parser(['--settings', str(settings), '--project', str(project), '--action', 'validate'])
        original_hash = digest(script)
        try:
            valid = run(args)
            result['stages'].append({'name': 'valid_candidate', 'script_sha256': digest(script), 'report': valid})
            if valid['status'] != 'validation_reported_success':
                result['status'] = 'blocked_before_negative_control'
            else:
                script.write_text(BAD_SCRIPT, encoding='utf-8')
                bad = run(args)
                result['stages'].append({'name': 'deliberate_syntax_error', 'script_sha256': digest(script), 'report': bad})
                negative = bad['status'] in {'errors_in_log', 'validation_failed_or_engine_error'} and any(SCRIPT_NAME.lower() in line.lower() for line in bad.get('error_lines', []))
                script.write_text(GOOD_SCRIPT, encoding='utf-8')
                fixed = run(args)
                result['stages'].append({'name': 'restored', 'script_sha256': digest(script), 'report': fixed})
                same_compiler = len({item['report'].get('compiler_sha256') for item in result['stages']}) == 1 and bool(valid.get('compiler_sha256'))
                result['control_sequence_passed'] = negative and fixed['status'] == 'validation_reported_success' and same_compiler and digest(script) == original_hash
                result['status'] = 'control_output_checks_passed' if result['control_sequence_passed'] else 'control_output_checks_failed'
        finally:
            script.write_text(GOOD_SCRIPT, encoding='utf-8')
    (project.parent/'controls.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    return result


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--destination', type=Path, required=True)
    p.add_argument('--settings', type=Path)
    p.add_argument('--run', action='store_true')
    args = p.parse_args(argv)
    if args.run and not args.settings:
        p.error('--run requires --settings')
    result = controls(args.settings, args.destination, args.run)
    print(json.dumps(result, indent=2))
    return 0 if not args.run or result['control_sequence_passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
