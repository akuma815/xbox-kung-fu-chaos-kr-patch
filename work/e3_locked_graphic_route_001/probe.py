import re,struct,json,hashlib,capstone
from pathlib import Path
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); W=R/'work/e3_locked_graphic_route_001';b=(R/'extracted/disc/default.xbe').read_bytes();H=lambda b:hashlib.sha256(b).hexdigest()
u=lambda o:struct.unpack_from('<I',b,o)[0];ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def va(o):
 for s in ss:
  if s[3]<=o<s[3]+s[4]:return s[1]+o-s[3]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
strings=[]
for m in re.finditer(rb'[ -~]{4,}',b):
 s=m.group().decode()
 if any(x in s.lower() for x in ['lock_demo','e3','fe_level','locked','level_%','%s_lock']):
  a=va(m.start());refs=[hex(va(t.start())) for t in re.finditer(re.escape(struct.pack('<I',a)),b)] if a else []
  strings.append({'s':s,'offset':m.start(),'va':hex(a) if a else None,'refs':refs})
(W/'candidate_strings.json').write_text(json.dumps(strings,indent=2));print(json.dumps(strings,indent=2))
