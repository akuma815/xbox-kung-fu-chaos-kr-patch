from pathlib import Path
import struct,capstone,hashlib,re,json,sys
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=R/'work/remaining_frontend_context_001/warning_trace'; b=(R/'extracted/disc/default.xbe').read_bytes()
u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 s=next(s for s in ss if s[1]<=v<s[1]+s[4]);return s[3]+v-s[1]
def va(o):
 s=next(s for s in ss if s[3]<=o<s[3]+s[4]);return s[1]+o-s[3]
def refs(v):
 ans=[]; p=0
 while (p:=b.find(struct.pack('<I',v),p))>=0:
  try:ans.append(hex(va(p)))
  except StopIteration:pass
  p+=1
 return ans
def dis(a,z):
 for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(b[off(a):off(a)+z-a],a): print(hex(i.address),i.mnemonic,i.op_str)
if __name__=='__main__':
 if sys.argv[1]=='find':
  for m in re.finditer(rb'[ -~]{5,}',b):
   if any(t.lower().encode() in m[0].lower() for t in sys.argv[2:]):
    try: print(hex(va(m.start())),m[0].decode(),refs(va(m.start())))
    except StopIteration:pass
 elif sys.argv[1]=='refs':
  for v in sys.argv[2:]:print(v,refs(int(v,16)))
 else:dis(int(sys.argv[1],16),int(sys.argv[2],16))
