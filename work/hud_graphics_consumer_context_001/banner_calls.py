from inspect_source import *
for target in [0x16cb70]:
 for p in range(4096,2238688-5):
  if b[p]==0xe8 and va(p)+5+struct.unpack_from('<i',b,p+1)[0]==target:
   x=va(p);print(hex(x));print(dump(x-75,x+8))

