import sys,runpy,struct,re,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[3]
h=runpy.run_path(str(root/'work/analysis/short_ui_consumers_001/inspect_xbe.py'))
globals().update({k:v for k,v in h.items() if not k.startswith('__')})
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='dis':
  a,z=map(lambda x:int(x,0),sys.argv[2:4])
  for i in md.disasm(blob(a,z-a),a): print(f'{i.address:08x} {i.bytes.hex():24} {i.mnemonic:8} {i.op_str}')
 elif mode=='refs':
  for v in sys.argv[2:]:
   n=int(v,0);print(v,[hex(x) for x in refs(n)])
 elif mode=='str':
  for s in sys.argv[2:]:
   for m in re.finditer(re.escape(s.encode()),b):
    try: v=va(m.start());print(hex(v),repr(string(v)),[hex(x) for x in refs(v)])
    except:pass
 elif mode=='float':
  for v in sys.argv[2:]:print(v,struct.unpack('<f',blob(int(v,0),4))[0])
