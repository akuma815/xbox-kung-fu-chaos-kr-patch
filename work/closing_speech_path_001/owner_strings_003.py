from inspect import *
for v in [0x303120,0x2dc9f0,0x2d928c,0x2d9274]:
 o=off(v);print(hex(v),repr(b[o:b.index(0,o)]))
