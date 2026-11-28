"""Prepare fixed residual117 source context. Create-only outputs; --check never writes.
No Korean authoring, adopted aliases, source/build/save/UI/process interaction.
"""
from pathlib import Path
import argparse,collections,copy,hashlib,json,re,struct
import capstone
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
LANGS=['en','fr','de']
CAT='workspace/text/reports/draft_worklist_014.json'
CAT_SHA='e359f178bbcb51344b0c1664efbd757e008999b0a78051de92cb89e410dfcce4'
SRC_SHA='96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149'
XBE_SHA='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
HINTS=['IDS_TRAIN_WOOD_SUB','IDS_REDNINJA_HINT_SUB','IDS_BLINDNINJA_HINT_SUB']
PROTECTED=['IDS_FRACTION_SEPERATOR','IDS_FINAL_CUT_SEPERATOR','IDS_TIME_SEPERATOR','IDS_FC_BLOCKS_TOP_OUT']+['IDS_PLAYER_'+x+y for x in ['ONE','TWO','THREE','FOUR','CPU'] for y in ['','_SHORT']]
PRIOR={
'ui_font':'work/analysis/ui_font_consumers_001.json',
'font_assets':'work/analysis/font_asset_loading_001.json',
'training_HUD':'work/analysis/training_text_consumers_002.json',
'escape':'work/analysis/inf_escape_policy_001.json',
'wood_dynamic':'work/analysis/dynamic_training_text_001.json',
'finalcut':'work/analysis/finalcut_consumers_001.json',
'save_context':'work/analysis/level_save_alias_context_002.json',
'save_compatibility':'work/analysis/level_save_alias_compatibility_001.json',
'instruction':'work/analysis/instruction_text_consumer_002.json',
'combat':'work/combat_training_context_001/combat_training_context_001.json',
'level':'work/analysis/level_instruction_context_001.json',
'miniseries':'work/analysis/miniseries_context_001.json',
'unlock_percentage':'work/results_statistics_context_001/value_trace/adjunct_001.json',
'population':'work/analysis/text_population_survey_001.json',
'longtext':'work/analysis/frontend_longtext_extraction_001.json',
'warning':'work/remaining_frontend_context_001/warning_trace/evidence.json',
'cursor_toggle':'work/remaining_frontend_context_001/warning_trace/adjunct_001_evidence.json'}
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def parse(bb,lang):
 assert bb[:2]==b'\xff\xfe';out={};offset=2
 for order,line in enumerate(bb[2:].decode('utf-16le').splitlines(keepends=True)):
  raw=line.encode('utf-16le');assert bb[offset:offset+len(raw)]==raw
  m=re.fullmatch(r'(?P<prefix>(?P<key>[A-Za-z0-9_]+)\s*=\s*")(?P<value>.*)(?P<suffix>"\s*)',line)
  if m:
   k=m['key'];assert k not in out
   out[k]=dict(id=f'global_{lang}:{k}',key=k,source_path=f'extracted/jam/global_{lang}/strings.inf',physical_order=order,line_offset=offset,line_size=len(raw),raw_line_hex=raw.hex(),raw_line_sha256=sha(raw),prefix=m['prefix'],raw_value=m['value'],suffix=m['suffix'],controls=[dict(character_offset=x.start(),token=x[0]) for x in re.finditer(r'\\.|<[^>]*>',m['value'])],literal_newline_segments=m['value'].split(r'\n'))
  else:assert line.strip() in ('','[strings]')
  offset+=len(raw)
 assert offset==len(bb)
 return out

def category(k,v):
 if v=='':return 'english_empty_hold'
 if v.startswith('TBD'):return 'placeholder_source_hold'
 if k.endswith('_SAVE') or k=='IDS_FC_SAVE_NAME':return 'save_related_hold'
 if k in PROTECTED:return 'protected_nonprose'
 if k in HINTS:return 'training_hint'
 return 'other_nonempty_UI'

def validate_partition(allkeys,groups,residual):
 seen=set()
 for name,keys in groups.items():
  assert len(keys)==len(set(keys)),('duplicate',name)
  assert not seen&set(keys),('overlap',name)
  assert set(keys)<=set(allkeys),('unknown',name)
  seen.update(keys)
 assert len(residual)==len(set(residual))
 assert residual==[k for k in allkeys if k not in seen], 'residual mismatch/order'
 assert seen|set(residual)==set(allkeys)

