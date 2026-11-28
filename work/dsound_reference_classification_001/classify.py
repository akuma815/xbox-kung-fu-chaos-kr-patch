from pathlib import Path
import struct,capstone,hashlib,json
W=Path(__file__).parent;R=W.parents[1];b=(R/'extracted/disc/default.xbe').read_bytes()
u=lambda q:struct.unpack_from('<I',b,q)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
 raise ValueError(hex(v))
def va(q):
 for s in ss:
  if s[3]<=q<s[3]+s[4]:return s[1]+q-s[3]
 return q+0x10000
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);md.detail=True
def dump(a,z):
 print('DUMP',hex(a),hex(z))
 for i in md.disasm(b[off(a):off(z)],a):print(hex(i.address),i.bytes.hex(),i.mnemonic,i.op_str)
if __name__=='__main__':
 for s in ss: print('SECTION',b[s[5]-u(0x104):s[5]-u(0x104)+25].split(b'\0')[0],list(map(hex,s[:5])))
 print('DSOUND TARGET REFS')
 for q in range(len(b)-3):
  t=u(q)
  if 0x260000<=t<0x26c26c and 0x24e580<=va(q)<0x260000:print(hex(va(q)),hex(t))
 for a in range(0x260004,0x26c244,0x400):print(hex(a),b[off(a):off(a)+64].hex())
