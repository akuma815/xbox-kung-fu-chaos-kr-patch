"""Source-only result/statistics context; creates new artifacts or compares exactly.

No Korean drafts, game changes, live documentation, UI or runtime actions.
"""
from pathlib import Path
import argparse, hashlib, json, re, struct
import capstone

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
CAT='workspace/text/reports/draft_worklist_014.json'
CAT_SHA='e359f178bbcb51344b0c1664efbd757e008999b0a78051de92cb89e410dfcce4'
XBE_SHA='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
EXTRA='IDS_C_RESULTS_LIFE_STAR IDS_STARS_OUT_OF IDS_PERCENTAGE IDS_SUB_MULTISTAT IDS_B_STATS_TITLE IDS_VARIETY_FAIL_LEVEL IDS_VARIETY_WIN_LEVEL IDS_INSTRUCT_TITLE IDS_SUDDEN_DEATH_TITLE IDS_CHAMP_INTRO_TITLE IDS_CHAMP_INTRO IDS_STORY_RES_BUTTON_FIN IDS_STORY_RES_SUBTITLE_FIN NC_TRAINING_FAILURE'.split()
FILM=['IDS_STORY_SCORE_'+x for x in ['ONE','TWO','THREE','FOUR','FIVE']]
LANGS=['en','fr','de']
def sha(b):return hashlib.sha256(b).hexdigest()
def encode(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf-8')
def wanted(k):return k.startswith(('STAT_','CHAMP_CLOSE_')) or k in EXTRA+FILM
def parse(raw,lang):
 assert raw[:2]==b'\xff\xfe'
 result={};offset=2
 for order,line in enumerate(raw[2:].decode('utf-16le').splitlines(keepends=True)):
  bb=line.encode('utf-16le');assert raw[offset:offset+len(bb)]==bb
  m=re.fullmatch(r'(?P<prefix>(?P<key>[A-Za-z0-9_]+)\s*=\s*\")(?P<value>.*)(?P<suffix>\"\s*)',line)
  if m:
   k=m['key'];assert k not in result
   result[k]=dict(id=f'global_{lang}:{k}',key=k,source_path=f'extracted/jam/global_{lang}/strings.inf',physical_order=order,line_offset=offset,line_size=len(bb),raw_line_hex=bb.hex(),raw_line_sha256=sha(bb),prefix=m['prefix'],raw_value=m['value'],suffix=m['suffix'],raw_value_hex=m['value'].encode('utf-16le').hex(),controls=[dict(character_offset=x.start(),token=x[0]) for x in re.finditer(r'\\.|<[^>]*>',m['value'])],literal_newline_segments=m['value'].split(r'\n'))
  else:assert line.strip() in ('','[strings]')
  offset+=len(bb)
 assert offset==len(raw)
 return result

def build(require_value_trace=True):
 inputs={};cache={}
 def read(path,expected=None):
  assert path not in ['README.md','docs/STATUS.md']
  if path not in cache:
   cache[path]=(ROOT/path).read_bytes();inputs[path]=dict(size=len(cache[path]),sha256=sha(cache[path]))
  if expected:assert sha(cache[path])==expected,(path,'input changed')
  return cache[path]
 def jr(path,expected=None):return json.loads(read(path,expected))
 cat=jr(CAT,CAT_SHA);assert len(cat['records'])==cat['authored_unique_primary_records']==753
 selected={r['id'] for r in cat['records']};assert len(selected)==753
 source=jr('workspace/text/source/global_en_strings.json');assert len(source['records'])==1115
 canonical=read('workspace/text/translation/ko_strings.json')
 read('workspace/scripts/draft_checkpoint_006.py')
 tables={l:parse(read(f'extracted/jam/global_{l}/strings.inf'),l) for l in LANGS}
 for row in source['records']:
  x=tables['en'][row['key']];assert x['raw_line_hex']==row['raw_line_hex'] and x['line_offset']==row['line_offset']
 keys=[r['key'] for r in source['records'] if wanted(r['key']) and r['id'] not in selected]
 assert len(keys)==70 and len(set(keys))==70
 assert all(k in tables[l] for l in LANGS for k in keys)
 assert sum(k.startswith('STAT_') for k in keys)==46
 assert sum(k.startswith('CHAMP_CLOSE_') for k in keys)==5
 assert all(k in keys for k in FILM+EXTRA)
 for absent in ['IDS_STORY_SCORE1','IDS_STORY_SCORE5','IDS_VARIETY_FAIL','IDS_VARIETY_WIN']:assert absent not in tables['en']
 xbe=read('extracted/disc/default.xbe',XBE_SHA)
 u=lambda o:struct.unpack_from('<I',xbe,o)[0]
 sections=[struct.unpack_from('<9I',xbe,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
 def off(v,n=1):
  ss=[s for s in sections if s[1]<=v and v+n<=s[1]+s[4]];assert len(ss)==1,(hex(v),n)
  return ss[0][3]+v-ss[0][1]
 def va(o):
  ss=[s for s in sections if s[3]<=o< s[3]+s[4]];assert len(ss)==1
  return ss[0][1]+o-ss[0][3]
 def raw(v,n):return xbe[off(v,n):off(v,n)+n]
 def dw(v):return struct.unpack('<I',raw(v,4))[0]
 def cs(v):
  o=off(v);z=xbe.index(0,o);off(v,z-o+1);return xbe[o:z].decode('ascii')
 def region(v,n):return dict(va=hex(v),file_offset=off(v,n),raw_hex=raw(v,n).hex(),sha256=sha(raw(v,n)))
 def ptr(v):
  target=dw(v);t=cs(target)
  return dict(**region(v,4),target_va=hex(target),text=t,target_evidence=region(target,len(t)+1))
 md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
 ranges=[
 ('localized_factory',0x137fd0,0x138055),
 ('style_level_enum',0x1382b1,0x138308),('style_stat_enums',0x138464,0x1384d8),
 ('style_level_loads',0x137c47,0x137c83),('style_stat_loads',0x137d4d,0x137da3),
 ('FES_CCRESULT_VRESULT_SINGLESTAT_dispatch',0x14d63d,0x14d835),
 ('CCRESULT_factory',0x150540,0x1505a5),('VRESULT_factory',0x1505b0,0x15063a),('SINGLESTAT_factory',0x1506a0,0x150704),
 ('base_closing_constructor',0x1424d0,0x142519),
 ('base_closing_star_producer',0x1426ef,0x14271a),('base_closing_star_ranks',0x1427c8,0x14280f),
 ('CCRESULT_replace_name_with_life_delta',0x142be0,0x142c53),('CCRESULT_deletes_base_film_rank',0x142cfe,0x142d28),
 ('selection_type_story',0x159700,0x15971f),('selection_star_rank',0x159b5f,0x159bda),
 ('VRESULT_initialization',0x142de0,0x142eae),('VRESULT_type_property',0x143240,0x1432a1),('VRESULT_type_values',0x1432b0,0x1432ef),
 ('SINGLESTAT_constructor',0x143350,0x1433a5),('SINGLESTAT_initialize',0x143520,0x1435b5),
 ('SINGLESTAT_stat_labels_and_no_stat_failure',0x1439b0,0x143ab8),
 ('ForestClosingSceneTemplate_named_initializer',0xf3853,0xf387b),
 ('ForestClosingSceneTemplate_descriptor_base',0xf38a0,0xf38b8),
 ('ForestClosingSceneTemplate_StarFive_field',0xf4e85,0xf4ec5),
 ]
 dis=[]
 for label,a,z in ranges:
  ins=list(md.disasm(raw(a,z-a),a));assert sum(i.size for i in ins)==z-a,(label,hex(ins[-1].address+ins[-1].size))
  dis.append(dict(name=label,**region(a,z-a),instructions=[dict(va=hex(i.address),raw_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
 films={str(n+1):FILM[n] for n in range(5)}
 film_targets=[dw(0x142994+4*i) for i in range(5)]
 select_targets=[dw(0x159dbc+4*i) for i in range(5)]
 assert film_targets==[0x1427f5,0x1427ee,0x1427e7,0x1427e0,0x1427d9]
 assert select_targets==[0x159bc0,0x159bb9,0x159bb2,0x159bab,0x159ba4]
 for n in range(5):assert cs(dw(film_targets[n]+1))==cs(dw(select_targets[n]+1))==FILM[n]
 close_targets=[dw(0x142d28+4*i) for i in range(6)]
 close_keys=['CHAMP_CLOSE_MINUS_TWO','CHAMP_CLOSE_MINUS_TWO','CHAMP_CLOSE_MINUS_ONE','CHAMP_CLOSE_NONE','CHAMP_CLOSE_ONE','CHAMP_CLOSE_TWO']
 assert [cs(dw(t+1)) for t in close_targets]==close_keys
 vtables={hex(a):dict(**region(a,40),entries=[hex(dw(a+i*4)) for i in range(10)]) for a in [0x2eb158,0x2ec3ac,0x2ec4b4]}
 assert dw(0x2eb158+4)==0x142be0 and dw(0x2ec3ac+4)==0x143520 and dw(0x2ec4b4+4)==0x142de0
 stat_table=[dict(index=i,**ptr(0x346698+i*4)) for i in range(46)]
 assert {x['text'] for x in stat_table}=={k for k in keys if k.startswith('STAT_')}
 fes=[];all_fes=[];support=set()
 name_pattern=r'(?:.*(?:result|stats|suddendeath).*|champintro|storydetails|champlevel|varietylevel|battleinstructions|champinstructions|storyinitial|varietyinitial|trainingintrocombat|trainingintrofree|battleslydeath|champslydeath)\.fes'
 for folder in sorted((ROOT/'extracted/jam').iterdir()):
  if not folder.is_dir() or not any(folder.name.endswith('_'+l) for l in LANGS):continue
  lang=folder.name.rsplit('_',1)[1]
  for f in sorted(folder.glob('*.fes')):
   path=f.relative_to(ROOT).as_posix();bb=read(path);txt=bb.decode('cp1252')
   tokens=list(dict.fromkeys(re.findall(r'\b[A-Z][A-Z0-9_]+\b',txt)))
   refs=[k for k in tokens if k in tables[lang]]
   tags=[dict(tag=m[1],byte_offset=m.start(),raw_hex=bb[m.start():m.end()].hex(),text=m[0],attributes=dict(re.findall(r'(\w+)\s*=\s*"([^"]*)"',m[2]))) for m in re.finditer(r'<(\w+)\b([^>]*?)>',txt)]
   entry=dict(path=path,language=lang,sha256=sha(bb),target_keys=[k for k in keys if k in refs])
   all_fes.append(entry)
   if entry['target_keys'] or re.fullmatch(name_pattern,f.name):
    entry.update(raw_hex=bb.hex(),text=txt,referenced_source_keys=refs,tags=tags)
    fes.append(entry);support.update(refs)
 # Supporting source labels are exact adjacent functional units, not Korean prose.
 support.update(k for k in tables['en'] if k.startswith(('INST_','NC_TRAIN_','NC_TRAINING_','IDS_STORY_RES_','IDS_C_RESULTS_','IDS_B_RESULTS_','COMBAT_','ROUND_')))
 prior=jr('work/analysis/level_instruction_context_001.json')
 level_units=[{k:u[k] for k in ['id','slot','numeric_coordinates','asset','record_ids'] if k in u} for u in prior['functional_units']]
 for unit in level_units:support.update(v.split(':',1)[1] for v in unit['record_ids'].values() if v and v.startswith('global_en:'))
 support.update(['IDS_TIME_SEPERATOR','IDS_UNLOCKED'])
 support=sorted(k for k in support if k not in keys)
 styles={}
 for lang in LANGS:
  path=f'extracted/jam/global_{lang}/fontstyle.txt';bb=read(path);txt=bb.decode('cp1252')
  styles[lang]=[{**dict(source_path=path,byte_offset=m.start(),raw_hex=bb[m.start():m.end()].hex(),name=m[1],text=m[0]),'font':re.search(r'Font\s*\( FONT (\w+) \)',m[2])[1],'scale':float(re.search(r'FontScale\s*\( (\S+)',m[2])[1])} for m in re.finditer(r'CFontStyleTemplate (\w+)\s*\{([^}]+)\}',txt)]
 literal_xrefs={}
 for k in keys:
  hits=[]
  for m in re.finditer(re.escape(k.encode()+b'\0'),xbe):
   if m.start()>0 and xbe[m.start()-1]!=0:continue
   v=va(m.start());refs=[dict(va=hex(va(x.start())),file_offset=x.start()) for x in re.finditer(re.escape(struct.pack('<I',v)),xbe)]
   hits.append(dict(**region(v,len(k)+1),raw_pointer_candidates=refs))
  literal_xrefs[k]=hits
 for k in ['IDS_INSTRUCT_TITLE','IDS_C_RESULTS_LIFE_STAR']:
  assert not literal_xrefs[k] and not any(k in f['target_keys'] for f in all_fes)
 prior=jr('work/analysis/level_instruction_context_001.json')
 identity=prior['source_identity'];member=identity['objects_member_inventory'];iso=ROOT/identity['iso_relative_path']
 assert iso.stat().st_size==identity['iso_size']
 with iso.open('rb') as f:f.seek(member['offset']);objects=f.read(member['size'])
 assert sha(objects)==identity['objects_member_sha256']
 forest=next(x for x in prior['configuration_blocks'] if x['name']=='ForestCSTemplate_Hard')
 bforest=bytes.fromhex(forest['raw_hex']);assert objects[forest['byte_offset']:forest['byte_offset']+len(bforest)]==bforest and sha(bforest)==forest['sha256']
 assert forest['type']=='CForestClosingSceneTemplate'
 star5=next(x for x in forest['active_fields_in_source_order'] if x['field']=='StarFive');assert star5['value']=='25'
 assert raw(0xf4e8c,6).hex()=='8d8dc8000000' and cs(dw(0xf4e93))=='StarFive'
 forest_join=dict(source_configuration=forest,descriptor_class='CForestClosingSceneTemplate',field='StarFive',field_offset='0xc8',value=25,initializer='0xf3853..0xf387b',descriptor_builder='0xf38a0',descriptor_binding='0xf4e8c..0xf4ea3',consumer='value_trace:0x5fdc0..0x5fe41',conclusion='This inspected Ninja Bash% denominator is the Hard template five-star threshold25, not the NumberKillsForPass5, NumberKillsForPerfect9 or number of attempts. Later overrides and all execution routes are not ruled out.',supersedes='Only the unresolved Forest field name/value question in the older frozen value_trace snapshot. No other limits are removed.')
 disc_guard=dict(path=identity['iso_relative_path'],file_size=identity['iso_size'],offset=member['offset'],size=member['size'],sha256=sha(objects),full_ISO_rehashed=False)
 findings=[
 dict(id='scope',finding='Exactly70 unselected source records:46 STAT,5 film ratings,5 life-delta labels,14 other keys. Numeric STORY_SCORE1..5 and bare VARIETY_FAIL/WIN are request shorthands, not source IDs.'),
 dict(id='championship_rules',finding='Full EN/FR/DE introduction describes up to4 actors,6 sets, highest person/team score wins; Scene1 Main Feature awards5/3/1 points for places1/2/3; Scene2 winner plays alone to gain lives for Scene3; Scene3 Short Film awards3/1. This is source instruction meaning, not a fresh gameplay scoring verification.',evidence='champintro.fes STATIC STYLE_INSTRUCTION_LEVEL plus IDS_CHAMP_INTRO in all3 source languages'),
 dict(id='film_ratings',finding='Stored star ratings1..5 map to Straight-to-Video, Turkey, Break-Even, Sleeper Hit, Colossal Hit. These are film-success labels: do not translate Turkey as the animal. FR Modeste succes simplifies English Sleeper Hit; DE Geheimtipp is a cult/word-of-mouth recommendation. English remains the requested source.',evidence='selection_star_rank and both5-entry jump tables',style=15,font='FONT_ORNATE'),
 dict(id='base_rank_deleted',finding='CCRESULT calls base0x1425E0, which temporarily constructs the film rank, then CCRESULT deletes and zeros slot+0x9C at0x142CFE..D22. Do not count the temporary base film label as a visible final closing-results consumer.',evidence='CCRESULT_deletes_base_film_rank'),
 dict(id='closing_life_delta',finding='Closing star values0/1 select Lose Two Lives;2 Lose One;3 No Bonus;4 One Bonus;5 Two Bonus. >5 selects no new label. This proves label selection; actual gameplay life mutation is a separate claim.',evidence='CCRESULT_replace_name_with_life_delta and6-entry jump table',style=14,font='FONT_ORNATE'),
 dict(id='variety_level',finding='VRESULT type property LEVEL_WIN sets+0x8C=0, LEVEL_FAIL sets1. Initializer selects Pass for0 and Fail otherwise using style16. Thus level win/fail screens are direct proven consumers.',evidence='VRESULT_type_values and VRESULT_initialization',style=16,font='FONT_ORNATE'),
 dict(id='variety_final_inconsistency',finding='Source final-result FES use GAME_WIN/GAME_FAIL. The bounded VRESULT type parser only recognizes LEVEL_WIN/LEVEL_FAIL; constructor defaults1. On this source path both unknown GAME_* values retain failure. Do not silently reinterpret GAME_WIN as a proved win mapping; runtime behavior and any upstream bypass remain unverified.',evidence='VRESULT_factory, VRESULT_type_values and varietyfinalresultswin/fail.fes'),
 dict(id='single_stats',finding='SINGLESTAT loops at most6 selected stat rows. Labels use STYLE_SINGLE_STAT_HEADER28 (ORNATE0.60); numeric/value formatter is called with STYLE_STAT_SINGLE_RESULT30 (ORNATE0.60). Therefore a STAT key does not imply numeric FONT_NUMBER.',evidence='SINGLESTAT_stat_labels_and_no_stat_failure and style_stat_enums/load plus source fontstyle'),
 dict(id='multi_stats',finding='MULTISTAT keyed labels use style29 STYLE_MULTI_STAT_HEADER (SIMPLE0.85); separately formatted numeric values use style27 STYLE_STAT_RESULT (SIMPLE1.0). Numeric FONT_NUMBER is not implied by these statistic rows. STYLE_STATISTIC19 is a distinct NUMBER style, not the proven caller here.',evidence='value_trace/adjunct_001.json:0x144C5B and0x144CFB'),
 dict(id='percentage_suffix',finding='IDS_PERCENTAGE is a separate unlock-completion suffix in two proven consumers, not appended by generic stat-ratio formatter. Unlock-screen progress uses ORNATE42; selector progress uses ORNATE41. The complete numeric string also contains IDS_UNLOCKED. Exact conditions and delimiters are in the adjunct.',evidence='value_trace/adjunct_001.json:0x1457C0 and0x1522A0'),
 dict(id='training_fallback',finding='NC_TRAINING_FAILURE occurs when the first selectable stat lookup returns sentinel47 and stage field[global0x38D9F8+0x1F8]==7. It is rendered with style28 in SINGLESTAT, not inferred from ordinary trainresultfail.fes, which uses the separate INSTRUCTION_TYPE_TRAIN_FAILURE route.',evidence='SINGLESTAT_stat_labels_and_no_stat_failure',style=28,font='FONT_ORNATE'),
 dict(id='finish_option',finding='Finish/Get Out Of Here is the active third option in storyresultsfinish.fes, nextscreen mainmenu.fes. Retry and continue remain alongside it. thisscreen attribute remains storyresults.fes in this source; the filename identifies this variant.',evidence='full storyresultsfinish.fes EN/FR/DE'),
 dict(id='unlinked_literal_keys',finding='IDS_INSTRUCT_TITLE and IDS_C_RESULTS_LIFE_STAR exist in all3 strings files, but no exact ASCII-NUL XBE occurrence or exact token reference exists in all extracted EN/FR/DE FES. Unresolved consumer, not proven unused.'),
 dict(id='nasty_deaths',finding='STAT_SUICIDE_DEATHS source is Nasty Deaths; FR Morts horribles and DE Uble Niederlage do not establish intentional self-killing. One bounded event route increments it if no credited actor resolves via flag+0x7C4, pointer+0x7BC and virtual+8. A resolved credited actor instead receives STAT_LIVES_TAKEN. Thus this route counts unattributed deaths; it does not prove intent, all possible causes or all other writers.',evidence='value_trace/adjunct_001.json'),
 dict(id='ninja_bash_denominator',finding=forest_join['conclusion'],evidence='ForestClosingSceneTemplate_StarFive_field plus exact objects.txt block and value_trace producer'),
 dict(id='preservation',finding='All source bytes, canonical translations and frozen catalog/helper are preserved; only this new context directory is written. No translated prose, font, asset, ISO, live README/STATUS, runtime or layout approval.'),
 ]
 routes={}
 for k in keys:
  r=[]
  for f in fes:
   for tag in f['tags']:
    for a,v in tag['attributes'].items():
     if v==k:r.append(dict(kind='direct_FES',path=f['path'],tag=tag['tag'],attribute=a,attributes=tag['attributes'],source_offset=tag['byte_offset']))
  if k.startswith('STAT_'):r.append(dict(kind='dynamic_stat_key_table',stat_index=next(x['index'] for x in stat_table if x['text']==k),table_va='0x346698',label_consumers=['SINGLESTAT style28 ORNATE','MULTISTAT see value_trace'],value_consumer='separate format producer, see value_trace'))
  if k in FILM:r.append(dict(kind='selection_star_rank',star_value=FILM.index(k)+1,style=15,font='FONT_ORNATE',excluded_visible_claim='CCRESULT base temporary rank is deleted'))
  if k.startswith('CHAMP_CLOSE_'):r.append(dict(kind='CCRESULT_life_delta',star_values=[i for i,x in enumerate(close_keys) if x==k],style=14,font='FONT_ORNATE'))
  if k.startswith('IDS_VARIETY_'):r.append(dict(kind='VRESULT',type='LEVEL_FAIL' if 'FAIL' in k else 'LEVEL_WIN',style=16,font='FONT_ORNATE',limit='Do not extend LEVEL mapping to final GAME_WIN/GAME_FAIL source attributes.'))
  if k=='NC_TRAINING_FAILURE':r.append(dict(kind='SINGLESTAT_no_first_stat_stage7',style=28,font='FONT_ORNATE'))
  if k=='IDS_STARS_OUT_OF':r.append(dict(kind='star_numeric_suffix',evidence='value_trace',warning='Not a normal printf placeholder. Generic value uses truncate(value*10)*0.1 then %.1f, space and localized Out of5.0. Preserve5.0 meaning.'))
  if k=='IDS_PERCENTAGE':r.append(dict(kind='unlock_completion_suffix',evidence='value_trace/adjunct_001.json',styles=[41,42],font='FONT_ORNATE',not_generic_stat_ratio_suffix=True))
  routes[k]=r
 entries=[dict(key=k,id='global_en:'+k,source_record=next(x for x in source['records'] if x['key']==k),languages={l:tables[l][k] for l in LANGS},routes=routes[k],context_status='unresolved_consumer' if not routes[k] else 'source_context_available_with_explicit_limits',new_translation=None,human_approved=False,selected_for_build=False,runtime_verified=False) for k in keys]
 worker=None
 if require_value_trace:
  path='work/results_statistics_context_001/value_trace/value_context.json'
  worker=dict(path=path,sha256=sha(read(path)),snapshot=jr(path))
  assert worker['sha256']=='92a4f0af1c4a93a41262bb461a8e7d38fee4e4ed4d0df0ae28759cb913ca2805'
  apath='work/results_statistics_context_001/value_trace/adjunct_001.json'
  worker['adjunct']=dict(path=apath,sha256=sha(read(apath)),snapshot=jr(apath))
  assert worker['adjunct']['sha256']=='5b6ea7f00048403d9081f3589c173d5b496caccf2522254d1c7f040a27d06404'
 result=dict(schema_version=1,context_id='results-statistics-context-001',source_only=True,runtime_verified=False,new_korean_drafts=0,source_record_count=1115,frozen_catalog=dict(path=CAT,sha256=CAT_SHA,records=753),scope=dict(total=70,stats=46,film_ratings=5,closing_life_labels=5,other=14,selected_overlap=0,actual_key_spelling=True),entries=entries,supporting_source_records=[dict(key=k,languages={l:tables[l].get(k) for l in LANGS}) for k in support],full_functional_screens=fes,full_FES_scan=all_fes,source_fontstyles=styles,stat_key_table=stat_table,literal_XBE_key_evidence=literal_xrefs,pointer_candidate_warning='Raw pointer-byte hits are not proof of a consumer; use bounded instruction routes for claims.',bounded_disassembly=dis,vtables=vtables,film_rating_mapping=films,closing_bonus_mapping={str(i):k for i,k in enumerate(close_keys)},jump_table_evidence=[region(0x142994,20),region(0x159dbc,20),region(0x142d28,24)],findings=findings,value_semantics=worker,unresolved_decisions=[
 'Two literal keys lack an established consumer: IDS_INSTRUCT_TITLE, IDS_C_RESULTS_LIFE_STAR. Keep out of font/layout or release claims until a producer is found.',
 'Nasty Deaths must not be called intentional suicide based solely on its internal key. Value trace distinguishes proven counter increment conditions from player-facing terminology.',
 'Film-rank wording needs human judgment for English Sleeper Hit, Turkey and Straight-to-Video. Other source languages provide evidence, not approval.',
 'Source VRESULT final GAME_WIN/GAME_FAIL attribute mismatch must not silently become a Korean correction. Runtime/source-path investigation and a human product choice are separate.',
 'The exact gameplay descriptions of percentage denominators are only as strong as value_trace writer evidence; generic ratio formatting alone cannot name a denominator.',
 'All style/geometry evidence is source static. No Korean width, glyph completeness, wrapping, runtime residency or full playthrough is proved.'
 ],forest_denominator_resolution=forest_join,gameplay_source_context_units=level_units,gameplay_context_limit='Source instruction/description groups provide scene context. Group inclusion alone does not prove each STAT key is emitted on every listed scene.',source_disc_slices=[disc_guard],inputs=inputs)
 for path,guard in inputs.items():assert sha((ROOT/path).read_bytes())==guard['sha256'],('input changed',path)
 return result

def document(d):
 out=['# Results and statistics: source-only context001','',f"Exact scope: {d['scope']['total']} unselected English source records; no Korean drafting. Frozen catalog014 has753 drafts.",'','## Findings']
 for f in d['findings']:out+=['',f"### {f['id']}",f['finding'],str(f.get('evidence',''))]
 out+=['','## Precise unresolved decisions']+['- '+x for x in d['unresolved_decisions']]
 out+=['','## All70 source units in source order']
 for e in d['entries']:
  out+=['',f"### {e['key']}"]
  for l,row in e['languages'].items():out.append(f"{l.upper()}: {row['raw_value']}")
  out+=['Routes: '+json.dumps(e['routes'],ensure_ascii=False),'Source: '+e['languages']['en']['source_path']+f" byte{e['languages']['en']['line_offset']} / lineSHA{e['languages']['en']['raw_line_sha256']}"]
 out+=['','## Full functional screen inventory']
 out+=['- '+f['path']+' SHA '+f['sha256'] for f in d['full_functional_screens']]
 out+=['','Full EN/FR/DE screen bytes, attributes, neighboring strings, style templates, stat table, bounded instructions, jump tables and source guards are in context.json. Numeric/counter evidence is in value_trace/value_context.json and its readable report. This package does not authorize source correction or select a translation.','']
 return '\n'.join(out).encode('utf-8')

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--create',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args();assert a.create != a.check
 d=build();outs={'context.json':encode(d),'context.md':document(d),'source_guards.json':encode(d['inputs'])}
 for name,b in outs.items():
  p=HERE/name
  if a.create:
   assert not p.exists(),p
   with p.open('xb') as f:f.write(b)
  else:assert p.read_bytes()==b,('reproduction differs',name)
  assert p.read_bytes()==b
 print(json.dumps(dict(status='PASS',scope=d['scope'],source_guards=len(d['inputs']),functional_screens=len(d['full_functional_screens']),supporting_keys=len(d['supporting_source_records']),outputs={k:sha(v) for k,v in outs.items()}),indent=2))
if __name__=='__main__':main()
