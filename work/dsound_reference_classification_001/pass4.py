from classify import *
for t in [0x251986,0x251424]:
 print('REF',hex(t),[(hex(va(q))) for q in range(len(b)-3) if u(q)==t])
 for q in range(off(0x24e580),off(0x258e00)-5):
  if b[q]==0xe8 and va(q)+5+struct.unpack_from('<i',b,q+1)[0]==t: print('CALL',hex(va(q)));dump(va(q)-40,va(q)+90)
dump(0x254b90,0x254c40)
dump(0x255020,0x2550d0)
