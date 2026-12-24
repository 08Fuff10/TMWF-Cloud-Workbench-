from pathlib import Path
p=Path('FBX_Ready')
expected=[*(f'TMWF_Interceptor_body_LOD{i}.fbx' for i in range(3)), 'TMWF_Interceptor_magazine.fbx','TMWF_Interceptor_bolts.fbx']
for n in expected:
 f=p/n
 assert f.is_file() and f.stat().st_size>100, f'Missing or empty: {f}'
 print(n, f.stat().st_size)
print('All 5 FBX files present. Engine compatibility NOT tested.')
