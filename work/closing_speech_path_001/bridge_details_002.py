from inspect import *
for v in [0x2dbb70,0x2dba88,0x2e8850,0x2ebe70]:
 o=off(v);print(hex(v),repr(b[o:b.index(0,o)]))
for target in [0x1a4c50,0x1a43b0,0x1a2730]:
 print('CALLS',hex(target))
 for m in re.finditer(b'\xe8',b):
  o=m.start()
  try:
   v=va(o)
   if v+5+struct.unpack_from('<i',b,o+1)[0]==target:print(hex(v))
  except:pass
print(dis(0x1a43b0,0x1a441d))
print(dis(0x208e70,0x208ec0))
print(dis(0x208480,0x2084d0))
