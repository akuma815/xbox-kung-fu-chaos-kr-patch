from inspect import *
for target in [0x1a54b0,0x1a27c0,0x1a2730,0x1a96a0,0x194ba0,0x194be0,0x194c90]:
 found=[]
 for m in re.finditer(b'\xe8',b):
  o=m.start()
  try:
   v=va(o)
   if v+5+struct.unpack_from('<i',b,o+1)[0]==target:found.append(hex(v))
  except: pass
 print(hex(target),found)

