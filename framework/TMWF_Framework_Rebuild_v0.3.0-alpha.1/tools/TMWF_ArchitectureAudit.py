from pathlib import Path
import re, sys
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'Scripts/Game/TMWF'
files=sorted(SRC.rglob('*.c'))
errors=[]
# Directory/layer report
layers={}
for p in files:
    rel=p.relative_to(SRC)
    layer=rel.parts[0] if len(rel.parts)>1 else 'Root'
    layers[layer]=layers.get(layer,0)+1
# Service IDs
ids={}
for p in files:
    t=p.read_text(encoding='utf-8')
    if ': TMWF_Service' not in t: continue
    c=re.search(r'class\s+(TMWF_\w+)\s*:\s*TMWF_Service',t)
    i=re.search(r'override\s+string\s+GetId\s*\(\)\s*\{\s*return\s+"([^"]+)"',t)
    if c and i:
        if i.group(1) in ids: errors.append(f'duplicate service id {i.group(1)}')
        ids[i.group(1)]=c.group(1)
# Simple suspicious markers
for p in files:
    t=p.read_text(encoding='utf-8')
    if 'TODO_ENGINE' in t: errors.append(f'unresolved TODO_ENGINE in {p.relative_to(ROOT)}')
print('TMWF ARCHITECTURE AUDIT')
print('Layers:')
for k in sorted(layers): print(f' - {k}: {layers[k]} files')
print('Concrete service IDs:', len(ids))
if errors:
    print('AUDIT: FAILED')
    for e in errors: print(' -',e)
    sys.exit(1)
print('AUDIT: PASSED')
