"""Reproduce a new file-only source/context audit. No translation or game writes.

Default computes in memory; --write only creates absent reports; --check compares.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import struct
import capstone

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
NAME = 'combat_training_context_001'
XBE_SHA = 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
OBJECT_OFFSET, OBJECT_SIZE = 388517888, 298937
OBJECT_SHA = '8be292d919b3c98227e216a89ed28146df0a6fcac36a3ed2d2e73a56fda40406'
SUBS = {0: [], 1: ['IDS_TRAIN_WOOD_SUB'], 2: ['IDS_TRAIN_TAUNT_SUB', 'IDS_TRAIN_TAUNT_SIG_SUB'],
    3: ['IDS_TRAIN_BLOCK_SUB'], 4: ['IDS_TRAIN_TRIP_SUB'], 5: ['IDS_TRAIN_RECOVER_SUB'],
    6: ['IDS_TRAIN_COUNT_SUB'], 7: ['IDS_TRAIN_FAST_COUNT_SUB'], 8: ['IDS_TRAIN_WIDE_SUB'],
    9: ['IDS_TRAIN_RUN_SUB'], 10: ['IDS_TRAIN_WOOD_SUB'], 11: ['IDS_TRAIN_UNBLOCK_SUB'],
    12: ['IDS_TRAIN_MED_SUB'], 13: ['IDS_TRAIN_FAST_SUB'], 14: ['IDS_TRAIN_FIGHT_SUB']}
MODE_LABELS = ['FREESTYLE','WOODEN_COMBO1','TAUNT','BLOCK','TRIP','RECOVER_COUNTER','COUNTER',
    'FAST_COUNTER','THREESIXTY','RUNNING_SPECIAL','WOODEN_COMBO2','UNBLOCK','MEDIUM','FAST','FIGHT']
MODE_ANCHORS = {1:0x163733,10:0x163751,3:0x16376F,6:0x16378D,7:0x1637AB,5:0x1637C9,
    4:0x1637E7,11:0x163805,12:0x163823,13:0x163841,2:0x16385C,9:0x163877,8:0x163892,14:0x1638AD}
PRIOR_NAMES = ['level_instruction_context_001','instruction_text_consumer_002','training_text_consumers_002',
    'dynamic_training_text_001','formatted_training_title_consumers_001','combo_length_unit_001',
    'manual_combat_terms_001','inf_escape_policy_001']
RANGES = [('instruction_constructor',0x140030,0x140073),('instruction_attribute_parser',0x140100,0x140203),
    ('instruction_factory',0x140280,0x1402BC),('rounds_combat_composition',0x1402C0,0x140508),
    ('instruction_dispatch',0x140510,0x140648),('training_label_parser',0x1636F9,0x1638BF),
    ('taunt_three_notification',0x19B3DD,0x19B40C),('level_list_subtitle_getter',0x15A950,0x15A99E)]
ISSUES = [
 {'id':'counter_timing','severity':'player_instruction','evidence_keys':['IDS_INSTRUCT_COMBAT_COUNT_TRAIN','IDS_INSTRUCT_COMBAT_FAST','IDS_INSTRUCT_COMBAT_RECOVER','IDS_TRAIN_RECOVER_SUB'],
  'finding':'COUNT counters BEFORE a red unblockable hit. FAST counters DURING a simple combo with fast attack. RECOVER attacks JUST AFTER the enemy three-hit combo. EN/FR/DE preserve the distinction.',
  'open':'Exact gameplay timing windows and trigger predicates were not verified. Do not merge all three into one generic counter instruction.'},
 {'id':'taunt_threshold','severity':'player_instruction','evidence_keys':['IDS_INSTRUCT_COMBAT_TAUNT_TRAIN','IDS_FAIL_COMBAT_TAUNT_TRAIN','IDS_TRAIN_TAUNT_SUB','IDS_TRAIN_TAUNT_SIG_SUB','IDS_INSTRUCT_VAR_LAM_3'],
  'finding':'Training explicitly requires THREE successful taunts, simultaneous with knocking enemies down. Miniseries LAM_3 explicitly requires FIVE. Bounded target code compares object+0x3C to3 immediately before queuing TAUNT_SIG_SUB.',
  'open':'The compared field event ownership and all rule overrides are not exhaustively traced. Preserve per-unit3/5, do not globally normalize. Target configuration fields alone are not proof of the selected rule.'},
 {'id':'combo_openers','severity':'player_instruction','evidence_keys':['IDS_WIN_COMBAT_WOOD_TRAIN_ADV','IDS_TRAIN_WOOD1_SUB14','IDS_TRAIN_WOOD2_SUB13','IDS_TRAIN_WOOD2_SUB14','IDS_TRAIN_WOOD2_SUB15'],
  'finding':'English and German list alternative openers: a,a OR f OR a,f. Commas denote sequential action tokens; a token may itself render as a simultaneous physical-button chord. French punctuation is less explicit and must not collapse the alternatives.',
  'open':'Existing combo_length_unit_001 leaves concrete target attack-table lengths unresolved. Manual recipes support total action groups including opener, but are not binary-revision proof. Existing WOOD1/2 wording is support only, not redrafted here.'},
 {'id':'sink_block_joke','severity':'human_semantic_choice','evidence_keys':['IDS_WIN_COMBAT_BLOCK_TRAIN'],
  'finding':'English BLOCK/kitchen-sink obstruction joke becomes a psychological blockage in French and a writing pad in German. This is intentional language-specific wordplay, not a literal plumbing instruction.',
  'open':'Choose Korean adaptation with human judgment while preserving the practical START > Controller Options > AUTOBLOCK directions. START is literal source wording, not an action token.'},
 {'id':'power_balls','severity':'human_semantic_choice','evidence_keys':['IDS_WIN_COMBAT_TAUNT_TRAIN'],
  'finding':'English steal their balls of power; German spheres of power; French drains power. Preserve taunting as power theft rather than describing an ordinary attack.',
  'open':'Whether to retain innuendo or use orb terminology needs contextual judgment; target visuals were not observed.'},
 {'id':'menu_idiom','severity':'human_semantic_choice','evidence_keys':['IDS_COMBAT_SUBTITLE_WOODEN_ADV','IDS_COMBAT_SUBTITLE_TAUNT','IDS_INSTRUCT_COMBAT_FREE_TRAIN'],
  'finding':'Cows return to roost mixes idioms; Add Injury To Insult reverses a familiar saying; free practice has deliberately casual profanity.',
  'open':'These tones require individual judgment. Menu records are supporting context, not silently added to the requested next authoring scope.'},
 {'id':'source_misleading_shorthand','severity':'player_instruction','evidence_keys':['IDS_COMBAT_SUBTITLE_RECOVER','IDS_TRAIN_RECOVER_SUB','IDS_INSTRUCT_COMBAT_RECOVER'],
  'finding':'The menu subtitle says Hit Back When You Getting Hit; the complete recover lesson and live subtitle specify blocking first and attacking after recovery begins.',
  'open':'Do not let a short menu summary override the detailed lesson timing.'},
 {'id':'remapping','severity':'protected_controls','evidence_keys':['IDS_INSTRUCT_COMBAT_TRIP_TRAIN','IDS_WIN_COMBAT_WOOD_TRAIN_ADV'],
  'finding':'Backslash action controls are configuration-dependent icons. Literal START, ATTACK, BLOCK and other words remain text. Preserve token order, line breaks, NBSP, quotes and significant spaces.',
  'open':'Current controller configuration, resource residency and Korean glyph/layout fit remain unverified; no fixed X/Y/A/B replacement is authorized.'},
 {'id':'ninja_placeholder','severity':'scope_exclusion','evidence_keys':['IDS_INSTRUCT_COMBAT_NINJA_TEAM','IDS_INSTRUCT_COMBAT_NINJA_FREE'],
  'finding':'Combat table slots10/11 both alias NINJA_FREE. NINJA_TEAM is TBD in all three source languages and has no exact ASCII key in target XBE. Slots18/19 instead reference missing key NINJA_TRAIN.',
  'open':'Absence in this static route is not proof of global impossibility; do not translate the placeholder as finished game content or synthesize the missing key.'},
]

def sha(raw): return hashlib.sha256(raw).hexdigest()

def parse_inf(raw, lang):
    assert raw[:2] == b'\xff\xfe'
    rows, offset = {}, 2
    for line in raw[2:].decode('utf-16le').splitlines(keepends=True):
        encoded=line.encode('utf-16le')
        m=re.fullmatch(r'(?P<prefix>(?P<key>\w+)\s*=\s*")(?P<value>.*)(?P<suffix>"\s*)',line,re.S)
        if m:
            assert m['key'] not in rows
            rows[m['key']]=dict(id=f'global_{lang}:'+m['key'],key=m['key'],line_offset=offset,
                line_size=len(encoded),raw_line_hex=encoded.hex(),raw_value=m['value'],prefix=m['prefix'],suffix=m['suffix'])
            assert (m['prefix']+m['value']+m['suffix']).encode('utf-16le') == encoded
        offset += len(encoded)
    assert offset == len(raw) and len(rows) == 1115
    return rows

def build():
    inputs={}
    def read(path):
        raw=(ROOT/path).read_bytes(); inputs[path]=sha(raw); return raw
    def load(path):return json.loads(read(path))
    source=load('workspace/text/source/global_en_strings.json')
    prior={n:load('work/analysis/'+n+'.json') for n in PRIOR_NAMES}
    assert inputs['work/analysis/instruction_text_consumer_002.json']=='2cd37f841f7199b9df85dcf823d7c109ffa49b460e24b43a8f770fb214328a4c'
    catalog=load('workspace/text/reports/draft_worklist_011.json')
    descriptions=load('workspace/text/translation/level_descriptions_authored_001.json')
    combatdraft=load('workspace/text/translation/combat_rules_rounds_authored_001.json')
    # Guard existing canonical ledger; no changes are made to any prior artifacts.
    read('workspace/text/translation/ko_strings.json')
    b=read('extracted/disc/default.xbe'); assert sha(b)==XBE_SHA
    u32=lambda at:struct.unpack_from('<I',b,at)[0]
    sections=[struct.unpack_from('<9I',b,u32(0x120)-u32(0x104)+i*56) for i in range(u32(0x11C))]
    def off(va,size=1):
        ss=[s for s in sections if s[1]<=va and va+size<=s[1]+s[4]]; assert len(ss)==1,hex(va)
        return ss[0][3]+va-ss[0][1]
    def va(at):
        ss=[s for s in sections if s[3]<=at<s[3]+s[4]]
        return ss[0][1]+at-ss[0][3] if len(ss)==1 else None
    def cstr(addr):
        if not addr:return None
        at=off(addr); end=b.index(0,at)+1; raw=b[at:end]; off(addr,len(raw))
        return dict(va=hex(addr),file_offset=at,raw_hex=raw.hex(),text=raw[:-1].decode('ascii'),sha256=sha(raw))
    def ptr(addr):
        at=off(addr,4);raw=b[at:at+4];target=cstr(struct.unpack('<I',raw)[0])
        return dict(va=hex(addr),file_offset=at,raw_hex=raw.hex(),target=target,
            pointer_state='null' if target is None else 'empty_cstring' if not target['text'] else 'named_cstring')
    def refs(key):
        out=[]
        for m in re.finditer(re.escape(key.encode('ascii')+b'\0'),b):
            addr=va(m.start())
            if addr is None:continue
            out.append(dict(string=cstr(addr),pointer_bytes=[dict(va=hex(va(q.start())) if va(q.start()) else None,
                file_offset=q.start(),raw_hex=q[0].hex()) for q in re.finditer(re.escape(struct.pack('<I',addr)),b)]))
        return out
    decoder=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    def dis(name,start,end):
        raw=b[off(start,end-start):off(start)+end-start]; ins=list(decoder.disasm(raw,start))
        assert sum(i.size for i in ins)==len(raw),(name,hex(ins[-1].address))
        return dict(id=name,va_start=hex(start),va_end_exclusive=hex(end),file_offset=off(start),
            bytes_hex=raw.hex(),sha256=sha(raw),instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins])
    # Prior evidence is source-bound and is freshly checked, not merely trusted by filename.
    inherited_ranges=[]
    def check_evidence(node,report):
        if isinstance(node,dict):
            if 'va_start' in node and ('bytes_hex' in node or 'raw_hex' in node):
                raw=bytes.fromhex(node.get('bytes_hex',node.get('raw_hex')))
                addr=int(node['va_start'],16); assert b[off(addr,len(raw)):off(addr)+len(raw)]==raw
                inherited_ranges.append(dict(report=report,id=node.get('id',node.get('name')),va_start=hex(addr),byte_size=len(raw),sha256=sha(raw)))
            for v in node.values():check_evidence(v,report)
        elif isinstance(node,list):
            for v in node:check_evidence(v,report)
    for n,d in prior.items():check_evidence(d,n)
    stylepath='extracted/jam/global_en/fontstyle.txt';styleraw=read(stylepath)
    assert sha(styleraw)==prior['instruction_text_consumer_002']['source_hashes'][stylepath]
    for style in prior['instruction_text_consumer_002']['style_evidence'].values():
        raw=bytes.fromhex(style['raw_hex']);start=style['byte_offset']
        assert styleraw[start:start+len(raw)]==raw
    hudstyle=prior['training_text_consumers_002']['fontstyle']
    assert bytes.fromhex(hudstyle['block_bytes_hex']) in styleraw
    languages={lang:parse_inf(read(f'extracted/jam/global_{lang}/strings.inf'),lang) for lang in ['en','fr','de']}
    en=languages['en'];assert list(en.values())==source['records']
    assert inputs[source['source_path']]==source['source_sha256']
    actionmap=prior['inf_escape_policy_001']['action_index_map']
    def record(lang,key):
        if key not in languages[lang]:return dict(key=key,presence='missing_named_key')
        r=dict(languages[lang][key]);t=r['raw_value'];path=f'extracted/jam/global_{lang}/strings.inf'
        r.update(source_path=path,source_sha256=inputs[path],raw_line_sha256=sha(bytes.fromhex(r['raw_line_hex'])),
            raw_value_utf16le_hex=t.encode('utf-16le').hex(),presence='present_empty' if t=='' else 'present_nonempty',
            explicit_segments=t.split('\\n'),nbsp_offsets=[i for i,c in enumerate(t) if c=='\xa0'],
            internal_quote_offsets=[i for i,c in enumerate(t) if c=='"'],trailing_space_count=len(t)-len(t.rstrip(' ')),
            ordered_controls=[dict(offset=m.start(),token=m[0],raw_hex=m[0].encode('utf-16le').hex(),
                action_index=actionmap.get(m[0][1:]),kind='line_break' if m[0]=='\\n' else 'scale_prefix' if m[0].startswith('<') else 'action' if m[0][1:] in actionmap else 'unresolved')
                for m in re.finditer(r'\\.|^<0\.[0-9]+>',t)])
        return r
    tables={n:[dict(slot=i,**ptr(addr+4*i)) for i in range(count)] for n,addr,count in
        [('combat',0x35FED0,50),('initial',0x35FF98,15),('fail',0x35FFD4,15),('win',0x360010,15)]}
    def keyat(table,i):return tables[table][i]['target']['text'] if tables[table][i]['target'] else None
    for table in tables.values():
        for r in table:
            k=r['target']['text'] if r['target'] else None
            r['source_presence']='no_named_key' if not k else 'missing_named_key' if k not in en else 'present_empty' if not en[k]['raw_value'] else 'placeholder' if en[k]['raw_value'].startswith('TBD ') else 'present_nonempty'
    assert keyat('combat',10)==keyat('combat',11)=='IDS_INSTRUCT_COMBAT_NINJA_FREE'
    assert keyat('combat',18)==keyat('combat',19)=='IDS_INSTRUCT_COMBAT_NINJA_TRAIN' and keyat('combat',18) not in en
    evidence=[dis(*r) for r in RANGES]
    label_map=[]
    for i,label in enumerate(MODE_LABELS):
        key='TRAINING_MODE_'+label; rr=refs(key);assert len(rr)==1
        if i:
            a=MODE_ANCHORS[i];assert b[off(a):off(a)+7]==b'\xc7\x45\x00'+struct.pack('<I',i)
        label_map.append(dict(value=i,label=key,name_reference=rr,store_va=hex(MODE_ANCHORS[i]) if i else '0x163713',
            claim='String parser maps this exact symbolic label to numeric value. Does not establish currently selected gameplay state.'))
    screens=[]; screen_keys=set(); option_by_slot={}
    screen_names=['traininggame.fes','trainingintrocombat.fes','trainingintrofree.fes','pausetraininst.fes',
        'trainresultfail.fes','trainresultwin.fes','trainresultfinalwin.fes']
    for lang in ['en','fr','de']:
        for name in screen_names:
            paths=[f'extracted/jam/{group}_{lang}/{name}' for group in ['global','front_end']]
            for path in paths:
                if not (ROOT/path).is_file():continue
                raw=read(path);text=raw.decode('cp1252')
                blocks=[dict(tag=m[1],raw=m[0],attributes=dict(re.findall(r'(\w+)="([^"]*)"',m[0]))) for m in re.finditer(r'<(SCREEN|OPTION|INSTRUCTION|LOAD|SUBTITLE)\b[^>]*>',text)]
                screens.append(dict(path=path,sha256=sha(raw),raw_hex=raw.hex(),text=text,blocks=blocks))
                for row in blocks:
                    for field in ['text','title','subtitle','positivebuttontext','negativebuttontext','complete']:
                        if row['attributes'].get(field):screen_keys.add(row['attributes'][field])
                    if lang=='en' and name=='traininggame.fes' and row['tag']=='OPTION':
                        mode=row['attributes'].get('gamevalue');index=next(x['value'] for x in label_map if x['label']==mode)
                        option_by_slot[index]=row
    targets=[k for k in en if k.startswith(('IDS_ROUND_','IDS_INSTRUCT_COMBAT_','IDS_FAIL_COMBAT_','IDS_WIN_COMBAT_','IDS_TRAIN_'))
        or re.fullmatch(r'(IDS|TIT)_NC_TRAIN_[1-4]_TITLE',k) or re.fullmatch(r'(IDS_NC_TRAINING_[1-4]_DESC|LOCK_NC_TRAINING_[1-4])',k)
        or k.startswith('LOCK_TRAINING_') and k.endswith('_NC_S')]
    support=set(screen_keys)|{'NC_TRAINING_FAILURE','IDS_INSTRUCT_VAR_LAM_3'}
    support.update(k for k in en if k.startswith('COMBAT_RULE_'))
    used=set(targets)|support
    for table in tables.values():
        used.update(r['target']['text'] for r in table if r['target'] and r['target']['text'])
    for issue in ISSUES:used.update(issue['evidence_keys'])
    ordered=[k for k in en if k in used]+sorted(used-set(en))
    records=[dict(key=k,languages={l:record(l,k) for l in languages}) for k in ordered]
    selected_ids={r['id'] for r in catalog['records']}
    def authored_entries(node):
        found=[]
        if isinstance(node,dict):
            if 'id' in node and any(k in node for k in ['draft_text','translation']):found.append(node)
            for v in node.values():found.extend(authored_entries(v))
        elif isinstance(node,list):
            for v in node:found.extend(authored_entries(v))
        return found
    pending_desc=authored_entries(descriptions);pending_combat=authored_entries(combatdraft)
    assert len(pending_desc)==110 and len(pending_combat)==16
    pending_ids={r['id'] for r in pending_desc+pending_combat}
    rules=[keyat('combat',i) for i in range(16) if i not in [4,5,11]]
    roundkeys=[k for k in en if k.startswith('IDS_ROUND_')]
    assert len(rules)==13 and len(roundkeys)==3
    assert {r['id'] for r in pending_combat}=={'global_en:'+k for k in rules+roundkeys}
    combat_counts={field:sum(en[k]['raw_value'].count(token) for k in rules+roundkeys) for field,token in [('literal_line_tokens','\\n'),('internal_quotes','"')]}
    assert combat_counts=={'literal_line_tokens':25,'internal_quotes':20}
    assert en['IDS_INSTRUCT_COMBAT_TAKES_TEAM']['raw_value'].endswith(' ')
    assert en['IDS_INSTRUCT_COMBAT_MOJO_TEAM']['raw_value'].split('\\n')[0].endswith(' ')
    subtitle_refs={k:refs(k) for k in targets if k.startswith('IDS_TRAIN_') and not re.fullmatch(r'IDS_TRAIN_WOOD[12]_SUB\d+',k)}
    subtitle_sites=[]
    for key,rr in subtitle_refs.items():
        for match in rr:
            for hit in match['pointer_bytes']:
                if hit['va'] is None:continue
                a=int(hit['va'],16)-1
                if b[off(a)]!=0xBE:continue
                raw=b[off(a):off(a)+10]
                assert raw[5]==0xE8 and a+10+struct.unpack('<i',raw[6:10])[0]==0x16FFE0
                ev=dis('subtitle_'+key+'_'+hex(a),a,a+10);evidence.append(ev)
                subtitle_sites.append(dict(key=key,key_load_va=hex(a),receiver_call_va=hex(a+5),receiver='0x16FFE0',
                    evidence_id=ev['id'],font='FONT_SIMPLE',style='STYLE_HUD_SUBTITLE',
                    claim='Direct key load and receiver call; shared receiver/update/draw route revalidated from training_text_consumers_002. Upstream lesson-state reachability is not exhaustive.'))
    assert not subtitle_refs['IDS_TRAIN_WOOD_SUB'] and not refs('IDS_INSTRUCT_COMBAT_NINJA_TEAM')
    units=[]
    for i in range(15):
        keys={name:keyat(name,i) for name in ['initial','fail','win']}
        dynamic=[k for k in en if k.startswith('IDS_TRAIN_WOOD'+('1' if i==1 else '2')+'_SUB')] if i in [1,10] else []
        units.append(dict(id='training-slot:'+str(i),table_index=i,source_label=label_map[i]['label'],
            sequence=[dict(role=role,key=k,presence=('no_named_key' if not k else 'present_empty' if not en[k]['raw_value'] else 'present_nonempty')) for role,k in keys.items()],
            related_subtitle_keys=SUBS[i],dynamic_subtitle_source_order=dynamic,
            subtitle_sequence_limit='Initial/fail/win are alternative display stages, not one guaranteed temporal run. Dynamic numeric suffix order is source/index order; WOOD2 index15..26 is outside conditional mystic0..14 bound.',
            menu_option=option_by_slot.get(i),speaker='Tutorial/directorial second-person instructional voice; exact voiced speaker not proved.',
            fonts=dict(initial_fail_win='FONT_SIMPLE',hud_subtitle='FONT_SIMPLE'),
            state_condition='Initial indexes state+8. Failure indexes state+8 when pause flag is true, otherwise state+0x250. Win indexes state+0x250. Same numeric row is a co-indexed functional unit; transition/state-writer closure remains open.'))
    nodes=[]
    for r in prior['level_instruction_context_001']['source_progression_order']:
        if not r['specialized_flag']:continue
        raw=bytes.fromhex(r['raw_hex']); assert b[r['file_offset']:r['file_offset']+len(raw)]==raw
        title=r['specialized_fields']['title']['target']['text'];n=int(title.split('_')[-2]);index=r['raw_dwords'][14]
        assert index==[1,2,7,10][n-1]
        extras={1:'COMBO1',2:'TAUNT',3:'FAST_COUNTER',4:'COMBO2'}
        nodes.append(dict(source_node=r,training_slot_field_at_0x38=index,
            roles=dict(formatted_title=title,plain_title=title.replace('IDS_','TIT_',1),description=f'IDS_NC_TRAINING_{n}_DESC',
                lock=f'LOCK_NC_TRAINING_{n}',unlock_success='LOCK_TRAINING_'+extras[n]+'_NC_S'),
            unit_ref='training-slot:'+str(index),title_existing_catalog=True,
            limit='Raw node association and exact label-parser values, not proof that all intervening selection/state writers preserve the field.'))
    local=load('workspace/config/paths.local.json'); inv=load('work/analysis/disc_inventory.json');profile=load('workspace/config/source_profile.json')
    iso=ROOT/local['source_image'];assert iso.stat().st_size==prior['level_instruction_context_001']['source_identity']['iso_size']
    with iso.open('rb') as f:f.seek(OBJECT_OFFSET);objects=f.read(OBJECT_SIZE)
    assert sha(objects)==OBJECT_SHA
    configs=[]
    for m in re.finditer(r'(?P<type>\w+)\s+(?P<name>\w+)\s*\{[^{}]*\}',objects.decode('cp1252')):
        if not ('Train' in m[2] or m[1]=='CCharacterGlobalTemplate'):continue
        raw=objects[m.start():m.end()]
        configs.append(dict(type=m[1],name=m[2],source='source-disc:objects.txt',byte_offset=m.start(),iso_byte_offset=OBJECT_OFFSET+m.start(),
            byte_size=len(raw),raw_hex=raw.hex(),text=raw.decode('cp1252'),sha256=sha(raw),xbe_exact_name_refs=refs(m[2]),
            limit='Complete source configuration. Name references are not proof of effective selected difficulty/template or timing units.'))
    levelpath='extracted/jam/global_common/levels.txt';levelraw=read(levelpath)
    m=re.search(rb'Level\s*\( mystic \)\s*\{[^}]*\}',levelraw); assert m
    level=dict(path=levelpath,byte_offset=m.start(),raw_hex=m[0].hex(),text=m[0].decode('cp1252'),sha256=sha(m[0]))
    waves=[]
    for w in re.findall(r'AttackWaves\d+\s*\(\s*([^ )]+)',level['text']):
        if w=='none':continue
        path='extracted/jam/global_common/'+w;raw=read(path)
        waves.append(dict(path=path,raw_hex=raw.hex(),text=raw.decode('cp1252'),sha256=sha(raw),
            limit='Numbered field selection is not assigned an inferred gameplay enum.'))
    dyn=prior['dynamic_training_text_001'];container=next(c for c in dyn['level_text_scan']['containers'] if c['container']=='mystic.level')
    member=next(m for m in container['text_members'] if m['name']=='mys_entity.txt')
    extent=next(e for e in inv['entries'] if e['path']=='mystic.level')
    with iso.open('rb') as f:f.seek(extent['offset']+member['container_offset']);entity=f.read(member['size'])
    assert sha(entity)==member['sha256']
    entity_binding=dict(container='mystic.level',member='mys_entity.txt',iso_offset=extent['offset']+member['container_offset'],
        member_size=len(entity),sha256=sha(entity),wooden_spawn_entities=[e for e in dyn['level_text_scan']['wooden_spawn_entities'] if e['container']=='mystic.level'],
        conditional_domain=dyn['conditional_domain'],claim='Source member extent freshly hashed; prior full ISO hash is not claimed freshly recomputed.')
    existing_support=[k for k in targets if 'global_en:'+k in selected_ids]
    empty=[k for k in targets if en[k]['raw_value']=='']
    placeholder=['IDS_INSTRUCT_COMBAT_NINJA_TEAM']
    no_direct=['IDS_TRAIN_WOOD_SUB']
    eligible=[k for k in targets if en[k]['raw_value'] and k not in placeholder+no_direct and 'global_en:'+k not in selected_ids]
    new_author=[k for k in eligible if 'global_en:'+k not in pending_ids]
    out=dict(schema_version=1,audit_id=NAME,purpose='Source/context evidence only; candidate-for-draft is not human approval or distribution eligibility.',
        runtime_verified=False,translation_written=False,source_identity=dict(xbe_sha256=XBE_SHA,source_inf_sha256=source['source_sha256'],
            iso_sha256_recorded=profile['source']['sha256'],iso_full_hash_recomputed=False,objects_extent=dict(offset=OBJECT_OFFSET,size=OBJECT_SIZE,sha256=OBJECT_SHA)),
        summary=dict(source_language_records_each=1115,context_keys=len(records),requested_source_keys=len(targets),
            combat_rules=13,round_labels=3,training_units=15,nc_training_nodes=4,existing_catalog_support=len(existing_support),
            empty_source_records=len(empty),new_authoring_nonempty_candidates=len(new_author),pending_combat_records=len(pending_combat),
            subtitle_direct_call_sites=len(subtitle_sites),new_bounded_disassemblies=len(evidence)),
        authoring_scope=dict(requested_keys_in_source_order=targets,new_authoring_candidate_keys=new_author,
            pending_authored_combat_keys=roundkeys+rules,existing_catalog_support_only=existing_support,
            excluded_empty_source_keys=empty,excluded_placeholder_keys=placeholder,held_no_direct_key_consumer=no_direct,
            eligibility='Context candidates only. Source uncertainty, independent review, human semantic decisions, glyph supply and layout/runtime remain separate gates.'),
        pending_draft_binding=dict(path='workspace/text/translation/combat_rules_rounds_authored_001.json',
            sha256=inputs['workspace/text/translation/combat_rules_rounds_authored_001.json'],source_counts=combat_counts,
            terminal_space_key='IDS_INSTRUCT_COMBAT_TAKES_TEAM',first_row_trailing_space_key='IDS_INSTRUCT_COMBAT_MOJO_TEAM',
            changed=False,other_pending_description_count=len(pending_desc)),
        records=records,pointer_tables=tables,training_label_parser=label_map,training_units=units,nc_training_units=nodes,
        combat_unit=dict(round_keys=roundkeys,finished_rule_keys=rules,selection='state(+0x14)+2*state(+0x24)',
            enum_limit='Do not assign combat-selector enum names from array position. Symbolic TRAINING_MODE parser evidence is separate.',
            modes=prior['instruction_text_consumer_002']['mode_composition'],
            semantics=['KILLS: score one point per opponent kill; team variant retains team scoring.','LIVES: most remaining lives wins; lost lives cannot be earned back.',
                'MOJO: longest possession time wins; FREE alone states first kill acquires Mojo; kill holder to steal it.',
                'STYLE: performance/fighting points, not equivalent to kill count.','NINJA_FREE: rating and three-star advancement, shared by two table slots.',
                'SUDDEN: one take/life and last player/team standing.','WOODEN: destroy most wooden men; Super Attacks keep enemies away longer, not extra dummy points.']),
        subtitle_consumers=subtitle_sites,subtitle_exact_refs=subtitle_refs,
        consumer_contracts=dict(instruction=dict(factory='0x137FD0',helper='0x140280',slot=3,initial_style=23,pause_style=26,font='FONT_SIMPLE',
                initial_scale=1.0,line_spacing=1.2,context=4,rectangle=[640,480],initial_center=[320,216],result_center=[320,158.4],
                note='FES centers differ. Initial/fail/win selects one slot3 object; pause uses failure table and style26. No auto-wrap, no arbitrary character-count cap. Font metrics, shadows, animation, overscan, neighboring elements and runtime remain open.'),
            combat_rounds=dict(source_report='instruction_text_consumer_002',initial_styles=[25,25,24,23],pause_styles=[26,26,26,26],gap=15,
                note='Four objects compose when branch permits. Round label+decimal share row. Mode3 state+0x20==1 skips decimal and rule. Synthetic worst-case packing is not proof of reachability.'),
            subtitles=dict(source_report='training_text_consumers_002',style=4,name='STYLE_HUD_SUBTITLE',font='FONT_SIMPLE',scale=0.9,line_spacing=1.0,rectangle=[0,284,640,484],
                note='Shared receiver0x16FFE0, update factory0x1700F3, draw queue established statically. No actual speaker identity, screen residency or Korean fit proven.'),
            nc_titles=dict(source_report='formatted_training_title_consumers_001',font='FONT_ORNATE',styles=[14,39],existing_drafts_only=True),
            nc_description_lock=dict(font='FONT_SIMPLE',style=3,scale=0.8,line_spacing=1.0,source_report='instruction_text_consumer_001',
                note='Fresh0x15A950..0x15A99E getter accepts owner mode0 or1: last selected record+0x1C==0, nonzero byte+0x0C selects lock+0x30, zero selects description+0x2C. Flag origin/current selection and new glyph coverage are not established.'),
            nc_unlock_success=dict(font=None,consumer='Not independently closed in this audit; do not borrow title style39 for success subtitle.')),
        screens=screens,objects_configuration=configs,mystic_level=level,mystic_waves=waves,mystic_entity=entity_binding,
        semantic_questions=ISSUES,source_order_limit='Physical source order and numeric lookup order retained. Neither is assumed to be the complete temporal play sequence.',
        inherited_evidence=[dict(report='work/analysis/'+n+'.json',sha256=inputs['work/analysis/'+n+'.json']) for n in PRIOR_NAMES],
        inherited_xbe_ranges_revalidated=inherited_ranges,bounded_disassembly=evidence,decoder=dict(name='capstone',version=capstone.__version__,architecture='x86-32'),
        limits=['No Korean prose created or changed; no canonical, previous report, font, asset, ISO or product changes.',
            'No UI/emulator launch, window/focus/input/process changes or process inspection.',
            'Candidate labels do not assert reachable normal play, human wording approval, release fitness or font/layout completion.',
            'Missing keys, empty pointer strings, present empty rows and placeholder text are distinct. No source slots are synthesized.',
            'Target XBE, exact language files, object/entity extents and prior bounded code bytes are freshly checked. Prior full image hash remains recorded evidence only.',
            'No external manual was newly fetched or rendered. Earlier manual report is supporting documentary evidence with its original revision limits.'],
        input_sha256=inputs,preservation=dict(all_inputs_rehashed_at_end=True,output_paths=[str((HERE/(NAME+'.json')).relative_to(ROOT)),str((HERE/(NAME+'.md')).relative_to(ROOT))]))
    for path,h in inputs.items():assert sha((ROOT/path).read_bytes())==h,path
    return out

def markdown(d):
    s=d['summary'];a=d['authoring_scope']
    text=['# Combat and training context 001','',
        'File-only source research. No Korean prose, canonical ledger, old evidence, fonts, game assets or ISO were changed. No UI or runtime operations.','',
        '## Coverage','',json.dumps(s,ensure_ascii=False,indent=2),'',
        'The JSON preserves all complete EN/FR/DE rows, source bytes and framing, table slots, aliases, empty rows, source order, screen definitions and source-bound bounded disassembly.','',
        '## Next units','',
        '- Round labels + 13 finished combat rules: exact 16-entry pending draft bound, not rewritten. Independently confirmed 25 literal line tokens and 20 internal quotes. TAKES_TEAM final space and MOJO_TEAM first-row final space are preserved in source.',
        '- 15 co-indexed training units join initial/failure/success help and related HUD subtitles. Menu options and four specialized NC title/description/lock nodes are included as context.',
        '- Existing eight NC title records and all authored WOOD1/2 subtitles remain supporting context only. Empty WOOD2 slots retain their source positions.',
        '- New nonempty candidates are listed exactly below. They are candidates for drafting, not release-eligible text. Generic IDS_TRAIN_WOOD_SUB remains held because no direct target-XBE key occurrence was found.','',
        *['- '+k for k in a['new_authoring_candidate_keys']], '',
        '## Selection and aliases','',
        '- Combat table 0x35FED0 has 50 preserved slots. Index is state(+0x14)+2*state(+0x24); active enum meanings are not guessed. Slots10/11 alias NINJA_FREE. Slots18/19 alias missing NINJA_TRAIN. STINKY4/5 are named but empty. Slots22/23/48/49 are empty C strings.',
        '- TBD NINJA_TEAM exists in all three language files but its key is absent from the target XBE. It is not the key used by either Ninja table alias. It remains excluded, without claiming global unreachability.',
        '- Training initial/fail/win tables are 0x35FF98/0x35FFD4/0x360010, 15 slots each. Initial uses state+8. Failure uses state+8 in pause, state+0x250 otherwise. Win uses state+0x250. A row joins related stages; it is not a proof of all state transitions.',
        '- Unlike combat enum guesses, TRAINING_MODE names are bound to numeric values by exact parser comparisons and stores at0x1636F9..0x1638BF. Four NC node fields identify1,2,7,10. No current runtime selection is claimed.',
        '- Round numeric mode0: BATTLE plus decimal(global0x38D728 +0x54 +1). Numeric mode3: CHAMP plus decimal(state+0x1EC); when state+0x20==1 use CHAMP_CLOSING and skip decimal and combat rule.','',
        '## Consumer constraints','',
        '- Initial/fail/win instruction slot3 uses SIMPLE, style23 (scale1/spacing1.2); pause retains style26. A640x480 metric rectangle is not a safe visual budget. Explicit backslash-n controls set rows; no auto-wrap or character-count limit is established.',
        '- Composed rounds/rules/level use styles25/25/24/23 (pause26), 15-unit gaps. Conditional whole-stack fit matters, not each string in isolation.',
        '- HUD subtitles directly queue to0x16FFE0; shared style4 HUD_SUBTITLE uses SIMPLE0.9, spacing1, nominal rectangle x0..640/y284..484. Runtime visibility, timing, clipping and Korean coverage remain unverified.',
        '- Formatted NC titles retain established ORNATE styles14/39. Description/lock subtitle path is SIMPLE style3, scale0.8. These are consumer requirements, not new font coverage claims.','',
        '## Semantic findings and open decisions','']
    for q in d['semantic_questions']:text += ['- **'+q['id']+'**: '+q['finding']+' Open: '+q['open']]
    text += ['', '## Complete training group order', '']
    for u in d['training_units']:
        text.append('- '+str(u['table_index'])+' '+u['source_label']+': '+', '.join(x['role']+'='+str(x['key'] or '<empty pointer>')+' ['+x['presence']+']' for x in u['sequence']))
        text.append('  Subtitles: '+', '.join(u['related_subtitle_keys']+u['dynamic_subtitle_source_order']))
    text += ['', '## Reproduce', '',
        'python -B work/combat_training_context_001/build_context.py --check',
        'python -B work/combat_training_context_001/test_context.py', '',
        'Default computes in memory. --write refuses existing outputs. --check regenerates and compares exact bytes. Tests must run with assertions enabled. All reads are local; source ISO checks cover the guarded object/entity extents and size, not a new full-image hash.','']
    return '\n'.join(text)

def outputs(d):return {HERE/(NAME+'.json'):(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8'),HERE/(NAME+'.md'):markdown(d).encode('utf-8')}

if __name__=='__main__':
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group();g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true');args=p.parse_args()
    d=build();out=outputs(d)
    if args.write:
        assert not any(p.exists() for p in out),'Refusing to overwrite reports'
        for path,raw in out.items():path.write_bytes(raw)
    if args.check:
        for path,raw in out.items():assert path.read_bytes()==raw,path
    print(json.dumps(dict(summary=d['summary'],artifacts={str(p.relative_to(ROOT)):sha(raw) for p,raw in out.items()},verified=args.check),indent=2))
