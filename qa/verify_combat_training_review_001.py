"""Independent, file-only review verification. Never writes translated or game data."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, re, struct, subprocess, sys
import capstone
ROOT = Path(__file__).resolve().parents[1]
SELF = 'qa/verify_combat_training_review_001.py'
MANIFEST = 'qa/combat_training_review_bindings_001.json'
SOURCE = 'workspace/text/source/global_en_strings.json'
CONTEXT = 'work/combat_training_context_001/combat_training_context_001.json'
CATALOG = 'workspace/text/reports/draft_worklist_012.json'

def sha(b): return hashlib.sha256(b).hexdigest()
def require(v, m):
    if not v: raise ValueError(m)
def unique(pairs):
    d = {}
    for k,v in pairs:
        require(k not in d, 'Duplicate JSON key: '+k); d[k]=v
    return d
def load(p): return json.loads((ROOT/p).read_bytes(), object_pairs_hook=unique)
def encoded(x): return (json.dumps(x, ensure_ascii=False, indent=2)+'\n').encode('utf-8')
def binding(p): return {'path':p, 'sha256':sha((ROOT/p).read_bytes())}

def parse_inf(raw, language):
    require(raw[:2]==b'\xff\xfe','UTF-16LE BOM')
    lines=raw[2:].decode('utf-16le').splitlines(keepends=True)
    require(lines[0].strip()=='[strings]','INF header')
    pat=re.compile(r'(?P<prefix>(?P<key>[A-Za-z0-9_]+)[ \t]*=[ \t]*")(?P<value>.*)(?P<suffix>"[ \t]*(?:\r\n|\n|\r)?)',re.DOTALL)
    offset=2+len(lines[0].encode('utf-16le')); rows=[]; ids=set()
    for line in lines[1:]:
        m=pat.fullmatch(line); require(m is not None,'Unparsed INF line')
        key=m['key']; identity='global_'+language+':'+key
        require(identity not in ids,'Duplicate INF key');ids.add(identity)
        b=line.encode('utf-16le')
        rows.append(dict(id=identity,key=key,line_offset=offset,line_size=len(b),raw_line_hex=b.hex(),raw_value=m['value'],prefix=m['prefix'],suffix=m['suffix']))
        offset+=len(b)
    require(offset==len(raw),'INF end mismatch');require(len(rows)==1115,'INF denominator mismatch')
    require(b'\xff\xfe'+b''.join(z.encode('utf-16le') for z in lines)==raw,'Exact source roundtrip')
    return rows

def token_checks(source,target):
    require(isinstance(target,str) and target!='','Empty translation')
    require(not any(ord(z)<32 for z in target),'Raw control in translation')
    tok=lambda s:re.findall(r'<[0-9.]+>|\\.',s)
    require(tok(source)==tok(target),'Control identity or order')
    require(re.findall(r'[0-9]+',source)==re.findall(r'[0-9]+',target),'Decimal sequence')
    require(source.count('"')==target.count('"'),'ASCII quotes')
    a,b=source.split(r'\n'),target.split(r'\n');require(len(a)==len(b),'Logical rows')
    for x,y in zip(a,b):
        require((x=='')==(y==''),'Blank row')
        require(x.count('\xa0')==y.count('\xa0'),'NBSP row')
        require(len(x)-len(x.rstrip(' '))==len(y)-len(y.rstrip(' ')),'Trailing spaces')
        require(x.count('"')==y.count('"'),'Quote row')
        require(tok(x)==tok(y),'Action token row')
    return dict(ordered_controls=tok(source),logical_rows=len(a),blank_rows=[i for i,x in enumerate(a) if x==''],nbsp_per_row=[x.count('\xa0') for x in a],trailing_spaces_per_row=[len(x)-len(x.rstrip(' ')) for x in a],ascii_quotes=source.count('"'),decimal_sequence=re.findall(r'[0-9]+',source),maximum_authored_row_utf16_units=max(len(x.encode('utf-16le'))//2 for x in b),pixel_fit_verified=False)

def simulate(raw,rows,proposals):
    out=bytearray();end=0
    for r in rows:
        start=r['line_offset'];require(start>=end,'Overlapping input')
        out.extend(raw[end:start]);out.extend((r['prefix']+proposals.get(r['id'],r['raw_value'])+r['suffix']).encode('utf-16le'));end=start+r['line_size']
    out.extend(raw[end:]);candidate=bytes(out);parsed=parse_inf(candidate,'en');untouched=0
    for before,after in zip(rows,parsed):
        require(before['id']==after['id'],'Order/identity changed')
        require((before['prefix'],before['suffix'])==(after['prefix'],after['suffix']),'Framing changed')
        require(after['raw_value']==proposals.get(before['id'],before['raw_value']),'Value changed')
        if before['id'] not in proposals:
            require(before['raw_line_hex']==after['raw_line_hex'],'Untouched source bytes changed');untouched+=1
    if not proposals:require(candidate==raw,'No-op is not byte identical')
    return dict(records_parsed=len(parsed),replaced_records=len(proposals),untouched_records=untouched,simulation_sha256=sha(candidate),simulation_bytes=len(candidate),INF_written=False)

def verify_xbe(ctx,xbe):
    base=struct.unpack_from('<I',xbe,0x104)[0];n=struct.unpack_from('<I',xbe,0x11c)[0];sa=struct.unpack_from('<I',xbe,0x120)[0]-base
    sections=[struct.unpack_from('<5I',xbe,sa+i*0x38) for i in range(n)]
    def off(va):
        for flags,v,vs,f,fs in sections:
            if v<=va<v+fs:return f+va-v
        if base<=va<base+struct.unpack_from('<I',xbe,0x108)[0]:return va-base
        raise ValueError('Unmapped XBE VA '+hex(va))
    dis=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);insn=0
    for r in ctx['bounded_disassembly']:
        va=int(r['va_start'],16);o=off(va);b=bytes.fromhex(r['bytes_hex'])
        require(o==r['file_offset'] and xbe[o:o+len(b)]==b and sha(b)==r['sha256'],'XBE bounded range')
        actual=list(dis.disasm(b,va));require(len(actual)==len(r['instructions']),'Disassembly count')
        for a,e in zip(actual,r['instructions']):
            require((hex(a.address),a.bytes.hex(),a.mnemonic,a.op_str)==(e['va'],e['bytes_hex'],e['mnemonic'],e['operands']),'Disassembly record')
        insn+=len(actual)
    for r in ctx['inherited_xbe_ranges_revalidated']:
        o=off(int(r['va_start'],16));require(sha(xbe[o:o+r['byte_size']])==r['sha256'],'Inherited XBE range')
    pointers=0
    for name,rows in ctx['pointer_tables'].items():
        for r in rows:
            o=off(int(r['va'],16));require(o==r['file_offset'] and xbe[o:o+4].hex()==r['raw_hex'],'Pointer row')
            t=r.get('target')
            if t and 'raw_hex' in t:
                to=off(int(t['va'],16));b=bytes.fromhex(t['raw_hex'])
                require(to==t['file_offset'] and xbe[to:to+len(b)]==b,'Pointer target')
                require(struct.unpack_from('<I',xbe,o)[0]==int(t['va'],16),'Pointer target VA')
            pointers+=1
    for u in ctx['nc_training_units']:
        r=u['source_node'];o=off(int(r['va'],16));b=bytes.fromhex(r['raw_hex'])
        require(o==r['file_offset'] and xbe[o:o+len(b)]==b and sha(b)==r['sha256'],'NC node')
    return dict(xbe_sha256=sha(xbe),bounded_code_ranges=len(ctx['bounded_disassembly']),instructions_redecoded=insn,inherited_code_ranges=len(ctx['inherited_xbe_ranges_revalidated']),pointer_rows=pointers,nc_nodes=4,capstone_version=capstone.__version__,runtime_verified=False)

COMBAT_NOTES={
 'IDS_ROUND_BATTLE':'Separate label and numeric object: required rounds, not rounds already won.',
 'IDS_ROUND_CHAMP':'Separate remaining-round label and decimal object preserved.',
 'IDS_ROUND_CHAMP_CLOSING':'Winner bonus label; closing branch omits the decimal and combat-rule objects.',
 'SCORE':'Kill-count scoring stays separate from STYLE performance points; team subject remains team.',
 'TAKES':'Most lives remaining at scene end wins, and a lost life cannot be regained. Existing menu label is a human-review candidate, not an authorization to infer life transfer.',
 'MOJO':'Longest possession time and killing the holder to steal are preserved. First-kill acquisition occurs only in FREE wording.',
 'POINTS':'Fighting/performance score and highest-score victory preserved, not reduced to kill count.',
 'NINJA':'Three-star advancement is preserved within this source record; warehouse four-star and finale five-star instructions remain distinct.',
 'SUDDEN':'One chance and last surviving player/team preserved. Film-take metaphor is reduced and remains an editorial choice.',
 'WOODEN':'Destroy the most dummies; Super Attacks keep enemies away longer. No invented extra dummy-point reward.'}

def training_note(key):
    if key.startswith('LOCK_NC_TRAINING_'):return 'Three-star prerequisite and current exact stage-title candidate match. Not the separate four/five-star gates.'
    if key.startswith('IDS_NC_TRAINING_'):return 'NC node description matches its co-indexed lesson. Arsenal denotes breadth of techniques, not physical weapons.'
    if key.startswith('LOCK_TRAINING_'):return 'Current exact NC title candidate matches. Display consumer for the success string remains unclosed.'
    if 'FREE_TRAIN' in key:return 'Free practice retains deliberately casual profanity; tone/intensity needs human judgment.'
    if 'FAST_COUNT' in key or key.endswith('COMBAT_FAST'):return 'FAST counter occurs DURING the opponent combo, and uses fast attack. Success text preserves enemy counter-baiting and action-token row.'
    if 'COUNT' in key:return 'COUNT counters BEFORE the red unblockable hit. Attack/fast-attack alternatives and blocking-until-red condition remain distinct from FAST/RECOVER.'
    if 'RECOVER' in key:return 'RECOVER blocks first, then counters after the opponent combo while recovery prevents blocking; HUD explicitly says JUST AFTER the three-hit combo.'
    if 'TRIP' in key:return 'Unblockable trip, lift, then throw off-platform sequence retained; three action icons retain order. Success teaches a separate attack-button kick.'
    if 'BLOCK' in key and 'UNBLOCK' not in key:return 'Weak-attack defense preserved. Success joke remains an editorial adaptation; practical START > controller options > autoblock route and exact UI labels remain.'
    if 'TAUNT' in key:return 'Taunt and knockdown are simultaneous; three successful taunts, extended down time and Super Attack preserved. Power-ball wording remains editorial, not observed artwork.'
    if 'RUN' in key:return 'Brief run precedes running attack; aiming during the attack, crowd use and less-blocking targets are preserved as applicable.'
    if 'WIDE' in key:return 'Spin attack makes room against surrounding enemies; weakness and use during combos retained as applicable.'
    if 'WOOD' in key:return 'Dummy destruction, displayed input sequence/timing and subtitle hints retained. Approximately forty remains approximate; advanced openers remain a,a OR f OR a,f, not one long sequence.'
    if 'MED' in key:return 'Medium power/speed and attack icon retained; empty alternative stages were not filled.'
    if 'FAST' in key:return 'Fast attack remains quick but weak, distinct from the FAST_COUNTER lesson.'
    if 'UNBLOCK' in key:return 'Heavy-attack HUD instruction preserved; source-empty initial/fail/win records remain excluded.'
    if 'FIGHT' in key:return 'Recovery by button presses while knocked out is temporary incapacity, not death/life restoration; exact Korean term remains editorial.'
    raise ValueError('No semantic review note for '+key)

def combat_note(key):
    if key in COMBAT_NOTES:return COMBAT_NOTES[key]
    return next(v for k,v in COMBAT_NOTES.items() if '_'+k+'_' in key)

def build():
    manifest=load(MANIFEST); inputs={SELF:sha((ROOT/SELF).read_bytes()),MANIFEST:sha((ROOT/MANIFEST).read_bytes())}
    for p,h in manifest['pins'].items():
        require(sha((ROOT/p).read_bytes())==h,'Pinned evidence changed: '+p);inputs[p]=h
    rawctx=load(CONTEXT);base=load(SOURCE);catalog=load(CATALOG)
    spec=importlib.util.spec_from_file_location('review_erratum',ROOT/'work/combat_training_context_erratum_001/build_erratum.py');helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
    ctx=helper.apply_erratum(rawctx,load(manifest['erratum']));helper.validate_corrected_context(ctx)
    require(len(ctx['records'])==200,'Corrected context denominator')
    languages={};raws={}
    for l in ['en','fr','de']:
        path='extracted/jam/global_'+l+'/strings.inf';raws[l]=(ROOT/path).read_bytes();languages[l]=parse_inf(raws[l],l);inputs[path]=sha(raws[l])
    require(languages['en']==base['records'],'Independent parser differs from extraction baseline')
    require(base['source_sha256']==sha(raws['en']),'Source INF binding')
    bylang={l:{r['key']:r for r in rows} for l,rows in languages.items()}
    source_triples=0
    for r in ctx['records']:
        for l,s in r['languages'].items():
            if 'raw_line_hex' not in s:continue
            require(all(s[k]==v for k,v in bylang[l][r['key']].items()),'Context multilingual source mismatch');source_triples+=1
    for p,h in ctx['input_sha256'].items():
        require(sha((ROOT/p).read_bytes())==h,'Context input hash mismatch: '+p);inputs[p]=h
    xbe=verify_xbe(ctx,(ROOT/'extracted/disc/default.xbe').read_bytes())
    all_proposals={};package_results={};reports={};catalog_ids={r['id'] for r in catalog['records']}
    require(len(catalog_ids)==573,'Prior current catalog denominator')
    for kind,spec in manifest['packages'].items():
        draft=load(spec['draft']);package=load(spec['context']);authored=load(spec['authored'])
        entries=draft['entries'];require(entries==authored['entries'],'Serializer changed authored prose')
        if kind=='training':require(package['corrected_source_context']==ctx,'Training corrected context differs')
        require(len(entries)==spec['count'],'Package denominator')
        require(not draft['selected_for_build'] and not draft['distribution_eligible'] and not draft['runtime_verified'],'Unexpected eligibility')
        for p,h in package['input_sha256'].items():
            require(sha((ROOT/p).read_bytes())==h,'Package input hash mismatch: '+p);inputs[p]=h
        proposals={e['id']:e['draft_text'] for e in entries};require(len(proposals)==len(entries),'Duplicate authored IDs')
        require(not (set(proposals)&catalog_ids),'Already-current ID included')
        require(not (set(proposals)&set(all_proposals)),'Package overlap');all_proposals.update(proposals)
        mechanics={identity:token_checks(bylang['en'][identity.split(':',1)[1]]['raw_value'],value) for identity,value in proposals.items()}
        require({r['id'] for r in package['entries']}==set(proposals),'Package context entry set')
        for e in package['entries']:
            key=e['id'].split(':',1)[1]
            require(e['exact_authored_text']==proposals[e['id']],'Package context wording')
            require(e['source_record']==bylang['en'][key],'Package source record')
            for l,source_row in e['same_disc_comparison'].items():
                require(all(source_row[k]==v for k,v in bylang[l][key].items()),'Package multilingual entry')
        simulation=simulate(raws['en'],languages['en'],proposals)
        require(simulation['untouched_records']==1115-len(entries),'Untouched denominator')
        checks=package['mechanical_checks']
        require(simulation['simulation_sha256']==checks['simulation_sha256'],'Independent simulation differs from serializer')
        package_results[kind]=dict(count=len(entries),simulation=simulation,ordered_controls=sum(len(x['ordered_controls']) for x in mechanics.values()),ascii_quotes=sum(x['ascii_quotes'] for x in mechanics.values()),nbsp_count=sum(sum(x['nbsp_per_row']) for x in mechanics.values()),record_count=len(mechanics))
        review_entries=[]
        for e in entries:
            key=e['id'].split(':',1)[1];unit_refs=[]
            if kind=='training':
                for u in ctx['training_units']:
                    if key in [r['key'] for r in u['sequence']]+u['related_subtitle_keys']+u['dynamic_subtitle_source_order']:unit_refs.append(u['id'])
                for u in ctx['nc_training_units']:
                    if key in u['roles'].values():unit_refs.append('nc-node:'+str(u['source_node']['order']))
            else:unit_refs=['combat-round-composition']
            review_entries.append(dict(id=e['id'],wording_sha256=sha(e['draft_text'].encode('utf-8')),source_line_sha256=sha(bytes.fromhex(bylang['en'][key]['raw_line_hex'])),source_languages_reviewed=['en','fr','de'],complete_unit_refs=unit_refs,semantic_review='independently_reviewed_no_confirmed_mistranslation',note=training_note(key) if kind=='training' else combat_note(key),mechanical_checks=mechanics[e['id']],human_approval=False,selected_for_build=False,distribution_eligible=False,runtime_verified=False))
        reports[kind]=dict(schema_version=1,review_id=spec['review_id'],reviewer='independent_review_combat_lesson_drafts',review_date='2026-11-07',scope='File-only independent source/context/semantic/mechanical review; no Korean text edits.',review_status='needs_human_review',independent_review_completed=True,technical_checks_passed=True,bindings={k:binding(spec[k]) for k in ['draft','context','authored','serializer','tests']},source_baseline=binding(SOURCE),source_context=binding(CONTEXT),context_erratum=binding(manifest['erratum']),current_reference_catalog=binding(CATALOG),verifier=binding(SELF),manifest=binding(MANIFEST),reviewed_record_count=len(entries),reviewed_entry_ids=[e['id'] for e in entries],entries=review_entries,confirmed_translation_errors=[],confirmed_context_evidence_errors=[dict(id='taunt_threshold_wrong_miniseries_key',source_context=CONTEXT,json_location='semantic_questions[id=taunt_threshold]',wrong_key='IDS_INSTRUCT_VAR_LAM_3',correct_key='IDS_INSTRUCT_VAR_NINJA_3',finding='NINJA_3 requires FIVE taunts. LAM_3 instead describes a mountain duel with ten lives and supercharged KOs. Frozen context001 remains byte unchanged; use the linked source-bound erratum. Korean candidates are unaffected.')],mechanical_result=package_results[kind],human_approval=False,selected_for_build=False,build_eligible=False,distribution_eligible=False,runtime_verified=False)
    require(len(all_proposals)==74,'Combined scope')
    require({e.split(':',1)[1] for e in all_proposals if e not in {x['id'] for x in load(manifest['packages']['combat']['draft'])['entries']}}==set(ctx['authoring_scope']['new_authoring_candidate_keys']),'Training scope not complete')
    combined=simulate(raws['en'],languages['en'],all_proposals);noop=simulate(raws['en'],languages['en'],{})
    current={r['source_key']:r['draft_text'] for r in catalog['records']}
    exact_references=[]
    for rule,menu in [('SCORE','SCORE'),('TAKES','TAKES'),('MOJO','MOJO'),('POINTS','POINTS'),('WOODEN','WOODEN_MAN')]:
        for mode in ['FREE','TEAM']:
            identity='global_en:IDS_INSTRUCT_COMBAT_'+rule+'_'+mode
            require('"'+current['COMBAT_RULE_'+menu]+'"' in all_proposals[identity],'Current combat label mismatch')
            exact_references.append(dict(id=identity,reference='global_en:COMBAT_RULE_'+menu,text=current['COMBAT_RULE_'+menu]))
    block=all_proposals['global_en:IDS_WIN_COMBAT_BLOCK_TRAIN']
    for key in ['IDS_CONTROLLER_TITLE','CONTROLLER_AUTOBLOCK_TITLE']:
        require(current[key] in block,'Current block-setting label mismatch');exact_references.append(dict(id='global_en:IDS_WIN_COMBAT_BLOCK_TRAIN',reference='global_en:'+key,text=current[key]))
    require('START' in block,'Literal START missing')
    require(current['IDS_MAIN_MENU_BUTTON_FREE'] in all_proposals['global_en:IDS_WIN_COMBAT_WOOD_TRAIN'],'Current freestyle label mismatch')
    exact_references.append(dict(id='global_en:IDS_WIN_COMBAT_WOOD_TRAIN',reference='global_en:IDS_MAIN_MENU_BUTTON_FREE',text=current['IDS_MAIN_MENU_BUTTON_FREE']))
    lock_refs={'LOCK_NC_TRAINING_1':'TIT_NC_SURVIVAL_1_TITLE','LOCK_NC_TRAINING_2':'TIT_KUNGFU_DELETED_TITLE','LOCK_NC_TRAINING_3':'TIT_FOREST_DELETED_TITLE','LOCK_NC_TRAINING_4':'TIT_ADVENTURE_DELETED_TITLE'}
    for a,b in lock_refs.items():
        require(current[b] in all_proposals['global_en:'+a],'Current NC prerequisite title mismatch');exact_references.append(dict(id='global_en:'+a,reference='global_en:'+b,text=current[b]))
    for u in ctx['nc_training_units']:
        a,b=u['roles']['unlock_success'],u['roles']['plain_title']
        require(current[b] in all_proposals['global_en:'+a],'Current NC success title mismatch');exact_references.append(dict(id='global_en:'+a,reference='global_en:'+b,text=current[b]))
    # Independently verify the correction directly against all three source files.
    correction={l:{k:bylang[l][k]['raw_value'] for k in ['IDS_INSTRUCT_VAR_NINJA_3','IDS_INSTRUCT_VAR_LAM_3']} for l in ['en','fr','de']}
    require('FIVE Taunts' in correction['en']['IDS_INSTRUCT_VAR_NINJA_3'] and '10 lives' in correction['en']['IDS_INSTRUCT_VAR_LAM_3'],'Erratum source')
    # Complete adjacent source units remain supporting context, not additional reviewed Korean drafts.
    combat_context=load(manifest['packages']['combat']['context']);adjacent_triples=0
    for r in combat_context['adjacent_level_source_records']:
        for l,s in [('en',r['source_record']),*r['same_disc_comparison'].items()]:
            require(all(s[k]==v for k,v in bylang[l][s['key']].items()),'Adjacent source mismatch');adjacent_triples+=1
    executions=[]
    for command in manifest['validation_commands']:
        result=subprocess.run([sys.executable,'-B',*command],cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
        require(result.returncode==0,'Validation failed: '+' '.join(command)+'\n'+result.stdout+result.stderr)
        match=re.search(r'Ran (\d+) tests?',result.stdout+result.stderr)
        executions.append(dict(command='python -B '+' '.join(command),exit_code=0,tests=int(match.group(1)) if match else None))
    shared_limits=['Independent review is not human approval. No source, Korean draft, canonical ledger, font, asset, XBE, JAM or ISO was edited.','All 1115 source records parsed in EN/FR/DE; no-op byte equality and in-memory candidate reparses do not prove target runtime parsing.','Action icons remain controller-configuration dependent. No fixed physical-button substitution was approved.','FONT_SIMPLE glyph coverage, actual widths, assembled layout, shadows, safe area, animation, active resource residency and runtime are unverified. No automatic wrap/shrink or character-count cap is assumed.','Training initial/fail/win rows are co-indexed alternatives, not a guaranteed linear temporal sequence. Complete upstream state-writer closure remains open.','Current catalog012, names, menu labels, manual terms, WOOD1/2 and eight NC titles are supporting unapproved development wording, not new human terminology decisions.','Original whole ISO hash is recorded provenance, not recomputed by this reviewer. Source-context reproduction rechecks its bounded ISO evidence.','This review applies only to the exact per-package, authored, source, code and erratum hashes; changed wording or evidence requires affected review again.']
    reports['combat']['editorial_choices']=[dict(id='rule_labels',affected_ids=[e['id'] for e in reports['combat']['entries'] if any(s in e['id'] for s in ['TAKES','POINTS','SCORE'])],finding='Current labels match COMBAT_RULE_SCORE/TAKES/POINTS candidates. 생명 뺏기 can suggest transfer and 멋진 장면 adapts STYLE; full rule prose preserves the actual mechanics. Human wording choice remains open; no confirmed gameplay error.'),dict(id='film_take',affected_ids=[e['id'] for e in reports['combat']['entries'] if 'SUDDEN' in e['id']],finding='기회는 단 한 번 preserves one chance but reduces the film-take pun. Editorial choice, not a confirmed rule error.')]
    reports['combat']['consumer_scope']={'complete_unit':'Round label + separate counter + independently selected combat block + level block when permitted by dispatch.','adjacent_level_units':23,'adjacent_instruction_comparison':'All ordinary/NC instruction sources in EN/FR/DE reviewed as supporting context; this review does not reapprove the existing Korean level translations.','mode0':'All four slots; no arbitrary combat/level Cartesian pair is declared reachable.','mode3_closing':'Round label and level only; decimal/combat omitted.','mode1':'NC level only; generic three-star combat wording must not replace warehouse four-star or finale five-star gates.','layout':'No combined-fit safety in bounded composer; synthetic 568.2-unit example is not an observed reachable Korean overflow.'}
    reports['training']['editorial_choices']=[dict(id='sink_block_pun',affected_ids=['global_en:IDS_WIN_COMBAT_BLOCK_TRAIN'],finding='Kitchen-sink blockage wordplay is individually adapted; FR/DE also adapt the joke. Practical START, 컨트롤러 설정 and 자동 방어 instructions remain. Human tone/pun choice open.'),dict(id='power_balls',affected_ids=['global_en:IDS_WIN_COMBAT_TAUNT_TRAIN'],finding='힘의 구슬 follows EN balls and DE spheres; FR drains power. Taunt power theft is preserved. Visual identity and innuendo are not proven; human choice open.'),dict(id='casual_profanity',affected_ids=['global_en:IDS_INSTRUCT_COMBAT_FREE_TRAIN'],finding='꼴리는 대로 renders casual profanity; acceptable intensity/voice requires human judgment.'),dict(id='arsenal_metaphor',affected_ids=['global_en:IDS_NC_TRAINING_1_DESC','global_en:IDS_NC_TRAINING_4_DESC'],finding='Current authored_002 uses breadth of techniques, avoiding a false physical-weapons instruction. Exact metaphor/voice remains a human choice.'),dict(id='knocked_out_context',affected_ids=['global_en:IDS_TRAIN_FIGHT_SUB'],finding='Here KO is recoverable downed/incapacitated state, not loss of life. 기절 is a contextual candidate and not a universal adopted KO translation.')]
    reports['training']['consumer_scope']={'training_units':15,'nc_nodes':4,'initial_fail_win':'Slot3 FONT_SIMPLE, styles23/26; distinct initial/result centers.','hud':'FONT_SIMPLE style4,0.9 scale; nominal640x200 rectangle, no safe-area proof.','nc_description_lock':'FONT_SIMPLE style3,0.8 scale from bounded selected-node getter; current state/selection not proven.','nc_unlock_success':'Four success-string consumers not independently closed. Do not inherit ornate-title style39.','existing_titles':'Eight formatted/plain titles are supporting context only; four exact names referenced by success strings match catalog012.','source_empty_exclusions':ctx['authoring_scope']['excluded_empty_source_keys'],'held_generic_wood_sub':'IDS_TRAIN_WOOD_SUB has no direct exact-key consumer established and was not authored.','historic_authored_001':'Not current and not reviewed as current; authored_002 is the exact binding.'}
    common=dict(schema_version=1,review_id='combat_training_review_checks_001',source_language_record_counts={k:len(v) for k,v in languages.items()},source_context_language_records_checked=source_triples,adjacent_level_language_records_checked=adjacent_triples,no_op=noop,packages=package_results,combined74=combined,xbe=xbe,context_correction_source=correction,exact_current_label_checks=exact_references,executed_validations=executions,input_sha256=inputs,human_approval=False,build_eligible=False,runtime_verified=False,INF_written=False)
    outputs={'qa/logs/combat_training_review_checks_001.json':encoded(common)}
    for kind,r in reports.items():
        r['limits']=shared_limits;r['independent_verification_log']={'path':'qa/logs/combat_training_review_checks_001.json','sha256':sha(outputs['qa/logs/combat_training_review_checks_001.json'])}
        path=manifest['packages'][kind]['review_json'];outputs[path]=encoded(r)
        lines=['# '+r['review_id'],'','Independent file-only review of '+str(r['reviewed_record_count'])+' exact current Korean candidates. No confirmed Korean semantic or protected-information defect was found. This is not human approval or build/runtime eligibility.','', '## Exact bindings','']
        for k,b in r['bindings'].items():lines.append('- '+k+': `'+b['path']+'` SHA256 `'+b['sha256']+'`.')
        lines+=['- Source context: `'+CONTEXT+'` SHA256 `'+r['source_context']['sha256']+'`.','- Required context erratum: `'+r['context_erratum']['path']+'` SHA256 `'+r['context_erratum']['sha256']+'`.','','## Confirmed evidence correction','','Frozen context001 miscites LAM_3 as the five-taunt miniseries. The correct source is NINJA_3. LAM_3 specifies ten lives and supercharged KOs. Current Korean candidates need no change for this correction.','','## Mechanical verification','', '- All EN/FR/DE source INF files independently parsed at 1115 records each.','- Candidate in-memory reparse: '+str(r['mechanical_result']['count'])+' replacements, '+str(r['mechanical_result']['simulation']['untouched_records'])+' byte-identical untouched records.','- Ordered controls, same-row action icons, blank rows, decimals, ASCII quotes, NBSP and significant trailing spaces retained.','- Code evidence: 23 independently redecoded ranges / 596 instructions; 91 inherited byte ranges, 95 pointer rows and four NC nodes verified.','- No INF, font, game, canonical or ISO output.','','## Editorial choices','']
        for q in r['editorial_choices']:lines.append('- '+q['id']+': '+q['finding'])
        lines+=['','## Consumer scope','']
        for k,v in r['consumer_scope'].items():lines.append('- '+k+': '+(json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else str(v)))
        lines+=['','## Reviewed entries','']
        for e in r['entries']:lines.append('- `'+e['id']+'`: '+e['note'])
        lines+=['','## Limits','']+['- '+z for z in shared_limits]+['','Reproduce all reports without modifying inputs: `python -B qa/verify_combat_training_review_001.py --check`.','']
        outputs[path.replace('.json','.md')]='\n'.join(lines).encode('utf-8')
    for p,h in inputs.items():require(sha((ROOT/p).read_bytes())==h,'Input changed during review: '+p)
    return outputs,common

if __name__=='__main__':
    ap=argparse.ArgumentParser();g=ap.add_mutually_exclusive_group();g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true');a=ap.parse_args()
    outputs,report=build()
    if a.write:
        require(not any((ROOT/p).exists() for p in outputs),'Refusing overwrite of review artifact')
        for p,b in outputs.items():
            with (ROOT/p).open('xb') as f:f.write(b)
            require((ROOT/p).read_bytes()==b,'Review output readback')
    if a.check:
        for p,b in outputs.items():require((ROOT/p).read_bytes()==b,'Review reproduction differs: '+p)
    print(json.dumps({'outputs':{p:sha(b) for p,b in outputs.items()},'packages':report['packages'],'combined74':report['combined74'],'verified':a.check},ensure_ascii=False,indent=2))
