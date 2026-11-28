from inspect import *
def cs(v):
 try:
  o=off(v); return b[o:b.index(0,o)].decode('ascii')
 except: return ''
for a,z,step in [(0x364830,0x364910,16),(0x364ca0,0x364ed0,40),(0x3786a4,0x378710,36)]:
 for v in range(a,z,step):
  vals=struct.unpack_from('<'+'I'*(step//4),b,off(v));print(hex(v),[(hex(x),cs(x)) for x in vals])
