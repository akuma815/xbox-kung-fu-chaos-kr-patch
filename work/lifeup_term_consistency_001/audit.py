import pathlib,json,hashlib,re,struct
R=pathlib.Path(__file__).resolve().parents[2];W=pathlib.Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def j(p):return json.loads((R/p).read_bytes())
def put(p,v):(W/p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
pins={};frozen=j('build/poc_integrated_1010_012/frozen_before.json')
def read(p,want=None):
 q=R/p;b=q.read_bytes();h=H(b);expected=want or frozen.get(str(q));assert expected is None or h==expected,(p,h,expected);pins[str(p)]=h;return b
sel=json.loads(read('docs/development_selection_012.json'));assert sel['sha256']=='dd057f72c341a6f55a7c6aaffb0d0164eb2789caf004d1a165ddcff167b6d4d4'
iso=R/sel['artifact']
with iso.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sel['sha256']
plan=json.loads(read('build/poc_integrated_1010_012/expected_writes.json'));e=plan['expected_filesystem']['global_en.group']
with iso.open('rb') as f:f.seek(e['offset']);cur=f.read(e['size'])
assert H(cur)==plan['selected_inputs']['global_en.group'][1]
source=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
with source.open('rb') as f:
 assert hashlib.file_digest(f,'sha256').hexdigest()=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
 f.seek(230103040);original=f.read((R/'extracted/disc/global_en.group').stat().st_size)
assert original==read('extracted/disc/global_en.group','eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8')
def member(b,name):
 u=lambda o:struct.unpack_from('<I',b,o)[0]
 assert b[:4]==b'JAM1' and u(4)==4096 and u(544)==58
 for i in range(u(544)):
  p=556+28*i;n=p+u(p+4);z=b.index(0,n,4096)
  if b[n:z].decode('ascii')==name:
   start=u(p+8)*2048;size=u(p+12);assert start+size<=len(b);return b[start:start+size],start
 raise KeyError(name)
def parse(b):
 assert b[:2]==b'\xff\xfe';s=b[2:].decode('utf-16le');assert s.startswith('[strings]\r\n');out={}
 for line in s[len('[strings]\r\n'):].splitlines(keepends=True):
  m=re.fullmatch(r'([A-Za-z0-9_]+)( += ")(.*)("\r\n)',line);assert m
  assert m[1] not in out;out[m[1]]={'text':m[3],'line_sha256':H(line.encode('utf-16le'))}
 assert len(out)==1115;return out
si,so=member(original,'strings.inf');ci,co=member(cur,'strings.inf');sr=parse(si);cr=parse(ci)
assert ci==read('work/expanded_text_resources_006/strings.inf')
cat=json.loads(read('workspace/text/reports/draft_worklist_017.json'));audit=json.loads(read('work/analysis/ui_font_requirements_018.json'));routes={x['id']:x for x in audit['entries']};chosen={x['id']:x for x in cat['records'] if routes[x['id']]['required_font_families']}
assert len(chosen)==1010
for id,c in chosen.items():
 assert sr[c['source_key']]['text']==c['source_text'] and sr[c['source_key']]['line_sha256']==c['source_line_sha256'];assert cr[c['source_key']]['text']==c['draft_text'];assert not routes[id]['unknown_route']
excluded=set(sr)-{x['source_key'] for x in chosen.values()};assert len(excluded)==105
assert all(cr[k]['text']==sr[k]['text'] for k in excluded)
entries=[];related=[]
for id,c in chosen.items():
 text=c['source_text'];ko=c['draft_text'];key=c['source_key']
 if not re.search(r'\blife\b|\blives\b|energy|라이프\s*업',text+' '+ko,re.I):continue
 formal=bool(re.search(r'life[ -]?ups?|라이프\s*업',text+' '+ko,re.I))
 if key=='IDS_INSTRUCT_VAR_CHIKI_3':kind='named_award_with_energy_restoration_instruction'
 elif key=='STAT_LIVES_GAINED':kind='named_award_statistics_label'
 elif key=='IDS_INSTRUCT_NC_KUNGFU_MF':kind='ordinary_stock_gain_from_golden_awards_not_explicit_Life_Up_name'
 elif key=='IDS_INSTRUCT_VAR_CHOP_2':kind='energy_maintenance_from_fumes_not_Life_Up'
 elif key.startswith('CHAMP_CLOSE_') or key=='IDS_CHAMP_INTRO':kind='championship_stock_bonus_or_penalty_not_explicit_Life_Up'
 else:kind='other_life_lives_reference_not_Life_Up'
 row=dict(id=id,classification=kind,source_text=text,selected_korean=ko,actual_current012_text=cr[key]['text'],actual_current012_exact_match=True,source_line_sha256=sr[key]['line_sha256'],current_line_sha256=cr[key]['line_sha256'],wording_id=c['wording_id'],draft_path=c['draft_path'],draft_sha256=c['draft_sha256'],context_path=c.get('context_path'),full_context_group=c.get('full_context_group'),source_routes=routes[id]['source_routes'],styles=routes[id]['styles'],runtime='NOT_RUN')
 if formal or key=='IDS_INSTRUCT_NC_KUNGFU_MF':
  d=json.loads(read(c['draft_path'],c['draft_sha256']));assert any(x['id']==id and x['draft_text']==ko for x in d['entries'])
  if c.get('context_path'):read(c['context_path'],c.get('context_sha256'))
  entries.append(row)
 else:related.append(row)
assert len(entries)==3 and sum('named_award' in e['classification'] for e in entries)==2
for p in ['docs/lifeup_shared_fallback_decision_001.json','workspace/text/translation/lifeup_shared_fallback_authored_001.json','work/lifeup_rule_scope_001/REPORT.md','work/lifeup_rule_scope_001/evidence.json','work/lifeup_branch_design_001/REPORT.md','work/integrated_image_independent_verify_012/verification.json']:read(p)
put('entries.json',{'primary_entries':entries,'other_selected_life_lives_energy_mentions':related,'note':'Only selected1010 rows. Other mentions are comparison exclusions, not candidates for global replacement.'})
put('evidence.json',{'status':'PASS_BOUNDED_STATIC_TERM_AUDIT','runtime':'NOT_RUN','current_iso':{'path':sel['artifact'],'sha256':sel['sha256'],'fresh_full_hash_verified':True},'source_iso_sha256':'3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2','source_full_hash_verified':True,'current_group':{'sha256':H(cur),'extent':e},'source_group':{'sha256':H(original),'offset':230103040},'source_inf':{'sha256':H(si),'member_offset':so,'bytes':len(si)},'current_inf':{'sha256':H(ci),'member_offset':co,'bytes':len(ci),'matches_frozen_text_resource':True},'population':{'source_total':1115,'selected_exact_current':1010,'unselected_source_preserved':105,'formal_Life_Up_entries':2,'ordinary_award_stock_gain_entry':1,'other_selected_mentions':len(related)},'input_pins':pins,'no_translation_or_ISO_edits':True})
lines=['# LIFE UP terminology consistency audit 001','','Status: bounded static verification passed. Runtime NOT_RUN. No translation, native, ISO, or live state was modified.','','## Finding','','The selected1010 text contains two formal Life Up references, both spelled **라이프 업** with a space, not 라이프업. Both are present exactly in current012. The shared HUD 생명 증가 differs from the award/system name used in these strings. No examined instruction promises an extra stock where the source says energy restoration. This is a real cross-surface terminology mismatch and possible recognition ambiguity, not an established contradictory gameplay instruction. The accepted broad HUD wording must not erase the energy meaning in Poison Lair.','','## Exact primary entries','']
for e in entries:
 lines += ['### '+e['id'],'Classification: '+e['classification'],'Source: '+e['source_text'],'Selected Korean and exact current012: '+e['selected_korean'],'Authority: '+e['draft_path']+'; '+e['wording_id'],'Context: '+str(e['context_path'])+'; styles '+str(e['styles']),'']
lines+=['## Routes and interpretation','','- IDS_INSTRUCT_VAR_CHIKI_3: Chiki Mini-Series episode 3, Poison Lair (EASY). Existing source-backed rule-scope evidence joins ChikiVarietyGame.LevelThree -> ChikiVarietyLevelThree -> AdventureMFScriptTwo, ADVENTURE MAIN, NINJA_QUOTA wave 1, UseLongEnergyBar=true. The instruction explicitly retains 체력 and says to collect the named award. Route/code context is inherited from pinned prior source analysis, not a newly executed runtime test.','- STAT_LIVES_GAINED: dynamic statistics key table, stat index 41, table VA 0x346698; SINGLESTAT/MULTISTAT label consumers, styles 28/29. The label names Life Ups and does not itself claim a stock-versus-energy outcome.','- IDS_INSTRUCT_NC_KUNGFU_MF: Ninja Challenge Kung Fu main-feature instruction. Golden awards grant extra lives; Korean explicitly says 목숨. This ordinary stock-gain wording is compatible with the shared HUD. It does not use the formal name Life Up.','','## Scope/exclusions','','All 1115 source/current INF rows were parsed; every selected1010 row matches its selected Korean exactly. All 105 unselected rows retain source text and are excluded from the selected terminology population. The catalog flags alone are historical; actual selection is reconstructed from the frozen font-route selection and verified against the current INF.','entries.json also separates other selected life/lives/energy mentions: ordinary stock counts, combat Lives rules, championship bonuses/penalties, life-ring rescue, life stories, and tomb-fume energy maintenance. Those are not evidence that every occurrence should be renamed. No automatic replacement is authorized or proposed.','','## Review recommendation','','If cross-surface consistency is desired, review IDS_INSTRUCT_VAR_CHIKI_3 and STAT_LIVES_GAINED individually against the user-selected shared HUD. Preserve the energy-restoration instruction, distinguish the award name from its contextual effect, and reassess layout/glyph needs after any separately approved wording. No replacement sentence has been authored here. No change is necessary to the ordinary golden-award stock-gain sentence merely to match the HUD name.','','## Identity and limits','','Current012 SHA256: '+sel['sha256']+' (fresh full-file read verified).','Source ISO SHA256: 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2 (fresh full-file read verified).','Current/source group and INF identities, exact text line hashes, authority hashes and routes are in evidence.json and entries.json. Current group was read directly from current012; source group directly from immutable original ISO.','This audit establishes stored text presence and static context, not actual display, award collection, unlock/cache identity, human wording acceptance, or release readiness. No UI/input/emulator/HDD/EEPROM, upload, installation, or title work. No permission denial or blocker.']
(W/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
put('PACKAGE_FREEZE.json',{'runtime':'NOT_RUN','files':{p.name:{'sha256':H(p.read_bytes()),'bytes':p.stat().st_size} for p in W.iterdir() if p.is_file() and p.name!='PACKAGE_FREEZE.json'}})
print(json.dumps({'primary':len(entries),'other':len(related),'current_inf_sha256':H(ci),'report_sha256':H((W/'REPORT.md').read_bytes())}))
