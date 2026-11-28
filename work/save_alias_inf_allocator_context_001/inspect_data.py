import sys,struct,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'save_alias_inf_loader_context_001'))
from source_windows import b,e,off
for a in [0x397a00,0x38e774,0x10134,0x10138]:
 s=next((s for s in e['source_sections'] if s['va']<=a<s['va']+s['virtual_size']),None)
 print(hex(a),s)
 try: print('raw',b[off(a):off(a)+4].hex())
 except:print('not raw backed')
print('header', b[0x134:0x13c].hex())
