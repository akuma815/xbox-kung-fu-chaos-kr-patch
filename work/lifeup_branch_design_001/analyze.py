"""Read-only source/current009 analysis. Writes only this directory; no product output."""
from pathlib import Path
import json,struct,hashlib,capstone,sys
W=Path(__file__).resolve().parent; R=W.parents[1]
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda p:json.loads((R/p).read_text('utf8'))
b=(R/'extracted/disc/default.xbe').read_bytes()
assert H(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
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
p=J('work/life_hud_native_plan_001/plan.json'); base=J('work/remaining_translation_inventory_001/baseline_proof.json')['009']
e=next(x for x in J('work/remaining_text_population_001/disc_scope.json') if x['path']=='default.xbe')
with (R/base['iso']).open('rb') as f:
 f.seek(e['offset']);cur=f.read(e['size'])
 f.seek(base['direct_read_group_offset']);group=f.read(base['direct_read_group_size'])
assert H(cur)==p['current_direct_read']['009']['xbe_sha256']; assert H(group)==base['direct_read_group_sha256']
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
ranges=[('allocate_feedback',0xb02ad,0xb02e3),('release_feedback_call',0xb0587,0xb05a0),('feedback_age',0xb1164,0xb1186),('feedback_draw_call',0xb26de,0xb26ec),('feedback_load',0x131000,0x1310ea),('feedback_release',0x1310f0,0x131164),('feedback_select',0x131170,0x1311f7),('feedback_draw',0x131200,0x131344),('lifeup_effect',0x198ad0,0x198be5),('texture_lookup',0x19e7f0,0x19e87e),('sprite_descriptor_defaults',0x38750,0x387bc),('sprite_uv_setter',0x14e50,0x14f1a),('sprite_constructor',0x387c0,0x3890a),('sprite_destructor',0x38910,0x38947),('sprite_named_binding',0x38950,0x38a66),('sprite_pointer_setters',0x14e30,0x14e4a),('resource_addref',0x2bac90,0x2bacc7),('resource_release',0x2bacd0,0x2bad1d)]
res=J('work/english_texture_residency_001/evidence.json')
for x in res['code']:ranges.append(('residency_'+x['label'],int(x['va'],16),int(x['end'],16)))
code=[]
for label,a,z in ranges:
 raw=b[off(a):off(z)]; ii=list(md.disasm(raw,a)); assert sum(i.size for i in ii)==len(raw),(label,hex(a),hex(z))
 assert cur[off(a):off(z)]==raw,label
 code.append(dict(label=label,va=hex(a),end=hex(z),file_offset=off(a),size=len(raw),sha256=H(raw),raw_hex=raw.hex(),same_current009=True,instructions=[dict(va=hex(i.address),hex=i.bytes.hex(),text=i.mnemonic+' '+i.op_str) for i in ii]))
# Exhaustive byte-pattern denominator, explicitly NOT exhaustive executable reference proof.
targets=[0x131000,0x1310f0,0x131170,0x131200,0x198ad0]
rel={hex(x):[] for x in targets}
for s in ss:
 if not s[0]&4:continue
 for q in range(s[3],s[3]+s[4]-4):
  if b[q] in (0xe8,0xe9):
   t=va(q)+5+struct.unpack_from('<i',b,q+1)[0]
   if t in targets:rel[hex(t)].append(dict(va=hex(va(q)),opcode=hex(b[q]),raw_hex=b[q:q+5].hex()))
def rawrefs(v):
 needle=struct.pack('<I',v); q=0; rr=[]
 while (q:=b.find(needle,q))>=0:
  rr.append(dict(file_offset=q,va=hex(va(q)) if va(q) else None));q+=1
 return rr
textures=J('work/graphics_text_population_002/textures.json')
name='hud_energy_restore'
assert not any(t['name'].upper()==name.upper() for t in textures)
assert name.encode() not in b and name.encode() not in group
result=dict(scope='Design-only; no executable/native/archive/image writes or runtime',source_xbe_sha256=H(b),current009_xbe_sha256=H(cur),current009_iso=base['iso'],current009_iso_hash_inherited_not_rehashed=base['declared_iso_sha256'],current009_group_sha256=H(group),section_map=ss,code=code,raw_rel32_candidates=rel,raw_absolute_candidates={hex(v):rawrefs(v) for v in [0x2d8320,0x2d8344,0x2d8348,0x2d834c,0x2d8374,0x3098d0,0x393730,0x198ad0,0x131000,0x1310f0]},raw_c08_pattern=rawrefs(0xc08),candidate_name=dict(name=name,catalog_count=len(textures),collision=False,limit='1737 catalog records + current009 global group + original XBE; not all possible future resident dictionaries'),limits=['Raw rel32/absolute scans are candidate audits, not complete indirect/reference proofs.','All bounded slices fresh source/current009 equal; no whole-ISO rehash.','No hook placement or runtime evidence; no adopted final Korean wording.'])
result['data']=[]
for label,a,n in [('sprite_vtable',0x3098d0,32),('feedback_table',0x2d8320,84),('lifeup_dispatch_pointer',0x2dbdb4,4)]:
 raw=b[off(a):off(a)+n];assert cur[off(a):off(a)+n]==raw
 result['data'].append(dict(label=label,va=hex(a),file_offset=off(a),raw_hex=raw.hex(),sha256=H(raw),same_current009=True))
out=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode()
if '--verify' in sys.argv:assert (W/'evidence.json').read_bytes()==out
else:
 (W/'evidence.json').write_bytes(out)
 (W/'source_disassembly.txt').write_text('\n\n'.join(c['label']+'\n'+'\n'.join(i['va']+' '+i['hex']+' '+i['text'] for i in c['instructions']) for c in code),'utf8')
print('PASS',len(code),'gap-free slices identical source/current009; candidate-name catalog count',len(textures));print(json.dumps(rel));print('evidence SHA256',H(out))


