"""Static-only design inputs. Writes its own JSON/Markdown, never game assets."""
from pathlib import Path
import json,hashlib,struct,re,capstone,collections
ROOT=Path(__file__).resolve().parents[2]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 snapshots={}
 def read(p):
  p=str(p).replace('\\','/');b=(ROOT/p).read_bytes();snapshots[p]=sha(b);return b
 def load(p):return json.loads(read(p))
 b=read('extracted/disc/default.xbe');assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
 u=lambda o:struct.unpack_from('<I',b,o)[0]
 ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
 def off(v):
  s=next(s for s in ss if s[1]<=v<s[1]+s[4]);return s[3]+v-s[1]
 def string(v):return b[off(v):].split(b'\0')[0].decode('ascii')
 prior=load('work/analysis/ui_font_consumers_001.json');assets=load('work/analysis/font_asset_loading_001.json')
 styles={m[1]:{'font':re.search(r'Font \( FONT (\w+) \)',m[2])[1],'source_block':m[0]} for m in re.finditer(r'CFontStyleTemplate (\w+)\s*\{([^}]+)}',read('extracted/jam/global_en/fontstyle.txt').decode('ascii'))}
 ranges=[('toggle_dispatch',0x14de90,0x14dead),('toggle_other_dispatch',0x14e448,0x14e465),('toggle_factory',0x150290,0x1502ae),('toggle_constructor',0x153bf0,0x153dcd),('soundtrack_dispatch',0x14dbf0,0x14dc28),('soundtrack_constructor',0x153110,0x1532b9),('soundtrack_attribute_delegate',0x153320,0x153381),('toggle_attribute_delegate',0x154610,0x15464a),('toggle_subtitle_attribute',0x154858,0x154880),('toggle_subtitle_getter',0x1560c0,0x156110),('toggle_state_styles',0x155092,0x155101),('toggle_text_creation',0x1555d0,0x155636),('toggle_initialization',0x1556f0,0x155720),('negativebuttontext',0x14f9ff,0x14fa2f),('numeric_style_lookup',0x138150,0x1384f5),('style_loader',0x137b20,0x137d0f)]
 md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);evidence=[]
 for name,a,z in ranges:
  raw=b[off(a):off(a)+z-a];ins=list(md.disasm(raw,a));assert sum(x.size for x in ins)==len(raw),(name,hex(ins[-1].address))
  evidence.append({'id':name,'va_start':hex(a),'file_offset':off(a),'bytes_hex':raw.hex(),'instructions':[{'va':hex(i.address),'bytes_hex':i.bytes.hex(),'mnemonic':i.mnemonic,'operands':i.op_str} for i in ins]})
 # Numeric identities independently decoded from code comparison/return branches.
 numeric={}
 instructions=list(md.disasm(b[off(0x138150):off(0x1384f5)],0x138150));current=None
 for i in instructions:
  if i.mnemonic=='mov' and i.op_str.startswith('edi, 0x'):current=string(int(i.op_str.split(', ')[1],16))
  if current and i.mnemonic=='mov' and i.op_str.startswith('eax, ') and i.address!=0x138163:numeric[int(i.op_str.split(', ')[1],0)]=current
  if i.address==0x13816c:numeric[0]=current
 assert {x:numeric[x] for x in [2,10,12]}=={2:'STYLE_ACTION_NEGATIVE',10:'STYLE_TOGGLE_TITLE',12:'STYLE_TOGGLE_TITLE_SELECT'}
 tables={}
 for name,a in [('toggle',0x2e9a18),('soundtrack',0x2eaf60)]:
  raw=b[off(a):off(a)+72];v=struct.unpack('<18I',raw);assert v[9]==0x1560c0
  tables[name]={'va':hex(a),'file_offset':off(a),'bytes_hex':raw.hex(),'slots':{hex(j*4):hex(x) for j,x in enumerate(v)}}
 expected_drafts={'ui_title_menu':'7cc4181ae2601cc9f3ca75fa7e7426a83168f13566f73871026333ac7e192b5f','ui_battle_flow':'497ae3ff1083b69b576b8715facb9b0d857a3ed8e61c407589760782ed1463b3','ui_settings':'8fc43be0376999e912981dee9a8dcd95e9f0193ab1d0ff53be537b7af7868798'}
 drafts={};records={}
 for name,count in [('ui_title_menu',21),('ui_battle_flow',14),('ui_settings',28)]:
  p=f'workspace/text/translation/{name}_draft_001.json';d=load(p);assert len(d['entries'])==count;assert snapshots[p]==expected_drafts[name]
  drafts[p]={'sha256':snapshots[p],'draft_id':d['draft_id'],'count':count}
  for e in d['entries']:
   assert e['id'] not in records
   records[e['id']]={'id':e['id'],'wording_id':d['draft_id']+':'+e['id'],'draft_path':p,'draft_sha256':snapshots[p],'draft_text':e['draft_text'],'draft_text_utf8_sha256':sha(e['draft_text'].encode()),'references':[]}
 assert len(records)==63
 ctx=load('workspace/text/reports/translation_context_001/context_index.json')
 allrefs=[]
 for e in ctx['records']:
  if e['id'] in records and records[e['id']]['draft_path'].endswith('ui_title_menu_draft_001.json'):
   for x in e['fes_references']:
    f=ctx['source_files'][x['file_index']];allrefs.append((e['id'],dict(x,path=f['path']),f['sha256']))
 for name in ['ui_battle_flow','ui_settings']:
  p=f'workspace/text/reports/{name}_001/context.json';c=load(p);assert c['draft_sha256']==drafts[f'workspace/text/translation/{name}_draft_001.json']['sha256'];files={f['path']:f['sha256'] for f in c['files']}
  for e in c['entries']:
   if e['id'] in records:
    assert e['wording_id']==records[e['id']]['wording_id']
    for x in e['references']:allrefs.append((e['id'],x,files[x['path']]))
 route={('SCREEN','title'):0,('SCREEN','positivebuttontext'):1,('SCREEN','negativebuttontext'):2,('OPTION','text'):6,('OPTION','subtitle'):3,('OPTION','lock'):3,('STATIC','text'):18,('TOGGLE','text'):12,('TOGGLE','subtitle'):3,('SOUNDTRACK','text'):12,('SOUNDTRACK','subtitle'):3}
 seen=set()
 for key,x,h in allrefs:
  p=x['path'];assert sha(read(p))==h
  ident=(key,p,x['line'],x['tag'],x['attribute'])
  if ident in seen:continue
  seen.add(ident);idx=route.get((x['tag'],x['attribute']));unresolved=[]
  if x['attribute']=='lock':unresolved.append('Exact lock-record +0x0c to string-key join remains unproven. Retain conditional SIMPLE glyph demand.')
  if 'textstyle' in x['attributes']:idx=None;unresolved.append('Explicit textstyle override not joined.')
  if idx is None:unresolved.append('No proven consumer mapping. Retain glyph demand in unresolved bucket.')
  style=numeric.get(idx);font=styles[style]['font'] if style else None
  records[key]['references'].append({'source_path':p,'source_sha256':h,'line':x['line'],'tag':x['tag'],'attribute':x['attribute'],'attributes':x['attributes'],'default_style_index':idx,'style_name':style,'font':font,'conditional_style_indices':[10,12] if x['tag'] in ['TOGGLE','SOUNDTRACK'] and x['attribute']=='text' else ([6,7] if x['tag']=='OPTION' and x['attribute']=='text' else []),'unresolved':unresolved,'proof':'conditional_static_route' if x['attribute'] in ['subtitle','lock'] else 'static_constructor_or_factory_route','runtime_verified':False})
 def cps(s):return [f'U+{ord(c):04X}' for c in sorted(set(s))]
 def rep(s):
  s=''.join(sorted(set(s)));return {'characters':s,'codepoints':cps(s),'count':len(s),'hangul_syllables':''.join(c for c in s if '\uac00'<=c<='\ud7a3'),'hangul_count':sum('\uac00'<=c<='\ud7a3' for c in s)}
 candidate_path='work/font_ui_candidate_001/fe_font_system.abc';candidate=read(candidate_path)
 def codes(raw):
  n=struct.unpack_from('<I',raw,24)[0];assert len(raw)==28+n*24;v=[struct.unpack_from('<H',raw,28+i*24+22)[0] for i in range(n)];assert v[1:]==sorted(v[1:]);return set(v[1:])
 supplied=codes(candidate);families={};original=[]
 for a in assets['source_assets']:
  raw=read(a['abc_path']);assert sha(raw)==a['abc_sha256'];original.append(a)
 for font in ['FONT_ORNATE','FONT_NUMBER','FONT_SIMPLE','FONT_SYSTEM','UNRESOLVED']:
  selected=[r for r in records.values() if any((x['font'] or 'UNRESOLVED')==font for x in r['references'])];chars=''.join(r['draft_text'] for r in selected);v=rep(chars);v['wording_ids']=[r['wording_id'] for r in selected]
  v['missing_from_system_candidate']=rep(''.join(c for c in set(chars) if ord(c) not in supplied))
  if font!='UNRESOLVED':
   a=next(a for a in original if a['language']=='en' and a['font_index']==assets['font_enum'][font]);covered=codes(read(a['abc_path']));v['english_original_asset']=a;v['missing_from_own_original_abc']=rep(''.join(c for c in set(chars) if ord(c) not in covered))
  families[font]=v
 for r in records.values():r['required_repertoire']=rep(r['draft_text']);r['required_font_families']=sorted({x['font'] or 'UNRESOLVED' for x in r['references']})
 assert len(seen)==176
 assert families['FONT_ORNATE']['count']==99 and families['FONT_SIMPLE']['count']==153
 assert len([x for r in records.values() for x in r['references'] if x['unresolved']])==4
 out={'schema_version':2,'audit_id':'ui_font_requirements_002','runtime_verified':False,'design_approved':False,'distribution_eligible':False,'drafts':drafts,'entries':list(records.values()),'unique_wording_count':len(records),'deduplicated_reference_count':len(seen),'per_font_requirements':families,'combined_repertoire':rep(''.join(r['draft_text'] for r in records.values())),'candidate':{'path':candidate_path,'sha256':sha(candidate),'physical_font':'FONT_SYSTEM','codepoints':cps(''.join(chr(c) for c in supplied)),'metric_height':struct.unpack_from('<I',candidate,4)[0],'atlas_width_metadata':struct.unpack_from('<I',candidate,8)[0],'atlas_height_metadata':struct.unpack_from('<I',candidate,12)[0],'comparison_limit':'Membership only. Candidate is not routed to ORNATE or SIMPLE; even matching codes cannot satisfy those consumers.'},'style_numeric_identities':numeric,'style_definitions':{numeric[i]:styles[numeric[i]] for i in sorted(set(route.values())|{7,10,11,13})},'conditional_unresolved_requirements':[{'wording_id':r['wording_id'],'repertoire':r['required_repertoire'],'references':[x for x in r['references'] if x['unresolved']]} for r in records.values() if any(x['unresolved'] for x in r['references'])],'string_evidence':{hex(v):{'value':string(v),'file_offset':off(v),'bytes_hex':(string(v).encode()+bytes([0])).hex()} for v in [0x2eb51c,0x2eb544,0x2ebc2c,0x2eb384,0x2ef6b8,0x2ef6e8,0x2ef790]},'vtable_evidence':tables,'evidence':evidence,'original_assets_all_languages':original,'source_hashes':snapshots,'dependencies':['docs/ui_font_consumers_001.md','work/analysis/ui_font_consumers_001.json','docs/font_asset_loading_001.md','work/analysis/font_asset_loading_001.json'],'limits':['63 unapproved candidate wordings only; not final game corpus or active working set.','Explicit TOGGLE/SOUNDTRACK text and subtitle fields only; runtime values, imported soundtrack names and implicit subtitles are outside this corpus.','Four lock references (two unique wording IDs) have unresolved key joins; their full per-wording glyph requirements are retained in conditional_unresolved_requirements and conservatively included in SIMPLE. Empty UNRESOLVED family bucket means no unknown font family, not complete key reachability.','All state writers and overrides are not exhaustively excluded.','English asset residency, actual language selection, upload, glyph ink, layout and runtime rendering remain unverified.','No prose changes, source changes, candidate changes, UI, emulator, focus, input, or window operations.']}
 (ROOT/'work/analysis/ui_font_requirements_002.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 lines=['# UI font requirements 002','','Static design input only. All 63 unapproved wordings are deduplicated by stable wording ID. No candidate/source edits or runtime/UI work.','','## Proven additions','','- SCREEN negativebuttontext: 0x14FA1D pushes style 2. Code name lookup 0x13818F–0x1381AC returns 2 for STYLE_ACTION_NEGATIVE, FONT_ORNATE.','- TOGGLE: tag dispatch 0x14DEA8 calls factory 0x150290; it calls constructor 0x153BF0. Constructor 0x153CB8 stores style 12 at +0x48. SOUNDTRACK constructor 0x153110 calls that same constructor at 0x15311B.','- Style 12 is STYLE_TOGGLE_TITLE_SELECT by code comparison 0x138277 and return 0x13828B, not TXT declaration order. Conditional state writes at 0x15509A/0x1550AD choose 10/12. Style 10 is STYLE_TOGGLE_TITLE (code 0x13823D/0x138251). Both use ORNATE.','- TOGGLE/SOUNDTRACK text parsers delegate to base 0x15D460. Initialization 0x1556F0 calls title creation 0x1555D0, which reads +0x48 at 0x15560F and passes it to factory 0x137FD0 at 0x155624. Value styles 11/13 are separate; no dynamic values are silently added to the 63-wording corpus.','- Their subtitle parser 0x154858 compares subtitle and stores at +0x9C via 0x194DB0. Both vtables have slot +0x24 = 0x1560C0. Getter returns explicit +0x9C when nonempty; lock branches and fallback 0x154BE0 are distinct. SCREEN selected-item update and style-3 renderer are proven in audit 001. Therefore explicit subtitles conditionally use SIMPLE.','- Previous SCREEN/OPTION/STATIC routes remain applicable. OPTION may use styles 6/7, both ORNATE. Lock key join is still unresolved and its SIMPLE demand is retained conservatively.','','## Exact input identity','']
 for p,d in drafts.items():lines.append(f"- {p}: {d['count']} entries; SHA-256 {d['sha256']}")
 lines+=['',f"Unique wording IDs: {len(records)}. Deduplicated FES references: {len(seen)}. Combined codepoints: {out['combined_repertoire']['count']}; Hangul syllables: {out['combined_repertoire']['hangul_count']}.",'','## Per-font demand and original geometry','']
 for f,v in families.items():
  lines.append(f"- {f}: {len(v['wording_ids'])} wordings, {v['count']} codepoints, {v['hangul_count']} Hangul syllables.")
  if 'english_original_asset' in v:
   a=v['english_original_asset'];lines.append(f"  Original EN ABC metric height {a['metric_height']}; atlas metadata {a['atlas_width_metadata']}×{a['atlas_height_metadata']}; texture {a['texture_width']}×{a['texture_height']}. Missing from own original: {v['missing_from_own_original_abc']['count']}.")
  lines.append(f"  Missing even by membership in existing system candidate: {v['missing_from_system_candidate']['count']} codepoints ({v['missing_from_system_candidate']['hangul_count']} Hangul). Exact characters and U+ values are in JSON.")
 lines+=['','The system candidate is bound to SYSTEM, not ORNATE or SIMPLE. These set comparisons do not transfer its coverage across families. ABC +4 is geometry metric height; +8/+12 are atlas metadata, not interchangeable. Preserve per-family metrics as design inputs; no font choice, atlas change or shortening is approved here.','','## Reproduction and limits','','Run `python workspace/scripts/analyze_ui_font_requirements.py`. It verifies exact source/context hashes, deduplicates reused wording, decodes bounded instruction ranges fully, validates ABC record sizes/order and checks unchanged input bytes after writing only this report and its JSON. JSON contains exact per-wording text hashes, FES references, full per-font Unicode repertoires/missing sets, numeric style evidence, vtables and EN/DE/FR source metrics.','']+['- '+s for s in out['limits']]
 (ROOT/'docs/ui_font_requirements_002.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 for p,h in snapshots.items():assert sha((ROOT/p).read_bytes())==h,p
 assert all(r['references'] for r in records.values());assert json.loads((ROOT/'work/analysis/ui_font_requirements_002.json').read_text('utf-8'))['unique_wording_count']==63
 print(json.dumps({'wordings':len(records),'references':len(seen),'fonts':{f:{'codepoints':v['count'],'hangul':v['hangul_count'],'missing_candidate':v['missing_from_system_candidate']['count']} for f,v in families.items()},'unchanged_inputs':len(snapshots)}))
if __name__=='__main__':main()


