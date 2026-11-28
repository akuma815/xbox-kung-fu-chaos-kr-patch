from pathlib import Path
import struct,capstone
R=Path.cwd(); b=(R/'extracted/disc/default.xbe').read_bytes(); md=capstone.Cs(3,4)
u=lambda p:struct.unpack_from('<I',b,p)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def va(p):
 for s in ss:
  if s[3]<=p<s[3]+s[4]:return p-s[3]+s[1]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return v-s[1]+s[3]
def refs(n):
 p=0
 while (p:=b.find(n,p))>=0:
  if va(p):yield va(p)
  p+=1
def dis(a,z):
 for i in md.disasm(b[off(a):off(z)],a):print(f'{i.address:08x} {i.mnemonic} {i.op_str}')
if __name__=='__main__':
 for name in [b'AdventureMFScriptTwo',b'KungFuMFScriptOne',b'BigEndDSScriptThree',b'WarehouseScriptNewOne',b'UseLongEnergyBar',b'variety.txt',b'IDS_INSTRUCT_VAR_CHIKI_3']:
  for v in refs(name):print(name,hex(v),[hex(x) for x in refs(struct.pack('<I',v))])
