"""Source-only remaining reward context. --create is create-only; --check is read-only.

Never imports live README/STATUS, modifies sources, drafts prose or runs the game.
"""
from pathlib import Path
import argparse, copy, hashlib, json, re, struct
import capstone

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
LANGS=('en','fr','de')
ACTORS=['LAM','NINJA','CHOP','SPANKY','LUCY','CHIKI','CAPTAIN','XUITAN','WU']
XBE_SHA='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
CAT_SHA='e359f178bbcb51344b0c1664efbd757e008999b0a78051de92cb89e410dfcce4'
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def classify(k):
 if re.fullmatch(r'LOCK_COMBAT_(KILLS|MOJO|WOODEN_MAN|POINTS)(_S)?',k):return 'combat_initial_success_8'
 if re.fullmatch(r'LOCK_OPTION_(SPEED|FILM_FILTERS)(_S)?',k):return 'option_initial_success_4'
 if k in ['LOCK_VARIETY_'+a for a in ACTORS]:return 'series_initial_9'
 if re.fullmatch(r'LOCK_VAR_\w+_[123]_S',k):return 'episode_success_27'
 if re.fullmatch(r'LOCK_LEVEL_(?:[1-7]_(?:MAIN|DELETED)|[1-6]_CLOSING|SURVIVAL[23])_S',k):return 'level_success_22'
 if k in ['LOCK_GAME_CHAMPIONSHIP_S','LOCK_GAME_VARIETY_S']:return 'game_success_2'
 if re.fullmatch(r'LOCK_OUTFIT_\w+_S',k):return 'outfit_success_8'
 if k in ['IDS_UNLOCK_CONGRATULATIONS','IDS_UNLOCK_NEW_FEATURE','IDS_UNLOCK_NEW_LEVEL','IDS_UNLOCK_NOW_AVAILABLE']:return 'unlock_common_4'
 if k=='IDS_TITLE_UNLOCK':return 'unlock_title_1'
 if k in ['IDS_LOCK_TYPE_'+x for x in ['LEVEL','GAME','RULE','OPTION','OUTFIT','VARIETY','VARIETY_GAME']]:return 'category_7'
 if k=='LOCK_LEVELS_GENERAL':return 'general_level_lock_1'
 return None

def parse(raw,lang):
 assert raw[:2]==b'\xff\xfe';out={};offset=2
 for order,line in enumerate(raw[2:].decode('utf-16le').splitlines(keepends=True)):
  bb=line.encode('utf-16le');assert raw[offset:offset+len(bb)]==bb
  m=re.fullmatch(r'(?P<prefix>(?P<key>[A-Za-z0-9_]+)\s*=\s*")(?P<value>.*)(?P<suffix>"\s*)',line)
  if m:
   k=m['key'];assert k not in out
   v=m['value'];out[k]=dict(id=f'global_{lang}:{k}',key=k,source_path=f'extracted/jam/global_{lang}/strings.inf',physical_order=order,line_offset=offset,line_size=len(bb),raw_line_hex=bb.hex(),raw_line_sha256=sha(bb),prefix=m['prefix'],raw_value=v,suffix=m['suffix'],raw_value_hex=v.encode('utf-16le').hex(),literal_backslash_n_segments=v.split('\\n'),controls=[dict(character_offset=n.start(),token=n.group()) for n in re.finditer(r'\\.|<[^>]*>',v)],numbers=re.findall(r'\d+(?:\.\d+)?',v))
   assert (m['prefix']+v+m['suffix']).encode('utf-16le')==bb
  else:assert line.strip() in ('','[strings]')
  offset+=len(bb)
 assert offset==len(raw)
 return out

