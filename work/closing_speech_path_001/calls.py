from inspect import *
for target in [0xb6070,0xb4b60,0x1a7ca0,0x1a3a90]:
 found=[]
 for m in re.finditer(b'\xe8',b):
  o=m.start()
  try:
   v=va(o)
   if v+5+struct.unpack_from('<i',b,o+1)[0]==target:found.append(hex(v))
  except: pass
 print(hex(target),found)
