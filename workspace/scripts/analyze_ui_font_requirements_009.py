"""File-only current318 font audit. Default/check are read-only; --write is exclusive.

No source, translation, font, product, prior report, UI, input or process changes.
Run python -B; assertions are audit requirements. No runtime result is claimed.
"""
from pathlib import Path
import argparse
import collections
import copy
import hashlib
import json
import re
import struct
import capstone

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = 'workspace/scripts/analyze_ui_font_requirements_009.py'
TEST = 'tests/test_ui_font_requirements_009.py'
OUT = 'work/analysis/ui_font_requirements_009.json'
DOC = 'docs/ui_font_requirements_009.md'
OLD = 'work/analysis/ui_font_requirements_008.json'
CAT = 'workspace/text/reports/draft_worklist_008.json'
TRAIN = 'work/analysis/formatted_training_title_consumers_001.json'
LEVEL = 'workspace/text/translation/level_titles_draft_001.json'
COMPACT = 'workspace/text/translation/compact_ui_draft_001.json'
PINS = {
    OLD: '1eb3e7661c861f42f4a90fe8efaf232a856365cb67d7b76956185b5e58da768b',
    CAT: '778c61f35232a02cf879fe276f63e15e44d318b5a11bba3ed20c6815c9d6fb02',
    LEVEL: '300030f79995c779fefa58ca1b268ce02e44be83439be9fb6cb6b88f9b2ad918',
    COMPACT: '8443abc72f09ccaf51c75343818adc3632bfb6671d3cedc1f6e2a572443979a6',
    'extracted/disc/default.xbe': 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635',
}
TOKENS = re.compile(r'<[0-9]+\.[0-9]+>|\\.')
RANGES = [
    ('plain_title_dispatch', 0x14f2e0, 0x14f416),
    ('formatted_level_copy_and_index_join', 0x156630, 0x15681f),
    ('formatted_level_selection', 0x159920, 0x159a61),
    ('unlock_title_factory', 0x145b90, 0x145be4),
    ('cpu_title_factory', 0x1521a0, 0x15229d),
    ('toggle_state_style_writes', 0x155092, 0x1550be),
    ('toggle_state_virtual_value_call', 0x15524f, 0x155266),
    ('toggle_value_consumer', 0x155df0, 0x156020),
    ('load_tag_factory_and_owner_assignment', 0x14db20, 0x14db55),
    ('load_object_constructor', 0x13b310, 0x13b340),
    ('load_status_key_getter', 0x13b770, 0x13b7b7),
    ('screen_subtitle_dispatch', 0x14f6f0, 0x14f834),
    ('subtitle_key_factory', 0x140b50, 0x140ba0),
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def repertoire(text):
    chars = ''.join(sorted(set(text)))
    hangul = ''.join(c for c in chars if 0xac00 <= ord(c) <= 0xd7a3)
    return dict(characters=chars, codepoints=[f'U+{ord(c):04X}' for c in chars],
                count=len(chars), hangul_syllables=hangul, hangul_count=len(hangul))


def codes(raw):
    n = struct.unpack_from('<I', raw, 24)[0]
    assert len(raw) == 28 + n * 24
    values = [struct.unpack_from('<H', raw, 28 + 24 * i + 22)[0] for i in range(1, n)]
    assert values == sorted(set(values))
    return set(map(chr, values))  # record zero fallback is not matching coverage


def audit():
    hashes, cache = {}, {}

    def read(path, expected=None):
        path = str(path).replace('\\', '/')
        raw = cache.setdefault(path, (ROOT / path).read_bytes())
        digest = sha(raw)
        assert expected is None or expected == digest, (path, digest, expected)
        hashes[path] = digest
        return raw

    def load(path, expected=None):
        return json.loads(read(path, expected))

    for p, h in PINS.items():
        read(p, h)
    read(SCRIPT)
    read(TEST)
    old, cat, train = map(load, (OLD, CAT, TRAIN))
    assert old['unique_draft_count'] == 244 and cat['authored_unique_primary_records'] == 318
    assert cat['human_approved_records'] == 0 and cat['selected_by_ISO_build_records'] == 63
    for p, h in old['source_hashes'].items():
        read(p, h)
    for p, h in train['input_hashes'].items():
        read(p, h)
    for row in cat['records']:
        read(row['draft_path'], row['draft_sha256'])
        read(row['independent_review_report'])
    source = load('workspace/text/source/global_en_strings.json', cat['source_baseline_sha256'])
    source_by_id = {e['id']: e for e in source['records']}
    inf = read(source['source_path'])
    b = read('extracted/disc/default.xbe')
    u = lambda at: struct.unpack_from('<I', b, at)[0]
    base = u(0x104)
    sections = [struct.unpack_from('<9I', b, u(0x120) - base + i * 56) for i in range(u(0x11c))]

    def offset(va, length=1):
        hits = [s for s in sections if s[1] <= va and va + length <= s[1] + s[4]]
        assert len(hits) == 1
        return hits[0][3] + va - hits[0][1]

    def blob(va, size):
        p = offset(va, size)
        return b[p:p + size]

    def dword(va):
        return struct.unpack('<I', blob(va, 4))[0]

    def data(name, va, size):
        raw = blob(va, size)
        return dict(id=name, va_start=hex(va), va_end_exclusive=hex(va + size),
                    file_offset=offset(va, size), size_bytes=size, bytes_hex=raw.hex(), sha256=sha(raw))

    def string(va):
        p = offset(va)
        raw = b[p:b.index(b'\0', p) + 1]
        result = data('ascii_key', va, len(raw))
        result['text'] = raw[:-1].decode('ascii')
        return result

    verified = collections.Counter()

    def verify(obj, group):
        if isinstance(obj, dict):
            if 'bytes_hex' in obj and 'file_offset' in obj:
                raw = bytes.fromhex(obj['bytes_hex'])
                p = obj['file_offset']
                p = int(p, 0) if isinstance(p, str) else p
                assert b[p:p + len(raw)] == raw, (group, p)
                if 'sha256' in obj:
                    assert sha(raw) == obj['sha256']
                verified[group] += 1
            for v in obj.values():
                verify(v, group)
        elif isinstance(obj, list):
            for v in obj:
                verify(v, group)

    verify(train, 'training_title_source_evidence')
    core = load('work/analysis/ui_font_consumers_001.json')
    toggle = load('work/analysis/ui_font_requirements_002.json')
    for report, group in [(core, 'core_style_consumer'), (toggle, 'toggle_style_consumer')]:
        verify(report['evidence'], group)
        verify(report['vtable_evidence'], group + '_vtable')
    decoder = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    decoder.detail = True
    evidence, insns = [], {}
    for name, start, end in RANGES:
        ds = list(decoder.disasm(blob(start, end - start), start))
        cursor = start
        for i in ds:
            assert i.address == cursor
            cursor += i.size
            insns[i.address] = i
        assert cursor == end, (name, hex(cursor), hex(end))
        rec = data(name, start, end - start)
        rec['instructions'] = [dict(va=hex(i.address), bytes_hex=i.bytes.hex(), mnemonic=i.mnemonic,
                                    operands=i.op_str) for i in ds]
        evidence.append(rec)
    anchors = {
        0x14f3e9: '8b0c8d78dc3500', 0x14f3f8: '8b0c9578dc3500', 0x14f407: '6a00',
        0x1566e5: '8b8ed8db3500', 0x1566eb: '894d08', 0x15667b: '8a4534',
        0x145bcc: '8b0c8d30e23500', 0x145bd5: '6a27', 0x15999c: '6a0e',
        0x1521c6: '6a00', 0x1521c8: 'b990b12e00',
        0x1550a1: 'c787f40000000b000000', 0x1550b4: 'c787f40000000d000000',
        0x15525a: 'ff5244', 0x155df4: '8be9', 0x155f7a: 'b900a72e00',
        0x155f9c: 'b9f0a62e00', 0x155f73: '8b85f4000000', 0x155f95: '8b85f4000000',
        0x14db52: '894374', 0x13b337: 'c70620eb2e00',
        0x14f789: '8b4e74', 0x14f7c1: 'ff5024', 0x140b92: '6a03',
    }
    for va, expected in anchors.items():
        assert insns[va].bytes.hex() == expected, (hex(va), insns[va].bytes.hex(), expected)
    for va, target in [(0x14f409, 0x137fd0), (0x1521cd, 0x137fd0), (0x155fb4, 0x137fd0),
                       (0x14db49, 0x13b310), (0x14f7c7, 0x140b50)]:
        assert insns[va].mnemonic == 'call' and insns[va].operands[0].imm == target

    # Preserve existing244 evidence verbatim; current catalog is joined separately.
    entries = copy.deepcopy(old['entries'])
    contexts = {}
    for p in [LEVEL, COMPACT]:
        draft = load(p)
        context = load(draft['context_package'])
        assert context['draft_sha256'] == hashes[p]
        contexts[p] = {e['id']: e for e in context['entries']}
    indices = {e['id']: e for e in entries}
    style_defs = toggle['style_definitions'] | train['style_definitions']
    style_names = {i: toggle['style_numeric_identities'][str(i)] for i in [0, 1, 3, 11, 13, 14]}
    style_names[39] = 'STYLE_UNLOCK_LARGE'
    style_bytes = read('extracted/jam/global_en/fontstyle.txt')
    for i, name in style_names.items():
        definition = style_defs[name]
        block = definition.get('source_block', definition.get('block_ascii')).encode('ascii')
        assert style_bytes.count(block) == 1
        assert definition['font'] == ('FONT_SIMPLE' if i == 3 else 'FONT_ORNATE')
        if 'index' in definition:
            assert definition['index'] == i
    joins = []
    load_refs = []
    for folder in ['extracted/jam/global_en', 'extracted/jam/front_end_en']:
        for f in sorted((ROOT / folder).glob('*.fes')):
            p = f.relative_to(ROOT).as_posix()
            raw = read(p)
            for m in re.finditer(rb'<LOAD\b[^>]*>', raw):
                load_refs.append(dict(path=p, sha256=hashes[p], byte_offset=m.start(), raw_tag_ascii=m.group().decode('ascii')))
    assert load_refs and string(0x2eb550)['text'] == 'LOAD'
    assert dword(0x2eeb20 + 0x24) == 0x13b770
    assert dword(0x2e9a18 + 0x44) == 0x155df0
    virtual_tables = [data('load_vtable_through_getter', 0x2eeb20, 0x28), data('toggle_vtable', 0x2e9a18, 0x48)]

    def route(kind, style, **kw):
        styles = [style] if isinstance(style, int) else style
        fonts = {style_defs[style_names[i]]['font'] for i in styles}
        assert len(fonts) == 1
        return dict(kind=kind, style_indices=styles, style_names=[style_names[i] for i in styles],
                    font=next(iter(fonts)), conditional=True, initial_control_disable_flag=0,
                    factory='0x137fd0', controls_evidence=TRAIN,
                    later_writers='not_exhaustively_excluded', **kw)

    def unlock(key):
        found = []
        #126 is the documented empty-queue sentinel; search only preceding actual records.
        for n in range(126):
            va = 0x35e228 + 20 * n
            pointer = dword(va + 8)
            if pointer and 0x2e0000 <= pointer < 0x300000 and string(pointer)['text'] == key:
                found.append(route('exact_unlock_title_table_join', 39, record_index=n,
                    source_table_base='0x35e228', record_stride_bytes=20, title_field_offset=8,
                    key_string=string(pointer), record=data(key + '_unlock_record', va, 20),
                    key_read='0x145bcc', factory_call='0x145bd7', layout_call='0x145cc4', render_call='0x145e16',
                    prerequisite='Queued payload selected as owner +0x7C must equal this exact index; map/style/font residency and successful lookup required.'))
        return found

    for p in [LEVEL, COMPACT]:
        draft = load(p)
        for e in draft['entries']:
            identity, text = e['id'], e['draft_text']
            assert identity not in indices
            src, ctx = source_by_id[identity], contexts[p][identity]
            raw = bytes.fromhex(src['raw_line_hex'])
            assert inf[src['line_offset']:src['line_offset'] + src['line_size']] == raw
            assert src == ctx['source_record'] and sha(raw) == ctx['source_line_sha256']
            assert TOKENS.findall(text) == TOKENS.findall(src['raw_value']) == ctx['protected_controls']
            key = src['key']
            refs = []
            if p == LEVEL:
                base_table = 0x35dbd8 if key.startswith('IDS_') else 0x35dc78
                table_hits = [j for j in range(40) if dword(base_table + j * 4)
                              and string(dword(base_table + j * 4))['text'] == key]
                assert len(table_hits) == 1, (key, table_hits)
                j = table_hits[0]
                a, variant = divmod(j, 3)
                table = data(key + '_title_table_pointer', base_table + j * 4, 4)
                join = dict(id=identity, table_base=hex(base_table), table_index=j, level_value=a,
                            variant_value=variant, pointer=table, key_string=string(dword(base_table + j * 4)))
                if key.startswith('IDS_'):
                    level_hits = []
                    for n in range(27):
                        va = 0x35eec8 + n * 60
                        fields = struct.unpack('<15I', blob(va, 60))
                        if fields[0:2] == (a, variant) and blob(va + 0x34, 1) == b'\0':
                            level_hits.append(n)
                            refs.append(route('exact_nonspecial_level_record_and_title_table_join', 14,
                                record_index=n, record=data(key + '_level_record', va, 60),
                                title_table_join=join, copy='0x156679', special_flag=0,
                                key_read='0x1566e5', copied_title_write='0x1566eb',
                                factory_call='0x15999e', render_call='0x159549',
                                prerequisite='Mode owner +0x134=0; copied record +0x34=0 selects table overwrite using 3*record[0]+record[4]; selected record +0x1C=0. Allocation and map/font residency required.'))
                    assert len(level_hits) == 1, (key, level_hits)
                    join['level_record_index'] = level_hits[0]
                    refs += unlock(key)
                else:
                    assert a != 7, 'training special branch excluded from new table claims'
                    refs.append(route('exact_plain_title_table_join', 0, title_table_join=join,
                        key_reads=['0x14f3e9', '0x14f3f8'], factory_call='0x14f409', owner_field='+0x1C0',
                        prerequisite='Take regular-title dispatcher branch; selector=3*category+variant must equal exact table index. Replay flag owner+0x1BB chooses session +0x1F8/+0x1FC vs +0x1C/+0x20. Category7 uses separate training switch. Incoming screen/session gates remain conditional.'))
                joins.append(join)
            else:
                for f in ctx['fes_references']:
                    raw_fes = read(f['path'], f['sha256'])
                    tag = f['raw_tag_ascii'].encode('ascii')
                    assert raw_fes[f['byte_offset']:f['byte_offset'] + len(tag)] == tag
                    assert f['tag'] == 'SCREEN' and f['attribute'] in ['title', 'positivebuttontext']
                    refs.append(route('exact_FES_display_attribute', 0 if f['attribute'] == 'title' else 1,
                        fes_reference=f, instruction_evidence='work/analysis/ui_font_consumers_001.json:screen_attributes',
                        prerequisite='This exact SCREEN declaration is loaded and parsed; text manager/map/style/font lookup succeeds.'))
                refs += unlock(key)
                if key == 'IDS_CHAR_TITLE_CPU':
                    assert string(0x2eb190)['text'] == key
                    refs.append(route('exact_cpu_title_key_factory', 0, key_string=string(0x2eb190),
                        factory_call='0x1521cd', owner_field='+0x1C4',
                        prerequisite='Function0x1521A0 entered; owner+0x1C4 is zero; factory succeeds. Subsequent state/scale/gating remains conditional.'))
                if key in ['IDS_BOOL_TRUE', 'IDS_BOOL_FALSE']:
                    addr = 0x2ea6f0 if key.endswith('TRUE') else 0x2ea700
                    assert string(addr)['text'] == key
                    refs.append(route('exact_toggle_boolean_value_branch', [11, 13], key_string=string(addr),
                        comparisons=[string(0x2f4a64), string(0x2f4a6c)], factory_call='0x155fb4',
                        object_style_field='+0xF4', object_text_field='+0xE8',
                        style_write_instructions=['0x1550a1', '0x1550b4'],
                        owner_chain='0x15524F keeps EDI object; vtable+0x44 at0x15525A dispatches0x155DF0 which copies ECX to EBP; same +0xF4 field is pushed at0x155F79/0x155F9B.',
                        prerequisite='Toggle state style assignment11 or13 is retained; value type+0xC4 is neither1 nor2; value serializer returns exact FALSE or TRUE including terminator. Unknown later style writers not excluded.'))
                if key in ['IDS_LOADING', 'IDS_LOADING_READY', 'IDS_LOADING_READY_REPLAY', 'IDS_LOADING_UNLOAD']:
                    addr = {'IDS_LOADING':0x2eebd4, 'IDS_LOADING_UNLOAD':0x2eebe0,
                            'IDS_LOADING_READY':0x2eebf4, 'IDS_LOADING_READY_REPLAY':0x2eec08}[key]
                    assert string(addr)['text'] == key
                    pred = {'IDS_LOADING':'state+0xCC outside2,3,4,5',
                            'IDS_LOADING_UNLOAD':'state+0xCC in4,5',
                            'IDS_LOADING_READY':'state+0xCC in2,3 and +0xD0=0',
                            'IDS_LOADING_READY_REPLAY':'state+0xCC in2,3 and +0xD0!=0'}[key]
                    refs.append(route('exact_LOAD_status_virtual_subtitle', 3, key_string=string(addr),
                        load_fes_references=load_refs, constructor='0x13b310', vtable='0x2eeb20', getter='0x13b770',
                        owner_join='LOAD factory0x14DB49 stores object in screen+0x74 at0x14DB52; screen0x14F789 reads that field and dispatches vtable+0x24 at0x14F7C1; EAX key goes to0x140B50 at0x14F7C7.',
                        prerequisite='Screen subtitle exists; ordinary path reaches screen+0x74 rather than alternate type/selected-object branch; LOAD +0xD1=0 and ' + pred + '; successful localized lookup.'))
            families = sorted({r['font'] for r in refs})
            controls = [dict(token=m.group(), offset=m.start(),
                             interpretation=('scale_multiplier_not_absolute_size' if m.group().startswith('<') else 'newline_command_not_U000A') if families else 'unresolved_initial_control_flag')
                        for m in TOKENS.finditer(text)]
            if families:
                assert all(c['token'] in ['<0.9>', '\\n'] for c in controls)
                rendered = repertoire(TOKENS.sub('', text))
            else:
                rendered = None
            row = dict(id=identity, wording_id=draft['draft_id'] + ':' + identity, draft_path=p,
                draft_sha256=hashes[p], draft_text=text, text_sha256=sha(text.encode('utf-8')),
                source_record=src, source_line_sha256=sha(raw), references=refs,
                required_font_families=families, controls=controls, raw_repertoire=repertoire(text),
                rendered_glyph_repertoire=rendered,
                font_demand_scope='proven_conditional_static_routes' if families else 'unresolved_consumer_family_and_control_state',
                source_candidates=ctx.get('source_pointer_candidates', ctx.get('source_evidence', [])),
                unresolved=[] if families else ['No exact key-to-font consumer join established in this audit. Enum spelling and absent literal references are not a family assignment or evidence of unused text.',
                    'For difficulty prefixes the source <0.8> is preserved but initial control state is unresolved; no command exclusion is credited as rendered demand.'],
                human_approved=False, runtime_verified=False, selected_for_iso_by_this_audit=False)
            indices[identity] = row
            entries.append(row)
    assert len(entries) == len(indices) == 318
    assert set(indices) == {e['id'] for e in cat['records']}
    catalog_binding = []
    for row in cat['records']:
        e = indices[row['id']]
        assert (e['wording_id'], e['draft_path'], e['draft_sha256'], e['source_line_sha256']) == (
            row['wording_id'], row['draft_path'], row['draft_sha256'], row['source_line_sha256'])
        catalog_binding.append(copy.deepcopy(row))
    assert entries[:244] == old['entries']
    per_font, capacities = {}, {}
    known = [e for e in entries if e['required_font_families']]
    unknown = [e for e in entries if not e['required_font_families']]
    assert len(known) == 305 and len(unknown) == 13
    for family, prior in old['per_font_requirements'].items():
        rows = [e for e in known if family in e['required_font_families']]
        required = set(''.join(e['rendered_glyph_repertoire']['characters'] for e in rows))
        supply = codes(read(prior['current_asset']['path'], prior['current_asset']['sha256']))
        missing = required - supply
        per_font[family] = dict(record_count=len(rows), wording_ids=[e['wording_id'] for e in rows],
            demand=repertoire(required), current_asset=prior['current_asset'],
            missing_from_current=repertoire(missing), added_demand_since008=repertoire(required - set(prior['demand']['characters'])))
        if family in old['capacity_profiles']:
            c = old['capacity_profiles'][family]
            capacities[family] = dict(append_capacity=c['append_capacity'], current_used_append_cells=c['current_used_append_cells'],
                current_free_append_cells=c['current_free_append_cells'], missing_proven318_scope_codepoints=len(missing),
                free_after_proven_missing_addition=c['current_free_append_cells'] - len(missing),
                geometric_cell_shortfall=max(0, len(missing) - c['current_free_append_cells']),
                unresolved_records_not_allocated=len(unknown), actual_font_changed=False, geometric_only=True)
        else:
            assert family == 'FONT_NUMBER'
            capacities[family] = dict(append_capacity=None, adopted_append_allocation=False,
                missing_proven318_scope_codepoints=len(missing), required_record_count=len(rows),
                explanation='No proven NUMBER demand in this318 scope; no adopted append-cell capacity is credited.',
                actual_font_changed=False, geometric_only=True)
    unknown_raw = repertoire(''.join(e['draft_text'] for e in unknown))
    unknown_prose = repertoire(''.join(TOKENS.sub('', e['draft_text']) for e in unknown))
    unknown_comparisons = {}
    for family, f in per_font.items():
        supply = set(f['current_asset']['explicit_codepoints']['characters'])
        unknown_comparisons[family] = dict(
            raw_codepoints_absent=repertoire(set(unknown_raw['characters']) - supply),
            prose_codepoints_absent=repertoire(set(unknown_prose['characters']) - supply),
            not_a_font_assignment=True,
            note='Hypothetical membership only, not required glyph allocation; no consumer family or control stripping is proven for these13.')
    limits = [
        'Current318 primary drafts only; 1115 total primary source records remain the denominator. No biography logical units are included.',
        'All wording remains unapproved. Existing font scope170, development selection63 and product files are unchanged.',
        '305 records have at least one inspected static/conditional font route; 13 have unresolved family. This is not exhaustive consumer discovery or unconditional visibility.',
        'All244 previous entries, current names002 supersession, command meanings and prior route caveats are retained unchanged.',
        'For new formatted titles the level-list path uses non-special flag0 and computes a title-table overwrite. It is not the training special-flag1 preservation path.',
        'Unlock joins cover22 of23 new formatted titles and four combat-rule labels. SURVIVAL1 has no unlock join in the inspected126-record domain; its level-list join is independently proven.',
        'Plain titles require exact category/variant and screen/session gates. Other incoming references and later writers remain unknown.',
        'The key factory initially enables controls. Prefix0.9 multiplies style scale: nominal0.63 for style14,0.81 for39; literal backslash-n is a newline command, not literal glyph demand. Tokens remain in drafts.',
        'The three unresolved difficulty <0.8> prefixes are not removed from any proven rendered repertoire; speculative prose-only sets are labelled separately.',
        'Exact bool TRUE/FALSE and loading state predicates are retained. Runtime map/style/font residency, successful lookup, render reachability and later writers are not globally proved.',
        'Fallback record0 is not matching coverage. Missing glyphs remain missing; geometric cell headroom does not establish ink, metrics, clipping, RAM/GPU residency or layout.',
        'No wording shortening, font change, source/INF/JAM/ISO change, runtime operation, UI/emulator/input/window/process inspection or control occurred.',
        'Capstone ranges are gap-free bounded decoding, not an assertion of complete functions, whole-program CFGs or exhaustive reference/writer discovery.',
    ]
    result = dict(schema_version=1, audit_id='ui_font_requirements_009', purpose='current318 conditional consumer demand against unchanged expanded170 candidate002',
        unique_draft_count=318, known_consumer_draft_count=len(known), unresolved_consumer_draft_count=len(unknown),
        baseline_primary_records=1115, excluded_biography_logical_units=True, human_approval_count=0,
        runtime_verified=False, design_approved=False, game_operation_pass=False, font_changed=False, iso_changed=False,
        current_font_draft_count=170, selected_by_existing_development_catalog=63,
        catalog_path=CAT, catalog_sha256=hashes[CAT], catalog_bindings=catalog_binding,
        previous_audit=OLD, previous_audit_sha256=hashes[OLD], supersession=old['supersession'],
        entries=entries, per_font_requirements=per_font, capacity_profiles=capacities,
        rendered_union=repertoire(''.join(e['rendered_glyph_repertoire']['characters'] for e in known)),
        rendered_union_scope='proven305 only; not a fully resolved current318 rendered bound',
        raw_union=repertoire(''.join(e['draft_text'] for e in entries)),
        current_missing_union=repertoire(''.join(f['missing_from_current']['characters'] for f in per_font.values())),
        unresolved=dict(ids=[e['id'] for e in unknown], raw_repertoire=unknown_raw,
            hypothetical_command_excluded_prose_repertoire=unknown_prose, candidate_font_membership=unknown_comparisons),
        title_table_joins=joins, new_instruction_evidence=evidence,
        new_consumed_style_definitions={str(i): dict(name=name, **style_defs[name]) for i, name in style_names.items()},
        instruction_anchors=[dict(va=hex(v), bytes_hex=h) for v, h in anchors.items()],
        virtual_table_evidence=virtual_tables, load_fes_references=load_refs,
        inherited_control_and_style_evidence=dict(training_report=TRAIN, core_report='work/analysis/ui_font_consumers_001.json',
            toggle_report='work/analysis/ui_font_requirements_002.json', previous_limits=old['inherited_limits'] + old['limits']),
        verified_prior_machine_ranges=dict(verified), decoder=dict(name='capstone', version=capstone.__version__, arch='x86', mode=32),
        limits=limits, source_hashes=dict(sorted(hashes.items())),
        preservation=dict(all_inputs_rechecked=True, previous_entries_byte_semantics_unchanged=True,
                          write_targets=[OUT, DOC], prior_reports_replaced=False))
    recheck(result['source_hashes'])
    return result


def recheck(hashes):
    for p, h in hashes.items():
        assert sha((ROOT / p).read_bytes()) == h, p


def markdown(r):
    u, gap = r['rendered_union'], r['current_missing_union']
    lines = ['# UI font requirements009: current318', '',
        'Catalog008: existing244 plus46 paired-title records and28 compact labels. Biographies excluded; current names002 supersession preserved.', '',
        f'- Known static/conditional family: **305**; unresolved family: **13**.',
        f'- Proven305 rendered union: **{u["count"]} codepoints / {u["hangul_count"]} Hangul**. This is not a resolved318 rendered bound.',
        f'- Missing union against unchanged expanded170 candidate002: **{gap["count"]} codepoints**.',
        '- Human approvals0; runtime NOT_RUN; font/product selection unchanged.', '', '## Per-family actual conditional demand', '']
    for family, f in r['per_font_requirements'].items():
        d, m = f['demand'], f['missing_from_current']
        lines += [f'- {family}: {f["record_count"]} records; {d["count"]} codepoints/{d["hangul_count"]} Hangul; missing **{m["count"]}**.',
                  '  Missing: ' + (m['characters'] or '(none)'), '  Codes: ' + (', '.join(m['codepoints']) or '(none)')]
        if r['capacity_profiles'][family]['append_capacity'] is not None:
            c = r['capacity_profiles'][family]
            lines += [f'  Appendix cells {c["current_used_append_cells"]}/{c["append_capacity"]} used, {c["current_free_append_cells"]} free; adding proven missing set would leave {c["free_after_proven_missing_addition"]}. This is geometry only; unresolved13 are not allocated.']
    lines += ['', '## Exact new consumer routes', '',
        '- All46 level-title records: ORNATE. Each IDS record has an exact non-special mode0 record join to table0x35DBD8 using3*level+variant, then style14. Unlike training, flag0 takes the +8 overwrite. Each TIT record independently joins table0x35DC78 consumed at0x14F3E9/0x14F3F8, then style0.',
        '-22 of23 IDS titles additionally join unlock records at0x35E228 with stride20, title+8, then style39. SURVIVAL1 has only the proven level-list route in this inspection. Every table index, pointer, source key and record byte range is in JSON.',
        '- Four compact SCREEN labels use exact FES title/style0 or positivebuttontext/style1. CPU title has a direct style0 factory at0x1521CD.',
        '- COMBAT_RULE_SCORE/MOJO/WOODEN_MAN/POINTS have exact unlock-record title joins to style39. Their enum spelling alone is never consumer evidence.',
        '- IDS_BOOL_TRUE/FALSE follow exact serialized TRUE/FALSE comparisons to keyed factory0x155FB4 with toggle+0xF4 style11/13, both ORNATE. The owner/vtable+0x44 join and initial style writes are recorded; later writers remain open.',
        '- Four loading labels: exact LOAD factory stores object in screen+0x74; constructor assigns vtable0x2EEB20, slot+0x24 is getter0x13B770. Screen0x14F789/+0x24 passes the returned key to subtitle style3/SIMPLE. Exact +0xCC/+0xD0/+0xD1 predicates are preserved.',
        '- New resolved scale/newline tokens are commands only on the proven initial enabled paths. Prefix0.9 multiplies source scale; no token text is changed or moved.', '', '## Explicit unresolved13', '']
    lines += ['- ' + i for i in r['unresolved']['ids']]
    x = r['unresolved']
    lines += ['', f'Unresolved raw set: {x["raw_repertoire"]["count"]} codepoints/{x["raw_repertoire"]["hangul_count"]} Hangul. '
        f'Hypothetical prose-only set: {x["hypothetical_command_excluded_prose_repertoire"]["count"]} codepoints. The three <0.8> initial control flags remain unknown; this is not rendered glyph evidence.', '']
    for family, c in x['candidate_font_membership'].items():
        lines += [f'- If compared with {family}: raw absent{c["raw_codepoints_absent"]["count"]}, prose-only absent{c["prose_codepoints_absent"]["count"]}. No font assignment is implied.']
    lines += ['', '## Reproduce', '',
        '- `python -B workspace/scripts/analyze_ui_font_requirements_009.py --check` recomputes and compares both output bytes read-only.',
        '- `python -B tests/test_ui_font_requirements_009.py` runs focused regression tests.',
        '- `--write` is initial publication only and refuses existing output paths.',
        f'- {len(r["source_hashes"])} input files are hashed and rechecked, including current catalog, all drafts/reviews, inherited evidence, XBE, English FES files and unchanged font payloads.', '', '## Limits', '']
    lines += ['- ' + s for s in r['limits']]
    return '\n'.join(lines) + '\n'


def encoded(r):
    return [(json.dumps(r, ensure_ascii=False, indent=2) + '\n').encode('utf-8'), markdown(r).encode('utf-8')]


def main():
    if not __debug__:
        raise RuntimeError('Assertions required; do not run -O.')
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    paths = [ROOT / OUT, ROOT / DOC]
    if args.write and any(p.exists() for p in paths):
        raise FileExistsError('Existing reports are immutable; choose a new revision.')
    r = audit()
    raws = encoded(r)
    if args.write:
        for p, raw in zip(paths, raws):
            with p.open('xb') as f:
                f.write(raw)
    if args.check or any(p.exists() for p in paths):
        assert all(p.exists() for p in paths), 'Partial or missing publication'
        for p, raw in zip(paths, raws):
            assert p.read_bytes() == raw, str(p)
    recheck(r['source_hashes'])
    print(json.dumps(dict(records=318, known=305, unresolved=13, rendered_codepoints=r['rendered_union']['count'],
        hangul=r['rendered_union']['hangul_count'], missing_union=r['current_missing_union']['count'],
        per_font={k:dict(records=v['record_count'], glyphs=v['demand']['count'], missing=v['missing_from_current']['count']) for k,v in r['per_font_requirements'].items()},
        inputs=len(r['source_hashes']), json_sha256=sha(raws[0]), markdown_sha256=sha(raws[1])), indent=2))


if __name__ == '__main__':
    main()
