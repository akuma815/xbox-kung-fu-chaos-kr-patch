import struct,json,hashlib,capstone
from pathlib import Path
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=R/'work/graphics_text_consumer_routes_001';b=(R/'extracted/disc/default.xbe').read_bytes();assert hashlib.sha256(b).hexdigest()=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda o:struct.unpack_from('<I',b,o)[0]; ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def va(o):
 for s in ss:
  if s[3]<=o<s[3]+s[4]:return s[1]+o-s[3]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);out=[]
