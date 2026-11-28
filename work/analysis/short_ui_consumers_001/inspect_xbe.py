from pathlib import Path
import struct,re,capstone,hashlib,json
ROOT=Path(__file__).resolve().parents[3]
b=(ROOT/'extracted/disc/default.xbe').read_bytes()
assert hashlib.sha256(b).hexdigest()=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v,n=1):
 hits=[s for s in ss if s[1]<=v and v+n<=s[1]+s[4]];assert len(hits)==1
 s=hits[0];return s[3]+v-s[1]
def va(o):
 s=next(s for s in ss if s[3]<=o<s[3]+s[4]);return s[1]+o-s[3]
def blob(v,n):return b[off(v,n):off(v,n)+n]
def dw(v):return u(off(v,4))
def string(v):
 o=off(v);return b[o:b.index(b'\0',o)].decode('ascii','replace')
def refs(v):return [va(m.start()) for m in re.finditer(re.escape(struct.pack('<I',v)),b)]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);md.detail=True
def dis(a,z):
 ds=list(md.disasm(blob(a,z-a),a));p=a
 for i in ds:
  assert p==i.address;p+=i.size
 assert p==z,(hex(p),hex(z))
 return ds
def show(a,z):
 for i in dis(a,z):
  note=[]
  for o in i.operands:
   if o.type==capstone.x86.X86_OP_IMM and 0x2e0000<=o.imm<0x360000:
    try:
     s=string(o.imm)
     if s and len(s)<100 and all(31<ord(c)<127 for c in s):note.append(s)
    except:pass
  print(f'{i.address:08x} {i.mnemonic} {i.op_str}'+(' ; '+', '.join(note) if note else ''))
if __name__=='__main__':
 import sys
 show(int(sys.argv[1],0),int(sys.argv[2],0))