def build():
 inputs={};cache={};regions=[]
 def read(p):
  assert p not in ('README.md','docs/STATUS.md')
  if p not in cache:
   cache[p]=(ROOT/p).read_bytes();inputs[p]=dict(size=len(cache[p]),sha256=sha(cache[p]))
  return cache[p]
 def jr(p):return json.loads(read(p).decode('utf-8-sig'))
 cat=jr('workspace/text/reports/draft_worklist_014.json');assert sha(cache['workspace/text/reports/draft_worklist_014.json'])==CAT_SHA
 assert cat['authored_unique_primary_records']==len(cat['records'])==753
 current={r['id']:r for r in cat['records']}
 source=jr('workspace/text/source/global_en_strings.json');assert len(source['records'])==1115
 tables={l:parse(read(f'extracted/jam/global_{l}/strings.inf'),l) for l in LANGS}
 for r in source['records']:
  q=tables['en'][r['key']];assert q['raw_line_hex']==r['raw_line_hex'] and q['line_offset']==r['line_offset']
 keys=[k for k in tables['en'] if classify(k)];assert len(keys)==93
 assert not {f'global_en:{k}' for k in keys}&set(current)
 counts={g:sum(classify(k)==g for k in keys) for g in sorted({classify(k) for k in keys})}
 assert counts==dict(combat_initial_success_8=8,option_initial_success_4=4,series_initial_9=9,episode_success_27=27,level_success_22=22,game_success_2=2,outfit_success_8=8,unlock_common_4=4,unlock_title_1=1,category_7=7,general_level_lock_1=1)
 xbe=read('extracted/disc/default.xbe');assert sha(xbe)==XBE_SHA
 u=lambda o:struct.unpack_from('<I',xbe,o)[0]
 sections=[struct.unpack_from('<9I',xbe,u(0x120)-u(0x104)+n*56) for n in range(u(0x11c))]
 def off(v,n=1):
  ss=[s for s in sections if s[1]<=v and v+n<=s[1]+s[4]];assert len(ss)==1,(hex(v),n)
  return ss[0][3]+v-ss[0][1]
 def raw(v,n):o=off(v,n);return xbe[o:o+n]
 def dw(v):return struct.unpack('<I',raw(v,4))[0]
 def cs(v):
  if not v:return None
  o=off(v);z=xbe.index(0,o);off(v,z-o+1);return xbe[o:z].decode('ascii')
 def data(v,n):return dict(va=hex(v),file_offset=off(v,n),raw_hex=raw(v,n).hex(),sha256=sha(raw(v,n)))
 def ptr(v):
  target=dw(v);txt=cs(target);return dict(**data(v,4),target=None if not target else dict(text=txt,**data(target,len(txt)+1)))
 rewards=[]
 for i in range(126):
  v=0x35e228+20*i
  rewards.append(dict(index=i,kind=dw(v),**data(v,20),fields={name:ptr(v+n) for name,n in [('texture',4),('title',8),('audio',12),('subtitle',16)]}))
 categories=[dict(index=i,**ptr(0x35e200+4*i),consumer='kind0 is skipped at 0x145BA0; other valid kinds use style40') for i in range(10)]
 rkey={r['fields']['subtitle']['target']['text']:r for r in rewards if r['fields']['subtitle']['target'] and r['fields']['subtitle']['target']['text']}
 assert all(rkey[k]['index']==i+2 for i,k in enumerate([k for k in tables['en'] if classify(k)=='level_success_22']))
 mini=jr('work/analysis/miniseries_context_001.json');level=jr('work/analysis/level_instruction_context_001.json')
 identity=level['source_identity'];image=ROOT/identity['iso_relative_path'];member=identity['objects_member_inventory']
 with image.open('rb') as f:f.seek(member['offset']);objects=f.read(member['size'])
 assert sha(objects)==identity['objects_member_sha256']==mini['source_identity']['objects_member_sha256']
 regions.append(dict(path=identity['iso_relative_path'],file_size=image.stat().st_size,offset=member['offset'],size=member['size'],sha256=sha(objects),purpose='Exact objects.txt member only; full ISO is not rehashed by this source-context task.'))
 checks=dict(raw_source_regions=0,xbe_regions=0,text_rows=0)
 def verify(node):
  if isinstance(node,list):
   for n in node:verify(n)
  elif isinstance(node,dict):
   if 'source_path' in node and 'raw_line_hex' in node:
    bb=bytes.fromhex(node['raw_line_hex']);a=node['line_offset'];assert read(node['source_path'])[a:a+len(bb)]==bb;checks['text_rows']+=1
   if 'source' in node and 'byte_offset' in node and 'raw_hex' in node:
    bb=bytes.fromhex(node['raw_hex']);a=node['byte_offset'];src=objects if node['source']=='source-disc:objects.txt' else read(node['source']);assert src[a:a+len(bb)]==bb
    if 'sha256' in node:assert sha(bb)==node['sha256']
    checks['raw_source_regions']+=1
   if ('va' in node or 'va_start' in node) and ('raw_hex' in node or 'bytes_hex' in node) and ('file_offset' in node or 'offset' in node):
    v=int(node.get('va',node.get('va_start')),16);bb=bytes.fromhex(node.get('raw_hex',node.get('bytes_hex')));assert off(v,len(bb))==node.get('file_offset',node.get('offset')) and raw(v,len(bb))==bb;checks['xbe_regions']+=1
   for v in node.values():
    if isinstance(v,(dict,list)):verify(v)
 verify(mini);verify(level)
 # Preserve only functional evidence, not historical live document dependencies or old draft candidates.
 mini_snapshot={k:copy.deepcopy(mini[k]) for k in ['functional_groups','configuration_blocks','script_blocks','level_blocks','wave_files','screens','consumer_findings','ambiguity_and_conflict_register','bounded_disassembly','limits']}
 level_snapshot={k:copy.deepcopy(level[k]) for k in ['functional_units','records','pointer_tables','source_progression_order','level_blocks','configuration_blocks','wave_files','screens','consumer_findings','discrepancies_and_meaning_risks','bounded_disassembly','limits']}
 for q in level_snapshot['functional_units']:q.pop('title_candidates',None);q.pop('title_candidate_status',None)
 prior_paths=['consumer_evidence_v002.json','nc_success_font_reference.json','nc_success_unlock_registration_adjunct.json']
 prior={}
 for filename in prior_paths:
  p='work/epilogue_reward_context_001/consumer_trace/'+filename;d=jr(p);verify(d);prior[filename]=dict(path=p,sha256=inputs[p]['sha256'],snapshot=d)
 predicate_path='work/remaining_reward_context_001/predicate_trace/predicate_evidence.json'
 pred=jr(predicate_path);verify(pred)
 summary_path='work/remaining_reward_context_001/predicate_trace/condition_summary.json'
 summary=jr(summary_path);assert summary['evidence_sha256']==inputs[predicate_path]['sha256']
 training_path='work/remaining_reward_context_001/predicate_trace/training_supplement.json'
 training=jr(training_path);verify(training)
 coordinate_units={tuple(u['numeric_coordinates']):u for u in level_snapshot['functional_units']}
 named_conditions=copy.deepcopy(summary)
 for group in ['episodes','outfits','combat_and_options']:
  for entry in named_conditions[group]:
   t=entry['trigger']
   if 'level' in t and (t['level'],t['scene']) in coordinate_units:
    cu=coordinate_units[t['level'],t['scene']];t['level_unit_id']=cu['id'];t['title_key']=cu['record_ids']['plain_title'].split(':',1)[1];t['source_title']=tables['en'][t['title_key']]['raw_value'];t['current_title_draft']=current.get('global_en:'+t['title_key'])
 # Correct operative path is explicit and supersedes old generic +0x74 interpretation in a historical snapshot.
 operative='SCREEN+0x1BC -> first +0x10 list node -> payload+8 -> virtual+0x24 -> getter0x145FC0 -> subtitle factory0x140B50.'
 md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
 ranges=[('generic_unlock_text',0x145940,0x1459c9),('category_and_reward_title',0x145b90,0x145be4),('success_getter',0x145fc0,0x145fce),('style_enum_unlock',0x138586,0x1385c0),('style_load_unlock',0x137e3d,0x137e65),('screen_title_attribute',0x14f9a7,0x14fa5e),('general_level_lock_getter',0x15a950,0x15a99e),('subtitle_factory',0x140b50,0x140c20)]
 dis=[]
 for name,a,z in ranges:
  ins=list(md.disasm(raw(a,z-a),a));assert sum(i.size for i in ins)==z-a,(name,hex(ins[-1].address+ins[-1].size))
  dis.append(dict(name=name,**data(a,z-a),instructions=[dict(va=hex(i.address),raw_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
 styles={}
 for lang in LANGS:
  p=f'extracted/jam/global_{lang}/fontstyle.txt';bb=read(p);txt=bb.decode('cp1252')
  styles[lang]={}
  for style in ['STYLE_TITLE','STYLE_SUBTITLE','STYLE_UNLOCK_LARGE','STYLE_UNLOCK_SMALL']:
   m=re.search(r'CFontStyleTemplate '+style+r'\s*\{[^}]*\}',txt);assert m
   styles[lang][style]=dict(source_path=p,byte_offset=m.start(),raw_hex=bb[m.start():m.end()].hex(),text=m[0],font=re.search(r'Font\s*\( FONT (\w+) \)',m[0])[1],scale=float(re.search(r'FontScale\s*\( ([\d.]+) \)',m[0])[1]))
 screens=[]
 for lang in LANGS:
  p=f'extracted/jam/front_end_{lang}/unlockgeneric.fes';bb=read(p);screens.append(dict(path=p,sha256=sha(bb),raw_hex=bb.hex(),text=bb.decode('cp1252')))
 assert raw(0x145ba0,2)==bytes.fromhex('741e') and dw(0x2ec428+0x24)==0x145fc0
 assert raw(0x145956,2)==bytes.fromhex('85c9') and raw(0x14595f,2)==bytes.fromhex('7527')
 title_unit={u['record_ids']['formatted_title']:u for u in level_snapshot['functional_units']}
 groups={g['actor_table_index']*3+g['episode_index_zero_based']:g for g in mini_snapshot['functional_groups']}
 complete_units=[];context_keys=set()
 for k in keys:
  unit=dict(key=k,group=classify(k),reward_index=rkey[k]['index'] if k in rkey else None,source_context_status='established_literal_source; predicate conflicts and uncertainty are separate',new_translation=None,selected_for_build=False,human_approved=False,runtime_verified=False)
  if k in rkey:
   r=rkey[k];title=r['fields']['title']['target']['text'];context_keys.add(title);unit['reward_record']=r;unit['title_key']=title
   unit['success_consumer']=dict(style_index=3,style='STYLE_SUBTITLE',font='FONT_SIMPLE',scale=0.8,operative_route=operative)
   unit['title_consumer']=dict(style_index=39,style='STYLE_UNLOCK_LARGE',font='FONT_ORNATE',scale=0.9)
   if classify(k)=='level_success_22':
    u=title_unit['global_en:'+title];unit['level_unit']=u;context_keys.update(x.split(':',1)[1] for x in u['record_ids'].values() if x)
   elif classify(k)=='episode_success_27':
    g=groups[r['index']-57];unit['miniseries_unit']=g
    context_keys.update(v['key'] for v in g['english'].values())
    a=ACTORS[g['actor_table_index']];unit['whole_series_locked_key']='LOCK_VARIETY_'+a
   elif classify(k) in ('combat_initial_success_8','option_initial_success_4'):
    paired=k[:-2];unit['paired_locked_key']=paired;context_keys.add(paired)
  if k.startswith('LOCK_VARIETY_'):
   a=ACTORS.index(k[len('LOCK_VARIETY_'):]);unit['episodes']=[groups[a*3+i] for i in range(3)]
  complete_units.append(unit)
 # Exact condition join is independent of *_S naming or English paraphrase.
 byreward={q['reward']:q for q in pred['nc_condition_mapping']}
 compact={q['reward']:q for group in ['episodes','outfits','combat_and_options'] for q in named_conditions[group]}
 for unit in complete_units:
  ri=unit['reward_index']
  if ri in byreward:unit['nc_grant_paths']=byreward[ri]
  if ri in compact:unit['named_grant_condition']=compact[ri]
  if ri in [2,3,5,22]:
   unit['exact_grant_context']='Ninja Challenge-origin training, corresponding training already unlocked, active rules virtual success OR state+0x255 bypass, target still locked. Exact mode and predicate identities verified in training supplement.'
   unit['translation_context_limit']='The Go Play notification and destination are established. Counter-event writers/target overrides and bypass provenance are not exhaustive; do not invent fixed action counts or star requirements.'
  if ri in [1,67,68,76,77,82,83]:
   unit['presentation_status']='direct playable/category flag clear established; no individual queue on inspected normal grant paths'
   unit['translation_eligibility']='literal_source_meaning_established; no wording approval; ordinary-presentation/build-scope claim pending'
  else:unit['translation_eligibility']='source_context_prepared; no wording or human approval granted'
 for g in mini_snapshot['functional_groups']:context_keys.update(v['key'] for v in g['english'].values())
 for u in level_snapshot['functional_units']:context_keys.update(v.split(':',1)[1] for v in u['record_ids'].values() if v)
 context_keys|={k for k in tables['en'] if k.startswith(('PLAYER_','IDS_PLAYER_','COMBAT_RULE_','GAME_SPEED_','FILM_EFFECT_'))}
 context_keys|={k for k in tables['en'] if k.startswith(('LOCK_BIO_','LOCK_PAYOFF_','LOCK_CHARACTER_','LOCK_TRAINING_')) or k in ['LOCK_GAME_BIO','LOCK_GAME_PAYOFF','LOCK_GAME_VARIETY','LOCK_GAME_CHAMPIONSHIP','IDS_MAIN_MENU_BUTTON_BATTLE','IDS_MAIN_MENU_BUTTON_VARIETY','IDS_MAIN_MENU_BUTTON_STORY','IDS_MAIN_MENU_BUTTON_CHAMP']}
 context_keys-=set(keys);assert all(k in tables['en'] for k in context_keys)
 records=[dict(key=k,group=classify(k),languages={l:tables[l][k] for l in LANGS}) for k in keys]
 context_records=[dict(key=k,languages={l:tables[l][k] for l in LANGS},current_catalog014_draft=current.get('global_en:'+k),status='context_only_not_new_target; current drafts are not human-approved names') for k in tables['en'] if k in context_keys]
 conflicts=[dict(id='duds_german',keys=[k for k in keys if k.startswith('LOCK_OUTFIT_')],finding="All eight German sources say neue Trottelfreunde (new fool friends). English duds, French fringues, kind5 Alternate Outfit and alternate portrait texture establish clothes. Do not adopt German friends as the referent.",impact='Supporting-language conflict resolved by English and functional context; no source correction or Korean wording authored.'),dict(id='all_levels_advice',keys=[k for k in keys if k.startswith('LOCK_VAR_') and 'Ultra-Unlockness' in tables['en'][k]['raw_value']],finding='The all-level-five-star line is post-grant advice and playful general encouragement. It is not each episode grant predicate, and Ultra-Unlockness is not established as a separately named mode or reward.',impact='Keep advice separate from exact individual conditions in predicate_trace.'),dict(id='kind0_category',keys=['IDS_LOCK_TYPE_LEVEL'],finding='Category pointer table slot0 names this key, but 0x145BA0 skips category construction for kind0. The inspected generic branch instead emits NEW_LEVEL, without NOW_AVAILABLE.',impact='Do not claim this category key is rendered here or globally unused. Literal Level meaning is established; alternate consumer reachability is unresolved.')]
 conflicts.append(dict(id='soundstage_of_pain',keys=['LOCK_LEVEL_SURVIVAL2_S','LOCK_LEVEL_SURVIVAL3_S'],finding='Both success notices say Soundstage Of Pain, but reward title fields are IDS_NC_SURVIVAL_2_TITLE (Lights! Camera! Attack!) and IDS_NC_SURVIVAL_3_TITLE (Behind-The-Scenes Brawl). The phrase occurs only in those two English table rows.',impact='Preserve notification wording separately from actual stage-title identity. A named alternate title is not established. If a translation would choose a proper-name treatment rather than a descriptive phrase, that choice remains blocked pending context or explicit terminology decision.'))
 wordplay=[
 dict(key='LOCK_LEVEL_2_DELETED_S',phrase='Pole-ar Opposites',unit='level-unit:FOREST_DELETED',finding='The reward title is Four Poles And A Princess. Whole ordinary and NC instructions describe throwing/catching a princess to knock actors off their poles. Pole-ar evokes polar opposites using poles; no polar-climate setting is established.'),
 dict(key='LOCK_LEVEL_3_CLOSING_S',phrase='Haunted A-Maze-Ment',unit='level-unit:ADVENTURE_CLOSING',finding='The reward title is Tomb Robber. Whole instructions require stealing golden rings in a haunted tomb while avoiding invincible vampires. A-Maze-Ment combines amazement with maze; do not turn this into the different fog-following main feature.'),
 dict(key='LOCK_LEVEL_7_MAIN_S',phrase='Critical Smackdown',unit='level-unit:WAREHOUSE_MAIN',finding="Reward title Everybody's A Critic and critical wording are film-review wordplay. The full instructions identify jealous co-stars wanting the starring role and fighting two at a time, not a proven group of professional critics."),
 dict(key='LOCK_LEVEL_5_MAIN_S',phrase='Dino-Licious',unit='level-unit:DINOSAUR_MAIN',finding='Dino plus delicious/excitement wordplay. Whole stage has a runaway raft, flesh-eating piranhas and a Tyrannosaurus Rex guest star. No dinosaur meal or eating the dinosaur is stated.'),
 dict(key='LOCK_LEVEL_2_CLOSING_S',phrase='Royal Treatment',unit='level-unit:FOREST_CLOSING',finding='The player picks up/throws/catches the princess to knock ninjas from a platform. Royal treatment is comic princess-related wording, not a newly established royal audience, luxury service or medical procedure.'),
 dict(key='LOCK_LEVEL_6_DELETED_S',phrase='Unidentified Fighting Objects',unit='level-unit:SCIFI_DELETED',finding='A UFO/unidentified flying objects pun with Fighting substituted. Whole stage fights on a wobbling flying saucer and warns careless fighting causes falls. Do not silently normalize Fighting to Flying.'),
 dict(key='LOCK_VAR_LAM_1_S',phrase='Ultra-Unlockness',finding='Playful coinage for further unlocking. Repeated post-grant advice across21 episode messages, including the three Shao sources. The whole-series grant can occur without a literal all-five-stars test; not a named extra game mode.'),
 dict(key='LOCK_OUTFIT_LAM_S',phrase='new duds',finding='Colloquial clothes/outfit. Apply to each of eight named characters, not new friends, defective weapons or a change of actor identity.')]
 references=[]
 for p in ['extracted/jam/front_end_en/combatrules.fes','extracted/jam/front_end_en/gameoptions.fes','extracted/jam/front_end_en/gameplayoptions.fes','extracted/jam/front_end_en/varietycharacter.fes']:
  if (ROOT/p).exists():bb=read(p);references.append(dict(path=p,raw_hex=bb.hex(),text=bb.decode('cp1252')))
 char_menu=next(x for x in references if x['path'].endswith('/varietycharacter.fes'))
 menu_options=[]
 for n,match in enumerate(re.finditer(r'<OPTION\s+([^>]+)>',char_menu['text'])):
  attrs=dict(re.findall(r'(\w+)="([^"]*)"',match[1]));menu_options.append(dict(source_order=n,byte_offset=match.start(),raw_hex=char_menu['text'][match.start():match.end()].encode('cp1252').hex(),attributes=attrs))
 first_row=[x for x in menu_options if x['attributes'].get('gamevalue2')=='PLAYER_OUTFIT_ONE']
 assert len(first_row)==9
 ui_order=[x['attributes']['gamevalue'][7:] for x in sorted(first_row,key=lambda x:float(x['attributes']['horizontalposition']))]
 assert ui_order==['LAM','NINJA','CHIKI','CHOP','XUITAN','LUCY','SPANKY','CAPTAIN','ANG_WU']
 level_conditions=[]
 training_names={2:'WOODEN_COMBO1',3:'TAUNT',5:'WOODEN_COMBO2',22:'FAST_COUNTER'}
 for index in range(2,24):
  rr=rewards[index];key=rr['fields']['subtitle']['target']['text'];condition=dict(reward_index=index,key=key,target_title_key=rr['fields']['title']['target']['text'],condition=None)
  if index in training_names:condition['condition']=dict(mode='Ninja Challenge-origin training',training=training_names[index],requires=['challenge flag nonzero','corresponding NC training lock already clear','active rules virtual success or state+0x255 bypass','target still locked'],supplement=training_path)
  elif index==8:condition['condition']=dict(mode='Ninja Challenge dispatcher aggregate tail',requires=['warehouse MAIN prior rating at progression+0x7C == 0','all21 ratings +0x28..+0x78 >=4 (three survival stages plus18 scenes of levels0..5)','target still locked'],scope='valid ordinary retained state; not an all-five-star requirement')
  else:
   cspec=copy.deepcopy(byreward[index]['conditions'])
   for c in cspec:
    if (c['level'],c['scene']) in coordinate_units:
     cu=coordinate_units[c['level'],c['scene']];c['source_title']=tables['en'][cu['record_ids']['plain_title'].split(':',1)[1]]['raw_value']
   condition['condition']=dict(mode='Ninja Challenge',paths=cspec,requires='target still locked')
  level_conditions.append(condition)
 result=dict(schema_version=1,purpose='source-only93 remaining reward context; no new Korean, merge, product build, runtime or approval',scope=dict(targets=93,groups=counts,catalog014_count=753,catalog014_sha256=CAT_SHA,disjoint_from_catalog=True,existing_primary_denominator=1115,excluded_not_declared_unused=['Demo/Previews/Downloads/debug locks','already-reviewed BIO/PAYOFF/CHARACTER','four NC-training success strings']),records=records,logical_units=complete_units,related_context_records=context_records,all_reward_records=rewards,category_pointer_table=categories,level_context=level_snapshot,miniseries_context=mini_snapshot,predicate_context=dict(evidence_path=predicate_path,evidence_sha256=inputs[predicate_path]['sha256'],summary_path=summary_path,summary_sha256=inputs[summary_path]['sha256'],named_summary=named_conditions,nc_conditions=pred['nc_condition_mapping'],registrations=pred['registrations'],status='bounded instruction interpretation, not runtime; actor and persistence assumptions remain'),wordplay=wordplay,conflicts=conflicts,consumer=dict(operative_subtitle_route=operative,screen_title=dict(key='IDS_TITLE_UNLOCK',style_index=0,style='STYLE_TITLE',font='FONT_ORNATE',scale=1.0),generic_text=dict(IDS_UNLOCK_CONGRATULATIONS=dict(style_index=39,font='FONT_ORNATE',scale=0.9,branch='both'),IDS_UNLOCK_NEW_LEVEL=dict(style_index=40,font='FONT_SIMPLE',scale=0.9,branch='kind0'),IDS_UNLOCK_NEW_FEATURE=dict(style_index=40,font='FONT_SIMPLE',scale=0.9,branch='kind!=0'),IDS_UNLOCK_NOW_AVAILABLE=dict(style_index=40,font='FONT_SIMPLE',scale=0.9,branch='kind!=0')),category=dict(style_index=40,style='STYLE_UNLOCK_SMALL',font='FONT_SIMPLE',scale=0.9,condition='nonzero kind, valid table index'),source_styles=styles,screens=screens,related_screens=references,bounded_disassembly=dis,prior_rechecked_evidence=prior),source_order=dict(primary_targets=keys,rule='Source storage order is preserved in records; logical_units join reward, stage or series without changing source bytes.',level_progression=level_snapshot['source_progression_order'],miniseries_menu_actor_order=ACTORS,miniseries_source_title_actor_order=['LAM','NINJA','CHOP','SPANKY','CHIKI','CAPTAIN','XUI','SHAO','LUCY'],note='Lucy source titles occur last but menu/table actor index4. Source kind changes first whole-series message to kind9 for Candi/Captain/Shao; episodes2/3 remain kind8 table records, not proof they are individually queued.'),verification_counts=checks,translation_status=dict(new_drafts=0,new_official_Korean_names=0,current_names='Exact catalog014 snapshots only; independently reviewed development working drafts are not official or human-approved.',distribution_eligible=False),limits=['Static source and code evidence only; no runtime execution, actual display, animation, glyph capacity, controller behavior or successful persistence is claimed.','Actor mapping presumes valid selected state, valid allocations and ordinary route. Alternate writers, cheats and live object substitutions are not exhaustively excluded.','Queued rewards clear their individual status at unlock screen initialization, not at enqueue. Duplicate pending reward handling and failed saves remain unproven.','Serialization/restore covers126 status bytes and208 progression bytes in T:\\GameOptions.opt, not verified restart persistence on a chosen save device.','Previous evidence snapshots are historical bounded inputs. The explicit corrected list-first operative subtitle route supersedes their original generic-branch interpretation.','Current README/STATUS are not read or guarded. No fixed667 build or settings/control scope is modified.'],input_files=inputs,input_regions=regions)
 result['predicate_context']['training_supplement']=dict(path=training_path,sha256=inputs[training_path]['sha256'],snapshot=training,precedence='supersedes original summary unknown training flag and success-function identity; preserves counter-event/bypass limits')
 result['predicate_context']['level_grant_conditions']=level_conditions
 result['source_order']['actor_numeric_table_order']=result['source_order'].pop('miniseries_menu_actor_order')
 result['source_order']['miniseries_character_menu_left_to_right']=ui_order
 result['source_order']['miniseries_character_menu_source_options']=menu_options
 result['source_order']['miniseries_episode_menu_order']=[1,2,3]
 result['source_order']['note']='Three distinct orders: numeric actor/table order (Lucy index4), source title block order (Lucy last), and FES character-menu left-to-right order (Monkey third, Xui fifth, Lucy sixth). Per-actor episode menu is1/2/3. Whole-series first records use kind9; companion records kind8 do not prove separate queueing.'
 # Do not silently turn source snapshot validation into a whole-ISO verification claim.
 for p,b in cache.items():assert (ROOT/p).read_bytes()==b,p
 return result

def render(d):
 lines=['# Remaining reward context 001','','Source-only evidence for exactly93 unselected primary records. No Korean drafted, no source/catalog/build changes and no UI or runtime actions.','','## Scope and source identity','',f"Catalog014:753 records, SHA-256 {CAT_SHA}. All93 targets are disjoint.",f"Original XBE SHA-256 {XBE_SHA}.",'EN/FR/DE exact rows preserve raw bytes, offsets, internal quotes, controls, whitespace and physical order. Full23 stage and27 miniseries units, configurations, scripts and relevant waves are included and rechecked against original bytes. Current names and instructions are context only.','']
 for k,v in d['scope']['groups'].items():lines.append(f'- {k}: {v}')
 lines+=['','## Meaning and source conflicts','']
 for x in d['wordplay']:lines.append(f"- {x['phrase']}: {x['finding']}")
 for x in d['conflicts']:lines.append(f"- {x['id']}: {x['finding']} {x['impact']}")
 lines+=['','## Named actual conditions','','The source-bound predicate companion separates call candidates from direct flag writes. Named joins below use independently checked stage tables.']
 for group in ['episodes','outfits','combat_and_options']:
  for x in d['predicate_context']['named_summary'][group]:lines.append('- '+x['key']+': '+json.dumps(x['trigger'],ensure_ascii=False))
 lines+=['','All22 level reward predicates:']
 for x in d['predicate_context']['level_grant_conditions']:lines.append('- '+x['key']+': '+json.dumps(x['condition'],ensure_ascii=False))
 lines+=['','Seven notification sources (global Miniseries success and six whole-series companion episodes) have ordinary individual notification presentation unresolved, not globally unused. Literal source meaning is established independently; a presentation claim or build-scope exclusion is not. Four training-linked level grants now have mode, Ninja Challenge origin and exact success virtual predicates joined. Counter-event writers, target overrides and bypass provenance remain bounded limitations, not invented action-count or star requirements.','','## Source, table and menu order','',d['source_order']['note'],'Character menu left-to-right: '+', '.join(d['source_order']['miniseries_character_menu_left_to_right'])]
 lines+=['','## Actual field consumers','','- Reward success field+16 uses STYLE_SUBTITLE3 / SIMPLE0.8 through '+d['consumer']['operative_subtitle_route'],'- Reward title field+8 uses STYLE_UNLOCK_LARGE39 / ORNATE0.9. Category is STYLE_UNLOCK_SMALL40 / SIMPLE0.9 only for nonzero kind.','- Congratulations uses ORNATE0.9. NEW_LEVEL, NEW_FEATURE and NOW_AVAILABLE use SIMPLE0.9 with different kind0/nonzero branches. Screen title Fantastical Newness uses STYLE_TITLE0 / ORNATE1.0.','- No font assignment is derived from an ID suffix. Font family/style is not a verified Hangul layout or resource-residency claim.','','## Complete logical sources','']
 bykey={r['key']:r for r in d['records']+d['related_context_records']}
 for u in d['logical_units']:
  lines+=['### '+u['key'],'']
  for l in LANGS:lines.append(l.upper()+': '+bykey[u['key']]['languages'][l]['raw_value'])
  if 'title_key' in u:lines.append('Reward title: '+u['title_key']+' = '+bykey[u['title_key']]['languages']['en']['raw_value'])
  if 'level_unit' in u:
   lines.append('Complete stage source:')
   for role,key in u['level_unit']['record_ids'].items():
    if key and key.split(':',1)[1] in bykey:lines.append('- '+role+': '+bykey[key.split(':',1)[1]]['languages']['en']['raw_value'])
  if 'miniseries_unit' in u:
   for role,r in u['miniseries_unit']['english'].items():lines.append('- '+role+': '+r['raw_value'])
  lines.append('')
 lines+=['## Verification and limits','','Run python -B work/remaining_reward_context_001/build_context.py --check. Run test_context.py for independent structural/mutation cases. Predicate_trace is a separately hashed, byte-rechecked companion.','']+['- '+x for x in d['limits']]
 return ('\n'.join(lines)+'\n').encode('utf-8')

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--create',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args();d=build()
 out={'context.json':blob(d),'context.md':render(d),'source_guards.json':blob(dict(files=d['input_files'],regions=d['input_regions']))}
 if a.create:
  for name in out:assert not (HERE/name).exists(),name
  for name,bb in out.items():
   with (HERE/name).open('xb') as f:f.write(bb)
 if a.check:
  for name,bb in out.items():assert (HERE/name).read_bytes()==bb,name
 print(json.dumps(dict(status='PASS',target_count=93,checks=d['verification_counts'],hashes={name:sha(bb) for name,bb in out.items()})))
if __name__=='__main__':main()
