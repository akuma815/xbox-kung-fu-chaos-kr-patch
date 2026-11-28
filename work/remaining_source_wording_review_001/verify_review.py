from pathlib import Path
import json, hashlib, sys, re, copy
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'workspace/scripts'))
import analyze_ui_font_requirements_015 as metric
sha=lambda b:hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def read(p):return (ROOT/p).read_bytes()
def load(p):return json.loads(read(p))
AUTH='workspace/text/translation/remaining_source_wording_authored_001.json'
assert sha(read(AUTH))=='b60f10b639f83c097016c64b9ea55554491f078b3908c868ab6766da4f422171'
a=load(AUTH)
pins=load('work/remaining_source_wording_review_001/fixed_pins.json')
for p,h in pins.items():assert sha(read(p))==h,p
for x in a['inputs']:assert sha(read(x['path']))==x['sha256'],x['path']
for p,h in load('work/font_delta_independent_verify_006/accepted_pins.json').items():assert sha(read(p))==h,p
s=load('workspace/text/source/global_en_strings.json')
source={r['id']:r for r in s['records']}
raw=read(s['source_path']);assert sha(raw)==s['source_sha256']
context=load('work/remaining_source_units_context_001/evidence.json')
raw_languages={l:read('extracted/jam/global_'+l+'/strings.inf') for l in ['en','fr','de']}
protected=[]
for unit in context['source_records']:
 for lang,r in unit['languages'].items():
  b=bytes.fromhex(r['raw_line_hex']);off=r['line_offset']
  assert raw_languages[lang][off:off+len(b)]==b,(lang,r['id'])
  assert b.decode('utf-16le')==r['prefix']+r['raw_value']+r['suffix'],r['id']
  assert re.findall(r'\\.|<[^>]*>',r['raw_value'])==r['controls'],r['id']
  protected.append(dict(id=r['id'],raw_line_sha256=sha(b),controls=r['controls'],blank_segments=[not x for x in r['raw_value'].split('\\n')]))
expected=['목각 인형 위에 나타나는 버튼을 눌러라!','동작','준비','별이 곧 목숨','악취 상태였던 시간','악취 상태가 된 횟수','악취가 가장 적은 배우가 승리한다']
notes=[
 ('Preserves pressing the displayed buttons and their location above the dummy. 목각 인형 matches the current Wooden Man draft and related training role. No sequence/timing or button token has been invented.', 'Retain current proposal for review, or ask the author to adjust imperative register if a project-wide training voice is approved. No rewrite proposed here.', 'Current 목각 인형 is a working term, not human-approved. Generic key route is unresolved; WOOD1/WOOD2 style4 cannot be inherited.'),
 ('동작 is a plausible action-list heading and does not confuse Actions with the cinematic ACTION countdown. Source does not itself specify a control-button heading.', 'Retain concise heading, or reassess after observing the actual heading and companion labels. Do not expand to a controls-only meaning based on the key.', 'Exact heading consumer and font unresolved. No confirmed semantic defect.'),
 ('준비 preserves the general Get Ready heading without adding a start input or claiming a player is ready. It compresses the exhortation into a nominal heading.', 'Retain short heading, or ask the author for a more explicit exhortation if actual screen voice calls for it.', 'A human style choice, not a mechanical defect. Exact heading consumer and font unresolved.'),
 ('별이 곧 목숨 preserves the source slogan relating stars to lives, and retains current 목숨 terminology. 곧 is rhetorically strong and can sound like direct equivalence; it states no explicit one-star/one-life rate. Adjacent gain/loss messages must remain separate.', 'Retain the source-like slogan, or ask the author for a less equivalential explanatory wording if the screen risks implying a universal exchange rate.', 'Human wording judgment: source itself says Stars Mean Lives, so the stronger reading is a risk candidate, not a confirmed mistranslation. No generic caption font is established.'),
 ('악취 상태였던 시간 distinguishes cumulative duration from acquisition count and treats Stinky as an adverse actor state, consistent with the native owner-state and timed score decrement. Past-tense stat wording fits historical statistics.', 'Retain the state-oriented proposal pending noun approval, or postpone the noun until visual/session evidence exists. Do not recast it as an item, named character, Mojo, or a beneficial charm.', '악취 is not an official Korean name. Stat32 formatter4 establishes minutes:seconds, not a complete session or winner rule.'),
 ('악취 상태가 된 횟수 preserves the integer acquisition/transfer counter, rather than duration or number of attacks. It does not invent an input or specific hit/death trigger.', 'Retain pending the same noun decision as the duration and subtitle; revisit only if actual callback/event evidence changes the counted event interpretation.', 'Native callbacks increment stat33 on acquisition/transfer, formatter0 integer. Exact callback senders remain unresolved.'),
 ('악취가 가장 적은 배우가 승리한다 preserves least-stink and actor-as-배우 consistently with the other rule subtitles. It avoids replacing the source with shortest time, fewest transfers, greatest score, or longest possession.', 'Retain source-level least-stink wording pending noun approval, or defer final wording until complete winner/session context is established. Do not invent a numeric winner formula.', 'High-impact rule context remains incomplete. No complete winner predicate, selectable-session acceptance, exact event trigger, or particle appearance is established. English free/team instructions remain empty.')
]
audit=load('work/analysis/ui_font_requirements_017.json')
styles={int(k):v for k,v in audit['style_evidence'].items()}
fonts={}
for family in ['SIMPLE','ORNATE']:
 p='work/font_delta_candidates_006/assets/'+family.lower()+'/fe_font_'+family.lower()+'.abc'
 fonts['FONT_'+family]=metric.abc(read(p))
