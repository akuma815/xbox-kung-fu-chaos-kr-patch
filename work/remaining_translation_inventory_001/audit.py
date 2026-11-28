import pathlib,json,hashlib,struct,collections,re
R=pathlib.Path(__file__).resolve().parents[2];W=pathlib.Path(__file__).parent
H=lambda b:hashlib.sha256(b).hexdigest()
inputs={}
def load(p):
 b=(R/p).read_bytes();inputs[p]=H(b);return json.loads(b)
def out(p,d):(W/p).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
src=load('workspace/text/source/global_en_strings.json');v=load('work/expanded_text_resources_006/verification.json');draft=load('workspace/text/reports/draft_worklist_017.json');di={r['id']:r for r in draft['records']}
held=set(v['unknown_route_retained']+v['untranslated_retained']);unknown=set(v['unknown_route_retained']);selected={r['id'] for r in v['wording_bindings']};assert len(selected)==1010 and len(held)==105 and not(selected&held)
strings=(R/'work/expanded_text_resources_006/strings.inf').read_bytes();inputs['work/expanded_text_resources_006/strings.inf']=H(strings)
proof={};txds={}
for ver in ['008','009']:
 plan=load(f'build/poc_integrated_1010_{ver}/expected_writes.json');man=load(f'build/poc_integrated_1010_{ver}/manifest.json');ap=next(a for a in plan['appends'] if a['writer']=='global_en.group')
 iso=R/f'build/poc_integrated_1010_{ver}'/man['artifact']
 with iso.open('rb') as f:f.seek(ap['offset']);group=f.read(ap['size'])
 assert H(group)==ap['sha256'];txd=(R/f'work/integrated_development_image_{ver}/global_en.txd').read_bytes();assert txd in group and strings in group;txds[ver]=txd
 proof[ver]={'iso':str(iso.relative_to(R)),'declared_iso_sha256':man['sha256'],'iso_size':iso.stat().st_size,'direct_read_group_offset':ap['offset'],'direct_read_group_size':len(group),'direct_read_group_sha256':H(group),'txd_sha256':H(txd),'exact_strings_inf_sha256':H(strings),'whole_iso_rehashed_this_audit':False}
rows=[]
for r in src['records']:
 if r['id'] not in held:continue
 key=r['key'];text=r['raw_value'];reason='';cat=''
 if r['id'] in unknown:cat='drafted_unknown_consumer_or_font_route';reason='Korean draft exists; concrete key-to-text object/font path not established. Preserve source until route is joined.'
 elif not text:cat='empty_source';reason='Source is empty; no English prose to translate. Do not invent rules.'
 elif key.endswith(('_MF_SAVE','_DS_SAVE')):cat='persisted_stage_save_alias';reason='14 persisted English stage aliases retained for saved-film name recognition compatibility; localization requires compatible recognition and runtime verification.'
 elif key=='IDS_FC_SAVE_NAME':cat='unjoined_final_cut_prefix';reason='Final Cut with significant trailing space. Separate producer from 14 stage aliases remains unjoined.'
 elif key=='IDS_INSTRUCT_COMBAT_NINJA_TEAM':cat='unfinished_source_placeholder';reason='Original explicitly says TBD, not finished rules. No invented team instructions.'
 elif key.startswith('IDS_ACTION_BUTT_'):cat='controller_icon_escape';reason='Protected button/icon escape, not English prose.'
 elif key.startswith('CONTROLLER_CONFIG_'):cat='controller_configuration_letter';reason='A/B/C/D configuration identifiers, not prose.'
 elif key.startswith('IDS_PLAYER_'):cat='player_cpu_identifier';reason='P1-P4/CPU labels and scale controls retained; not untranslated sentences.'
 else:cat='numeric_or_punctuation';reason='Number, separator or percentage sign retained; not prose.'
 rows.append({**r,'category':cat,'reason':reason,'iso008':'original_held','iso009':'original_held','draft':di.get(r['id']), 'held_raw_line_occurs_in_selected_inf':bytes.fromhex(r['raw_line_hex']) in strings})
