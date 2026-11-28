import sys,re
from pathlib import Path
r=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos')
sys.path.insert(0,str(r/'work/analysis/short_ui_consumers_001'))
import inspect_xbe as x
for m in re.finditer(rb'[ -~]{4,}',x.b):
 if any(t in m.group() for t in [b'Configuration',b'CONFIG_',b'CONFIGURATION',b'Soundtrack']): print(hex(x.va(m.start())),m.group(),[hex(v) for v in x.refs(x.va(m.start()))])
for a,n in [(0x1536b0,0xb0),(0x1d6f07,0xaf),(0x138060,0x80)]:
 print(hex(a))
 for i in x.md.disasm(x.blob(a,n),a):print(f'{i.address:x} {i.mnemonic} {i.op_str}')
for a,n in [(0x1d6fb6,0x190),(0x1d6e04,0x66),(0x1d6e6a,0x7e),(0x136af0,0xd0),(0x13825a,0x3a)]:
 print(hex(a))
 for i in x.md.disasm(x.blob(a,n),a):print(f'{i.address:x} {i.mnemonic} {i.op_str}')
import struct
for target in [0x15d2f0,0x13f740]:
 print('CALLS',hex(target))
 for m in re.finditer(b'\xe8',x.b):
  try:
   v=x.va(m.start()); dst=v+5+struct.unpack_from('<i',x.b,m.start()+1)[0]
   if dst==target:
    print(hex(v))
    for i in x.md.disasm(x.blob(v-25,45),v-25): print(f'{i.address:x} {i.mnemonic} {i.op_str}')
  except:pass
print('pathbytes',x.blob(0x2d308c,20).hex())
for a,n in [(0x1d6fb6,0x120),(0x138294,0x1d),(0x14dbd0,0x160)]:
 print(hex(a))
 for i in x.md.disasm(x.blob(a,n),a):print(f'{i.address:x} {i.mnemonic} {i.op_str}')
print('DBPATH',x.string(0x2d3094))
for a,n in [(0x13f850,0x220),(0x1d7172,0xc0),(0x14f420,0x90)]:
 print(hex(a))
 for i in x.md.disasm(x.blob(a,n),a):print(f'{i.address:x} {i.mnemonic} {i.op_str}')
for a,n in [(0xaf630,0xc0),(0x13f850,0x110),(0x137fd0,0x90),(0x137e15,0x14)]:
 print(hex(a))
 for i in x.md.disasm(x.blob(a,n),a):print(f'{i.address:x} {i.mnemonic} {i.op_str}')
