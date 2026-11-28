import json,struct,hashlib,capstone
from pathlib import Path
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=R/'work/hud_graphics_consumer_context_001';b=(R/'extracted/disc/default.xbe').read_bytes(); assert hashlib.sha256(b).hexdigest()=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda o:struct.unpack_from('<I',b,o)[0];ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
 raise ValueError(hex(v))
def va(o):
 for s in ss:
  if s[3]<=o<s[3]+s[4]:return s[1]+o-s[3]
def dw(v):return u(off(v))
def cs(v):
 p=off(v);return b[p:b.index(0,p)].decode('ascii')
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);md.detail=True
ins=[]
for s in ss:
 if s[0]&4:ins += list(md.disasm(b[s[3]:s[3]+s[4]],s[1]))
def dump(a,z):return '\n'.join(f'{i.address:08x} {i.bytes.hex():24} {i.mnemonic} {i.op_str}' for i in md.disasm(b[off(a):off(z)],a))
def refs(v):
 n=struct.pack('<I',v);p=0;r=[]
 while (p:=b.find(n,p))>=0:r.append(va(p));p+=1
 return r
if __name__=='__main__':
 print('sections',ss,'decoded',len(ins))
 print('table refs')
 for v in range(0x35d500,0x35d900,4):
  rr=[x for x in refs(v) if x and x<0x2b0000]
  if rr:print(hex(v),[hex(x) for x in rr])
 print('rating refs')
 for v in range(0x2d8320,0x2d8374,4):
  rr=[x for x in refs(v) if x and x<0x2b0000]
  if rr:print(hex(v),[hex(x) for x in rr])
 print(dump(0x38750,0x38a60))
