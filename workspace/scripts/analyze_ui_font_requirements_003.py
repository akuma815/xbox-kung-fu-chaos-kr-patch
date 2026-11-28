"""101-draft static glyph-demand audit. No builds, GUI, source edits, or tests installed."""
from pathlib import Path
import json, hashlib, struct, re, capstone
from prepare_translation_context import parse_fes
R=Path(__file__).resolve().parents[2]
sha=lambda b:hashlib.sha256(b).hexdigest()
def main():
 snapshots={}
 def read(p):
  p=str(p).replace('\\','/');b=(R/p).read_bytes();snapshots[p]=sha(b);return b
 def load(p):return json.loads(read(p))
 def repertoire(s):
  s=''.join(sorted(set(s)));h=''.join(c for c in s if '\uac00'<=c<='\ud7a3')
  return dict(characters=s,codepoints=[f'U+{ord(c):04X}' for c in s],count=len(s),hangul_syllables=h,hangul_count=len(h))
 b=read('extracted/disc/default.xbe');assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
 u=lambda o:struct.unpack_from('<I',b,o)[0]
 sections=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
 def off(v):
  s=next(s for s in sections if s[1]<=v<s[1]+s[4]);return s[3]+v-s[1]
 def string(v):return b[off(v):].split(b'\0')[0].decode('ascii')
 prior=load('work/analysis/ui_font_requirements_002.json');assets=load('work/analysis/font_asset_loading_001.json')
 dependencies={p:load(p) for p in ['work/analysis/ui_font_consumers_001.json','work/analysis/finalcut_consumers_001.json','work/analysis/storage_warning_consumers_001.json','work/analysis/inf_escape_policy_001.json']}
 # Audit prior machine evidence against the immutable original, not just report prose.
 verified_ranges=0
 for d in [prior,assets,*dependencies.values()]:
  for e in d.get('evidence',[]):
   if 'bytes_hex' in e and 'file_offset' in e:
    raw=bytes.fromhex(e['bytes_hex']);assert b[e['file_offset']:e['file_offset']+len(raw)]==raw;verified_ranges+=1
 styles={m[1]:dict(font=re.search(r'Font \( FONT (\w+) \)',m[2])[1],source_block=m[0]) for m in re.finditer(r'CFontStyleTemplate (\w+)\s*\{([^}]+)}',read('extracted/jam/global_en/fontstyle.txt').decode('ascii'))}
 md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);evidence=[]
 ranges=[('numeric_styles',0x138150,0x1384f5),('style_loader_extended',0x137b20,0x137dbe),('soundtracksong_dispatch',0x14dcd0,0x14dd0e),('soundtracksong_constructor',0x1537d0,0x153837),('save_dispatch',0x14da50,0x14da85),('save_constructor',0x13a390,0x13a3e4),('list_dispatch',0x14ddb0,0x14ddec),('list_constructor',0x15a9a0,0x15aa59),('glyph_lookup',0x136330,0x13638b)]
 for name,a,z in ranges:
  raw=b[off(a):off(a)+z-a];ii=list(md.disasm(raw,a));assert sum(i.size for i in ii)==len(raw),(name,hex(ii[-1].address))
  evidence.append(dict(id=name,start=hex(a),end=hex(z),file_offset=off(a),bytes_hex=raw.hex(),instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ii]))
 numeric={};current=None
 for i in md.disasm(b[off(0x138150):off(0x1384f5)],0x138150):
  if i.mnemonic=='mov' and i.op_str.startswith('edi, 0x'):current=string(int(i.op_str.split(', ')[1],16))
  if current and i.mnemonic=='mov' and i.op_str.startswith('eax, ') and i.address!=0x138163:numeric[int(i.op_str.split(', ')[1],0)]=current
  if i.address==0x13816c:numeric[0]=current
 assert {k:numeric[k] for k in [12,14,21,22,31]}=={12:'STYLE_TOGGLE_TITLE_SELECT',14:'STYLE_LEVEL_NAME',21:'STYLE_FINAL_CUT_DETAILS',22:'STYLE_FINAL_CUT_BLOCKS',31:'STYLE_SYSTEM'}
 tables={}
 for name,a in [('soundtracksong',0x2eafa8),('finalcutload',0x2e99e8),('save',0x2eeb7c)]:
  raw=b[off(a):off(a)+48];v=struct.unpack('<12I',raw);tables[name]=dict(va=hex(a),file_offset=off(a),bytes_hex=raw.hex(),slots={hex(i*4):hex(x) for i,x in enumerate(v)})
 assert tables['soundtracksong']['slots']['0xc']=='0x153320' and tables['soundtracksong']['slots']['0x24']=='0x1560c0'
 assert tables['finalcutload']['slots']['0x24']=='0x15c670'
 cat=load('workspace/text/reports/draft_worklist_003.json');records={}
 for batch in cat['batches']:
  d=load(batch['draft']);assert snapshots[batch['draft']]==batch['draft_sha256']
  for e in d['entries']:
   assert e['id'] not in records
   records[e['id']]=dict(id=e['id'],wording_id=d['draft_id']+':'+e['id'],draft_path=batch['draft'],draft_sha256=batch['draft_sha256'],draft_text=e['draft_text'],text_sha256=sha(e['draft_text'].encode()),references=[],human_approved=False)
 assert len(records)==101
 selected={e['id'] for e in cat['records'] if e['selected_for_development_build']};assert len(selected)==63
 for k,r in records.items():r['selected_in_existing_iso002']=k in selected
 route={('SCREEN','title'):0,('SCREEN','positivebuttontext'):1,('SCREEN','negativebuttontext'):2,('OPTION','text'):6,('OPTION','subtitle'):3,('OPTION','lock'):3,('STATIC','text'):18,('TOGGLE','text'):12,('TOGGLE','subtitle'):3,('SOUNDTRACK','text'):12,('SOUNDTRACK','subtitle'):3,('SOUNDTRACKSONG','text'):12,('SOUNDTRACKSONG','subtitle'):3}
 manifest=load('work/analysis/jam_containers.json');mh={m['extracted_path'].replace('\\','/'):m['sha256'] for c in manifest['containers'] for m in c['members']}
 scan=[];screens=[]
 for group in ['front_end_en','global_en','global_common']:
  for p in sorted((R/'extracted/jam'/group).glob('*.fes')):
   rel=p.relative_to(R).as_posix();raw=read(rel);assert sha(raw)==mh[rel];scan.append(rel);tags=parse_fes(raw)
   for tag in tags:
    if tag['tag'] in ['SAVE','FINALCUTLOAD']:screens.append(dict(path=rel,**tag))
    for attr,value in tag['attributes'].items():
     key='global_en:'+(value or '')
     if key not in records:continue
     idx=route.get((tag['tag'],attr));notes=[]
     if 'textstyle' in tag['attributes'] and attr=='text':
      name=tag['attributes']['textstyle'];idx=next((i for i,n in numeric.items() if n==name),None)
     if attr=='lock':notes.append('Exact lock-record string-key join remains conditional, including LOCK_FINALCUTS; retain SIMPLE demand.')
     if idx is None:notes.append('Consumer not joined; do not assume font from tag name.')
     variants=[6,7] if tag['tag']=='OPTION' and attr=='text' else ([10,12] if tag['tag'] in ['TOGGLE','SOUNDTRACK','SOUNDTRACKSONG'] and attr=='text' else [idx])
     records[key]['references'].append(dict(kind='static_FES',source_path=rel,source_sha256=sha(raw),attribute=attr,**tag,style_indices=variants,font=styles[numeric[idx]]['font'] if idx is not None else 'UNRESOLVED',conditional=attr in ['subtitle','lock'],unresolved=notes))
 dynamic={
 'IDS_FC_SPACE_REMAINING':(22,'0x13a847..0x13a850; SAVE widget label independent from numeric count'),
 'IDS_FC_SAVED_AS':(21,'0x13a783..0x13a792; SAVE success branch keyed factory, object +0xdc'),
 'IDS_FINALCUT_NONE':(14,'0x15b4f3..0x15b51d; empty FINALCUTLOAD list keyed factory'),
 'IDS_BUTTON_DELETE':(12,'0x15b697..0x15b739; FINALCUTLOAD dynamic delete action'),
 'IDS_FINALCUT_SUB_PICK':(3,'FINALCUTLOAD vtable 0x2e99e8 +0x24 = 0x15c670; live-record branch returns key at 0x15c697; SCREEN subtitle dispatch 0x14f6f0..0x14f834 to style 3'),
 'IDS_FINALCUT_SUB_NONE':(3,'FINALCUTLOAD vtable 0x2e99e8 +0x24 = 0x15c670; no-live/zero-count branch returns key at 0x15c690; same SCREEN style 3 subtitle dispatch')}
 for key,(idx,proof) in dynamic.items():
  records['global_en:'+key]['references'].append(dict(kind='dynamic_code',style_indices=[idx],font=styles[numeric[idx]]['font'],proof=proof,conditional=True,unresolved=[]))
 # Only proven control-bearing initial factory routes have syntax removed from glyph demand.
 for key,r in records.items():
  assert r['references'],key
  text=r['draft_text'];controls=[];render=text
  if '\\' in text or text.startswith('<'):
   assert key.startswith('global_en:IDS_WARNING_') or key in ['global_en:IDS_FC_SAVED_AS','global_en:IDS_FINALCUT_NONE'],key
   if render.startswith('<0.9>'):
    assert key=='global_en:IDS_FINALCUT_NONE';controls.append(dict(token='<0.9>',offset=0,meaning='initial scale prefix; not five glyphs'));render=render[5:]
   controls += [dict(token='\\n',offset=m.start(),meaning='two-code-unit newline command; no literal slash or n glyph') for m in re.finditer(re.escape('\\n'),text)]
   render=render.replace('\\n','');assert '\\' not in render
  r['controls']=controls;r['rendered_glyph_repertoire']=repertoire(render);r['raw_repertoire']=repertoire(text)
  r['required_font_families']=sorted({x['font'] for x in r['references']})
  r['control_evidence']='storage_warning_consumers_001 + inf_escape_policy_001' if key.startswith('global_en:IDS_WARNING_') else ('finalcut_consumers_001 + keyed factory flag zero + inf_escape_policy_001' if controls else 'no syntax removed')
 def codes(raw):
  n=struct.unpack_from('<I',raw,24)[0];assert len(raw)==28+n*24
  cc=[struct.unpack_from('<H',raw,28+i*24+22)[0] for i in range(n)];assert cc[1:]==sorted(cc[1:]) and len(set(cc[1:]))==n-1
  return set(cc[1:]),cc[0]
 families={}
 for font in ['FONT_ORNATE','FONT_NUMBER','FONT_SIMPLE','FONT_SYSTEM','UNRESOLVED']:
  rr=[r for r in records.values() if font in r['required_font_families']];chars=''.join(r['rendered_glyph_repertoire']['characters'] for r in rr)
  f=dict(demand=repertoire(chars),wording_ids=[r['wording_id'] for r in rr])
  if font!='UNRESOLVED':
   a=next(a for a in assets['source_assets'] if a['language']=='en' and a['font_index']==assets['font_enum'][font]);raw=read(a['abc_path']);assert sha(raw)==a['abc_sha256'];orig,fb=codes(raw)
   candidate={'FONT_ORNATE':'work/font_menu_candidates_002/ornate/fe_font_ornate.abc','FONT_SIMPLE':'work/font_menu_candidates_002/simple/fe_font_simple.abc'}.get(font,a['abc_path'])
   candidate=candidate.replace('\\','/');supplied,fallback=codes(read(candidate));f.update(original_asset=a,current_asset=dict(path=candidate,sha256=snapshots[candidate],explicit_codepoints=repertoire(''.join(chr(c) for c in supplied)),fallback_record_zero_code=f'U+{fallback:04X}'),missing_from_original=repertoire(''.join(c for c in chars if ord(c) not in orig)),missing_from_current=repertoire(''.join(c for c in chars if ord(c) not in supplied)))
   f['selected63_missing_from_current']=repertoire(''.join(c for r in rr if r['selected_in_existing_iso002'] for c in r['rendered_glyph_repertoire']['characters'] if ord(c) not in supplied))
  families[font]=f
 union=repertoire(''.join(r['rendered_glyph_repertoire']['characters'] for r in records.values()));assert union['hangul_count']==249
 missingunion=repertoire(''.join(f['missing_from_current']['characters'] for f in families.values() if 'missing_from_current' in f))
 out=dict(audit_id='ui_font_requirements_003',runtime_verified=False,human_approval_count=0,unique_draft_count=101,existing_iso_selected_count=63,iso_selection_changed=False,scope='English front_end_en/global_en and shared global_common FES; unique wording IDs, not language duplicate gameplay paths',scan_files=scan,widget_occurrences=screens,entries=list(records.values()),styles={str(i):dict(name=n,**styles[n]) for i,n in numeric.items()},per_font_requirements=families,rendered_union=union,raw_union=repertoire(''.join(r['draft_text'] for r in records.values())),current_missing_union=missingunion,evidence=evidence,vtable_evidence=tables,verified_prior_instruction_ranges=verified_ranges,source_hashes=snapshots,lookup_behavior=dict(function='0x136330..0x13638b',search='Binary search only records 1..count-1; uint16 code at record +0x16; 24-byte stride',on_miss='0x136373 returns object +0x100, the record-zero pointer. This fallback is not coverage.',coverage_rule='Only exact requested code in searchable records counts. No family substitution, no system-candidate substitution.'),limits=['Authored draft demand only, not final full-game repertoire or simultaneous active working set.','All 101 drafts remain human-unapproved. Only original 63 remain selected in existing ISO002; no build inputs changed.','LOCK_GAME and LOCK_FINALCUTS key joins remain conditional. Subtitle demand depends on selected item and lock state; preserve every alternate branch.','Original save-name/stage table, persisted recorded names, numeric counts and imported soundtrack/song values are additional runtime populations, not silently included in these 101 drafts.','System warnings cannot be supplied by ornate/simple menu002 even where codepoints overlap. Original system remains unchanged.','Initial scale/newline controls removed only where keyed factory escape-enable and shared token consumers are proven; no claim of all-runtime flag immutability.','ABC exact membership is not glyph ink, texture residency, size capacity, layout, clipping, or runtime verification.','No emulator, preview, foreground interaction, wording changes, source edits, test files, or product build.'])
 lines=['# UI font requirements 003','','Static, background-only analysis of all 101 authored UI drafts. Human approvals: zero. Existing ISO002 selection: 63, unchanged. No build or preview.','','## Scope and consumer joins','','Only English front_end_en/global_en and shared global_common FES are counted. Other-language copies are not English gameplay paths. Wordings are deduplicated by ID; every discovered English/static occurrence remains recorded separately.','','- Numeric styles come from machine-code name comparisons and returns, never fontstyle.txt declaration order. Styles 12 (STYLE_TOGGLE_TITLE_SELECT), 14 (STYLE_LEVEL_NAME), 21 (STYLE_FINAL_CUT_DETAILS), and 22 (STYLE_FINAL_CUT_BLOCKS) all select FONT_ORNATE. Style 20 (STYLE_FINAL_CUT_TITLE) is SIMPLE, but the three dynamic labels do not select it.','- SAVE dispatch 0x14DA50 calls constructor 0x13A390 at 0x14DA79; constructor installs vtable 0x2EEB7C. Prior Final Cut code evidence joins success text to 21 and block label/count to 22. The FES SCREEN title remains ordinary title style 0/ORNATE.','- FINALCUTLOAD dispatch 0x14DDB0 calls 0x15A9A0. It installs vtable 0x2E99E8. Slot +0x24 is 0x15C670: live-record/no-live alternatives IDS_FINALCUT_SUB_PICK and IDS_FINALCUT_SUB_NONE reach the selected-item SCREEN subtitle route, style 3/SIMPLE. Empty-list text uses 14/ORNATE and the delete action uses 12/ORNATE.','- SOUNDTRACKSONG dispatch 0x14DCD0 calls 0x1537D0; constructor calls TOGGLE constructor 0x153BF0. Vtable 0x2EAFA8 uses attribute delegate 0x153320 and subtitle getter 0x1560C0. Its title uses styles 10/12 ORNATE; explicit subtitle conditionally uses style 3 SIMPLE. Lock/fallback alternatives are not evidence that the explicit subtitle is always shown.','- Replay pause remains ordinary OPTION text styles 6/7 ORNATE and selected OPTION subtitle style 3 SIMPLE. Its distinct replay shell modes do not imply a different font.','- The six warnings override STATIC default 18 with STYLE_SYSTEM/31. They require SYSTEM, not the current ornate/simple candidates.','- Locks retain conditional SIMPLE demand; the precise lock-record-to-key join is not promoted to complete proof.','','## Required glyphs and current gaps','',f"Rendered union: {union['count']} codepoints, {union['hangul_count']} Hangul syllables. Union of current per-family gaps: {missingunion['count']} codepoints ({missingunion['hangul_count']} Hangul). Family gaps must still be satisfied independently.",'']
 for font,f in families.items():
  d=f['demand'];lines.append(f"- {font}: {len(f['wording_ids'])} wordings, {d['count']} glyph codepoints, {d['hangul_count']} Hangul.")
  if 'missing_from_current' in f:
   g=f['missing_from_current'];lines.append(f"  Current gap: {g['count']} codepoints ({g['hangul_count']} Hangul); original63 gap: {f['selected63_missing_from_current']['count']}. Asset: {f['current_asset']['path']}.")
 lines+=['','Exact per-family demanded and missing Unicode sets, per-wording repertoires, file hashes, source references and instruction bytes are in `work/analysis/ui_font_requirements_003.json`.','','## Commands versus glyphs','','Six warning entries and IDS_FC_SAVED_AS use literal backslash+n newline commands. IDS_FINALCUT_NONE additionally begins with <0.9>. Their proven initial keyed factory sets escape-disable to zero; prefix and newline consumers in the existing escape audit consume these as controls. Their raw code units remain in drafts and raw_repertoire, but are not falsely charged as literal glyphs. No other syntax is stripped.','','## Missing-code behavior','','The original lookup at 0x136330 searches records 1 through count-1 by unsigned UTF-16 code at record+0x16. On miss, 0x136373 returns record zero, not a matching Hangul glyph. The report excludes fallback record zero from coverage. A visible fallback, successful lookup return, or matching code in a different font does not close a gap.','','## Reproduction and limits','','Run `python workspace/scripts/analyze_ui_font_requirements_003.py`. It reads immutable source and existing candidates, verifies prior instruction bytes and source FES container hashes, decodes new bounded ranges fully, validates ABC search ordering, and writes only its two new report files. No test files are installed.','']+['- '+x for x in out['limits']]
 for p,h in snapshots.items():assert sha((R/p).read_bytes())==h,p
 jp=R/'work/analysis/ui_font_requirements_003.json';mp=R/'docs/ui_font_requirements_003.md'
 jp.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');mp.write_text('\n'.join(lines)+'\n',encoding='utf-8');assert json.loads(jp.read_bytes())==out
 for p,h in snapshots.items():assert sha((R/p).read_bytes())==h,p
 print(json.dumps(dict(wordings=len(records),refs=sum(len(r['references']) for r in records.values()),rendered_union=union['count'],hangul=union['hangul_count'],fonts={k:dict(wordings=len(f['wording_ids']),demand=f['demand']['count'],hangul=f['demand']['hangul_count'],missing=f.get('missing_from_current',{}).get('count')) for k,f in families.items()},unchanged_inputs=len(snapshots)),ensure_ascii=True))
if __name__=='__main__':main()


