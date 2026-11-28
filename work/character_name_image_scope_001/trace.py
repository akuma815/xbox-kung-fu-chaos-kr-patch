import pathlib,struct,json,capstone,re
R=pathlib.Path('.');O=R/'work/character_name_image_scope_001';b=(R/'extracted/disc/default.xbe').read_bytes();u=lambda o:struct.unpack_from('<I',b,o)[0];ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def va(o):
 for s in ss:
  if s[3]<=o<s[3]+s[4]:return s[1]+o-s[3]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
rows=[]
for name in ['bio_name_%s','dojo_deleted_scene_%s','ninja_sign','%s_sign','multipayoff','bio_anims']:
 p=b.find(name.encode()+b'\0');refs=[]
 if p<0:continue
 for m in re.finditer(re.escape(struct.pack('<I',va(p))),b):
  q=m.start();start=max(0,q-100);refs.append({'offset':q,'va':hex(va(q)),'hex':b[start:q+240].hex(),'disasm':[f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(b[start:q+240],va(start))]})
 rows.append({'name':name,'offset':p,'va':hex(va(p)),'refs':refs})
(O/'xrefs_initial.json').write_text(json.dumps(rows,indent=2))
print(json.dumps(rows,indent=2))
