import json,pathlib,re,hashlib,struct,collections
from scan import P,O,J,H,save,parse,verify,walk,Malformed,Unsupported
sur=J('work/analysis/text_population_survey_001.json');refs=J('work/custom_material_refs_001/material_references.json');exts=J('work/custom_material_refs_001/extensions.json');tex=J('work/graphics_text_population_002/textures.json');assets=J('work/graphics_text_population_002/assets.json')
assert len(tex)==1737
print('asset sample',assets[0])
# Join names only; no resident dictionary selection is implied.
byname=collections.defaultdict(list)
for t in tex:byname[t['name'].lower()].append(dict(t,source_asset=assets[t['asset_index']]))
byref=collections.defaultdict(list)
for r in refs:byref[r['name'].lower()].append(r['reference_id'])
old=J('work/graphics_text_population_003/dff_texture_refs.json')+J('work/graphics_text_population_006/dff_texture_refs.json')
priority=J('work/custom_material_refs_001/coverage.json')['priority_counts']
names=sorted(set(byref)|set(priority)|{x['name'].lower() for x in old})
cat=[{'id':'cmr001:texture:'+n,'lookup_name_ascii_casefold':n,'custom_reference_ids':byref[n],'indexed_source_texture_name_matches':byname[n],'previous_selected_standard_references':[x for x in old if x['name'].lower()==n],'interpretation':'Name match only; physical texture selection depends on resident dictionaries and first-match lookup; no reachability or substitution authorization.'} for n in names]
save('derived_name_catalog.json',cat)
# Preserve exact relevant entity blocks, not unrestricted ASCII occurrence searching.
models={'isl_ent_spa_nc0_lotion','sta_ent_testcube','sta_scene'};blocks=[];text_members=[]
with (P/sur['source']['path']).open('rb') as f:
 for c in sur['containers']:
  if c['container'] not in {'island.level','stadium.level'}:continue
  for m in c['members']:
   if not m['name'].endswith('.txt'):continue
   f.seek(m['iso_offset']);b=f.read(m['size']);text_members.append(dict(container=c['container'],**m,sha256=H(b)))
   for match in re.finditer(rb'\t(C\w+) ([^\r\n]+)\s*\{',b):
    start=match.start();q=b.index(b'{',start)+1;depth=1
    while depth and q<len(b):depth+=(b[q]==123)-(b[q]==125);q+=1
    if depth:raise ValueError('unbalanced entity')
    block=b[start:q];ds=[x.decode('ascii') for x in re.findall(rb'\bDff\s*\(\s*([^\s)]+)\s*\)',block)]
    if not models.intersection(ds) and match.group(2) not in {b'ent_spa_nc0',b'SCENE'}:continue
    blocks.append({'container':c['container'],'member':m['name'],'member_index':m['index'],'member_sha256':H(b),'member_iso_offset':m['iso_offset'],'offset':start,'end':q,'class':match.group(1).decode(),'name':match.group(2).decode(),'dff_values':ds,'text':block.decode('ascii')})
 entry=next(x for x in J('work/analysis/disc_inventory.json')['entries'] if x['path']=='levels.txt');f.seek(entry['offset']);levels=f.read(entry['size'])
 assert levels==(P/'extracted/disc/levels.txt').read_bytes()
 levelblocks=[]
 for match in re.finditer(rb'\bLevel\s*\(\s*(island|stadium)\s*\)\s*\{',levels):
  q=levels.index(b'{',match.start())+1;depth=1
  while depth:depth+=(levels[q]==123)-(levels[q]==125);q+=1
  levelblocks.append({'name':match.group(1).decode(),'offset':match.start(),'end':q,'text':levels[match.start():q].decode('ascii')})
save('entity_blocks.json',blocks);save('entity_scan_denominator.json',text_members);save('level_definitions.json',{'source_sha256':H(levels),'source':entry,'blocks':levelblocks})
# Independent validation over emitted original bytes, not a second full-disc DFF sweep.
for e in exts:
 d=bytes.fromhex(e['payload_hex']);assert H(d)==e['payload_sha256'];verify(d,e['texture_slots'])
 span=e['chunk_path'][-1];assert len(d)==span['payload_size'];assert span['end']==span['payload_start']+len(d)
 for field in e['field_spans']:assert 0<=field['start']<=field['end']<=len(d)
 assert e['field_spans'][0]['start']==0 and e['field_spans'][-1]['end']==len(d)
 assert all(a['end']==b['start'] for a,b in zip(e['field_spans'],e['field_spans'][1:]))
# Known crate field evidence is independently preserved and exactly joined.
known=J('work/crate_texture_consumer_001/material_extensions.json')
for k in known:
 e=next(x for x in exts if x['member']==k['member'] and x['container']=='dinosaur.level' and x['chunk_path'][-1]['offset']==k['chunk_path'][-1]['offset'])
 assert k['extension_hex']==e['payload_hex'] and k['member_sha256']==e['sha256']
 assert [(s['name'],s['member_name_offset']) for s in k['texture_slots']]==[(s['name'],s['name_member_offset']) for s in e['texture_slots']]
# Controlled boundary fixtures for walker: valid, truncated, overrun, wrong ancestry.
def chunk(t,d):return struct.pack('<III',t,len(d),0x310)+d
v=bytearray(78);v[0]=3;v[14]=1;v[22:25]=b'abc'
base=chunk(7,chunk(3,chunk(0x31e4b03,bytes(v))));tests=[]
for name,b,expect in [('valid_material',base,'processed'),('header_truncated',base[:11],'malformed'),('payload_overrun',base[:-1],'malformed'),('unknown_ancestry',chunk(0x31e4b03,bytes(v)),'unsupported'),('unknown_version',chunk(7,chunk(3,chunk(0x31e4b03,b'\4\0'))),'unsupported')]:
 ch=[];es=[]
 try:walk(b,0,len(b),[],ch,es);got=es[0]['status']
 except Malformed:got='malformed'
 assert got==expect;tests.append({'case':name,'expected':expect,'actual':got})
# All supported record truncations reject (partial bytes cannot be accepted).
for i in range(len(v)):
 try:parse(bytes(v[:i]));raise AssertionError('accepted truncation')
 except (Malformed,Unsupported):pass
# Max fixed-name width is supported: consumer explicitly adds terminator at +32.
v[22:54]=b'x'*32;version,slots,_=parse(bytes(v));assert slots[0]['name']=='x'*32;verify(bytes(v),slots)
save('independent_verification.json',{'extension_payloads_verified':len(exts),'crate_records_equal_prior':len(known),'walker_tests':tests,'all_single_slot_fixture_truncations_rejected':len(v),'full_32_byte_name_supported':True,'independence_limit':'Separate random-access field arithmetic; same analyst, same executable source evidence. Not runtime.'})
print('entities',[(x['container'],x['class'],x['name'],x['dff_values']) for x in blocks]);print('name catalog',len(cat),'TXD denominator',len(tex))

