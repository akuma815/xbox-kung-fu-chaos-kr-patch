import sys,json,re,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from explore import *
J=lambda p:json.loads((R/p).read_text('utf8')); H=lambda b:hashlib.sha256(b).hexdigest()
inv=J('work/remaining_text_population_001/disc_scope.json'); src=R/J('workspace/config/paths.local.json')['source_image']; cur=R/'build/poc_integrated_1010_010/KungFuChaos_Integrated1010_Loading_Locked_HUD57_Dev_010.iso'
for p in ['objects.txt','global_common.group','default.xbe']:
 e=next(e for e in inv if e['path']==p)
 with src.open('rb') as f:f.seek(e['offset']);s=f.read(e['size'])
 with cur.open('rb') as f:f.seek(e['offset']);c=f.read(e['size'])
 print(p,len(s),H(s),H(c),s==c)
 if p=='objects.txt':
  for m in re.finditer(rb'UseLongEnergyBar',s):print(s[m.start()-120:m.start()+100])
  for m in re.finditer(rb'CVariety\w+\s+\w+\s*\{[^{}]*\}',s):
   if any(n in m[0] for n in [b'AdventureMFScriptTwo',b'KungFuMFScriptOne',b'BigEndDSScriptThree',b'WarehouseScriptNewOne']):print(m[0].decode())
print('bool setter refs',[hex(v) for v in refs(struct.pack('<I',0x10f140))])
