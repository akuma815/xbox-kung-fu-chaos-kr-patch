from inspect import *
v=0x2db78c
for i,x in enumerate(struct.unpack_from('<15I',b,off(v))):print(hex(i*4),hex(x))