assert len(rows)==105 and all(r['held_raw_line_occurs_in_selected_inf'] for r in rows)
out('text_held_105.json',{'total_source':1115,'selected':1010,'held':105,'categories':dict(collections.Counter(r['category'] for r in rows)),'records':rows})
out('text_selected_1010.json',{'ids':sorted(selected),'source':'work/expanded_text_resources_006/verification.json / wording_bindings','note':'Actual strings.inf byte sequence is present in final ISO008 and ISO009 global groups. Stale selected:false in draft catalog is not build membership.'})
assets=load('work/graphics_text_population_002/assets.json');textures=load('work/graphics_text_population_002/textures.json');reviews={}
for n in range(2,7):
 p=f'work/graphics_text_population_{n:03}/visual_reviews.json'
 if not (R/p).exists():continue
 for rv in load(p):
  if 'asset_index' in rv and 'texture_ordinal' in rv:reviews[(rv['asset_index'],rv['texture_ordinal'])]={**rv,'review_source':p}
eq=load('work/graphics_text_population_006/pixel_equivalence_not_directly_viewed.json');eqmap={(e['asset_index'],e['texture_ordinal']):e for e in eq}
original=(R/'extracted/jam/global_en/global_en.txd').read_bytes()
graphics=[]
for t in textures:
 a=assets[t['asset_index']];k=(t['asset_index'],t['texture_ordinal']);rv=reviews.get(k);equiv=None
 if rv is None and k in eqmap:
  equiv=eqmap[k]
  for q in equiv['identical_to']:
   if tuple(q) in reviews:rv=reviews[tuple(q)];break
 row={'identity':t,'source_asset':a,'visual_review':rv,'pixel_equivalence_not_directly_viewed':equiv,'status008':'original_preserved_inherited_final_verification','status009':'original_preserved_inherited_final_verification'}
 if t['asset_index']==58:
  b=original[t['struct_offset']:t['struct_offset']+t['struct_size']];assert H(b)==t['struct_sha256']
  for ver in ['008','009']:
   bb=txds[ver];pos=bb.index(t['name'].encode()+b'\0')-8;size=struct.unpack_from('<I',bb,pos-8)[0];native=bb[pos:pos+size];hh=H(native)
   row['native_'+ver]={'struct_offset':pos,'struct_size':size,'sha256':hh};row['status'+ver]='original_unchanged_direct_iso_bound' if hh==H(b) else 'modified_direct_iso_bound'
 graphics.append(row)
out('graphics_physical_inventory_1737.json',graphics)
out('global_en_graphics_comparison_73.json',[g for g in graphics if g['identity']['asset_index']==58])
word=load('workspace/text/reports/graphics_wording_worklist_008.json');out('graphics_wording_reference_67.json',{'note':'Original worklist selection flags are historical; use actual native hashes above. Proposals are not inserted images.','source':word})
out('media_and_other_populations.json',{'disc_entries':load('work/remaining_text_population_001/disc_scope.json'),'direct_fes_literals':load('work/remaining_text_population_001/new_prose_source_units.json'),'extra_content_identities':load('work/remaining_text_population_001/content_inventory.json'),'speech_stream_member_metadata':load('work/remaining_text_population_001/stream_metadata.json'),'source_reports':['work/remaining_text_population_001/REPORT.md','work/graphics_text_population_006/REPORT.md'],'scope_note':'Video/dialogue subtitles, title video and ending are distinct unfinished populations, not waived by user satisfaction with other screens. Bundled demos/debug screens require explicit scope/consumer decisions.'})
out('baseline_proof.json',proof);out('input_hashes.json',inputs)
print('HELD',collections.Counter(r['category'] for r in rows))
for g in graphics:
 if g['identity']['asset_index']==58:print(g['identity']['name'],g['status008'],g['status009'],g['visual_review'].get('transcription') if g['visual_review'] else '')
