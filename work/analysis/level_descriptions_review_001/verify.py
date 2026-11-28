"""Independent file-only review checks. Never writes or alters game inputs/prose.

--write creates review artifacts once; --check reproduces them byte-for-byte.
The parser below is independent of the package serializer's parsing helpers.
"""
from pathlib import Path
import argparse, hashlib, json, re, subprocess, sys

ROOT = Path(__file__).resolve().parents[3]
OUT = 'work/analysis/level_descriptions_independent_review_001'
AUTHOR = 'workspace/text/translation/level_descriptions_authored_001.json'
CONTEXT = 'work/analysis/level_instruction_context_001.json'
CATALOG = 'workspace/text/reports/draft_worklist_011.json'
BASELINE = 'workspace/text/source/global_en_strings.json'
MANIFEST = 'workspace/text/translation/level_descriptions_authored_manifest_001.json'
CLUSTERS = {'titanic_dino': (6,30), 'scifi_tomb_forest': (9,45), 'kungfu_studio_survival': (8,35)}
PINS = {AUTHOR:'b59866e30e0062d7a9b8bb76ec425faba4b44410b30437589141fe081fd9d7cf',
        CONTEXT:'21cad12a89148a241259730ad4399a6fcd90a603770454932ac2d4997cdaf1c6',
        CATALOG:'e63744a66249dee30704d6c678965dd8579afe1cd4783edd841160590764db85',
        BASELINE:'96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
        MANIFEST:'08464368cee518e900b6d11b0e96f562c431f9a0863adc83c8efac8be81898cb',
        'workspace/scripts/prepare_level_description_batches_001.py':'c016600aed590e6f7eae085b656fdf768faf9f399c0bb2764e2b296f15385288',
        'work/analysis/level_description_context_001.json':'08057524c6a045e46f8d8b8c07372c7a75313330565c2a609940c4bfbc5123fb',
        'workspace/text/translation/level_titanic_dino_descriptions_draft_001.json':'1837b06327a23c15cf3949eafcb309e33bbcc771c9704fc41e04d5bf6b192538',
        'workspace/text/reports/level_titanic_dino_descriptions_001/context.json':'b73eb51b997fbea4d34c0edc7acd1819ce62cb39edec71a46424783a3dc7a37c',
        'workspace/text/translation/level_scifi_tomb_forest_descriptions_draft_001.json':'2b5d57d857f9c5f2d8957933a2e0bc94f8686cac70bc8149bd806a15a61eb708',
        'workspace/text/reports/level_scifi_tomb_forest_descriptions_001/context.json':'0184a247385f8f77c0a75353b6df49d4ccdb0500ea08b1555e324967a10f4bb0',
        'workspace/text/translation/level_kungfu_studio_survival_descriptions_draft_001.json':'e20382466caf352af3be3b484c28bf79af58e51713c3b95dfa4350844df76ebf',
        'workspace/text/reports/level_kungfu_studio_survival_descriptions_001/context.json':'6c8506b0dfa51f786d9f9586a86b3c3ddc42a5e91f644dbe3fb0679a621bbf95',
        'workspace/text/translation/ko_strings.json':'d6086bbbfb8faa237c444ddcff95614c8f287e06523537d1f231b1f1e7045c24'}
