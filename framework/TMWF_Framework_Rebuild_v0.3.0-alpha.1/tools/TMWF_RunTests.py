from pathlib import Path
import subprocess, sys
ROOT=Path(__file__).resolve().parents[1]
commands=[
 [sys.executable,str(ROOT/'tools/TMWF_StaticValidate.py')],
 [sys.executable,str(ROOT/'tools/TMWF_ArchitectureAudit.py')],
 [sys.executable,'-m','unittest','discover','-s',str(ROOT/'tests'),'-v'],
]
for cmd in commands:
    print('\n>', ' '.join(cmd))
    result=subprocess.run(cmd,cwd=ROOT)
    if result.returncode:
        sys.exit(result.returncode)
print('\nTMWF TEST SUITE: PASSED')
print('NOTE: This is static validation, not an Arma Reforger Workbench compile.')
