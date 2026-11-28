from pathlib import Path
import struct,json,hashlib,capstone
W=Path(__file__).resolve().parent;R=W.parents[2]
b=(R/'extracted/disc/default.xbe').read_bytes(); u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
 raise ValueError(hex(v))
def va(p):
 for s in ss:
  if s[3]<=p<s[3]+s[4]:return s[1]+p-s[3]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);md.detail=True
def dump(a,z):return '\n'.join(f'{i.address:08x} {i.bytes.hex()} {i.mnemonic} {i.op_str}' for i in md.disasm(b[off(a):off(z)],a))
x=json.loads((R/'work/lifeup_branch_design_001/evidence.json').read_text())
refs=x['raw_c08_pattern']; out=[]
for r in refs:
 a=int(r['va'],16) if r['va'] else 0
 if a and any(s[0]&4 and s[1]<=a<s[1]+s[4] for s in ss):out.append(dump(a-3,a+100))
(W/'c08_context.txt').write_text('\n\n'.join(out))
(W/'constructor.txt').write_text(dump(0x131000,0x131164)+'\n\n'+dump(0x387c0,0x38947))
print('c08 references',len(refs));print('vtable', [hex(u(off(0x3098d0)+i*4)) for i in range(8)])
print((W/'c08_context.txt').read_text())
