import pathlib,json,hashlib,re,struct,sys,importlib.util,difflib
sys.dont_write_bytecode=True
R=pathlib.Path(__file__).resolve().parents[2];W=pathlib.Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest();pins={}
def read(p,h=None):
 b=(R/p).read_bytes();v=H(b);assert h is None or h==v,(p,h,v);pins[p]=v;return b
def j(p,h=None):return json.loads(read(p,h))
def put(p,o):
 b=(json.dumps(o,ensure_ascii=False,indent=2)+'\n').encode() if not isinstance(o,str) else o.encode()
 with (W/p).open('xb') as f:f.write(b)
 assert (W/p).read_bytes()==b
D='workspace/text/translation/lifeup_term_revision_draft_001.json'
d=j(D,'1732a2d90b39ca9a91f7289a72ea82c03030f6560ece71faa4bc0efbb6dc7c66')
prior=j('work/lifeup_term_consistency_001/evidence.json');audit=j('work/analysis/ui_font_requirements_018.json','a611d7885dbe05aad607f2c9c3c1d152ee4cc8a672c5ddacfb8d068fab593f55');cat=j('workspace/text/reports/draft_worklist_017.json','85298eac111c6227e3f2066fbfb5e56ac615aacf2efd721006f47755bee70ec8');plan=j('build/poc_integrated_1010_012/expected_writes.json')
for p in ['work/lifeup_term_consistency_001/entries.json','docs/lifeup_shared_fallback_decision_001.json','docs/instruction_text_consumer_001.md','work/analysis/instruction_text_consumer_001.json','work/results_statistics_context_001/context.json','work/results_statistics_context_001/value_trace/adjunct_001.json','work/expanded_text_resources_006/build.py','work/expanded_text_resources_006/pins.json','work/text_layout_1032_007/CURRENT_FINDINGS.md']:read(p)
for e in d['entries']:read(e['context_path'])
def member(b,name):
 u=lambda o:struct.unpack_from('<I',b,o)[0]
 assert b[:4]==b'JAM1' and u(4)==4096 and u(544)==58
 for i in range(u(544)):
  p=556+28*i;n=p+u(p+4);z=b.index(0,n,4096)
  if b[n:z].decode()==name:
   a=u(p+8)*2048;return b[a:a+u(p+12)]
 raise KeyError(name)
iso=R/'build/poc_integrated_1010_012/KungFuChaos_Integrated1010_HUD64_BioNames9_Dev_012.iso'
with iso.open('rb') as f:
 assert hashlib.file_digest(f,'sha256').hexdigest()==prior['current_iso']['sha256']
 e=plan['expected_filesystem']['global_en.group'];f.seek(e['offset']);current=f.read(e['size'])
