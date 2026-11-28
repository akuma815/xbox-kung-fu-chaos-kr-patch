import sys,json,hashlib,struct,capstone
from pathlib import Path
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
b=(R/'extracted/disc/default.xbe').read_bytes(); H=lambda b:hashlib.sha256(b).hexdigest()
assert H(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
 raise ValueError(hex(v))
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def dis(a,z):
 for i in md.disasm(b[off(a):off(a)+z-a],a):print(f'{i.address:08x} {i.mnemonic} {i.op_str}')
if __name__=='__main__':
 for a,z in zip(sys.argv[1::2],sys.argv[2::2]):dis(int(a,16),int(z,16))
