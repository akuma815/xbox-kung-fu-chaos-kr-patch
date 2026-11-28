from classify import *
for q in range(off(0x24e580),off(0x259000)):
 t=u(q)
 if 0x259000<=t<0x26ba00:print(hex(va(q)),hex(t))
dump(0x251420,0x251510)
dump(0x251a30,0x251b00)
for a in range(0x25d000,0x25e000,0x100):print(hex(a),b[off(a):off(a)+64].hex())