for sid in [3,28,29]:
 v=styles[sid];b=bytes.fromhex(v['raw_hex'])
 assert read(v['source_path'])[v['byte_offset']:v['byte_offset']+len(b)]==b
entries=[]
for i,(r,word,n) in enumerate(zip(a['entries'],expected,notes)):
 assert r['draft_text']==word
 assert r['source_record']==source[r['id']],r['id']
 b=bytes.fromhex(r['source_record']['raw_line_hex'])
 assert sha(b)==r['source_raw_line_sha256']
 assert r['source_text']==r['source_record']['raw_value']
 assert len(b)==r['source_record']['line_size']
 assert raw[r['source_record']['line_offset']:r['source_record']['line_offset']+len(b)]==b
 assert not re.findall(r'\\.',word) and not re.findall(r'\\.',r['source_text'])
 si=None if i<4 else ([28,29] if i<6 else [3])
 profiles=None if si is None else [metric.metrics(word,styles[k],fonts,{}) for k in si]
 entries.append(dict(id=r['id'],source_record=r['source_record'],source_raw_line_sha256=r['source_raw_line_sha256'],source_text=r['source_text'],draft_text=word,wording_sha256=sha(word.encode()),semantic_review=n[0],options_not_rewrites=n[1],human_choice_and_context_limits=n[2],confirmed_semantic_defect=False,styles=si,profiles=profiles,unknown_route_actual_width=None,actual_layout_pass=False,runtime_verified=False,human_approval=False,selected_for_build=False,distribution_eligible=False,state='independently_reviewed_working_proposal_not_human_approved'))
assert len(entries)==7
for k in ['IDS_INSTRUCT_COMBAT_STINKY_FREE','IDS_INSTRUCT_COMBAT_STINKY_TEAM']:
 assert source['global_en:'+k]['raw_value']==''
 assert all(e['id']!='global_en:'+k for e in entries)
assert source['global_en:IDS_INSTRUCT_COMBAT_NINJA_TEAM']['raw_value']=='TBD Combat Ninja Team'
assert source['global_en:IDS_FC_SAVE_NAME']['raw_value']=='Final Cut '
# In-memory negative tests: assertions reject identity, route and eligibility drift without changing inputs.
def check(rows):
 assert len(rows)==7
 for i,(r,auth) in enumerate(zip(rows,a['entries'])):
  assert r['id']==auth['id'] and r['source_record']==auth['source_record']
  assert r['draft_text']==auth['draft_text'] and r['wording_sha256']==sha(auth['draft_text'].encode())
  assert r['styles']==(None if i<4 else ([28,29] if i<6 else [3]))
  assert r['profiles'] is None if i<4 else r['profiles'] is not None
  assert r['unknown_route_actual_width'] is None
  assert not any(r[k] for k in ['human_approval','selected_for_build','distribution_eligible','runtime_verified','actual_layout_pass'])