UNIT_NOTES = {
'TITANIC_MAIN': 'Iceberg attack tagline agrees with sinking-liner instructions. Four stars here unlock a new play style; five unlock one miniseries game. The Advanced Combo prerequisite references the current exact training title.',
'TITANIC_CLOSING': 'Actors are drowning rescue victims; neither actors nor the distracting seal becomes an attack objective. Both suffix records deliberately say five stars here. Three-star prerequisite references the current Titanic title candidate.',
'TITANIC_DELETED': 'Moving/bouncing iceberg action is compatible with the slipping/bumping instructions; 출렁이는 is an editorial motion choice. Both five-star rewards and three-star Seal of Destiny prerequisite are preserved.',
'DINOSAUR_MAIN': 'Jurassic fighting joke is retained literally, with register/parody effectiveness pending human choice. Four stars unlock film filters, not a new level; five unlock a miniseries. The prerequisite references the third survival title.',
'DINOSAUR_CLOSING': 'Trouble on the bridge over troubled waters retains setting and joke structure. The instruction confirms fish/turtle combat there. Both five-star unlock notices and three-star Enter the Dino prerequisite are preserved.',
'DINOSAUR_DELETED': 'Lily pads are correctly 수련잎, consistent with sinking pads and water hazards. Five-star notices and the three-star Climbing Fish, Falling Turtle prerequisite match the current title.',
'SCIFI_MAIN': 'Skyscraper fight and expensive-special-effects film joke are retained. Four stars unlock game speed settings; five unlock a miniseries. No claim that skyscraper buildings themselves fight is introduced.',
'SCIFI_CLOSING': 'The escaped subjects are alien experiments, not the player fleeing experiments. EN and FR plus the complete capture-and-crate instruction support the draft over divergent German wording. Both five-star notices and Revengeance Day reference are correct.',
'SCIFI_DELETED': 'Outer-space origin, wobbling saucer and Kung Fu fight are retained; falling-off hazard remains compatible. Five-star notices and Invasion of the Brain Snatcher reference are correct.',
'ADVENTURE_MAIN': 'Haunted horror-tomb setting and Kung Fu action survive. Explicit 유령이 출몰하는 interprets haunted; exact ghost-entity existence is not independently established and is an editorial option rather than a confirmed reversal. Four/five-star unlock categories are preserved.',
'ADVENTURE_CLOSING': 'Golden rings are stolen, not rescued or won by fighting. Exact source gives a haunted tomb and invincible-vampire avoidance; the short description need not repeat full instructions. Five-star rewards and current Night of the Living Fog title reference agree.',
'ADVENTURE_DELETED': 'Angry spirits demand human sacrifice; the draft retains motive, victims and haunted-tomb setting. The full instruction explains throwing opponents into traps. Desire versus demand strength and 유령 무덤 phrasing remain editorial, not a confirmed objective error.',
'FOREST_MAIN': 'Ninja abductors and princess rescue roles are preserved in all three mode descriptions. Four/five-star rewards are correct. Terrible Taunt prerequisite uses the explicit current 지독한 조롱 revision rather than historical 도발.',
'FOREST_CLOSING': 'Protection objective and invincible Ninja are preserved. Throwing the princess to knock Ninja off platforms is confirmed by complete instructions; the tagline is not incorrectly changed to harming the princess or defeating Ninja through ordinary damage.',
'FOREST_DELETED': 'Hot-potato metaphor is explicit and the princess is the thrown object, consistent with the full toss/catch instruction. The draft does not assert that the princess literally burns. Five-star rewards and To Catch a Princess reference are preserved.',
'KUNGFU_MAIN': 'Waterfront/dock showdown fits the riverfront, boats and docks in full instructions. New play-style four-star reward and miniseries five-star reward remain distinct. Basic Combo prerequisite is exact.',
'KUNGFU_CLOSING': 'Falling stuntmen remain rescue victims; falling large objects are hazards only in the complete instructions. Both five-star rewards and three-star Legend of the Drunken Bastards reference match.',
'KUNGFU_DELETED': 'Rotating pole remains a physical level obstacle. The short description does not invent a weapon or controller action. Complete instructions retain jumping and punching it; exact five-star rewards and stuntmen title prerequisite match.',
'WAREHOUSE_MAIN': 'Co-stars are fight opponents. Four stars here unlock Captain Won Ton; five unlock Shao Ting\'s Big End. The unlock prerequisite says four stars on all previous levels, not a four-star total. It is not conflated with the separate four-star pass instruction.',
'WAREHOUSE_DELETED': 'Behind-the-scenes cage match remains the premise. Generic five-star awesome-coolness reward is not narrowed to an invented reward. Entry requires five stars on Everybody\'s a Critic. Asset folder naming is not used to swap main/deleted titles.',
'NC_SURVIVAL_1': 'Meet your enemies escalation starts here. Four stars everywhere unlock Everybody\'s a Critic; five here is a playful just-because incentive, not another unlock. No absent survival-one lock is invented.',
'NC_SURVIVAL_2': 'More enemies escalation and timed Ninja defeat context agree. Four stars everywhere is global; five here makes the player look good without an invented reward. Swift Strike completion prerequisite is exact.',
'NC_SURVIVAL_3': 'Even more enemies escalation is retained. Four stars everywhere stays global; five here for the hell of it becomes a no-reason joke rather than an unlock. Degree/register of 훨씬 and the joke remain editorial. Three-star Little Iceberg reference is exact.'}

