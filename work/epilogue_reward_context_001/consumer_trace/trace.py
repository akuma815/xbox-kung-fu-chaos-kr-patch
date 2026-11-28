from pathlib import Path
import struct,capstone,sys
ROOT=Path.cwd(); b=(ROOT/'extracted/disc/default.xbe').read_bytes()
u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+n*56) for n in range(u(0x11c))]
def off(v):
 s=next(s for s in ss if s[1]<=v<s[1]+s[4]);return s[3]+v-s[1]
def va(o):
 s=next(s for s in ss if s[3]<=o<s[3]+s[4]);return s[1]+o-s[3]
def refs(v):
 n=struct.pack('<I',v);p=0
 while (p:=b.find(n,p))>=0:
  try: print(hex(va(p)),hex(p))
  except:pass
  p+=1
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def dis(a,z):
 for i in md.disasm(b[off(a):off(z)],a): print(f'{i.address:08x} {i.bytes.hex():24} {i.mnemonic} {i.op_str}')
def cs(v):return b[off(v):b.index(0,off(v))].decode('ascii',errors='replace')
if __name__=='__main__':
 if sys.argv[1]=='dis':dis(int(sys.argv[2],16),int(sys.argv[3],16))
 elif sys.argv[1]=='refs':refs(int(sys.argv[2],16))
