from inspect import *
for target in [0x16fe70,0x16ff90,0x16ffe0,0x170040,0x170230,0x1a3b30]:
 found=[]
 for m in re.finditer(b'\xe8',b):
  o=m.start()
  try:
   v=va(o)
   if v+5+struct.unpack_from('<i',b,o+1)[0]==target:found.append(hex(v))
  except: pass
 print(hex(target),found)

