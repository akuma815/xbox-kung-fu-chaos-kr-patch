from inspect import *
for q in [0x118,0x1744,0x1740,0x114]:
 print('DISP',hex(q))
 for o in hits(struct.pack('<I',q)):
  try:
   v=va(o)
   if 0x19e000<v<0x1aa000:print(dis(v-2,v+8))
  except:pass
