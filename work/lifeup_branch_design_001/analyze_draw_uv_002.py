"""Additive file-only draw/UV audit; writes only beside this script."""
from pathlib import Path
import json,struct,hashlib,capstone,sys
W=Path(__file__).resolve().parent;R=W.parents[1];H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads((R/p).read_text('utf8'))
b=(R/'extracted/disc/default.xbe').read_bytes();assert H(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
 raise ValueError(hex(v))
def va(p):
 for s in ss:
  if s[3]<=p<s[3]+s[4]:return s[1]+p-s[3]
 return None
base=J('work/remaining_translation_inventory_001/baseline_proof.json')['009'];e=next(x for x in J('work/remaining_text_population_001/disc_scope.json') if x['path']=='default.xbe')
with (R/base['iso']).open('rb') as f:f.seek(e['offset']);cur=f.read(e['size'])
assert H(cur)=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce'
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
ranges=[('draw',0x131200,0x131344),('actor_draw_call',0xb26de,0xb26ec),('selector_all7',0x131170,0x1311f7),('lifeup_inline',0x198ad0,0x198be5),('life_loss_donkey',0x198500,0x198846),('superkill',0x198850,0x198acf),('borrowed_setters',0x14e30,0x14e4a),('uv_setter',0x14e50,0x14f1a),('age_and_expiry',0xb1164,0xb1186),('config_descriptor',0xfc762,0xfc782),('config_owner',0xfbde0,0xfbeb0)]
code=[]
for name,a,z in ranges:
 raw=b[off(a):off(z)];ii=list(md.disasm(raw,a));assert sum(i.size for i in ii)==len(raw);assert raw==cur[off(a):off(z)]
 code.append(dict(name=name,va=hex(a),end=hex(z),file_offset=off(a),raw_hex=raw.hex(),sha256=H(raw),current009_equal=True,instructions=[dict(va=hex(i.address),bytes=i.bytes.hex(),text=i.mnemonic+' '+i.op_str) for i in ii]))
def refs(v):
 q=0;out=[];needle=struct.pack('<I',v)
 while (q:=b.find(needle,q))>=0:out.append(dict(file_offset=q,va=hex(va(q)) if va(q) else None));q+=1
 return out
rel=[]
for s in ss:
 if not s[0]&4:continue
 for q in range(s[3],s[3]+s[4]-4):
  if b[q] in (0xe8,0xe9) and va(q)+5+struct.unpack_from('<i',b,q+1)[0]==0x131200:rel.append(hex(va(q)))
data=[]
for label,a,n in [('feedback_table',0x2d8320,84),('sprite_vtable',0x3098d0,32)]:
 raw=b[off(a):off(a)+n];assert raw==cur[off(a):off(a)+n];data.append(dict(label=label,va=hex(a),file_offset=off(a),raw_hex=raw.hex(),sha256=H(raw),current009_equal=True))
result=dict(scope='Additive draw-time UV centralization analysis, no implementation',source_xbe_sha256=H(b),current009_xbe_sha256=H(cur),prior_evidence_sha256=H((W/'evidence.json').read_bytes()),code=code,data=data,draw_raw_rel32_candidates=rel,draw_raw_absolute_candidates=refs(0x131200),rules_slot_raw_absolute_candidates=refs(0x38d9e4),limits=['No complete indirect/bypass producer or renderer proof.','No guarantee UseLongEnergyBar remains stable from activation to draw.','No runtime resource-pointer uniqueness guarantee.','No emitted hooks, native edits or sampler verification.'])
out=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode()
if '--verify' in sys.argv:assert (W/'draw_uv_evidence_002.json').read_bytes()==out
else:(W/'draw_uv_evidence_002.json').write_bytes(out)
print('PASS:11 complete bounded code slices +2 data slices exact source/current009; draw rel32 candidates',rel,'absolute',refs(0x131200));print('evidence SHA256',H(out))
