import json,struct,hashlib,re,sys
from pathlib import Path
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2];W=Path(__file__).parent
exec((R/'work/graphics_text_consumer_routes_001/base.py').read_text())
H=lambda x:hashlib.sha256(x).hexdigest()
def save(n,x):(W/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def load(p):return json.loads((R/p).read_text(encoding='utf8'))
p=load('build/poc_integrated_1010_012/expected_writes.json');m=load('build/poc_integrated_1010_012/manifest.json');s=load('work/analysis/text_population_survey_001.json')
src=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso';cur=R/'build/poc_integrated_1010_012'/m['artifact'];assert cur.stat().st_size==3482644480;assert m['sha256']=='dd057f72c341a6f55a7c6aaffb0d0164eb2789caf004d1a165ddcff167b6d4d4'
def read(f,o,z):f.seek(o);x=f.read(z);assert len(x)==z;return x
bindings=[];data={}
with src.open('rb') as f,cur.open('rb') as cf:
 xe=p['expected_filesystem']['default.xbe']; xb=read(f,xe['offset'],xe['size']);cb=read(cf,xe['offset'],xe['size']);assert xb==b
 bindings.append(dict(name='default.xbe',**xe,source_sha256=H(xb),current012_sha256=H(cb),identical=xb==cb))
 for c in s['containers']:
  wanted={'island_common.group':['island_common.txd'],'island.level':['isl_entity.txt','isl_scene.dff'],'global_common.group':['levels.txt']}.get(c['container'],[])
  for mm in c['members']:
   if mm['name'] not in wanted:continue
   o=c['iso_offset']+mm['offset'];z=mm['size'];x=read(f,o,z);y=read(cf,o,z);assert x==y
   bindings.append(dict(container=c['container'],member=mm['name'],iso_offset=o,size=z,source_sha256=H(x),current012_sha256=H(y),identical=True));data[mm['name']]=x
 row=next(x for x in load('work/remaining_scene_text_scope_001/assets.json') if x['identity']['name']=='isl_theend');t=row['identity'];n=data['island_common.txd'][t['struct_offset']:t['struct_offset']+t['struct_size']];assert H(n)==t['struct_sha256'];save('native_binding.json',dict(source_identity=t,source_asset=row['source_asset'],current012_identical=True,mips=row['mips_fresh']))
ranges=[(0x17330,0x17d90,'end_object_full_class'),(0x68890,0x68af1,'island_constructor_and_sequence_names'),(0x68b10,0x698cd,'island_lifecycle'),(0x72683,0x726bc,'island_selection'),(0x1e100,0x1e253,'manager_register_and_retire'),(0x19e7f0,0x19e87e,'resident_texture_lookup'),(0x1efeb0,0x1efef2,'resident_dictionary_iteration'),(0x11000,0x1101a,'visibility_accessors'),(0x886e0,0x88750,'distance_query'),(0x44750,0x44751,'noop'),(0x3f910,0x3f926,'class_and_sort_indices'),(0x1e260,0x1e325,'manager_queue_visible_objects'),(0x73120,0x73808,'inherited_controller_update')]
ev=[];lines=[]
for lo,hi,label in ranges:
 x=xb[off(lo):off(hi)];y=cb[off(lo):off(hi)];assert x==y
 ins=[dict(va=hex(i.address),file_offset=off(i.address),size=i.size,bytes=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in md.disasm(x,lo)]
 ev.append(dict(label=label,start_va=hex(lo),end_va_exclusive=hex(hi),file_offset=off(lo),size=len(x),source_sha256=H(x),current012_sha256=H(y),identical=True,instructions=ins))
 lines+=['\n## '+label]+[i['va']+' '+i['mnemonic']+' '+i['operands'] for i in ins]
(W/'disassembly.txt').write_text('\n'.join(lines),encoding='utf8');save('disassembly.json',ev)
vt=[]
for v,z in [(0x30a434,40),(0x305430,112),(0x30a45c,11)]:
 x=xb[off(v):off(v)+z];assert x==cb[off(v):off(v)+z];vt.append(dict(va=hex(v),file_offset=off(v),size=z,sha256=H(x),hex=x.hex(),current012_identical=True))
save('vtable_and_name.json',vt);save('source_current012_bindings.json',bindings)
text=data['levels.txt'].decode('latin1');hits=[dict(offset=h.start(),snippet=text[max(0,h.start()-150):h.start()+1000]) for h in re.finditer(r'(?i)island',text)];save('level_config_snippets.json',hits)
ent=data['isl_entity.txt'];hits2=[dict(term=q.decode(),offset=h.start(),snippet=ent[max(0,h.start()-100):h.start()+150].decode('latin1')) for q in [b'isl_theend',b'TheEnd',b'THE END',b'theend'] for h in re.finditer(re.escape(q),ent)];save('bounded_entity_search.json',dict(terms=['isl_theend','TheEnd','THE END','theend'],hits=hits2,member_sha256=H(ent),limit='Exact spelling search in the actual island entity member only; no absence proof for aliases or generic effects.'))
pins={q:H((R/q).read_bytes()) for q in ['work/remaining_scene_text_scope_001/REPORT.md','work/remaining_scene_text_scope_001/assets.json','work/graphics_text_consumer_routes_001/REPORT.md','work/graphics_text_consumer_routes_001/disassembly_evidence.json','work/analysis/text_population_survey_001.json','build/poc_integrated_1010_012/manifest.json','build/poc_integrated_1010_012/expected_writes.json']};save('input_pins.json',pins)
save('baseline.json',dict(original_iso_sha256_recorded=p['source_sha256'],current012_iso_sha256_recorded=m['sha256'],current012_size_fresh=cur.stat().st_size,whole_iso_rehashed=False,relevant_extents_freshly_read=True,runtime='NOT_RUN'))
print(json.dumps(bindings,indent=2));print(json.dumps(hits,indent=2)[:12000])

