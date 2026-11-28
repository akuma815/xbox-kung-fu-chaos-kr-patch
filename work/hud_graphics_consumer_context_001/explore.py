from inspect_source import *
md.skipdata=True
code=list(md.disasm(b[4096:4096+2234592],0x11000))
for i in code:
 if ('0x35d' in i.op_str or (i.mnemonic=='call' and i.op_str in ['0x131170','0x1d1000','0x1d1040'])):print(hex(i.address),i.mnemonic,i.op_str)
print(dump(0x1d0f20,0x1d1000))