assert H(current)==plan['selected_inputs']['global_en.group'][1]
source=read('extracted/disc/global_en.group','eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8')
with (R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:
 assert hashlib.file_digest(f,'sha256').hexdigest()==prior['source_iso_sha256']
 f.seek(230103040);assert f.read(len(source))==source
def parse(b):
 assert b[:2]==b'\xff\xfe';s=b[2:].decode('utf-16le');assert s.startswith('[strings]\r\n');a={}
 for line in s[11:].splitlines(keepends=True):
  m=re.fullmatch(r'([A-Za-z0-9_]+)( += ")(.*)("\r\n)',line);assert m,line[:50];assert m[1]not in a;a[m[1]]={'text':m[3],'line':line,'prefix':m[1]+m[2],'suffix':m[4]}
 assert len(a)==1115;return a
si=member(source,'strings.inf');ci=member(current,'strings.inf');sr=parse(si);cr=parse(ci)
assert ci==read('work/expanded_text_resources_006/strings.inf')
routes={e['id']:e for e in audit['entries']};selected={e['id']:e for e in cat['records'] if routes[e['id']]['required_font_families']};assert len(selected)==1010
for id,e in selected.items():assert cr[e['source_key']]['text']==e['draft_text']
held=set(sr)-{e['source_key']for e in selected.values()};assert len(held)==105 and all(sr[k]['line']==cr[k]['line']for k in held)
mp='workspace/scripts/analyze_ui_font_requirements_015.py';read(mp);spec=importlib.util.spec_from_file_location('metrics',R/mp);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
glyphs={};fonts={}
for family in ['simple','ornate']:
 name='fe_font_'+family+'.abc';b=member(current,name);p='work/expanded_font_dictionary_007_three_font/assets/'+name;assert b==read(p);h,g,rs=m.abc(b);codes=[r['codepoint']for r in rs[1:]];assert codes==sorted(set(codes));glyphs['FONT_'+family.upper()]=(h,g,rs)
 fonts[family]={'abc_sha256':H(b),'header':h,'record_count':len(rs),'phrase_lookups':[]}
 for c in '생명 증가':
  cp=ord(c);lo,hi=1,len(rs)-1;trace=[];found=None
  while lo<=hi:
   mid=(lo+hi)//2;v=rs[mid]['codepoint'];trace.append([lo,hi,mid,v])
   if v==cp:found=rs[mid];break
   if cp<v:hi=mid-1
   else:lo=mid+1
  assert (found is not None)==(cp in g)
  fonts[family]['phrase_lookups'].append({'character':c,'codepoint':f'U+{cp:04X}','found':found,'binary_lookup_trace':trace})
 assert 0xC99D not in g
fonts['txd_sha256']=H(member(current,'global_en.txd'))
# The current012 dictionary adds HUD natives; ABC supplies above are byte-identical to selected text fonts.
results=[]
for e in d['entries']:
 id=e['id'];key=id.split(':')[1];old=e['previous_selected_korean'];new=e['draft_text'];assert id in selected and selected[id]['draft_text']==old and cr[key]['text']==old and sr[key]['text']==e['source_text']
 assert H(sr[key]['line'].encode('utf-16le'))==e['source_line_sha256'];assert H(cr[key]['line'].encode('utf-16le'))==e['previous_current_line_sha256']
 assert re.findall(r'\\.',old)==re.findall(r'\\.',new)==re.findall(r'\\.',e['source_text'])
 shape=lambda t:[(len(s)-len(s.lstrip(' ')),len(s)-len(s.rstrip(' ')),not s)for s in t.split(r'\n')]
 assert shape(old)==shape(new)==shape(e['source_text'])
 if key=='IDS_INSTRUCT_VAR_CHIKI_3':assert old.split(r'\n')[:-1]==new.split(r'\n')[:-1] and old.split(r'\n')[-1]=='라이프 업 보상을 모아 체력을 늘려라!' and new.split(r'\n')[-1]=='생명 증가 보상을 모아 체력을 늘려라!'
 else:assert key=='STAT_LIVES_GAINED' and old=='라이프 업' and new=='생명 증가'
 ps=[m.metrics(new,audit['style_evidence'][str(s)],glyphs,{}) for s in e['styles']]
 assert all(not p['all_glyph_metrics_supplied'] and p['max_width_range'] is None for p in ps)
 results.append({'id':id,'source_text':e['source_text'],'old':old,'new':new,'semantic_review':'PASS_BOUNDED_DEVELOPMENT_REVIEW_NOT_HUMAN_APPROVAL','control_order_paragraph_and_whitespace_shape_preserved':True,'source_raw_line_sha256':e['source_line_sha256'],'current_raw_line_sha256':e['previous_current_line_sha256'],'profiles':ps,'character_diff':[{'operation':tag,'old':old[a:b],'new':new[c:z]} for tag,a,b,c,z in difflib.SequenceMatcher(None,old,new).get_opcodes() if tag!='equal']})
assert {e['id']for e in d['entries']}=={'global_en:IDS_INSTRUCT_VAR_CHIKI_3','global_en:STAT_LIVES_GAINED'}
for p,h in pins.items():assert H((R/p).read_bytes())==h
report={'status':'BLOCKED_MISSING_GLYPH_NO_INF_EMITTED','runtime':'NOT_RUN','human_approved':False,'distribution_eligible':False,'current_iso_sha256':prior['current_iso']['sha256'],'fresh_current_and_original_iso_full_hash_verified':True,'current_inf_sha256':H(ci),'source_inf_sha256':H(si),'selected':1010,'held_exact_source':105,'unaffected_string_records':1113,'unaffected_record_comparison':'All 1115 baseline rows revalidated; no candidate emitted. Two proposed overrides only.','fonts':fonts,'entries':results,'blocker':{'codepoint':'U+C99D','character':'증','families':{'FONT_SIMPLE':{'styles':[23,26,29],'missing_unique_glyphs':1},'FONT_ORNATE':{'styles':[28],'missing_unique_glyphs':1}},'action_stopped':'source-first strings.inf component emission','denial':False,'outcome':'Not attempted because font prerequisite fails'},'input_pins':pins}
put('review.json',report)
put('REPORT.md','''# LIFE UP wording review 001

Result: semantic and protected-structure checks pass for bounded development review. Component emission is blocked by missing U+C99D 증 in both current012 text font families. No INF, font, archive, ISO, ledger, or prior file was modified. Human wording/presentation approval and runtime verification remain outstanding.

## Independent semantic review

IDS_INSTRUCT_VAR_CHIKI_3 still explicitly instructs the player to collect the named award to increase 체력 in Poison Lair. 생명 증가 보상 is the category name tied to the shared HUD fallback; it does not change the subsequent effect to stock gain. All earlier sentences, ghost count 5, wizard appearance/victory rule, poison depletion, eight literal backslash-n controls, nine rows and the internal blank row are unchanged. The broad category can remain contextually ambiguous in isolation, but this complete sentence explicitly resolves energy versus stocks. This is consistent with the recorded shared-label decision, not a claim that all Life Up contexts are stock increases.

STAT_LIVES_GAINED source Life Ups names the award category. 생명 증가 is a reasonable corresponding category label under that shared-label decision. It adds no numeric amount and does not change the dynamic table index41, formatter, counter, or event behavior. No claim that this label alone establishes counter increment semantics. No other life/lives/energy wording or character names were changed.

## Actual font and geometry checks

ABC tables extracted directly from the freshly hash-verified current012 ISO match selected SIMPLE006 and ORNATE007 supplies byte for byte. Binary-search lookup traces and actual ABC UV/left/bitmap/advance records for every codepoint in 생명 증가 are recorded in review.json. 생, 명, space and 가 exist in both; 증 U+C99D does not. Coverage of complete draft strings fails only on 증 in their actual required families. ORNATE is not an instruction consumer.

Instruction styles23/26: SIMPLE, scale1, header height23, spacing1.2. Established source consumer has nine explicit rows, no auto-wrap/shrink, and a single populated slot3. Nominal rest anchor320,220.8 and rectangle[0,-19.2,640,460.8]. First eight rows retain actual widths252,205,282,217,0,391,235,301. The changed final row has no valid full width until 증 is supplied; maximum block width and actual height are therefore null. Conditional nominal nine-row height is243.80003356933594. Do not turn that conditional height or the unchanged391 row into a full layout pass. No finite character-count limit was invented. Wonk, shadow, animation, neighbor widgets and safe-area fit remain unverified.

Statistics style28: ORNATE scale0.6/header31/spacing1; style29: SIMPLE scale0.85/header23/spacing1. Both are one row, with conditional nominal heights18.600000381469727 and19.55000114440918. Full widths are null due to the missing glyph. Existing statistics consumer evidence establishes styles and up-to-six selected SINGLESTAT rows, not a proved label clipping rectangle or complete composed-screen fit. The prior640x480 metric audit explicitly disclaims widget fit. This review does not promote that nominal envelope into a statistics-widget constraint.

No complete draft specimen was rendered because it would necessarily omit, replace, or invent 증. No missing-glyph fallback is counted as coverage. Rendering and measuring the exact complete strings must follow actual glyph supply.

## Scope and next gate

All1115 current INF records were parsed and compared with frozen source and selected1010 authority. All1010 selected values match current012; all105 held records remain exact source lines. Only two proposed existing-ID overrides are reviewed, leaving1113 records unaffected. Source line hashes, control order, blank rows and per-row leading/trailing spaces match. No candidate INF was emitted.

Next technical gate: supply exactly U+C99D 증 to FONT_SIMPLE (styles23/26/29) and FONT_ORNATE (style28), with source-first append allocation, ABC sorted lookup, raster/UV preservation and dictionary identity checks. Recompute complete line widths, ink support and applicable consumer geometry after supply; review actual-glyph specimens then. This is not permission for a broader corpus transform or font rewrite.

The frozen expanded_text_resources_006/build.py rejects wording differing from catalog017/audit018 and its pinned selected authorities. Do not bypass that policy or pretend these drafts already belong to it. A later separately adopted source-first component generator must take immutable original strings.inf, frozen catalog017 + audit018 selection (1010), a hash-bound two-entry override input carrying ID/source-line hash/current-line hash/old exact text/new exact text, reviewed font identities, and development-only eligibility. It must enforce an exact two-ID allowlist, raw prefixes/suffixes/control preservation,105 held exact-source lines and1113 other current012 line comparisons. Current patched INF may only be a comparison target, never the construction source.

No UI/input/focus, emulator, live HDD/EEPROM, upload, installation, title change, archive or ISO build. This is a deterministic prerequisite failure, not a tool denial or uncertain external action.
''')
put('PACKAGE_FREEZE.json',{'files':{p.name:{'sha256':H(p.read_bytes()),'bytes':p.stat().st_size}for p in W.iterdir() if p.is_file() and p.name!='PACKAGE_FREEZE.json'}})
print(json.dumps({'status':report['status'],'review_sha256':H((W/'review.json').read_bytes()),'report_sha256':H((W/'REPORT.md').read_bytes())}))
