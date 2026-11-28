from classify import *
dump(0x2518f0,0x251aba)
# validated DSOUND code region whole linear decode, identify references to object+3c/40
for i in md.disasm(b[off(0x24e580):off(0x258e00)],0x24e580):
 if ('0x3c]' in i.op_str or '0x40]' in i.op_str) and i.mnemonic in ('mov','lea','push'):print('FIELD',hex(i.address),i.mnemonic,i.op_str)
print('INDEX',(0x265984-0x259408)//32,(0x265984-0x259408)%32)