check(entries)
negative=[]
for label,mut in [
 ('changed source offset',lambda x:x[0]['source_record'].__setitem__('line_offset',0)),
 ('silent wording rewrite',lambda x:x[4].__setitem__('draft_text','changed')),
 ('borrowed unknown style',lambda x:x[0].__setitem__('styles',[4])),
 ('invented unknown width',lambda x:x[2].__setitem__('unknown_route_actual_width',1)),
 ('unapproved release eligibility',lambda x:x[6].__setitem__('distribution_eligible',True))]:
 x=copy.deepcopy(entries);mut(x)
 try:check(x)
 except AssertionError:negative.append(dict(case=label,rejected=True))
 else:raise AssertionError(label)
report=dict(schema_version=1,authored_path=AUTH,authored_sha256=sha(read(AUTH)),review_scope='Seven frozen root-authored proposals; no new prose draft, no source/catalog/product modification.',entries=entries,complete_context_source_boundaries=protected,source_records_checked=len(protected),protected_empty_english_stinky_instructions=['IDS_INSTRUCT_COMBAT_STINKY_FREE','IDS_INSTRUCT_COMBAT_STINKY_TEAM'],separate_held_scopes=['TBD Combat Ninja Team placeholder','Final Cut trailing-space save prefix','14 saved-film compatibility aliases'],limits=['No human approval or build selection.','Manual pp24-25 omits Stinky and does not establish a Korean Stinky name; revision identity remains unproven.','Do not backfill German lucky-charm/longest-possession/10-point death rules into empty English instructions.','Metric profiles are conditional ABC advances on accepted006 files, not actual visibility, fit, clipping, alpha-support or runtime tests.','Missing glyphs leave widths null, with no substitution. Four unjoined entries have null styles/profiles/widths.','Semantic review found no confirmed mistranslation; human authority still governs noun, register, slogan strength and rule-context acceptance.'],human_approval=False,selected_for_build=False,distribution_eligible=False)
verification=dict(authored_pin_pass=True,input_pin_count=len(pins),author_input_pins_pass=True,accepted006_pins_pass=True,seven_exact_source_identities_pass=True,multilingual_raw_boundary_count=len(protected),negative_tests=negative,control_and_empty_boundaries_pass=True,no_missing_glyph_substitution=True)
lines=['# Remaining source wording: independent review 001','','Seven frozen proposals independently reviewed. No confirmed semantic defect was found; none is human-approved, build-selected, or distribution-eligible.','','## Per-unit findings','']
for e in entries:
 lines += ['### '+e['id'],e['source_text']+' → '+e['draft_text'],'',e['semantic_review'],e['options_not_rewrites'],e['human_choice_and_context_limits'],'']
 if e['profiles'] is None:lines+=['Consumer/font/style/width: unresolved; left null.','']
 else:
  for p in e['profiles']:
   lines+=['Conditional style '+str(p['style_index'])+' '+p['family']+': missing '+json.dumps(p['rows'][0]['missing'],ensure_ascii=False)+'; advance width '+str(p['max_width_range'])+'.']
  lines+=['']
lines+=['## Protected context and limits','',str(len(protected))+' multilingual source records checked against exact extracted INF bytes, framing and lexical controls. Both empty English Stinky instruction values remain empty. Ninja Team placeholder, Final Cut significant space and saved aliases are not translated by this review.','']+report['limits']+['','## Reproduction','','Run python -B work/remaining_source_wording_review_001/verify_review.py. By default it verifies frozen report bytes; --write creates missing outputs only and refuses replacement. All writes are confined to this isolated review folder. No UI, emulator, windows or input was used.']
outputs={'review.json':enc(report),'verification.json':enc(verification),'REPORT.md':('\n'.join(lines)+'\n').encode()}
for name,b in outputs.items():
 p=OUT/name
 if p.exists():assert p.read_bytes()==b,'reproduction differs: '+name
 elif '--write' in sys.argv:p.write_bytes(b)
 else:raise AssertionError('missing: '+name)
print(json.dumps(dict(verification=verification,profiles=[dict(id=e['id'],profiles=e['profiles'])for e in entries if e['profiles']],outputs=list(outputs)),ensure_ascii=False))
