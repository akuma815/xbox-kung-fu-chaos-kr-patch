import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'hud_graphics_consumer_context_001'))
from inspect_source import *
O=R/'work/hud_graphics_consumer_context_addendum_001'
def calls(target):
 out=[]
 for s in ss:
  if s[0]&4:
   for p in range(s[3],s[3]+s[4]-5):
    if b[p]==0xe8 and va(p)+5+struct.unpack_from('<i',b,p+1)[0]==target:out.append(va(p))
 return out
if __name__=='__main__':
 import re
 for m in re.finditer(rb'[ -~]{5,}',b):
  if re.search(b'health|lifeup|life_up|energy',m[0],re.I):print(hex(va(m.start()) or 0),m[0].decode())
 print('feedback selector calls',list(map(hex,calls(0x131170))))
 print('rank factory calls')
 # identify containing initializer start from pinned code
 print(dump(0x170400,0x170450))