EDITORIAL = [
 dict(id='parody_and_fighting_register', affected_units=['DINOSAUR_MAIN','DINOSAUR_CLOSING','KUNGFU_MAIN'],
      finding='Jurassic Ass Kicking, Trouble On Bridge Over Troubled Waters and On The Waterfront contain joke/allusion candidates. Literal Korean preserves local meaning but allusion recognition and ass-kicking force are not settled.',
      options=['Retain current authored literal/collquial drafts.', 'Have the human choose individually authored stronger allusions or comic fighting register.'],
      recommendation='Retain as unapproved candidates until explicit wording selection; do not call the lost degree of allusion a proven gameplay error.'),
 dict(id='haunted_tomb_explicitness', affected_units=['ADVENTURE_MAIN','ADVENTURE_DELETED'],
      finding='유령이 출몰하는 makes haunted explicit; 유령 무덤 can sound like a tomb belonging to ghosts. EN/FR/DE establish a haunted tomb and angry spirits, while complete main instructions explicitly mention vampires. No runtime ghost model is proven.',
      options=['Retain atmospheric ghost/haunting adaptation.', 'Choose less entity-specific haunting wording and clarify the tomb relation in individually reviewed prose.'],
      recommendation='Human wording choice; do not mechanically remove the supernatural motif or claim a confirmed ghost-type mismatch.'),
 dict(id='hot_potato_metaphor', affected_units=['FOREST_DELETED'],
      finding='뜨거운 감자 같은 공주 preserves the throwing metaphor. Korean topical-controversy associations may compete with the pass-it-quickly game joke.',
      options=['Keep the explicit simile.', 'Choose a context-backed Korean comic tossing expression.'],
      recommendation='Review humor with the full catch/toss unit; no replacement with a literal burning-princess objective.'),
 dict(id='current_title_adaptations', affected_units=['TITANIC_CLOSING','DINOSAUR_CLOSING','ADVENTURE_CLOSING','KUNGFU_CLOSING','WAREHOUSE_MAIN'],
      finding='Lock/title references consistently reuse current unapproved candidates such as 타이타닉, 공룡의 습격, 안개 짙은 밤의 결투, 어느 주정뱅이의 전설 and 샤오 팅의 대단원. Earlier adaptation choices may lose source parody or detail; this review does not newly approve them.',
      options=['Approve the existing title choice and dependent reference together.', 'Revise each affected title and every dependent reference under a new explicit wording decision.'],
      recommendation='No local lock-only renaming; preserve consistency while human title review remains open.'),
 dict(id='reward_ui_wording_and_spacing', affected_units=['DINOSAUR_MAIN','SCIFI_MAIN','WAREHOUSE_MAIN','WAREHOUSE_DELETED'],
      finding='필름 필터, 게임 속도 설정, 캡틴 원톤이 열린다 and generic awesome-coolness retain reward referents. 열리다 register and 미니시리즈 versus older 미니 시리즈 spacing remain editorial consistency questions, not threshold errors.',
      options=['Keep current draft style.', 'Make a human-selected per-context UI wording/style decision with affected older candidates reviewed.'],
      recommendation='Do not bulk-normalize translated prose or infer unlocked runtime reward lists.'),
 dict(id='survival_joke_escalation', affected_units=['NC_SURVIVAL_1','NC_SURVIVAL_2','NC_SURVIVAL_3'],
      finding='Just Because..., To Look Really Good and For The Hell Of It retain non-reward motives. 그냥 and 아무 이유 없이 are close in Korean; for-the-hell-of-it cheekiness is softened. Meet / More / Even More remains distinguishable.',
      options=['Retain current playful prompts.', 'Choose stronger distinction and comic voice for each complete record.'],
      recommendation='Human tone choice, with five stars here preserved and no invented unlock reward.')]

