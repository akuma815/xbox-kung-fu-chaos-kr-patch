from pathlib import Path
import struct,re,hashlib,json,sys
import capstone
ROOT=Path(__file__).resolve().parents[2]
b=(ROOT/'extracted/disc/default.xbe').read_bytes()
base=struct.unpack_from('<I',b,0x104)[0]; n,t=struct.unpack_from('<II',b,0x11c)
secs=[struct.unpack_from('<5I',b,t-base+i*56)[1:] for i in range(n)]
def va(o): return next(a+o-f for a,s,f,z in secs if f<=o<f+z)
def off(v): return next(f+v-a for a,s,f,z in secs if a<=v<a+min(s,z))
def hits(x): return [m.start() for m in re.finditer(re.escape(x),b)]
def dis(a,z):
 d=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
 return '\n'.join(f'{i.address:08x} {i.bytes.hex():24} {i.mnemonic} {i.op_str}' for i in d.disasm(b[off(a):off(z)],a))
if __name__=='__main__':
 if sys.argv[1]=='strings':
  for m in re.finditer(rb'[ -~]{5,}',b):
   if re.search(sys.argv[2],m.group().decode(),re.I):
    o=m.start();v=va(o); print(hex(o),hex(v),m.group().decode(), 'refs', [hex(va(x)) for x in hits(struct.pack('<I',v))])
 elif sys.argv[1]=='dis': print(dis(int(sys.argv[2],16),int(sys.argv[3],16)))
 elif sys.argv[1]=='refs': print([hex(va(x)) for x in hits(struct.pack('<I',int(sys.argv[2],16)))])
