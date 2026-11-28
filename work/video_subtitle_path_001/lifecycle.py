from trace import *
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);md.skipdata=True
ins=list(md.disasm(b[off(0x14b000):off(0x150000)],0x14b000))
for j,i in enumerate(ins):
 if i.mnemonic=='call' and '+ 0x28]' in i.op_str:
  print('\nCALL28');print('\n'.join(f'{x.address:x} {x.mnemonic} {x.op_str}' for x in ins[max(0,j-7):j+10]))
