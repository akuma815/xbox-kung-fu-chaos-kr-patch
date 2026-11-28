from inspect_source import *
# exact relative-call candidates, then independently bounded contexts
for target in [0x16fbd0,0x131170,0x16fa00,0x19e820]:
 hits=[]
 for p in range(4096,2238688-5):
  if b[p]==0xe8 and va(p)+5+struct.unpack_from('<i',b,p+1)[0]==target:hits.append(va(p))
 print(hex(target),[hex(x) for x in hits])
 if target==0x16fbd0:
  for x in hits:print(dump(x-60,x+12))
