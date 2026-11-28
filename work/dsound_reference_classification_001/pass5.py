from classify import *
for i in md.disasm(b[off(0x24e580):off(0x258e00)],0x24e580):
 if '0x70]' in i.op_str:print('FIELD70',hex(i.address),i.mnemonic,i.op_str)
dump(0x254c32,0x254d50)
dump(0x2550c0,0x255200)
dump(0x24e65a,0x24e6b0)
