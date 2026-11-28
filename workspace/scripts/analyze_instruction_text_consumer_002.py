"""Source-bound ordinary/NC instruction composition audit; no game writes.

Default and --check are read-only. --write refuses either existing report.
This is consumer evidence, not a cumulative demand audit or runtime result.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import importlib.util
import json
import re
import struct
import capstone

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = 'workspace/scripts/analyze_instruction_text_consumer_002.py'
TEST = 'tests/test_instruction_text_consumer_002.py'
OUT = 'work/analysis/instruction_text_consumer_002.json'
DOC = 'docs/instruction_text_consumer_002.md'
PRIOR = 'work/analysis/instruction_text_consumer_001.json'
BASE_SCRIPT = 'workspace/scripts/analyze_instruction_text_consumer_001.py'
CTX = 'work/analysis/level_instruction_context_001.json'
SRC = 'workspace/text/source/global_en_strings.json'
XBE = 'extracted/disc/default.xbe'
STYLE = 'extracted/jam/global_en/fontstyle.txt'
FONT = 'work/simple_unified_candidate_002/assets/fe_font_simple.abc'
MANIFEST = 'work/simple_unified_candidate_002/assets/manifest.json'
CATALOG = 'workspace/text/reports/draft_worklist_011.json'
PINS = {
    PRIOR: 'f429ecbfd967ec3e2a0f23bbeebcc7dedbdcd856190bde4f1659dfd57503622b',
    BASE_SCRIPT: '5a5fadee4fe3e89dc1fea86262c6a14c8d9a7eb50bd1317323efc4e25f56b058',
    CTX: '21cad12a89148a241259730ad4399a6fcd90a603770454932ac2d4997cdaf1c6',
    SRC: '96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
    XBE: 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635',
    STYLE: 'e61bc5710de4391078dc7ee62307175deb69b992e41d6ca9bed6f8cb586a1490',
    FONT: '3f80b9bafdf44452df667bb342f89a6c54f62542aa83451c169f5aec3333e105',
    MANIFEST: '5ef4ea8a50081d346d6587c8a90768eb70442e8fab5fc1d1519fe3d6e60b8fcd',
    CATALOG: 'e63744a66249dee30704d6c678965dd8579afe1cd4783edd841160590764db85',
}
PACKAGES = [
    ('titanic_dino', 10, 'e82bb63bfe018d687eb93a417f93803812ec9c9fb4ce800a663c7ebefbead631', '60b793221c629189f15dfe9642f4d57b10798c327245d124dc32207ed12897e2', 'e78da6c6c3ba13f1ed6cc26f8ed0d97956179e985be9801941f7da02c0b81b6a'),
    ('scifi_tomb_forest', 15, 'e5f8c5f6a6ea48790bab718444ce044c34b23fd84786e44b13a10326380ff626', '53bd4b4991ee6bb8d53486fdad3f2955718a86c7e5e893c390932a9a73a2db38', '7eab0c72180e70424713c7140d746e552e8960822f38d7756c9c1e24bcc2c022'),
    ('kungfu_studio_survival', 12, '2f23af9610e6b1c4e8c03ad9357cd834b5e12511485edf5404a30ae4b2cb3a69', '0e558a6ca9eada71887eaa850fa762725ccba6cf0520ff02324e0684333e0870', '92c33fb8140c33dcc1677b3bda6284ecd166b300dc722b111866929ea864b0cd'),
]
RANGES = [
    ('mode3_rounds_combat_level', 0x1402c0, 0x14040f),
    ('mode0_rounds_combat_level', 0x140410, 0x140508),
    ('unkeyed_text_factory', 0x138060, 0x1380d3),
    ('decimal_to_UTF16_wrapper', 0x208a37, 0x208a63),
    ('ASCII_to_UTF16_bounded_copy', 0x20c655, 0x20c696),
    ('integer_digit_generation', 0x20c696, 0x20c6d4),
    ('signed_integer_base_selection', 0x20c6d4, 0x20c6fe),
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def compose(slots):
    """Source placement arithmetic in nominal units, not GPU or x87 bit proof.

    None means absent object; a (0,0) object is still present and keeps its gap.
    Slot1 aligns to the bottom of slot0, and never adds its own height.
    """
    assert len(slots) == 4
    x, y = [0.0]*4, [0.0]*4
    width = 0.0
    for i in (0, 1):
        if slots[i] is not None:
            width += slots[i][0]
            x[i] = width-slots[i][0]/2
            width += 15
    width -= 15
    x[0] -= width/2
    x[1] -= width/2
    height = 0.0
    for i, size in enumerate(slots):
        if size is None:
            continue
        if i != 1:
            height += size[1]
        y[i] = height-size[1]/2
        if i != 0 or slots[1] is None:
            height += 15
    height -= 15
    y = [v-height/2 for v in y]
    boxes = []
    for i, size in enumerate(slots):
        if size is not None:
            w, h = size
            boxes.append(dict(slot=i, center_offset=[x[i], y[i]],
                metric_bounds_relative_center=[x[i]-w/2, y[i]-h/2, x[i]+w/2, y[i]+h/2]))
    return dict(assembled_height=height, combined_round_width=max(0,width), objects=boxes)


def row_height(rows, height=23, spacing=1.2):
    # Exact formula in nominal units; report float32 spacing separately.
    return 0 if rows == 0 else height+(rows-1)*height*spacing


def build():
    hashes = {}
    def read(p, expected=None):
        raw = (ROOT/p).read_bytes()
        h = sha(raw)
        assert expected is None or h == expected, (p,h,expected)
        hashes[p] = h
        return raw
    def load(p, expected=None):
        return json.loads(read(p, expected))
    for p,h in PINS.items():
        read(p,h)
    read(SCRIPT)
    read(TEST)
    prior, context = load(PRIOR), load(CTX)
    for p,h in prior['source_hashes'].items():
        read(p,h)
    spec = importlib.util.spec_from_file_location('instruction_consumer001',ROOT/BASE_SCRIPT)
    base = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(base)
    source = load(SRC)
    by_id = {e['id']:e for e in source['records']}
    inf = read(source['source_path'],source['source_sha256'])
    def source_record(id):
        e = by_id[id]
        raw = inf[e['line_offset']:e['line_offset']+e['line_size']]
        assert raw.hex() == e['raw_line_hex']
        assert raw.decode('utf-16le') == e['prefix']+e['raw_value']+e['suffix']
        return copy.deepcopy(e) | dict(raw_line_sha256=sha(raw), source_path=source['source_path'])

    b = read(XBE)
    u = lambda p: struct.unpack_from('<I',b,p)[0]
    sections = [struct.unpack_from('<9I',b,u(0x120)-u(0x104)+56*i) for i in range(u(0x11c))]
    def off(v,n=1):
        ss = [s for s in sections if s[1] <= v and v+n <= s[1]+s[4]]
        assert len(ss) == 1, (hex(v),n)
        return ss[0][3]+v-ss[0][1]
    def blob(v,n):
        p = off(v,n)
        return b[p:p+n]
    def data(name,v,n):
        raw = blob(v,n)
        return dict(id=name,va=hex(v),file_offset=off(v,n),size_bytes=n,raw_hex=raw.hex(),sha256=sha(raw))
    def cstring(v):
        p = off(v)
        end = b.index(b'\0',p)
        return data('ASCII_key',v,end-p+1) | dict(text=b[p:end].decode('ascii'))
    decoder = capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    decoder.detail = True
    evidence, ins = [], {}
    # Revalidate inherited bounded source evidence, not only its report hash.
    for e in prior['bounded_disassembly']:
        raw = bytes.fromhex(e['raw_hex'])
        assert b[e['file_offset']:e['file_offset']+len(raw)] == raw
        ds = list(decoder.disasm(raw,int(e['va'],16)))
        assert sum(x.size for x in ds) == len(raw)
        assert [x.bytes.hex() for x in ds] == [x['bytes_hex'] for x in e['instructions']]
        ins.update((x.address,x) for x in ds)
    for name,a,z in RANGES:
        ds = list(decoder.disasm(blob(a,z-a),a))
        cursor = a
        for x in ds:
            assert x.address == cursor
            cursor += x.size
            ins[x.address] = x
        assert cursor == z, (name,hex(cursor),hex(z))
        evidence.append(data(name,a,z-a) | dict(va_end_exclusive=hex(z),instructions=[
            dict(va=hex(x.address),bytes_hex=x.bytes.hex(),mnemonic=x.mnemonic,operands=x.op_str) for x in ds]))
    anchors = {
        0x140523:'b819000000',0x140528:'898388000000',0x14052e:'8983a0000000',
        0x140534:'c783b800000018000000',0x14053e:'c783d000000017000000',
        0x1402ce:'83f901',0x1402e4:'b920d42e00',0x140314:'8b0c9590fd3500',
        0x140323:'8b90ec010000',0x140348:'8b83a0000000',0x140374:'b910d42e00',
        0x140392:'8b5024',0x140395:'8b4014',0x14039e:'8d0c50',
        0x1403a1:'8b93b8000000',0x1403a7:'8b0c8dd0fe3500',
        0x1403df:'8b0c8590fd3500',0x140416:'8b5154',0x140428:'42',
        0x14046d:'b9fcd32e00',0x1404a0:'8b0c8dd0fe3500',0x1404d8:'8b0c8590fd3500',
        0x1405fb:'8b148d30fe3500',0x138062:'8b74876c',0x138082:'6a00',
        0x140721:'83f801',0x140745:'8bb29c000000',
    }
    for v,h in anchors.items():
        assert ins[v].bytes.hex() == h, (hex(v),ins[v].bytes.hex(),h)
    assert ins[0x140745].op_str == 'esi, dword ptr [edx + 0x9c]'
    for v,target in [(0x1402e9,0x137fd0),(0x14034e,0x138060),(0x140379,0x137fd0),
                     (0x1403b1,0x137fd0),(0x1403ef,0x137fd0),(0x140447,0x138060),
                     (0x140472,0x137fd0),(0x1404aa,0x137fd0),(0x1404e8,0x137fd0),
                     (0x140331,0x208a37),(0x14042a,0x208a37),(0x138087,0x136af0),
                     (0x1405e2,0x140410),(0x1405e9,0x1402c0),
                     (0x140632,0x140700),(0x140639,0x140670),(0x140640,0x140870)]:
        assert ins[v].mnemonic == 'call' and ins[v].operands[0].imm == target
    mode_targets = [u(off(0x140658+4*i)) for i in range(5)]
    assert mode_targets == [0x1405e2,0x1405f0,0x140605,0x1405e9,0x14061a]

    sb = read(STYLE)
    styles = {k:copy.deepcopy(prior['style_evidence'][k]) for k in ['23','26']}
    for index,name,address in [(24,'STYLE_INSTRUCTION_COMBAT',0x2ef5a8),(25,'STYLE_INSTRUCTION_ROUNDS',0x2ef58c)]:
        assert cstring(address)['text'] == name
        m = re.search(rb'CFontStyleTemplate '+name.encode()+rb'\s*\{[^}]*\}',sb)
        assert m
        text = m[0].decode('ascii')
        assert 'Font ( FONT FONT_SIMPLE )' in text
        assert re.search(r'FontScale\s*\(\s*1.0\s*\)',text)
        assert re.search(r'LineSpacing\s*\(\s*1.2f\s*\)',text)
        styles[str(index)] = dict(index=index,name=name,font='FONT_SIMPLE',scale=1,line_spacing=1.2,
            vertical_justify='MIDDLE',horizontal_justify='CENTRE',wonk=True,
            source_path=STYLE,byte_offset=m.start(),raw_hex=m[0].hex(),source_block=text,
            numeric_identity_source='0x137CFB..0x137D5F manager slots and 0x1383F0..0x138464 index matcher')
    for e in styles.values():
        text = e['source_block']
        def color(prefix):
            return [int(re.search(prefix+k+r'\s*\(\s*(\d+)',text)[1]) for k in ['Red','Green','Blue','Alpha']]
        e['text_RGBA'] = color('Text')
        e['shadow_RGBA'] = color('Shadow')
    assert styles['25']['text_RGBA'] == [70,110,70,255]
    assert styles['24']['text_RGBA'] == [65,65,130,255]

    screens = []
    for e in context['screens']:
        if '<INSTRUCTION' not in e['text']:
            continue
        raw = read(e['source'],e['sha256'])
        assert raw[e['byte_offset']:e['byte_offset']+e['byte_size']].hex() == e['raw_hex']
        tag = re.search(r'<INSTRUCTION\b[^>]*>',e['text'])[0]
        attrs = dict(re.findall(r'(\w+)="([^"]*)"',tag))
        assert attrs['horizontalposition'] == '0.5' and attrs['verticalposition'] == '0.46'
        assert 'instructiontype' not in attrs and 'textstyle' not in attrs
        pause = 'pauseinstruction' in attrs
        screens.append(copy.deepcopy(e) | dict(instruction_attributes=attrs,pause_flag_present=pause,
            slot_styles=[26]*4 if pause else [25,25,24,23],
            branch_mode_from_filename_claimed=False,
            neighboring_tags=re.findall(r'<(LOAD|SUBTITLE)\b',e['text'])))
    assert len(screens) == 6 and sum(x['pause_flag_present'] for x in screens) == 3
    h,glyphs = base.abc_metrics(read(FONT))
    manifest = load(MANIFEST)
    assert h[1:4] == (23,512,1024) and h[6] == 878
    assert manifest['coverage']['total_records'] == h[6]
    assert manifest['profile']['used_append_cells'] == 653 and manifest['profile']['free_append_cells'] == 22

    drafts, bindings = {}, []
    for short,count,dh,ch,rh in PACKAGES:
        name = 'level_'+short+'_instructions'
        dp = 'workspace/text/translation/'+name+'_draft_001.json'
        cp = 'workspace/text/reports/'+name+'_001/context.json'
        rp = 'work/analysis/'+name+'_review_001.json'
        d,c,r = load(dp,dh),load(cp,ch),load(rp,rh)
        assert c['draft_path'] == dp and c['draft_sha256'] == dh and d['context_package'] == cp
        assert r['baseline']['draft_sha256'] == dh and r['baseline']['context_sha256'] == ch
        assert c['source_context_sha256'] == PINS[CTX]
        assert len(d['entries']) == count
        ce,reviews = {e['id']:e for e in c['entries']},{e['id']:e for e in r['reviewed_entries']}
        assert set(ce) == set(reviews) == {e['id'] for e in d['entries']}
        for e in d['entries']:
            id = e['id']
            assert id not in drafts and reviews[id]['draft_text'] == e['draft_text']
            sr = source_record(id)
            assert ce[id]['source_record'] == by_id[id]
            assert ce[id]['draft_value_utf16le_hex'] == e['draft_text'].encode('utf-16le').hex()
            st,dt = base.tokenize(sr['raw_value']),base.tokenize(e['draft_text'])
            assert [t['token'] for t in st] == [t['token'] for t in dt]
            assert [not x.strip() for x in sr['raw_value'].split('\\n')] == [not x.strip() for x in e['draft_text'].split('\\n')]
            rows = len(e['draft_text'].split('\\n'))
            drafts[id] = copy.deepcopy(e) | dict(source_record=sr,source_tokens=st,draft_tokens=dt,
                draft_path=dp,draft_sha256=dh,context_path=cp,context_sha256=ch,
                independent_review_path=rp,independent_review_sha256=rh,
                human_approved=False,selected_for_build=False,required_font_families=['FONT_SIMPLE'],
                consumer_slot=3,initial_style=23,pause_style=26,initial_control_disable_flag=0,
                later_writers_exhausted=False,authored_row_count=rows,
                terminal_blank_row_preserved=e['draft_text'].endswith('\\n'),
                utf16_units=len(e['draft_text'].encode('utf-16le'))//2,
                nominal_height_conditional_on_supplied_glyphs=row_height(rows),
                actual_width_and_coverage='Deferred to a catalog-bound demand/layout audit; no fallback widths assigned.',
                exact_pointer_consumers=[])
        bindings.append(dict(draft=dp,draft_sha256=dh,context=cp,context_sha256=ch,
            independent_review=rp,independent_review_sha256=rh,entries=count))
    assert len(drafts) == 37 and set(drafts) == set(context['primary_instruction_ids'])

    table_data, joins = [], []
    for name,address,modes in [('ordinary_instruction',0x35fd90,[0,3]),('ninja_instruction',0x35fe30,[1])]:
        rows = context['pointer_tables'][name]
        assert len(rows) == 40
        table_data.append(data(name,address,160))
        for row in rows:
            slot = row['slot']
            assert int(row['va'],16) == address+4*slot
            assert blob(address+4*slot,4).hex() == row['raw_hex']
            target = u(off(address+4*slot))
            if target == 0:
                assert row['pointer_state'] == 'null'
                continue
            key = cstring(target)
            assert key['text'] == row['target']['text'] and key['raw_hex'] == row['target']['raw_hex']
            id = 'global_en:'+key['text']
            if id not in drafts:
                continue
            unit = next(x for x in context['functional_units'] if x['slot'] == slot)
            assert unit['record_ids'][name] == id
            join = dict(id=id,table=name,table_va=hex(address),table_index=slot,
                pointer_va=hex(address+4*slot),pointer_raw_hex=row['raw_hex'],target=key,
                functional_unit=unit['id'],numeric_coordinates=unit['numeric_coordinates'],
                index_expression='3*game_state[+0x1C]+game_state[+0x20]',
                conditional_game_state_modes=modes,source_pointer_loads=(['0x140314','0x1403DF','0x1404D8'] if name=='ordinary_instruction' else ['0x1405FB']),
                factory='0x137FD0',consumer_slot=3,initial_style=23,pause_style=26,
                runtime_reachability_proven=False)
            joins.append(join)
            drafts[id]['exact_pointer_consumers'].append(join)
    assert len(joins) == 43
    assert sum(j['table']=='ordinary_instruction' for j in joins) == 20
    assert sum(j['table']=='ninja_instruction' for j in joins) == 23
    assert sum(len(e['exact_pointer_consumers'])==2 for e in drafts.values()) == 6

    combat, combat_sources = [], {}
    table_data.append(data('combat_rule_table_bounded50',0x35fed0,50*4))
    for i in range(50):
        pointer_va = 0x35fed0+4*i
        target = u(off(pointer_va))
        key = cstring(target)
        id = 'global_en:'+key['text'] if key['text'] else None
        state = 'empty_key_cstring' if not key['text'] else ('source_record_found' if id in by_id else 'named_key_absent_from_source')
        row = dict(table_index=i,pointer_va=hex(pointer_va),pointer_raw_hex=blob(pointer_va,4).hex(),
            target=key,id=id,source_state=state,consumer_slot=2,initial_style=24,pause_style=26,
            selection='game_state[+0x14]+2*game_state[+0x24]',runtime_reachability_proven=False)
        if id in by_id:
            sr = source_record(id)
            row['empty_source_value'] = not sr['raw_value']
            combat_sources[id] = dict(id=id,source_record=sr,tokens=base.tokenize(sr['raw_value']),
                authored_row_count=0 if not sr['raw_value'] else len(sr['raw_value'].split('\\n')),
                nominal_height_conditional_on_supplied_glyphs=row_height(0 if not sr['raw_value'] else len(sr['raw_value'].split('\\n'))))
        combat.append(row)
    assert combat[10]['target']['va'] == combat[11]['target']['va']
    assert [e['table_index'] for e in combat if e['source_state']=='named_key_absent_from_source'] == [18,19]
    assert [e['table_index'] for e in combat if e['source_state']=='empty_key_cstring'] == [22,23,48,49]
    round_sources = []
    for v,key in [(0x2ed3fc,'IDS_ROUND_BATTLE'),(0x2ed410,'IDS_ROUND_CHAMP'),(0x2ed420,'IDS_ROUND_CHAMP_CLOSING')]:
        assert cstring(v)['text'] == key
        round_sources.append(dict(id='global_en:'+key,key_evidence=cstring(v),source_record=source_record('global_en:'+key),
            consumer_slot=0,initial_style=25,pause_style=26))

    common = dict(predicate='owner instruction type remains constructor default4; exact FES does not override it',
        control_disable_flag=0,initial_slot_styles=[25,25,24,23],pause_slot_styles=[26]*4,
        initial_context=4,later_writers_exhausted=False,runtime_reachability_proven=False)
    modes = [
        dict(mode=0,branch='0x1405E2 -> 0x140410',populated_slots=[0,1,2,3],
             round_key='IDS_ROUND_BATTLE',number='signed32([global0x38D728]+0x54 +1), base10',
             combat='0x35FED0[state+0x14 + 2*(state+0x24)]',level='0x35FD90[3*(state+0x1C)+state+0x20]',
             closing_bypass_observed=False,**common),
        dict(mode=3,branch='0x1405E9 -> 0x1402C0; state+0x20 !=1',populated_slots=[0,1,2,3],
             round_key='IDS_ROUND_CHAMP',number='signed32(state+0x1EC), base10',
             combat='0x35FED0[state+0x14 + 2*(state+0x24)]',level='0x35FD90[3*(state+0x1C)+state+0x20]',**common),
        dict(mode=3,branch='0x1402CE equality state+0x20 ==1',populated_slots=[0,3],
             round_key='IDS_ROUND_CHAMP_CLOSING',number=None,combat=None,
             level='0x35FD90[3*(state+0x1C)+1]',**common),
        dict(mode=1,branch='0x1405F0 -> 0x140625 -> 0x140280',populated_slots=[3],
             round_key=None,number=None,combat=None,level='0x35FE30[3*(state+0x1C)+state+0x20]',**common),
    ]
    max_rows = max(e['authored_row_count'] for e in drafts.values())
    assert max_rows == 11
    # Explicit counterexample is a conditional, synthetic state. It is not a
    # discovered live combination or a claim that mode3 closing includes combat.
    synthetic = compose([(250,23),(20,23),(600,row_height(9)),(500,row_height(10))])
    assert abs(synthetic['assembled_height']-568.2)<1e-6
    max_core = max(x['nominal_height_conditional_on_supplied_glyphs'] for x in combat_sources.values()
                   if x['id'] in {e['id'] for e in combat[:16]})
    assert abs(max_core-105.8)<1e-6
    physical = [
        dict(id='global_en:IDS_INSTRUCT_LEVEL_KUNGFU_DS',exact_source_phrase='Press JUMP to leap! Press SPIN ATTACK to punch!',
             meaning='Plain action-name words, not an encoded physical button and not an icon token. They do not automatically follow remapping.'),
        dict(id='global_en:IDS_INSTRUCT_NC_DINO_DS',exact_source_phrase='all buttons and wriggle Left thumbstick as fast you can!',
             meaning='Literal all-buttons/physical Left-thumbstick instruction; not replaced by an action icon.'),
    ]
    for e in physical:
        assert e['exact_source_phrase'] in by_id[e['id']]['raw_value']
        e['source_record'] = source_record(e['id'])
    for p,h0 in hashes.copy().items():
        assert sha((ROOT/p).read_bytes()) == h0, ('Input changed during read-only audit',p)
    return dict(schema_version=1,audit_id='instruction_text_consumer_002',runtime_verified=False,
        scope=dict(new_draft_ids=37,ordinary_ids=20,NC_only_ids=17,table_joins=43,shared_closing_ids=6,
            cumulative_demand_recalculated=False,new37_font_deficit_recalculated=False,
            catalog463_binding=dict(path=CATALOG,sha256=PINS[CATALOG],role='Frozen successor input for the next separate demand audit; no demand recalculation here.'),
            source_context=CTX,source_context_sha256=PINS[CTX],prior_consumer_preserved=PRIOR),
        summary=dict(all37_conditional_font='FONT_SIMPLE',new_bounded_ranges=len(evidence),
            authored_row_range=[min(e['authored_row_count'] for e in drafts.values()),max_rows],
            maximum_utf16_units=max(e['utf16_units'] for e in drafts.values()),
            terminal_blank_records=sum(e['terminal_blank_row_preserved'] for e in drafts.values()),
            shared_closing_ids=sorted(e['id'] for e in drafts.values() if len(e['exact_pointer_consumers'])==2),
            whole_composition_fit_recheck_observed=False,unresolved_prior_count=13),
        bindings=bindings,entries=[drafts[id] for id in context['primary_instruction_ids']],
        exact_pointer_joins=joins,mode_composition=modes,style_evidence=styles,screens=screens,
        combat_table=combat,combat_source_records=list(combat_sources.values()),round_source_records=round_sources,
        capacity=dict(prose_fixed_copy_buffer=None,prose_static_row_cap=None,
            keyed_prose='0x137FD0 -> 0x136AF0 flag1 keeps resident UTF16 value pointer; no fixed prose copy.',
            numeric_prose_distinction='Only slot1 passes a stack-produced decimal number to unkeyed factory0x138060; constructor flag0 dynamically copies2*(UTF16 length+1).',
            decimal_wrapper=dict(va='0x208A37',ASCII_temporary_bytes=20,UTF16_copy_limit_units=20,
                callers_stack_reservation_bytes=520,signed32_base10_max_visible_units=11,max_units_including_NUL=12,
                safety='12<=20; buffer is for signed32 decimal only, not a prose length limit. Runtime counter range beyond signed32 not claimed.'),
            empty_source_values='Successful empty values create a present object with zero glyph width/height. Presence-based stacking can still retain its15-unit gap.',
            missing_key_behavior='If key lookup misses, 0x136A62..0x136AC7 creates UTF16 XXX + requested ASCII key + XXX. An empty key miss therefore yields XXXXXX, not an empty prose value. Actual runtime table reachability/key-hash lookup collisions are not exhausted.'),
        layout=dict(width=640,height=480,rest_center=[320,220.8],unshifted_rectangle=[0,-19.2,640,460.8],
            glyph_header_height=23,line_spacing_float32=base.f32(1.2),initial_scales=[1]*4,pause_scales=[1]*4,
            horizontal_round_gap=15,vertical_interblock_gap=15,
            horizontal_formula='When slots0/1 exist, width=W0+15+W1; X0=-(W1+15)/2; X1=(W0+15)/2. Slots2/3 remain centered.',
            vertical_formula='Add each present height except slot1. Slot1 center=H0-H1/2, bottom aligned with slot0. Suppress gap after0 when1 exists, add15 after other present slots, subtract trailing15, then subtract total/2 from every slot center.',
            full_formula='H0+H2+H3+30, if slots0/1/2/3 exist; source counter and label both have23-unit one-row height.',
            closing_mode3_formula='H0+H3+15; no slot1 or2.',NC_mode1_formula='H3 only.',
            measurement_and_reposition='Each object is initially measured against640x480 at0x140210/0x1375E0. 0x140700/670 calculates offsets;0x140870 translates each rectangle and its glyphs using0x137160. No subsequent combined fit check is in these bounded paths.',
            word_wrap=False,auto_shrink=False,narrower_margin_observed=False,
            individual_overflow='0x1376F0 compares width/height; overflow forces left alignment and glyph right-edge opacity changes. It is not text reflow.',
            general_vertical_scissor_proven=False,visible_safe_area_proven=False,
            nominal_viewport_condition='At rest, a vertically centered assembled height exceeds the screen top when H>441.6; H>480 also exceeds its own nominal480-high measurement capacity. These exclude Wonk/shadow/neighbors and animation.',
            row_formula='For these nonempty controlled strings with supplied glyphs:23+(authored_rows-1)*23*1.2, including protected terminal blank rows; not a parser row cap.',
            conditional_NC11_height=row_height(11),conditional_max_ordinary10_height=row_height(10),
            conditional_mode3_closing10_height=23+row_height(10)+15,
            conditional_mode0_core16max_combat_and_ordinary10_height=23+max_core+row_height(10)+30,
            synthetic_unvalidated_mode0_advanced_combat9_and_closing10=synthetic,
            synthetic_limit='568.2 demonstrates missing assembled fit protection if such a state is supplied. Acceptance of this mode0 level/combat cross-product is not proven. Mode3 closing explicitly cannot take this combat path.',
            float_precision_limit='Nominal units and formulas. Float32 style/rectangle constants are preserved; exact x87 intermediate rounding and GPU rasterization are not simulated.'),
        tokens=dict(grammar='Literal two-unit backslash+n is a row control. Physical LF U+000A is skipped, not equivalent. Only backslash+hfarsjtgbx invokes action mapping; letters/words alone are prose.',
            all37_prefix_controls_present=False,all37_token_sequence_equal_source=True,
            physical_word_evidence=physical,action_icon_evidence=copy.deepcopy(prior['action_icon_evidence']),
            controller_limit='Context4 resolves via the game controller state and bounded mapping alternatives. Current active controller, valid selector domain upstream, later remapping/writers and dynamic icon changes are unverified.',
            icon_color='Constructor passes white main and black shadow to action icons; initial text colors do not imply icons are tinted the same.',
            NBSP_preserved='IDS_INSTRUCT_COMBAT_TRIP_TRAIN contains U+00A0 in pick him up followed by and; no whitespace normalization applied.'),
        font_candidate_binding=dict(path=FONT,sha256=PINS[FONT],manifest=MANIFEST,manifest_sha256=PINS[MANIFEST],
            header=list(h),covered_scope=manifest['scope'],used_append_cells=653,free_append_cells=22,
            new37_coverage_claimed=False,actual_pixel_support_reverified_in_this_consumer_audit=False,
            limit='Header/metrics format and immutable identity checked; source routes do not expand this candidate scope. New37 plus same-ID revisions need a later catalog-bound deduplicated comparison.'),
        unresolved_prior13=copy.deepcopy(prior['unresolved_prior13']),
        data_evidence=table_data+[data('mode_jump_table',0x140658,20)],
        bounded_disassembly=evidence,instruction_byte_anchors={hex(v):h for v,h in anchors.items()},
        inherited_bounded_evidence=dict(path=PRIOR,sha256=PINS[PRIOR],range_count=len(prior['bounded_disassembly']),
            raw_ranges_revalidated=True,style_controls_and_constructor_capacity_reused=True),
        decoder=dict(name='capstone',version=capstone.__version__,architecture='x86-32',gap_free=True),
        source_hashes=dict(sorted(hashes.items())),
        limits=['Conditional consumer paths, not observed runtime screens or proven legal game-state combinations.',
            'Do not deduce live mode values from filenames or owner enum names. All six FES tags use the default dispatcher.',
            'No layout approval, prose revision, font build, game mutation, UI, emulator, process-state manipulation or ISO operation.',
            'No whole-game coverage:13 earlier unresolved labels remain unchanged; combat long instruction keys do not resolve the distinct short labels.',
            'No cumulative glyph demand recalculation here; next audit must use the bound final463 catalog, including37 additions and five same-ID revisions.',
            'Static pixels/metrics, if later supplied, do not verify CPU/GPU blending, active remappable bindings, dynamic icons, Wonk seed, animation, neighbor collisions, overscan or peak memory.'],
        preservation=dict(all_read_inputs_rehashed_unchanged=True,modified_existing_files=False,
            writes_allowed_only=[SCRIPT,TEST,OUT,DOC]))


def encoded(r):
    body = json.dumps(r,ensure_ascii=False,indent=2)+'\n'
    s,l = r['summary'],r['layout']
    lines = [
        '# Ordinary/NC instruction consumer 002', '',
        'Source-bound, file-only evidence. No runtime verification, prose approval, font build, or current-catalog demand expansion.', '',
        '## Results', '',
        '- All 37 reviewed records conditionally use SIMPLE through the exact level/NC pointer tables and keyed factory. 43 joins count six shared closing-scene IDs twice as consumers, once as text IDs.',
        '- Initial slots 0/1/2/3 use styles 25/25/24/23. Pause retains style 26 in every slot. All four styles use SIMPLE, scale 1, line spacing 1.2 and center/middle alignment.',
        '- The new records contain '+str(s['authored_row_range'][0])+'–'+str(s['authored_row_range'][1])+' authored rows and at most '+str(s['maximum_utf16_units'])+' UTF16 units. Protected terminal blank rows remain intact.',
        '- No fixed prose-copy buffer, SCROLLY row cap, automatic wrapping, or automatic shrink is established. Slot count is not row count.',
        '- The important additional limit is assembled-block fit: each object is measured independently, then shifted. The composition path has no second fit check.', '',
        '## Exact selection and composition', '',
        '| Raw game-state mode | Slots | Selection |',
        '|---|---|---|',
        '| 0 | 0,1,2,3 | Round label + signed decimal (global+0x54)+1; independently indexed combat rule; ordinary level table |',
        '| 3 and state+0x20 != 1 | 0,1,2,3 | Round label + signed decimal state+0x1EC; independently indexed combat rule; ordinary level table |',
        '| 3 and state+0x20 == 1 | 0,3 | Closing-round label and ordinary closing instruction only |',
        '| 1 | 3 | NC table, including six shared ordinary closing keys |', '',
        'These are conditional numeric branches, not a claim about live game-state validity. File names do not prove which mode is active. Combat index is state+0x14 + 2*(state+0x24); ordinary/NC index is 3*(state+0x1C) + state+0x20.', '',
        '## Styles, geometry and capacity', '',
        'Style25 rounds is RGBA(70,110,70,255); style24 combat is (65,65,130,255); style23 level is (130,65,65,255). Their shadow is (34,34,34,210). Pause26 is white with opaque black shadow. Action icons have separately passed white/black colors. All styles retain Wonk.', '',
        'The at-rest instruction anchor is (320,220.8) on a 640×480 canvas. Each pre-composition rectangle is [0,-19.2,640,460.8], with no narrower text margin found. Rounds label and number share a horizontal row separated by15 units, not two stacked rows. Slot1 is bottom-aligned with slot0. The other present objects stack with15-unit gaps.', '',
        '- Full four-slot assembled height: H0 + H2 + H3 +30.',
        '- Mode3 closing: H0 + H3 +15. Combat and number are absent.',
        '- Mode1 NC: H3.',
        '- A successful empty source value still creates a present zero-size object; presence-based spacing may remain.', '',
        'Prose values stay in the resident UTF16 resource via constructor flag1. Only the generated decimal number takes a stack-buffer route: a20-byte ASCII temporary is copied with a20-UTF16-unit limit, then dynamically copied by the text constructor. Signed32 decimal needs at most11 visible units plusNUL, so this does not establish a prose length cap.', '',
        '## Conditional overflow and unknowns', '',
        'With all required glyphs supplied at height23, the11-row NC record has nominal height299; a10-row ordinary block has271.4. Mode3 closing plus its one-row header is309.4. A four-row combat block plus a10-row ordinary block and header is430.2. These are metric conditions, not complete Korean width or UI-fit passes.', '',
        'The verified compositor can exceed the viewport even when individual blocks fit. A synthetic mode0 state combining a9-row advanced combat instruction with a10-row closing instruction gives568.2 units. That state combination has NOT been established as reachable. Mode3 closing specifically bypasses combat, so this example must never be attributed to it.', '',
        'At anchorY220.8, an assembled centered height above441.6 extends above the top of the480-high viewport. Wonk, shadow, title/subtitle/loading widgets, animated positions and screen overscan can impose tighter limits. The initial files contain neighboring LOAD/SUBTITLE tags; pause files differ. No safe margin or collision-free usable area is proven.', '',
        'The bounded combat table has50 pointer rows, aliases10/11 to the same NINJA_FREE key, source-empty values, missing named NINJA_TRAIN at18/19, and empty key strings at22/23/48/49. A key lookup miss constructs XXX + key + XXX; it does not silently become empty. Reachability, accepted state ranges and all later writers remain unproven.', '',
        '## Controls and source meaning', '',
        'Only literal backslash+n performs the documented row break. Physical LF is skipped. Only escaped hfarsjtgbx action tokens enter controller mapping; ordinary letters or action words are not icons. Token order, blank segments and terminal newlines match the source for all37 records.', '',
        'The ordinary KUNGFU_DS words “Press JUMP to leap! Press SPIN ATTACK to punch!” are plain source text. NC DINO_DS says “all buttons and wriggle Left thumbstick as fast you can!”, a physical-control instruction with no remappable token there. Do not replace either with guessed button glyphs. NC KUNGFU_DS separately uses dynamic action tokens.', '',
        'Consumer001 action tables are revalidated, including alternate spin-icon width23/46. Current controller configuration, upstream selector validity, later remapping and dynamic icons are not observed. U+00A0 in the combat TRIP source is preserved.', '',
        '## Font scope and next check', '',
        'The exact unified SIMPLE002 manifest and ABC are bound, with878 records,653/675 append cells used and22 free. That candidate covers its prior426-plus-biographies scope. This consumer report deliberately makes no new37 coverage or cumulative deficit claim. Frozen catalog011 (463 records, SHA256 e63744a66249dee30704d6c678965dd8579afe1cd4783edd841160590764db85) is bound for the next separate deduplicated demand audit, including its five same-ID revisions.', '',
        'All13 prior unresolved short UI labels are retained verbatim. Proving differently named long combat instructions does not resolve TAKES/SUDDEN_DEATH short labels.', '',
        '## Evidence and reproduction', '',
        '- JSON: `'+OUT+'`',
        '- Script: `'+SCRIPT+'`',
        '- Tests: `'+TEST+'`',
        '- New ranges: '+str(len(r['bounded_disassembly']))+' gap-free bounded disassemblies, plus36 inherited ranges revalidated against the immutable XBE.',
        '- Reproduce without writes: `python -B '+SCRIPT+' --check`',
        '- Run focused tests: `python -B -m unittest discover -s tests -p test_instruction_text_consumer_002.py`',
        '- `--write` is for first publication only and refuses either existing report.', '',
        'Every package, review, source record, pointer and style is hash/byte bound in JSON. All read inputs are rehashed at completion. No source/font/prose/game/ISO or earlier report is changed.', '',
    ]
    return body.encode('utf-8'), ('\n'.join(lines)).encode('utf-8')


def main():
    if not __debug__:
        raise RuntimeError('Assertions must remain enabled')
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group()
    g.add_argument('--write',action='store_true')
    g.add_argument('--check',action='store_true')
    args = p.parse_args()
    r = build()
    raw = encoded(r)
    if args.write:
        assert not any((ROOT/p).exists() for p in [OUT,DOC]), 'Preserve existing reports'
        for p,b in zip([OUT,DOC],raw):
            with (ROOT/p).open('xb') as f:
                f.write(b)
    elif args.check:
        for p,b in zip([OUT,DOC],raw):
            assert (ROOT/p).read_bytes() == b, ('Reproduction mismatch',p)
    print(json.dumps(dict(summary=r['summary'],reports={p:sha(b) for p,b in zip([OUT,DOC],raw)}),ensure_ascii=True,indent=2))


if __name__ == '__main__':
    main()