def sha(b): return hashlib.sha256(b).hexdigest()
def blob(v): return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def require(ok, why):
    if not ok: raise ValueError(why)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--write',action='store_true'); ap.add_argument('--check',action='store_true'); args=ap.parse_args()
    guards={}; cache={}
    def read(path, expected=None):
        raw=(ROOT/path).read_bytes(); digest=sha(raw)
        require(expected is None or digest==expected, 'Hash mismatch: '+path)
        require(path not in guards or guards[path]==digest, 'Changed during review: '+path)
        guards[path]=digest; cache[path]=raw; return raw
    def doc(path, expected=None): return json.loads(read(path,expected).decode('utf-8-sig'))
    for path,digest in PINS.items(): read(path,digest)
    read('work/analysis/level_descriptions_review_001/verify.py')
    read('tests/test_level_description_batches_001.py')
    # Parent-owned administrative records are guarded only during each run, not frozen as semantic inputs.
    admin={p:sha((ROOT/p).read_bytes()) for p in ['README.md','docs/STATUS.md']}
    author=doc(AUTHOR); context=doc(CONTEXT); catalog=doc(CATALOG); base=doc(BASELINE)
    rows=base['records']; raw=read(base['source_path'],base['source_sha256'])
    by_id={r['id']:r for r in rows}; require(len(rows)==len(by_id)==1115,'Primary denominator')
    require(raw[:2]==b'\xff\xfe','UTF16 BOM')
    def parse(data):
        text=data[2:].decode('utf-16le'); lines=text.split('\r\n'); require(lines[0]=='[strings]' and lines[-1]=='','CRLF/header framing')
        result=[]
        for line in lines[1:-1]:
            key,rhs=line.split('=',1); key=key.strip(); right=rhs.rstrip(' \t')
            require(right.endswith('"'),'Final quote'); at=right.index('"'); value=right[at+1:-1]
            result.append(('global_en:'+key,value,(line+'\r\n').encode('utf-16le')))
        return result
    original=parse(raw); require(len(original)==1115,'Independent source reparse')
    for r,(identity,value,line) in zip(rows,original):
        require(r['id']==identity and r['raw_value']==value,'Independent parse identity/value')
        require(raw[r['line_offset']:r['line_offset']+r['line_size']]==bytes.fromhex(r['raw_line_hex'])==line,'Exact raw line')
        require((r['prefix']+value+r['suffix']).encode('utf-16le')==line,'Exact lexical framing')
    units={u['id']:u for u in context['functional_units']}; crecs={r['id']:r for r in context['records']}
    require(len(units)==23 and len(crecs)==325,'Context denominator')
    langs={lang:read('extracted/jam/global_'+lang+'/strings.inf') for lang in ['en','fr','de']}
    for r in crecs.values():
        for loc in [r['source_record'],*r['same_disc_comparison'].values()]:
            data=read(loc['source_path'],loc['source_sha256']); segment=data[loc['line_offset']:loc['line_offset']+loc['line_size']]
            require(segment==bytes.fromhex(loc['raw_line_hex']),'EN/FR/DE exact raw line')
            require(sha(segment)==loc['raw_line_sha256'],'EN/FR/DE line hash')
            require((loc['prefix']+loc['raw_value']+loc['suffix']).encode('utf-16le')==segment,'EN/FR/DE value framing')
            require(loc['raw_value'].encode('utf-16le').hex()==loc['raw_value_utf16le_hex'],'EN/FR/DE value bytes')
        require(all(r['source_record'][k]==v for k,v in by_id[r['id']].items()),'Context EN baseline')
    xbe=read('extracted/disc/default.xbe',context['source_identity']['xbe_sha256']); span_count=0
    def spans(obj):
        nonlocal span_count
        if isinstance(obj,dict):
            if 'file_offset' in obj and 'raw_hex' in obj:
                at=obj['file_offset']; data=bytes.fromhex(obj['raw_hex']); require(xbe[at:at+len(data)]==data,'XBE pointer/code span')
                if 'sha256' in obj: require(sha(data)==obj['sha256'],'XBE span hash')
                span_count+=1
            for child in obj.values(): spans(child)
        elif isinstance(obj,list):
            for child in obj: spans(child)
    spans(context)
    disc=context['source_identity']; member=disc['objects_member_inventory']; ip=ROOT/disc['iso_relative_path']; require(ip.stat().st_size==disc['iso_size'],'ISO size')
    with ip.open('rb') as f: f.seek(member['offset']); objects=f.read(member['size'])
    require(sha(objects)==disc['objects_member_sha256'],'Objects extent hash')
    blocks=0
    for key in ['level_blocks','configuration_blocks','wave_files','screens']:
        for b in context[key]:
            data=objects if b['source']=='source-disc:objects.txt' else read(b['source'])
            data=data[b['byte_offset']:b['byte_offset']+b['byte_size']]
            require(data==bytes.fromhex(b['raw_hex']) and sha(data)==b['sha256'] and data.decode('ascii')==b['text'],'Full source block: '+key); blocks+=1
    authored={e['id']:e['draft_text'] for u in author['units'] for e in u['entries']}
    require(len(authored)==sum(len(u['entries']) for u in author['units'])==110,'Author unique110')
    target=set(context['primary_description_ids'])|{u['record_ids']['lock'] for u in units.values() if u['record_ids']['lock']}
    require(set(authored)==target and len(target)==110,'Exact88+22 scope')
    current={r['id']:r for r in catalog['records']}; require(len(current)==463 and not target&set(current),'Catalog011 denominator/disjointness')
    role_by_id={}; unit_reports=[]
    for u in author['units']:
        src=units[u['unit_id']]; desired={v for k,v in src['record_ids'].items() if k in ['description','description_at_3','description_at_4','battle_description','championship_description','lock'] and v}
        require(desired=={e['id'] for e in u['entries']},'Whole unit assignment')
        for k,v in src['record_ids'].items():
            if v in desired: role_by_id[v]=k
        unit_reports.append(dict(unit_id=u['unit_id'],reviewed_ids=[e['id'] for e in u['entries']],result='no_confirmed_semantic_error',finding=UNIT_NOTES[u['unit_id'].removeprefix('level-unit:')],editorial_decisions=[e['id'] for e in EDITORIAL if u['unit_id'].removeprefix('level-unit:') in e['affected_units']],human_approval=False,runtime_verified=False))
    entry_reviews=[]; title_joins=[]
    title_values={r['source_text'].casefold():r for r in current.values() if r['id'].startswith('global_en:TIT_')}
    for identity,text in authored.items():
        src=by_id[identity]['raw_value']; require(re.findall(r'\d+',src)==re.findall(r'\d+',text),'Integer sequence: '+identity)
        require(not any(c in src or c in text for c in ['\\','<','>','\r','\n','\x00']),'Unexpected control syntax')
        require(not any(ord(c)<32 or 0xd800<=ord(c)<=0xdfff for c in text),'Forbidden code units')
        text.encode('utf-16le')
        for quoted in re.findall('‘([^’]+)’',text):
            candidates=[r for r in title_values.values() if r['draft_text']==quoted and r['source_text'].casefold() in src.casefold()]
            require(len(candidates)==1,'Exact source/current Korean title join: '+identity)
            title_joins.append(dict(id=identity,title_id=candidates[0]['id'],title_wording_id=candidates[0]['wording_id'],source_reference=candidates[0]['source_text'],korean_reference=quoted))
        scope='here' if ' Here ' in src else 'everywhere' if ' Everywhere ' in src else 'all_previous_levels' if 'All Previous Levels' in src else 'named_prerequisite' if identity.startswith('global_en:LOCK_') else 'promotional_description'
        if scope=='here': require('여기서' in text,'Here scope')
        if scope=='everywhere': require('모든 곳에서' in text,'Everywhere scope')
        if scope=='all_previous_levels': require('이전 모든 레벨에서' in text,'All previous scope')
        entry_reviews.append(dict(id=identity,role=role_by_id[identity],source_text=src,draft_text=text,source_line_sha256=sha(bytes.fromhex(by_id[identity]['raw_line_hex'])),draft_utf8_sha256=sha(text.encode()),integer_sequence=re.findall(r'\d+',src),source_scope=scope,semantic_result='no_confirmed_error',protected_tokens=[]))
    # Independent splice/reparse, with every unselected record and inter-record span preserved.
    rebuilt=bytearray(); cursor=0; noop=bytearray(); new_offsets={}
    for r in rows:
        gap=raw[cursor:r['line_offset']]; rebuilt.extend(gap); noop.extend(gap); line=bytes.fromhex(r['raw_line_hex']); noop.extend(line)
        replacement=(r['prefix']+authored[r['id']]+r['suffix']).encode('utf-16le') if r['id'] in authored else line
        new_offsets[r['id']]=(len(rebuilt),len(replacement)); rebuilt.extend(replacement); cursor=r['line_offset']+r['line_size']
    rebuilt.extend(raw[cursor:]); noop.extend(raw[cursor:]); require(bytes(noop)==raw,'Whole no-op roundtrip')
    parsed=parse(bytes(rebuilt)); require(len(parsed)==1115,'Candidate memory1115')
    untouched=0
    for r,(identity,value,line) in zip(rows,parsed):
        require(identity==r['id'] and value==authored.get(identity,r['raw_value']),'Candidate full reparse')
        if identity not in authored: require(line==bytes.fromhex(r['raw_line_hex']),'Untouched byte identity'); untouched+=1
    require(untouched==1005,'Untouched1005')
    manual=doc('workspace/text/translation/character_manual_candidates_001.json'); me={e['id']:e for e in manual['entries']}; name_joins=[]
    for identity,name_id in [('global_en:IDS_WAREHOUSE_MF_DESC_3','global_en:PLAYER_CAPTAIN'),('global_en:IDS_WAREHOUSE_MF_DESC_4','global_en:PLAYER_ANG_WU')]:
        require(me[name_id]['candidate_text']==current[name_id]['draft_text'] and me[name_id]['candidate_text'] in authored[identity],'Manual full name match')
        name_joins.append(dict(id=identity,name_id=name_id,korean_name=me[name_id]['candidate_text'],manual_printed_pages=me[name_id]['manual_printed_pages'],evidence_kind=me[name_id]['evidence_kind']))
    manual_terms=doc('work/analysis/manual_combat_terms_001.json'); mp=Path(manual_terms['manual']['local_pdf_path']); require(sha(mp.read_bytes())==manual['manual']['pdf_sha256'],'Manual PDF hash')
    frozen=doc(MANIFEST); package_bindings=[]; packaged={}
    for cluster,(ucount,count) in CLUSTERS.items():
        stem='level_'+cluster+'_descriptions'; dp='workspace/text/translation/'+stem+'_draft_001.json'; cp='workspace/text/reports/'+stem+'_001/context.json'; apath='workspace/text/translation/'+stem+'_authored_001.json'; md='docs/'+stem+'_draft_001.md'
        d=doc(dp); c=doc(cp); a=doc(apath); read(md)
        require(guards[apath]==frozen['batches'][cluster]['sha256']==d['authored_sha256'],'Frozen author hash')
        require(guards[dp]==c['draft_sha256'],'Context draft hash'); require(guards[MANIFEST]==d['authored_manifest_sha256'],'Frozen manifest hash')
        require(len(d['entries'])==len(a['entries'])==len(c['entries'])==count and len(c['full_functional_units'])==ucount,'Batch denominator')
        for flag in ['selected_for_build','distribution_eligible','runtime_verified']: require(d[flag] is False and c[flag] is False,'Package false gate')
        require(d['human_approval'] in [False,'not_received'] and c['human_approval'] is False,'Human gate')
        for e in d['entries']:
            require(e['id'] not in packaged and e['draft_text']==authored[e['id']],'Exact unmodified parent author'); packaged[e['id']]=e['draft_text']
        for e in c['entries']:
            require(e['source_record']==by_id[e['id']],'Package exact protected source')
            require(e['exact_authored_entry']['draft_text']==authored[e['id']],'Package authored exact')
        package_bindings.append(dict(cluster=cluster,whole_units=ucount,entries=count,draft_path=dp,draft_sha256=guards[dp],context_path=cp,context_sha256=guards[cp],authored_path=apath,authored_sha256=guards[apath],document_path=md,document_sha256=guards[md],reviewed_ids=[e['id'] for e in d['entries']]))
    require(packaged==authored,'Packaged union exact110')
    # Only safe declared validation modes; no build/product or UI operations.
    commands=[['-B','workspace/scripts/prepare_level_description_batches_001.py','--validate-only'],['-B','workspace/scripts/prepare_level_description_batches_001.py','--check-existing'],['-B','tests/test_level_description_batches_001.py']]
    reproduction=[]
    for command in commands:
        run=subprocess.run([sys.executable,*command],cwd=ROOT,capture_output=True,encoding='utf-8',errors='strict')
        require(run.returncode==0,'Reproduction failed: '+' '.join(command)+'\n'+run.stdout+'\n'+run.stderr)
        stable_stderr=re.sub(r'Ran (\d+) tests in [0-9.]+s',r'Ran \1 tests (elapsed wall-clock time omitted)',run.stderr)
        reproduction.append(dict(command='python '+' '.join(command),exit_code=run.returncode,stdout=run.stdout,stderr=stable_stderr,normalization='Only unittest elapsed wall-clock duration is omitted for deterministic evidence.'))
    for path,digest in guards.items(): require(sha((ROOT/path).read_bytes())==digest,'End source guard: '+path)
    for path,digest in admin.items(): require(sha((ROOT/path).read_bytes())==digest,'End administrative guard: '+path)
    report=dict(schema_version=1,review_id='level-descriptions-independent-review-001',date='2026-11-07',
        result='independent_review_complete_no_confirmed_errors_human_approval_pending',confirmed_semantic_issues=[],confirmed_mechanical_issues=[],
        scope=dict(whole_units=23,unique_ids=110,descriptions=88,locks=22,full_source_records=1115,current_catalog_records=463,current_catalog_overlap=0),
        editorial_decisions=EDITORIAL,unit_reviews=unit_reports,entry_reviews=entry_reviews,
        semantic_high_risk_findings=['Rescue and protection roles retained in TITANIC_CS, KUNGFU_CS, FOREST_MF and FOREST_CS.', 'SCIFI_CS follows escaping subjects in EN/FR and the capture instruction; the DE preposition is not followed mechanically.', 'Warehouse four-star pass and five-star final-scene unlock remain distinct. All previous levels and everywhere remain distinct from here.', 'Survival five-star lines do not invent unlock rewards.', 'The same promotional texts in battle/championship are not claimed as the active combat-rule selector.'],
        title_reference_joins=title_joins,manual_name_joins=name_joins,manual_pdf_sha256=manual['manual']['pdf_sha256'],
        mechanics=dict(status='PASS',independent_parser=True,source_records_reparsed=1115,changed_records=110,untouched_records_byte_identical=1005,no_op_exact_roundtrip=True,memory_only_reparse=True,candidate_size=len(rebuilt),candidate_sha256=sha(bytes(rebuilt)),EN_FR_DE_records_verified=975,source_blocks_verified=blocks,xbe_spans_verified=span_count,protected_token_count=0,numeric_sequences_exact=110,source_objects_extent_sha256=sha(objects),INF_emitted=False),
        package_bindings=package_bindings,reproduction=reproduction,source_guards=dict(sorted(guards.items())),source_guards_unchanged=True,administrative_files_unchanged_during_review=True,
        human_approval=False,selected_for_build=False,distribution_eligible=False,runtime_verified=False,layout_verified=False,
        boundaries=dict(prose_edited=False,canonical_ledger_changed=False,README_STATUS_changed=False,source_ISO_changed=False,full_ISO_rehash=False,UI_emulator_process_window_focus_input_operations=False),
        limits=['Semantic review is independent; agreement does not constitute human wording approval.', 'All source values, threshold text and current title/name choices retain their evidence scope. No live unlock predicate, template selector or active combat rule was inferred.', 'Manual name spellings are inherited from the recorded visual manual audit and independently PDF-hash-checked here; this pass does not claim new visual page inspection.', 'No font/glyph repertoire, display geometry, wrapping, runtime fit or emulator execution is verified. New prose remains unselected and non-distributable.', 'Full ISO identity is inherited; this run verifies size and exact objects.txt extent only.', 'Parent-owned README/STATUS are read-only guarded within the review, not frozen as semantic dependencies.'])
    lines=['# Independent level-description review 001','','No confirmed semantic or mechanical error found in the exact 110 candidates across 23 complete units. Human wording approval, layout, runtime and distribution eligibility remain false.','',
           '## Confirmed issues','','None found. This is independent review, not approval.','',
           '## Mechanical evidence','',f'- Independently reparsed all 1,115 source and candidate records in memory; 1,005 unselected records are byte-identical.',f'- Verified 975 EN/FR/DE context records, {blocks} source blocks and {span_count} XBE evidence spans.',
           '- All 110 numeric sequences match. These 110 source/draft values are token-free. No INF/JAM/ISO/font was emitted.',f'- {len(title_joins)} quoted title references match their exact source referents and current catalog011 candidates. Captain Won Ton and Shao Ting match manual-backed current full names.',
           '- Frozen three-package union exactly preserves parent-authored prose. Validation, reproduction and focused tests pass.',
           '- Current catalog011 remains 463 records and has zero overlap with these 110 new IDs. No new catalog or canonical ledger was written.','',
           '## High-impact meaning checks','']
    lines += ['- '+s for s in report['semantic_high_risk_findings']]
    lines += ['','## Editorial choices, not confirmed errors','']
    for e in EDITORIAL: lines += ['### '+e['id'],'',e['finding'],'','Options: '+ ' / '.join(e['options']),'','Recommendation: '+e['recommendation'],'']
    lines += ['## Unit coverage','']
    for u in unit_reports: lines += ['### '+u['unit_id'],'',u['finding'],'','IDs: '+', '.join(u['reviewed_ids']),'']
    lines += ['## Boundaries','','No UI, emulator, process/window inspection, focus or input actions. No prose, source, canonical, README/STATUS, build, font or ISO modification. Runtime and layout remain unverified. Full ISO not rehashed.','',
              '## Reproduce','','python -B work/analysis/level_descriptions_review_001/verify.py --check','']
    outputs={OUT+'.json':blob(report),OUT+'.md':('\n'.join(lines)).encode('utf-8')}
    if args.write:
        require(not args.check,'Choose write or check')
        for path in outputs: require(not (ROOT/path).exists(),'Refuse overwrite: '+path)
        for path,data in outputs.items():
            with (ROOT/path).open('xb') as f: f.write(data)
    if args.check:
        for path,data in outputs.items(): require((ROOT/path).read_bytes()==data,'Review reproduction differs: '+path)
    print(json.dumps(dict(status='PASS',scope=report['scope'],mechanics=report['mechanics'],quoted_title_joins=len(title_joins),artifacts={p:sha(b) for p,b in outputs.items()}),indent=2))

if __name__=='__main__': main()
