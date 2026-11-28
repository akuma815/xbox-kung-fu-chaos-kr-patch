import sys,struct
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parent.parent/'save_alias_inf_loader_context_001'))
from source_windows import b,e,off,dump
for target in [0x397a00,0x38e774]:
 print('TARGET',hex(target))
 for s in e['source_sections']:
  raw=b[s['file_offset']:s['file_offset']+s['raw_size']];start=0
  while (q:=raw.find(struct.pack('<I',target),start))>=0:
   va=s['va']+q;print(hex(va),raw[max(0,q-8):q+12].hex());start=q+1
