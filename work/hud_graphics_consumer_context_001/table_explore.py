from inspect_source import *
for v in range(0x35d5f8-40*16,0x35d9f0,40):
 try:print(hex(v),hex(dw(v)),cs(dw(v+4)))
 except:print(hex(v),'boundary',hex(dw(v)))
print(dump(0x1b3900,0x1b3970))
for v in range(0x35d330,0x35d500,4):
 r=refs(v)
 if r:print(hex(v),[hex(x) for x in r])
