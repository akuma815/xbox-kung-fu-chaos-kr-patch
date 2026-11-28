import pathlib,struct,capstone,re,json,hashlib
R=pathlib.Path(__file__).resolve().parents[2];D=pathlib.Path(__file__).parent
b=(R/'extracted/disc/default.xbe').read_bytes();u=lambda o:struct.unpack_from('<I',b,o)[0];ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 s=next(s for s in ss if s[1]<=v<s[1]+s[4]);return s[3]+v-s[1]
def va(o):
 s=next(s for s in ss if s[3]<=o<s[3]+s[4]);return s[1]+o-s[3]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def dis(a,z):
 for i in md.disasm(b[off(a):off(z)],a):
  print(f'{i.address:x}: {i.mnemonic} {i.op_str}')
if __name__=='__main__':
 for m in re.finditer(rb'[ -~]{4,}\x00',b):
  st=m[0][:-1].decode()
  if any(t in st.upper() for t in ['TEAM','RESULT','WINNER']) and len(st)<120:
   try:a=va(m.start())
   except:continue
   refs=[hex(va(x.start())) for x in re.finditer(re.escape(struct.pack('<I',a)),b) if any(s[3]<=x.start()<s[3]+s[4] for s in ss)]
   print(hex(a),st,refs)
