import sys,struct,json,hashlib,pathlib
sys.dont_write_bytecode=True
R=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=R/'work/cache_excluded_hdd_001'
sys.path.insert(0,str(R/'work/original_game_cache_readonly_001'))
from inspect_cache import QC,FATX,identity,ck
q=QC();fs=FATX(q,0x2ee80000);rows=[]
for c in fs.chain(1):
 b=q.read(fs.offset(c),fs.C)
 for p in range(0,len(b),64):
  e=b[p:p+64];n=e[0]
  if n in (0,255):break
  if n==229:continue
  first,size=struct.unpack_from('<II',e,44)
  rows.append(dict(index=p//64,attributes=e[1],first=first,size=size))
h=q.phys(0,104)
out=dict(header=h.hex(),root=rows,identity=identity());q.f.close()
with (O/'preflight.json').open('x') as f:json.dump(out,f,indent=2)
print(json.dumps(out,indent=2))
