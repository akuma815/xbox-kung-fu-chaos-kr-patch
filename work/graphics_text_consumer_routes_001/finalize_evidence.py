from pathlib import Path
import hashlib,json,struct,functools
exec(Path('work/graphics_text_consumer_routes_001/base.py').read_text())
H=lambda data:hashlib.sha256(data).hexdigest()
assert H((O/'text_instructions.json').read_bytes())=='432b8edc9576485465d0d6a47ff29f7f76a98ec7c367e81a78b0d27a717a827a'
ranges=[(0x17340,0x17803,'end_constructor'),(0x178b0,0x17d65,'end_conditional_render'),(0x17330,0x17338,'end_retire_flag'),(0x19e7f0,0x19e87e,'resident_texture_lookup'),(0x1efeb0,0x1efef2,'texture_dictionary_iteration'),(0x72683,0x726bc,'island_type_selection'),(0x689b0,0x68af4,'island_constructor'),(0x68bb0,0x693e0,'island_initialization'),(0x693e0,0x69817,'island_update_draw_methods'),(0x1e100,0x1e159,'render_object_registration'),(0x71954,0x719d0,'sky_spec_parser_fields'),(0x71fb0,0x72046,'level_cube_load'),(0xc6270,0xc62e0,'cube_slot_loads'),(0xc5e50,0xc5ead,'cube_resource_lookup'),(0x194a20,0x194a52,'resource_name_hash'),(0x194a60,0x194add,'first_matching_resource'),(0x176471,0x17649e,'registry_list_init'),(0x175183,0x17523b,'register_loaded_container'),(0x181ff0,0x182033,'append_container_to_tail'),(0x1944f0,0x1945f9,'queue_group_variants'),(0x14880f,0x148834,'queue_global_group'),(0x1947a0,0x194914,'resource_type_conversion'),(0xc62e0,0xc638f,'cube_resource_release')]
dis=[]
for lo,hi,label in ranges:
 raw=b[off(lo):off(hi)];dis.append(dict(label=label,start_va=hex(lo),end_va=hex(hi),file_offset=off(lo),raw_sha256=H(raw),raw_hex=raw.hex(),instructions=[dict(va=hex(i.address),size=i.size,bytes=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in md.disasm(raw,lo)]))
paths=['extracted/disc/default.xbe','work/analysis/text_population_survey_001.json','work/graphics_text_population_002/assets.json','work/graphics_text_population_005/sky_config_consumers.json','work/graphics_text_consumer_routes_001/base.py','work/graphics_text_consumer_routes_001/probe.py','work/graphics_text_consumer_routes_001/text_instructions.json']
pins=[dict(path=p,sha256=H((R/p).read_bytes()),size=(R/p).stat().st_size) for p in paths]
sur=json.loads((R/paths[1]).read_text(encoding='utf8'));assets=json.loads((R/paths[2]).read_text(encoding='utf8'));namehash=lambda name:functools.reduce(lambda v,c:(v*129+(c if c<128 else c-256))&0xffffffff,name.encode('ascii'),0)
allmembers=[dict(container=c['container'],**m) for c in sur['containers'] for m in c['members']];target=namehash('sky_cubemap.dds');matches=[m for m in allmembers if m['raw_fields'][0]==target or namehash(m['name'])==target];mismatches=[dict(container=m['container'],name=m['name'],stored=m['raw_fields'][0],calculated=namehash(m['name'])) for m in allmembers if m['raw_fields'][0]!=namehash(m['name'])]
sourcekeys=[x for x in assets if (x['member']=='sky_cubemap.dds' or x['container']=='island_common.group' and x['extension']=='.txd')];bindings=[]
with next((R/'original').glob('*.iso')).open('rb') as f:
 for x in sourcekeys:
  f.seek(x['iso_offset']);raw=f.read(x['size']);assert H(raw)==x['sha256'];bindings.append(dict(x,source_rehash_equal=True))
configs=json.loads((R/paths[3]).read_text(encoding='utf8'));assert len(configs)==19
for x in configs:x['static_resource_candidates']=matches;x['runtime_selected_identity']='unobserved';x['condition']='namespace 0 container resident in searched registry; no aliases/hash collision in inventoried members'
coverage=dict(container_count=len(sur['containers']),member_count=len(allmembers),hash=hex(target),exact_name_count=sum(m['name']=='sky_cubemap.dds' for m in allmembers),stored_or_calculated_hash_matches=matches,name_hash_mismatches=mismatches)
# Raw displacement scan is bounded supporting evidence, not a proof about all aliases/dataflow.
refs=[];start=ss[0][3];end=start+ss[0][4];p=start
while (p:=b.find(struct.pack('<I',0x368),p,end))>=0:refs.append(dict(file_offset=p,va=hex(va(p)),context_hex=b[p-3:p+18].hex()));p+=1
for name,data in [('source_pins.json',pins),('source_bindings.json',bindings),('disassembly_evidence.json',dis),('sky_resolution_inventory.json',coverage),('sky_route_instances.json',configs),('island_owner_displacement_candidates.json',refs)]:
 dest=O/name
 if dest.exists():raise FileExistsError(dest)
 dest.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print('source members',len(allmembers),'hash mismatches',len(mismatches),'sky matches',len(matches),'disassembly slices',len(dis),'bindings',len(bindings))
