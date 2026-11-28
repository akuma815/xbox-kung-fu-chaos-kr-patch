from pathlib import Path
import struct,capstone,hashlib,json,sys
R=Path(__file__).resolve().parents[2];D=Path(__file__).resolve().parent
b=(R/'extracted/disc/default.xbe').read_bytes();u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 s=next(s for s in ss if s[1]<=v<s[1]+s[4]);return s[3]+v-s[1]
def va(o):
 s=next(s for s in ss if s[3]<=o<s[3]+s[4]);return s[1]+o-s[3]
def refs(v):
 needle=struct.pack('<I',v);return [va(i) for i in range(len(b)-3) if b[i:i+4]==needle]
def das(a,z):
 for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(b[off(a):off(a)+z-a],a):print(f'{i.address:08x} {i.mnemonic} {i.op_str}')
if __name__=='__main__':
 if len(sys.argv)>2:das(int(sys.argv[1],16),int(sys.argv[2],16))
 else:
  for s in [b'VIDEO\0',b'SUBTITLE\0',b'STYLE_HUD_SUBTITLE\0',b'STYLE_SUBTITLE\0',b'%s%s_%s.wmv\0',b'charactervolume\0',b'countdownscreen\0']:
   o=b.find(s);v=va(o);print(s,hex(o),hex(v),[hex(r) for r in refs(v)])