def build():
 inputs={};cache={};source_slices=[]
 def read(p,expected=None):
  assert p not in ('README.md','docs/STATUS.md')
  if p not in cache:
   cache[p]=(ROOT/p).read_bytes();inputs[p]=dict(size=len(cache[p]),sha256=sha(cache[p]))
  if expected:assert sha(cache[p])==expected,(p,'input changed')
  return cache[p]
 def jr(p,expected=None):return json.loads(read(p,expected))
 source=jr('workspace/text/source/global_en_strings.json',SRC_SHA);cat=jr(CAT,CAT_SHA)
 settings=jr('work/settings_control_context_001/context.json')
 rewards=jr('work/remaining_reward_context_001/context.json')
 results=jr('work/results_statistics_context_001/context.json')
 groups=dict(catalog014=[r['id'].split(':',1)[1] for r in cat['records']],settings82=settings['scope']['primary_keys_in_source_order'],rewards93=[r['key'] for r in rewards['records']],results70=[r['key'] for r in results['entries']])
 allkeys=[r['key'] for r in source['records']];done=set().union(*map(set,groups.values()));keys=[k for k in allkeys if k not in done]
 validate_partition(allkeys,groups,keys)
 assert [len(allkeys),len(keys)]+[len(v) for v in groups.values()]==[1115,117,753,82,93,70]
 current={r['id']:r for r in cat['records']}
 ledger=jr('workspace/text/translation/ko_strings.json');ledger_map={r['id']:r for r in ledger['entries']}
 tables={l:parse(read(f'extracted/jam/global_{l}/strings.inf'),l) for l in LANGS}
 for r in source['records']:
  q=tables['en'][r['key']];assert q['raw_line_hex']==r['raw_line_hex'] and q['line_offset']==r['line_offset']
 assert all(k in tables[l] for l in LANGS for k in keys)
 xbe=read('extracted/disc/default.xbe',XBE_SHA);u=lambda o:struct.unpack_from('<I',xbe,o)[0]
 sections=[struct.unpack_from('<9I',xbe,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
 def off(v,n=1):
  ss=[s for s in sections if s[1]<=v and v+n<=s[1]+s[4]];assert len(ss)==1,(hex(v),n)
  return ss[0][3]+v-ss[0][1]
 def va(o):
  ss=[s for s in sections if s[3]<=o<s[3]+s[4]];assert len(ss)==1
  return ss[0][1]+o-ss[0][3]
 def raw(v,n):return xbe[off(v,n):off(v,n)+n]
 def region(v,n):return dict(va=hex(v),file_offset=off(v,n),raw_hex=raw(v,n).hex(),sha256=sha(raw(v,n)))
 def cs(v):
  o=off(v);z=xbe.index(0,o);return xbe[o:z].decode('ascii')
 md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
 ranges=[('red_hint_producer',0x7ab50,0x7ac6d),('blind_hint_producer',0x7af10,0x7afe0),('level_full_mini_selector',0x159a61,0x159ac5),('level_style_enum',0x1382b1,0x138308),('level_style_load',0x137c47,0x137c83),('character_subtitle_dispatch',0x14f7cf,0x14f834),('player_marker_factory',0x15d260,0x15d2e7),('lock_demo_binding',0x103885,0x1038da),('lock_incomplete_binding',0x103916,0x10396b),('lock_previews_binding',0x1039a7,0x1039fc),('lock_online_binding',0x103a38,0x103a8d)]
 dis=[]
 for name,a,z in ranges:
  ins=list(md.disasm(raw(a,z-a),a));assert sum(i.size for i in ins)==z-a,(name,hex(ins[-1].address+ins[-1].size))
  dis.append(dict(name=name,**region(a,z-a),instructions=[dict(va=hex(i.address),raw_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
 assert cs(0x303108)=='IDS_REDNINJA_HINT_SUB' and cs(0x302f70)=='IDS_BLINDNINJA_HINT_SUB'
 assert struct.unpack('<f',raw(0x30a9a8,4))[0]==3.0
 literal={}
 for k in keys:
  hits=[]
  for m in re.finditer(re.escape(k.encode()+b'\0'),xbe):
   if m.start()>0 and xbe[m.start()-1]!=0:continue
   v=va(m.start());refs=[dict(va=hex(va(x.start())),file_offset=x.start()) for x in re.finditer(re.escape(struct.pack('<I',v)),xbe)]
   hits.append(dict(**region(v,len(k)+1),pointer_candidates=refs))
  literal[k]=dict(exact_ascii_NUL=hits,exact_utf16_NUL_offsets=[m.start() for m in re.finditer(re.escape(k.encode('utf-16le')+b'\0\0'),xbe)])
 prior={};rechecked=0
 def verify_xbe(node):
  nonlocal rechecked
  if isinstance(node,list):
   for n in node:verify_xbe(n)
  elif isinstance(node,dict):
   addr=node.get('va',node.get('va_start',node.get('start_va')))
   bb=node.get('raw_hex',node.get('bytes_hex'))
   pos=node.get('file_offset')
   if isinstance(addr,str) and addr.startswith('0x') and isinstance(bb,str) and pos is not None:
    data=bytes.fromhex(bb);v=int(addr,16);assert off(v,len(data))==pos and raw(v,len(data))==data;rechecked+=1
   for child in node.values():
    if isinstance(child,(list,dict)):verify_xbe(child)
 for label,path in PRIOR.items():
  x=jr(path);verify_xbe(x);prior[label]=dict(path=path,sha256=inputs[path]['sha256'])
 # Existing saved-alias evidence is linked unchanged, never adopted or migrated.
 for path in ['docs/level_save_alias_context_002.md','docs/level_save_alias_compatibility_001.md','docs/finalcut_consumers_001.md','docs/ui_font_consumers_001.md','docs/training_text_consumers_002.md']:read(path)
 original=jr('work/analysis/extraction_manifest.json');jam=jr('work/analysis/jam_containers.json')
 ext={x['member']:x for x in original['files']};members={m['extracted_path'].replace('\\','/'):(c,m) for c in jam['containers'] for m in c['members']}
 identity=jr(PRIOR['level'])['source_identity'];iso=ROOT/identity['iso_relative_path'];assert iso.stat().st_size==identity['iso_size']
 im=identity['objects_member_inventory']
 with iso.open('rb') as h:h.seek(im['offset']);objects=h.read(im['size'])
 assert sha(objects)==identity['objects_member_sha256']
 source_slices.append(dict(path=identity['iso_relative_path'],file_size=iso.stat().st_size,offset=im['offset'],size=im['size'],sha256=sha(objects)))
 verified_groups=set();joins={}
 def verify_member(path):
  c,m=members[path];g=c['container'];meta=ext[g]
  if g not in verified_groups:
   with iso.open('rb') as h:h.seek(meta['source_offset']);bb=h.read(meta['size'])
   assert sha(bb)==meta['sha256']==c['sha256'];cache['@group:'+g]=bb;verified_groups.add(g)
   source_slices.append(dict(path=identity['iso_relative_path'],file_size=iso.stat().st_size,offset=meta['source_offset'],size=meta['size'],sha256=sha(bb)))
  bb=read(path);assert sha(bb)==m['sha256'] and bb==cache['@group:'+g][m['offset']:m['offset']+m['size']]
  joins[path]=dict(group=g,member_offset=m['offset'],size=m['size'],sha256=sha(bb))
 for l in LANGS:verify_member(f'extracted/jam/global_{l}/strings.inf')
 selected_names=re.compile(r'(?:.*character.*|.*pause.*|.*warncontroller.*|warnload|confirmdemoquit|finalcutintro|.*attract.*|specialfeatures|specialtrailer|specialcredits|specialdemos|mainmenu(?:_demo)?|.*level.*|unlockgeneric|.*training.*|trainresult.*)\.fes')
 all_scan=[];screens=[];support=set();source_txt=[]
 for folder in sorted((ROOT/'extracted/jam').iterdir()):
  if not folder.is_dir() or not (any(folder.name.endswith('_'+l) for l in LANGS) or folder.name.endswith('_common')):continue
  lang=folder.name.rsplit('_',1)[-1]
  for f in sorted(folder.iterdir()):
   if f.suffix not in ['.fes','.txt']:continue
   path=f.relative_to(ROOT).as_posix();bb=read(path);txt=bb.decode('cp1252');verify_member(path)
   tokens=list(dict.fromkeys(re.findall(r'\b[A-Z][A-Z0-9_]+\b',txt)));targets=[k for k in keys if k in tokens]
   all_scan.append(dict(path=path,sha256=sha(bb),target_keys=targets))
   if f.suffix=='.txt':
    if targets:source_txt.append(dict(path=path,raw_hex=bb.hex(),text=txt,target_keys=targets))
    continue
   if targets or selected_names.fullmatch(f.name):
    comments=[(m.start(),m.end()) for m in re.finditer(r'<!--.*?-->',txt,re.S)]
    tags=[dict(tag=m[1],byte_offset=m.start(),raw_hex=bb[m.start():m.end()].hex(),text=m[0],inside_XML_comment=any(a<=m.start()<z for a,z in comments),attributes=dict(re.findall(r'(\w+)\s*=\s*"([^"]*)"',m[2]))) for m in re.finditer(r'<(\w+)\b([^>]*?)>',txt)]
    refs=[k for k in tokens if k in tables['en']];support.update(refs)
    screens.append(dict(path=path,language=lang,sha256=sha(bb),raw_hex=bb.hex(),text=txt,tags=tags,referenced_source_keys=refs,target_keys=targets))
 # Complete source family context and neighboring records, rather than isolated sentence snippets.
 for idx,k in enumerate(allkeys):
  if k in keys:support.update(allkeys[max(0,idx-2):idx+3])
 support.update(k for k in allkeys if k.startswith(('IDS_TRAIN_','IDS_COMBAT_','IDS_ACTION_','IDS_PLAYER_','PLAYER_','IDS_PAUSE_','IDS_CONFIRM_DEMO_','IDS_SPECIAL_','IDS_SPECAIL_','IDS_FC_','IDS_FINALCUT_')))
 support-=set(keys)
 styles={}
 for lang in LANGS:
  path=f'extracted/jam/global_{lang}/fontstyle.txt';bb=read(path);verify_member(path);txt=bb.decode('cp1252')
  styles[lang]=[dict(source_path=path,byte_offset=m.start(),raw_hex=bb[m.start():m.end()].hex(),name=m[1],text=m[0],font=re.search(r'Font\s*\( FONT (\w+) \)',m[2])[1]) for m in re.finditer(r'CFontStyleTemplate (\w+)\s*\{([^}]+)\}',txt)]
 ot=objects.decode('cp1252');oblocks=[]
 for m in re.finditer(r'(C\w+)\s+(\w+)\s*\{[^}]*\}',ot):
  if m[2] in ['PLAYER_TEAM','MiddleNinjaTemplate','BlindNinjaTemplate']:
   bb=objects[m.start():m.end()];oblocks.append(dict(type=m[1],name=m[2],source='source-disc:objects.txt',byte_offset=m.start(),raw_hex=bb.hex(),sha256=sha(bb),text=m[0]))
 assert len(oblocks)==3
 def routes(k):
  found=[]
  for f in screens:
   for tag in f['tags']:
    for a,v in tag['attributes'].items():
     if v==k:
      style=None
      if tag['tag']=='SCREEN' and a=='title':style='STYLE_TITLE / FONT_ORNATE'
      if tag['tag']=='OPTION' and a=='text':style='STYLE_OPTION or STYLE_OPTION_COMPLETE / FONT_ORNATE'
      if tag['tag']=='OPTION' and a in ['subtitle','lock']:style='STYLE_SUBTITLE / FONT_SIMPLE; lock conditional on object and state'
      if tag['tag']=='STATIC' and a=='text':style=tag['attributes'].get('textstyle','STYLE_STATIC')+'; see exact source style declaration and keyed style override'
      found.append(dict(kind='source_FES_attribute',path=f['path'],tag=tag['tag'],attribute=a,attributes=tag['attributes'],inside_XML_comment=tag['inside_XML_comment'],byte_offset=tag['byte_offset'],style=style))
  if k in ['IDS_CHAR_SUBTITLE_ADD_PLAYER','IDS_CHAR_SUBTITLE_ADD_CPU']:found.append(dict(kind='cursor_dead_complete',source=PRIOR['cursor_toggle'],style='STYLE_CURSOR_INSTRUCTION9 / FONT_ORNATE0.65',limit='exact numerical state and visibility predicates proved; full human/CPU state transitions held'))
  if k in ['IDS_REDNINJA_HINT_SUB','IDS_BLINDNINJA_HINT_SUB']:found.append(dict(kind='HUD_producer',selector='red_hint_producer' if 'RED' in k else 'blind_hint_producer',queue='0x16FFE0 with HUD[0x38DA3C]+0x230',style='STYLE_HUD_SUBTITLE4 / FONT_SIMPLE0.9',escape_context=4))
  if k in ['IDS_LEVEL_DESC_FULL','IDS_LEVEL_DESC_MINI']:found.append(dict(kind='level_selector',selector='0x159A98..0x159AB5',condition='selected entry field+4 equals0' if k.endswith('FULL') else 'selected entry field+4 nonzero',style='index15 STYLE_LEVEL_RANK / FONT_ORNATE',limit='inspected widget field+0x134==2 branch; no claim that every nonzero mode is a playable Short Film'))
  if k in ['IDS_CHAR_ADD_HUMAN_SUB','IDS_CHAR_ADD_CPU_SUB','IDS_CHAR_AUTO_COMP_SUB']:found.append(dict(kind='character_subtitle_state_dispatch',selector='0x14F7CF..0x14F833',style='STYLE_SUBTITLE3 / FONT_SIMPLE0.8',limit='exact type/state conditions in disassembly; physical Start-to-state transition not fully traced'))
  if k=='IDS_UNLOCKED':found.append(dict(kind='two_unlock_progress_formatters',source=PRIOR['unlock_percentage'],sites=['0x1457C0','0x1522A0'],style='STYLE_UNLOCK_PROGRESS_BAR42 and STYLE_UNLOCK_PROGRESS41 / FONT_ORNATE',limit='numeric suffix, not a standalone universal reward title'))
  if k.endswith('_SAVE'):found.append(dict(kind='persisted_alias',source=PRIOR['save_context'],compatibility=PRIOR['save_compatibility'],status='held; no alias replacement or save migration selected'))
  if k.startswith('PLAYER_TEAM_'):found.append(dict(kind='source_enum_member',source='objects.txt CEnum PLAYER_TEAM',related_screen='battlecharactersteam/champcharactersteam TOGGLE PLAYER_n_TEAM SPECIAL_TEAM',generic_consumer=PRIOR['cursor_toggle'],style='generic TOGGLE style11/13 FONT_ORNATE0.7',limit='generic property conversion-to-INF path proved; specific PLAYER_TEAM descriptor/conversion linkage held'))
  if k in PROTECTED:found.append(dict(kind='preserve_source_nonprose',source_value=tables['en'][k]['raw_value'],dynamic='player_marker_factory' if k.endswith('_SHORT') else 'see linked Final Cut or statistic evidence; unshortened player markers have no exact joined consumer'))
  if k.startswith('IDS_CONTROL_DISCONNECT_') or k=='IDS_WARNING_LOAD':found.append(dict(kind='warning_trace',path='warning_trace/evidence.json',status='source_bound_system_route; exact frontend/game selectors and remaining limits in warning report'))
  return found
 entries=[]
 for k in keys:
  r=dict(key=k,id='global_en:'+k,category=category(k,tables['en'][k]['raw_value']),languages={l:tables[l][k] for l in LANGS},canonical_ledger=ledger_map['global_en:'+k],current_catalog014_draft=None,routes=routes(k),language_nonempty={l:bool(tables[l][k]['raw_value']) for l in LANGS},new_translation=None,human_approved=False,build_selected=False,runtime_verified=False)
  if r['category']=='english_empty_hold':r['disposition']='Preserve English empty.19 of33 English-empty rows retain German text; this is a source-language discrepancy, not permission to backfill. Source emptiness is not a consumer absence proof.'
  elif r['category']=='placeholder_source_hold':r['disposition']='Hold unfinished source prose. Do not author a fictional Ninja Team rules explanation or translate TBD into a shipping rule.'
  elif r['category']=='save_related_hold':r['disposition']='Hold persistence/compatibility decision. IDS_FC_SAVE_NAME has trailing U+0020 and unresolved consumer;14 aliases are persisted metadata/name-hash inputs, not ordinary UI labels.'
  elif r['category']=='protected_nonprose':r['disposition']='Preserve exact source player identifiers/scale prefixes or separator/number. No Korean prose target.'
  elif not r['routes']:r['disposition']='Source meaning available, consumer/placement unresolved; bounded hold on product/visibility claim, not an unused exclusion.'
  else:r['disposition']='Source context available; inspect group-specific uncertainty before authoring. Not human approved or runtime verified.'
  entries.append(r)
 counts=dict(sorted(collections.Counter(e['category'] for e in entries).items()));assert counts==dict(english_empty_hold=33,other_nonempty_UI=51,placeholder_source_hold=1,protected_nonprose=14,save_related_hold=15,training_hint=3)
 result=dict(schema_version=1,context_id='remaining-frontend-context-001',source_only=True,new_Korean_authored=False,runtime_verified=False,scope=dict(exact_primary_source_count=1115,residual_count=117,partition_groups=groups,keys_in_source_order=keys,category_counts=counts,not_whole_game=True),entries=entries,supporting_records=[dict(key=k,languages={l:tables[l][k] for l in LANGS},current_catalog014_draft=current.get('global_en:'+k),role='unchanged supporting context only') for k in allkeys if k in support],full_functional_screens=screens,bounded_FES_TXT_scan=all_scan,source_TXT_hits=source_txt,objects_source_blocks=oblocks,source_fontstyles=styles,literal_XBE_evidence=literal,bounded_disassembly=dis,hint_timer_comparison=region(0x30a9a8,4),prior_evidence_links=prior,prior_XBE_regions_rechecked=rechecked,source_member_joins=joins,source_disc_slices=source_slices,full_ISO_rehashed=False,inputs=inputs)
 return result

def render(r):
 lines=['# Remaining frontend source context 001','','Source-only, no Korean prose authored, no build/save/UI/runtime action.','',f"Exactly117 residual records from global_en1115 after disjoint catalog753, settings82, reward93 and result/statistics70. Categories: {r['scope']['category_counts']}",'','Read findings.md for conclusions and uncertainty; source_reader.md contains all source units and whole relevant screens. Literal search results are bounded observations, not unused declarations.','', '## All residual records']
 for e in r['entries']:
  lines+=['','### '+e['key'],e['category']+'; '+e['disposition']]
  for l,s in e['languages'].items():lines.append('- '+l.upper()+': '+json.dumps(s['raw_value'],ensure_ascii=False))
  lines.append('- Source routes: '+str(len(e['routes']))+'; exact attributes/evidence in context.json.')
 return ('\n'.join(lines)+'\n').encode('utf-8')

def reader(r):
 out=['# Complete source reader','','Raw UTF-16 lines/offsets/hashes and FES bytes are in context.json. Literal backslashes below are source controls, not physical keys. Existing Korean is supporting catalog014 context only.']
 for e in r['entries']+r['supporting_records']:
  out+=['','## '+e['key']]
  for l,s in e['languages'].items():out+=['',l.upper()+': '+s['prefix']+s['raw_value']+s['suffix'].rstrip('\r\n')]
  if e.get('current_catalog014_draft'):out+=['','Current catalog014 record: '+json.dumps(e['current_catalog014_draft'],ensure_ascii=False)]
 out+=['','## Complete relevant FES']
 for f in r['full_functional_screens']:out+=['','### '+f['path'],'',f['text']]
 out+=['','## Source objects blocks']
 for b in r['objects_source_blocks']:out+=['','### '+b['name'],'',b['text']]
 return ('\n'.join(out)+'\n').encode('utf-8')

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');a=ap.parse_args();r=build()
 outputs={'context.json':blob(r),'context.md':render(r),'source_reader.md':reader(r),'source_guards.json':blob(dict(inputs=r['inputs'],source_disc_slices=r['source_disc_slices']))}
 if a.check:
  for name,b in outputs.items():assert (HERE/name).read_bytes()==b,(name,'reproduction mismatch')
 else:
  assert all(not (HERE/name).exists() for name in outputs),'create-only output exists'
  for name,b in outputs.items():(HERE/name).write_bytes(b)
 for p,v in r['inputs'].items():assert sha((ROOT/p).read_bytes())==v['sha256'],(p,'changed during analysis')
 print(json.dumps(dict(mode='check' if a.check else 'create',residual=len(r['entries']),support=len(r['supporting_records']),screens=len(r['full_functional_screens']),inputs=len(r['inputs']),rechecked_XBE=r['prior_XBE_regions_rechecked'],context_sha256=sha(outputs['context.json'])),indent=2))
if __name__=='__main__':main()

