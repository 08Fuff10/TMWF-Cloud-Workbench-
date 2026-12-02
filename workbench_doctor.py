"""Read-only host inventory. Does not install software or start Workbench."""
import json
import os
from pathlib import Path
import platform
import shutil
import sys

from workbench_runner import find_proton, make_plan, parser, preflight, steam_root


def inventory(args=None):
    commands = {name: shutil.which(name) for name in ('git', 'python3', 'steam', 'steamcmd', 'wine', 'vulkaninfo', 'Xvfb', 'ssh', 'sshd')}
    root = args.steam_root if args and args.steam_root else steam_root()
    proton = args.proton if args and args.proton else find_proton(root)
    prefix = args.prefix if args and args.prefix else (root/'steamapps/compatdata/1874910' if root else None)
    disk_path = args.output if args else Path.cwd()
    while not disk_path.exists():
        disk_path = disk_path.parent
    disk = shutil.disk_usage(disk_path)
    graphics = Path('/dev/dri').exists() or any(Path('/dev').glob('nvidia[0-9]*'))
    configured_env = args.launch_env if args else {}
    display = bool(configured_env.get('DISPLAY') or configured_env.get('WAYLAND_DISPLAY') or os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY'))
    blockers = []
    if sys.platform != 'linux' or platform.machine().lower() not in {'x86_64', 'amd64'}:
        blockers.append('This Linux deployment targets x86-64')
    if not commands['steam'] and root is None:
        blockers.append('Steam installation not detected')
    if proton is None:
        blockers.append('Proton installation not detected')
    if prefix is None or not (prefix/'pfx').is_dir():
        blockers.append('Tools Proton prefix has not been initialized')
    if not display:
        blockers.append('No desktop/display session detected')
    if not graphics:
        blockers.append('No GPU device detected; software rendering remains an unvalidated experiment')
    # Planning threshold, explicitly not an official minimum or a sufficient condition.
    if disk.free < 80 * 1024**3:
        blockers.append('Less than the 80 GiB planning allowance is free for game, Tools, prefix and working data')
    if args and all(getattr(args, key, None) for key in ('exe', 'project', 'game')):
        try:
            blockers += preflight(args, make_plan(args, args.output/'doctor-preview'))
        except ValueError as exc:
            blockers.append(str(exc))
    else:
        blockers.append('Workbench executable, game and test-project paths have not all been supplied')
    mem_gib = None
    if Path('/proc/meminfo').is_file():
        line = next((x for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemTotal:')), None)
        if line:
            mem_gib = round(int(line.split()[1])/1024**2, 2)
    return {'schema_version': 1, 'system': platform.system(), 'machine': platform.machine(),
            'cpus': os.cpu_count(), 'memory_gib': mem_gib, 'disk_free_gib': round(disk.free/1024**3, 2),
            'graphics_device_detected': graphics, 'desktop_session_detected': display,
            'commands': commands, 'steam_root': str(root) if root else None,
            'proton': str(proton) if proton else None, 'prefix': str(prefix) if prefix else None,
            'blockers': list(dict.fromkeys(blockers)), 'ready_for_attempt': not blockers,
            'workbench_execution_tested': False, 'native_acceptance_confirmed': False,
            'note': 'Inventory only. Presence of files/devices is not proof of working Vulkan, Steam access or compilation.'}


def main(argv=None):
    result = inventory(parser(argv, required=False))
    print(json.dumps(result, indent=2))
    return 0 if result['ready_for_attempt'] else 1


if __name__ == '__main__':
    sys.exit(main())
