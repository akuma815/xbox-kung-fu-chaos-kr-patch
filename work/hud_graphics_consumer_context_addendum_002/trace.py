import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'hud_graphics_consumer_context_addendum_001'))
from source_tools import *
O=Path(__file__).resolve().parent

def context(v,before=48,after=48):
 p=off(v);start=p-before
 while start>p-1000 and b[start-3:start]!=b'\x90'*3:start-=1
 if start<=p-1000:start=p-1000
 start = start if va(start) is not None else p; ii=list(md.disasm(b[start:p+after],va(start)))
 return '\n'.join(f'{i.address:08x} {i.bytes.hex():24} {i.mnemonic} {i.op_str}' for i in ii if i.address>=v-before)
if __name__=='__main__':
 for v in refs(0x7f1):
  print('\nREF',hex(v)); print(context(v))

