from pathlib import Path
import hashlib, json, subprocess, sys, zipfile
ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/'TMWF_PROJECT_MANIFEST.json').read_text())
subprocess.run([sys.executable,str(ROOT/'tools/TMWF_RunTests.py')],cwd=ROOT,check=True)
out=ROOT.parent/f"TMWF_Framework_Rebuild_v{manifest['version']}.zip"
exclude={'.git','__pycache__'}
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file(): continue
        rel=p.relative_to(ROOT)
        if any(part in exclude for part in rel.parts): continue
        if p.suffix in {'.pyc','.zip'}: continue
        z.write(p,Path(ROOT.name)/rel)
h=hashlib.sha256(out.read_bytes()).hexdigest()
sha=out.with_suffix(out.suffix+'.sha256')
sha.write_text(f"{h}  {out.name}\n")
print(out)
print('SHA256',h)
