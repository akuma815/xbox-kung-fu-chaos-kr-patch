from pathlib import Path
import sys,json,re,struct
P=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(P/'work/analysis/short_ui_consumers_001'))
from inspect_xbe import *
if sys.argv[1]=='dis':
 a=int(sys.argv[2],0); n=int(sys.argv[3],0)
 for i in md.disasm(blob(a,n),a):
  print(f'{i.address:08x} {i.bytes.hex()} {i.mnemonic} {i.op_str}')
elif sys.argv[1]=='strings':
 for term in sys.argv[2:]:
  for m in re.finditer(re.escape(term.encode()),b):
   v=va(m.start());print(term,hex(v),string(v),[hex(x) for x in refs(v)])
elif sys.argv[1]=='refs':
 for s in sys.argv[2:]: print(s,[hex(x) for x in refs(int(s,0))])
elif sys.argv[1]=='calls':
 for arg in sys.argv[2:]:
  target=int(arg,0);out=[]
  for m in re.finditer(b'\xe8',b):
   try:
    v=va(m.start());dest=v+5+struct.unpack_from('<i',b,m.start()+1)[0]
    if dest==target:out.append(hex(v))
   except: pass
  print(arg,out)
