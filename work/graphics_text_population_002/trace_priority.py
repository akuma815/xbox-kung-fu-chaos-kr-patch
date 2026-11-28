import struct,json,hashlib,capstone
from pathlib import Path
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=R/'work/graphics_text_population_002';b=(R/'extracted/disc/default.xbe').read_bytes();assert hashlib.sha256(b).hexdigest()=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda o:struct.unpack_from('<I',b,o)[0]; ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def va(o):
 for s in ss:
  if s[3]<=o<s[3]+s[4]:return s[1]+o-s[3]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);out=[]
for name in ['hud_good','hud_kill','hud_super_kill','hud_amazing_kill','hud_ko','hud_wrong_button','hud_spin_attack','load_error','load_back']:
 pos=b.find(name.encode()+b'\0')
 if pos<0:out.append(dict(name=name,status='no exact NUL name'));continue
 v=va(pos);needle=struct.pack('<I',v);refs=[];p=0
 while (p:=b.find(needle,p))>=0:
  rec=dict(file_offset=p,va=hex(va(p)))
  if b[p-1]==0x68:
   rec['instructions_from_push']=[f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(b[p-1:p+120],va(p-1))]
  else:rec['context_hex']=b[max(0,p-16):p+32].hex()
  refs.append(rec);p+=1
 out.append(dict(name=name,string_offset=pos,string_va=hex(v),refs=refs))
(O/'priority_xbe_references.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps(out,indent=2))

