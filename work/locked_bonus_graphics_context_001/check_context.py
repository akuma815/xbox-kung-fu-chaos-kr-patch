"""Frozen-source read-only checker. Default verifies; --build writes only adjacent evidence.json."""
import sys,json,struct,hashlib,re
from pathlib import Path
import capstone
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
inputs={}
def read(p):
 b=(R/p).read_bytes();inputs[p]={'size':len(b),'sha256':sha(b)};return b
b=read('extracted/disc/default.xbe')
assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
 raise ValueError(hex(v))
def va(o):
 for s in ss:
  if s[3]<=o<s[3]+s[4]:return s[1]+o-s[3]
def reg(v,n):
 p=off(v);raw=b[p:p+n];return {'va':hex(v),'file_offset':p,'size':n,'raw_hex':raw.hex(),'sha256':sha(raw)}
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def dis(a,z):
 raw=b[off(a):off(z)];ii=list(md.disasm(raw,a));assert sum(i.size for i in ii)==len(raw),(hex(a),hex(z))
 return {**reg(a,z-a),'instructions':[{'va':hex(i.address),'bytes':i.bytes.hex(),'mnemonic':i.mnemonic,'operands':i.op_str} for i in ii]}
ctx=json.loads(read('work/hud_graphics_consumer_context_001/context.json'))
names=['fe_locked','hud_bonus','hud_3_extra_lives','hud_4_extra_lives','hud_5_extra_lives']
txd=read('extracted/jam/global_en/global_en.txd')
assets=[]
for name in names:
 a=next(a for a in ctx['assets'] if a['review']['name']==name);t=a['texture'];raw=txd[t['struct_offset']:t['struct_offset']+t['struct_size']];assert sha(raw)==t['struct_sha256'];assets.append(a)
regions=[('cursor_usage_parser',0x13c390,0x13c3ef),('construction',0x13c3f0,0x13ca33),('draw_entry_and_lock_branches',0x13ca40,0x13cd3b),('lock_predicate',0x13b7f0,0x13b80d),('lock_attribute_parser_branches',0x149c2f,0x149cc9),('selectability_predicate',0x14b1e0,0x14b1fd),('alpha_draw',0x15d1f0,0x15d25d),('sprite_factory',0x387c0,0x3890a),('sprite_bind',0x38950,0x38a63),('sprite_draw_entry',0x38a70,0x38afd),('texture_lookup',0x19e7f0,0x19e87e)]
evidence={n:dis(a,z) for n,a,z in regions}
strings=[]
for v in [0x2ee710,0x2ee750,0x2ee734,0x2ee71c,0x2ebc4c,0x2ebc44]:
 p=off(v);s=b[p:b.index(0,p)];strings.append({'text':s.decode(),**reg(v,len(s)+1)})
# One bounded dynamic-name probe: original-XBE printable runs only; no filesystem rescan.
candidates=[]
for m in re.finditer(rb'[ -~]{4,}',b):
 s=m.group().decode()
 if ('hud_' in s and ('%' in s or 'extra' in s or 'bonus' in s)) or s in ('bonus','_extra_lives','hud_'):
  candidates.append({'text':s,'file_offset':m.start(),'va':hex(va(m.start()) or 0),'raw_hex':m.group().hex()})
exact={n:[m.start() for m in re.finditer(re.escape(n.encode()+b'\0'),b)] for n in names}
data={'schema':1,'inputs':inputs,'assets':assets,'evidence':evidence,'strings':strings,'sprite_vtable':reg(0x3098d0,20),'bonus_probe':{'scope':'Original XBE printable ASCII runs >=4 bytes; literal HUD formats/bonus/extra and exact fragments only. Does not exclude concatenation, aliases, resource-driven strings, hashes, or other files.','candidates':candidates,'exact_nul_name_offsets':exact}}
raw=(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode()
if '--build' in sys.argv:(O/'evidence.json').write_bytes(raw);print('Built',sha(raw))
else:assert (O/'evidence.json').read_bytes()==raw;print('PASS: source identities, five native texture hashes, source-byte regions, lock branches and bounded bonus probe reproduce exactly.')
