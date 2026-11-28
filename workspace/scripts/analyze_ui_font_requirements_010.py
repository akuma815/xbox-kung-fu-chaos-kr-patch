"""Current372 source-backed font demand. File-only, exclusive new010 outputs only.

Default/--check never write. --write refuses either existing report. No fonts,
prose, products, prior reports, UI, emulator, input or process changes.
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
SCRIPT = 'workspace/scripts/analyze_ui_font_requirements_010.py'
TEST = 'tests/test_ui_font_requirements_010.py'
OUT = 'work/analysis/ui_font_requirements_010.json'
DOC = 'docs/ui_font_requirements_010.md'
OLD = 'work/analysis/ui_font_requirements_009.json'
CAT = 'workspace/text/reports/draft_worklist_009.json'
DRAFT = 'workspace/text/translation/miniseries_titles_draft_002.json'
CONTEXT = 'work/analysis/miniseries_context_001.json'
REVIEW = 'work/analysis/miniseries_titles_review_002.json'
EXPANSION = 'work/analysis/ornate_atlas_expansion_001.json'
BIO = 'work/biography_simple_candidate_001/assets/fe_font_simple.abc'
PINS = {
    OLD: 'c46691e0c187dd1f89f09193d060ce849e24b4becd487d4af189a46c4d3ec5e7',
    CAT: '50d6af2fcee5b3b3aedb783e837c52ab6f805db7f74c2152fbbbd6be8d04a4d8',
    DRAFT: '9111a779c65b754dbb1ffe4d4d0f81f7d44a3bb5d830bd1b8afcf078b8f4589b',
    CONTEXT: 'f08376a578dfab4ec999512d636d4a19d6c2b8a35e027d23e62745748fc00012',
    REVIEW: 'fd61e90820d44eb1426396c4d5d69c78ecbbde03debfcdd35e74e5f0bcd6be07',
    EXPANSION: '9b58eb991e1715cad5ca6f3a3dd5378585d16af9d3f47e304f2c1a9b5e04ad3e',
    BIO: '19199725d124713b2f3db3c59b4ea169c1b6430fa473e35ebd7c7b72ccc4e994',
}
SPEC = importlib.util.spec_from_file_location('audit009_dependency', ROOT / 'workspace/scripts/analyze_ui_font_requirements_009.py')
PREV = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PREV)
rep, sha, codes = PREV.repertoire, PREV.sha, PREV.codes
RANGES = [
    ('mode1_list_copy', 0x156820, 0x156998),
    ('list_mode_dispatch', 0x1569d0, 0x156a0f),
    ('list_constructor_vtable', 0x156110, 0x156149),
    ('selected_title_and_layout', 0x159920, 0x159a61),
    ('selected_description_or_lock_getter', 0x15a950, 0x15a99e),
    ('screen_subtitle_dispatch', 0x14f6f0, 0x14f834),
    ('subtitle_factory', 0x140b50, 0x140ba0),
    ('bounded_unresolved_generic_value_path', 0x155f44, 0x155fbf),
]


def audit():
    hashes, cache = {}, {}

    def read(p, expected=None):
        p = str(p).replace('\\', '/')
        raw = cache.setdefault(p, (ROOT / p).read_bytes())
        h = sha(raw)
        assert expected is None or h == expected, (p, h, expected)
        hashes[p] = h
        return raw

    def load(p, expected=None):
        return json.loads(read(p, expected))

    for p, h in PINS.items():
        read(p, h)
    read(SCRIPT)
    read(TEST)
    old = load(OLD)
    # Recompute the previous audit, not merely its summary. It remains immutable.
    rebuilt = PREV.audit()
    assert PREV.encoded(rebuilt)[0] == read(OLD)
    for p, h in old['source_hashes'].items():
        read(p, h)
    cat, draft, context, expansion = map(load, [CAT, DRAFT, CONTEXT, EXPANSION])
    assert cat['authored_unique_primary_records'] == 372
    assert cat['human_approved_records'] == 0 and cat['selected_by_ISO_build_records'] == 63
    assert len(draft['entries']) == 54
    draft_context = load(draft['context_package'])
    assert draft_context['draft_sha256'] == hashes[DRAFT]
    src = load('workspace/text/source/global_en_strings.json', cat['source_baseline_sha256'])
    by_source = {e['id']:e for e in src['records']}
    inf = read(src['source_path'])
    b = read('extracted/disc/default.xbe')
    u = lambda p: struct.unpack_from('<I', b, p)[0]
    sections = [struct.unpack_from('<9I', b, u(0x120) - u(0x104) + i * 56) for i in range(u(0x11c))]

    def off(v, n=1):
        candidates = [s for s in sections if s[1] <= v and v+n <= s[1]+s[4]]
        assert len(candidates) == 1
        s = candidates[0]
        return s[3]+v-s[1]

    def blob(v, n):
        p = off(v, n)
        return b[p:p+n]

    def data(name, v, n):
        raw = blob(v, n)
        return dict(id=name, va_start=hex(v), file_offset=off(v, n), size_bytes=n,
                    bytes_hex=raw.hex(), sha256=sha(raw))

    def string(v):
        p = off(v)
        raw = b[p:b.index(b'\0', p)+1]
        d = data('exact_ascii_key', v, len(raw))
        d['text'] = raw[:-1].decode('ascii')
        return d

    evidence, instructions = [], {}
    decoder = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    decoder.detail = True
    for name, a, z in RANGES:
        ds = list(decoder.disasm(blob(a, z-a), a))
        cursor = a
        for i in ds:
            assert i.address == cursor
            cursor += i.size
            instructions[i.address] = i
        assert cursor == z, (name, hex(cursor), hex(z))
        e = data(name, a, z-a)
        e['va_end_exclusive'] = hex(z)
        e['instructions'] = [dict(va=hex(i.address), bytes_hex=i.bytes.hex(), mnemonic=i.mnemonic, operands=i.op_str) for i in ds]
        evidence.append(e)
    anchors = {
        0x156119:'c706a0992e00', 0x156860:'8b7330', 0x156872:'6bf63c',
        0x156875:'81c620f53500', 0x156882:'f3a5', 0x156938:'895d1c', 0x156962:'896808',
        0x15697b:'83ff03', 0x159997:'8b4808', 0x15999c:'6a0e',
        0x15a951:'8bb120010000', 0x15a965:'8b5608', 0x15a968:'8b5a1c',
        0x15a96f:'8a420c', 0x15a98c:'8b4230', 0x15a991:'8b422c',
        0x14f7bc:'8b4f08', 0x14f7c1:'ff5024', 0x140b92:'6a03',
        0x155f5a:'ff5210', 0x155faa:'8d4c241c',
    }
    for v, h in anchors.items():
        assert instructions[v].bytes.hex() == h, (hex(v), instructions[v].bytes.hex())
    for v, target in [(0x15999e,0x137fd0),(0x14f7c7,0x140b50),(0x155fb4,0x137fd0)]:
        assert instructions[v].mnemonic == 'call' and instructions[v].operands[0].imm == target
    assert u(off(0x2e99a0+0x24)) == 0x15a950
    for e in context['bounded_disassembly']:
        raw = bytes.fromhex(e.get('bytes_hex', e.get('raw_hex')))
        assert b[e['file_offset']:e['file_offset']+len(raw)] == raw
    for screen in context['screens']:
        raw = read(screen['source'], screen['sha256'])
        assert raw[screen['byte_offset']:screen['byte_offset']+screen['byte_size']] == bytes.fromhex(screen['raw_hex'])

    # Bounded follow-on: exact enum declarations, property tags, and generic serializer
    # path narrow the missing join but do not prove its dynamic type or output key.
    inventory = load('work/analysis/disc_inventory.json')
    local = load('workspace/config/paths.local.json')
    member = next(e for e in inventory['entries'] if e['path'] == 'objects.txt')
    image_path = ROOT / local['source_image']
    with image_path.open('rb') as f:
        f.seek(member['offset'])
        objects = f.read(member['size'])
    object_hash = context['input_hashes']['source-disc:objects.txt']
    assert sha(objects) == object_hash
    object_identity = dict(path=local['source_image'], member='objects.txt', offset=member['offset'],
                           size_bytes=member['size'], sha256=object_hash, whole_image_rehashed=False)
    enum_blocks = []
    for name in ['GAME_SPEED','PLAYER_DIFFICULTY','COMBAT_RULE']:
        hits = list(re.finditer(rb'CEnum\s+'+name.encode()+rb'\s*\{[^}]*\}', objects))
        assert len(hits) == 1
        m = hits[0]
        enum_blocks.append(dict(name=name, member_offset=m.start(), bytes_hex=m.group().hex(),
                                sha256=sha(m.group()), source_text=m.group().decode('ascii')))
    unknown = [e for e in old['entries'] if not e['required_font_families']]
    unknown_keys = [e['id'].split(':',1)[1] for e in unknown]
    fes_candidates, scan_files = [], []
    exact_fes_counts = {k:0 for k in unknown_keys}
    for folder in ['extracted/jam/global_en','extracted/jam/front_end_en']:
        for p in sorted((ROOT/folder).glob('*.fes')):
            rel = p.relative_to(ROOT).as_posix()
            raw = read(rel)
            scan_files.append(dict(path=rel, sha256=hashes[rel]))
            for m in re.finditer(rb'<[A-Za-z][^>]*>', raw):
                attrs = dict((a.decode(), v.decode()) for a,v in re.findall(rb'([A-Za-z_]+)="([^"]*)"', m.group()))
                for k in unknown_keys:
                    exact_fes_counts[k] += sum(v == k for v in attrs.values())
                if m.group().startswith(b'<TOGGLE') and (
                    attrs.get('gameproperty') == 'COMBAT_RULE' or
                    re.fullmatch(r'PLAYER_[1-4]_DIFFICULTY', attrs.get('gameproperty','')) or
                    attrs.get('globalproperty') in ['BatGameSpeed','ChaGameSpeed']):
                    fes_candidates.append(dict(path=rel, byte_offset=m.start(), raw_tag_ascii=m.group().decode('ascii'),
                                                attributes=attrs, font_assignment_proven=False))
    key_search = []
    for k in unknown_keys:
        key_search.append(dict(key=k, xbe_ascii_null_terminated_offsets=[m.start() for m in re.finditer(re.escape(k.encode()+b'\0'),b)],
            xbe_utf16le_null_terminated_offsets=[m.start() for m in re.finditer(re.escape(k.encode('utf-16le')+b'\0\0'),b)],
            exact_FES_attribute_values=exact_fes_counts[k],
            exact_objects_tokens=len(re.findall(rb'(?<![A-Za-z0-9_])'+k.encode()+rb'(?![A-Za-z0-9_])', objects))))
    follow_on = dict(status='BOUNDED_ATTEMPT_NO_FAMILY_PROMOTIONS', unresolved_count=13,
        source_disc_slice=object_identity, enum_declarations=enum_blocks, property_FES_candidates=fes_candidates,
        exact_key_search=key_search, searched_FES_files=scan_files,
        generic_consumer='0x155F5A invokes dynamic value-type vtable+0x10 into a32-byte buffer; non-boolean0x155FAA passes that buffer as key to0x137FD0 using object+0xF4. Audit009 proves toggle style11/13, but these12 enum values are not proven output of the dispatched serializer.',
        unresolved_link='Exact game/global property binding to effective enum type instance, enum serialization vtable target, selected value, and reachable accepted value domain remain unjoined. Source enum membership alone cannot fill that gap.',
        PLAY_limit='Exact key search is distinct from IDS_BUTTON_PLAY_FILM. Absence in inspected literal/FES populations is not proof of unused text.',
        initial_difficulty_controls='Three <0.8> prefixes remain raw; no stripping is credited as proven demand.',
        no_exhaustive_reachability_claim=True)

    entries = copy.deepcopy(old['entries'])
    by_draft = {e['id']:e for e in draft['entries']}
    routes = []
    for g in context['functional_groups']:
        n = g['menu_record_index']
        assert n == 3*g['actor_table_index'] + g['episode_index_zero_based']
        va = 0x35f520+60*n
        raw = blob(va,60)
        assert raw.hex() == g['menu_record']['raw_hex'] and sha(raw) == g['menu_record']['sha256']
        for role, field, style, family in [('title',8,14,'FONT_ORNATE'),('description',44,3,'FONT_SIMPLE')]:
            identity = g['english'][role]['id']
            e, source = by_draft[identity], by_source[identity]
            source_raw = bytes.fromhex(source['raw_line_hex'])
            assert inf[source['line_offset']:source['line_offset']+source['line_size']] == source_raw
            assert sha(source_raw) == g['english'][role]['raw_line_sha256']
            key = string(struct.unpack_from('<I',raw,field)[0])
            assert key['text'] == source['key'] == g['pointer_evidence'][role]['target']['text']
            assert PREV.TOKENS.findall(e['draft_text']) == PREV.TOKENS.findall(source['raw_value'])
            assert all(t == '\\n' for t in PREV.TOKENS.findall(e['draft_text']))
            route = dict(kind='exact_miniseries_'+role+'_consumer', group_id=g['group_id'], menu_record_index=n,
                source_record=data(identity+'_menu_record',va,60), key_pointer=data(identity+'_pointer',va+field,4),
                key_string=key, record_field_offset=field, copied_dwords=15, copy_instruction='0x156882',
                mode_condition='owner+0x134==1 dispatches0x156820; game_state+0x30 must select actor index'+str(g['actor_table_index'])+'; episode loop0..2 includes'+str(g['episode_index_zero_based']),
                style_indices=[style], font=family, conditional=True, initial_control_disable_flag=0,
                unknown_later_writers=True, runtime_verified=False)
            if role == 'title':
                route.update(selection='0x159920 selects first record with +0x1C==0; title is its +8',
                    factory_call='0x15999e', style='STYLE_LEVEL_NAME', render_call='0x159549',
                    control_meaning='Literal backslash+n is interpreted as a newline on the initial enabled key-factory route.')
            else:
                route.update(selection='0x15A950 iterates list and retains the last qualifying record(+0x1C==0) key. For this description to be returned, that record must have +0x0C==0; +0x0C!=0 instead returns lock+0x30 in mode1.',
                    vtable='0x2e99a0', vtable_slot='0x24', getter='0x15a950', key_read='0x15a991',
                    screen_join='Selected list object must reach screen subtitle dispatch0x14F7BC..0x14F7C7; virtual+0x24 returns EAX key to0x140B50, whose style3 is pushed at0x140B92.',
                    style='STYLE_SUBTITLE', factory='0x137fd0',
                    record_flag_writer='0x15688A calls0x15F600; returnedAL stored to copied+0x0C at0x156892. No unlocked gameplay state is asserted.')
            routes.append(route)
            entries.append(dict(id=identity, wording_id=draft['draft_id']+':'+identity,
                draft_path=DRAFT,draft_sha256=hashes[DRAFT],draft_text=e['draft_text'],
                text_sha256=sha(e['draft_text'].encode()),source_line_sha256=sha(source_raw),source_record=source,
                supersedes_unapproved_wording_id=e['supersedes_unapproved_wording_id'],
                references=[route],required_font_families=[family],font_demand_scope='exact_conditional_static_consumer',
                controls=[dict(token=m.group(),offset=m.start(),interpretation='newline_command_not_U000A')for m in PREV.TOKENS.finditer(e['draft_text'])],
                rendered_glyph_repertoire=rep(PREV.TOKENS.sub('',e['draft_text'])),raw_repertoire=rep(e['draft_text']),
                human_approved=False,runtime_verified=False,selected_for_iso_by_this_audit=False))
    assert len(entries) == 372 and entries[:318] == old['entries']
    rows = {e['id']:e for e in entries}
    assert set(rows) == {e['id']for e in cat['records']}
    for r in cat['records']:
        e = rows[r['id']]
        assert (e['draft_text'],e['draft_path'],e['draft_sha256'],e['source_line_sha256'],e['wording_id']) == (
            r['draft_text'],r['draft_path'],r['draft_sha256'],r['source_line_sha256'],r['wording_id'])
        read(r['draft_path'],r['draft_sha256'])
        read(r['independent_review_report'],r['independent_review_sha256'])
    known = [e for e in entries if e['required_font_families']]
    assert len(known) == 359
    per_font, capacity = {}, {}
    for family, f in old['per_font_requirements'].items():
        selected = [e for e in known if family in e['required_font_families']]
        chars = set(''.join(e['rendered_glyph_repertoire']['characters']for e in selected))
        supply = codes(read(f['current_asset']['path'],f['current_asset']['sha256']))
        missing = chars-supply
        per_font[family] = dict(record_count=len(selected),wording_ids=[e['wording_id']for e in selected],
            demand=rep(chars),current_asset=f['current_asset'],missing_from_current=rep(missing),
            added_demand_since009=rep(chars-set(f['demand']['characters'])))
        c = old['capacity_profiles'][family]
        if c['append_capacity'] is None:
            capacity[family] = copy.deepcopy(c)
        else:
            capacity[family] = dict(append_capacity=c['append_capacity'],current_used_append_cells=c['current_used_append_cells'],
                current_free_append_cells=c['current_free_append_cells'],missing_proven372_scope_codepoints=len(missing),
                free_after_proven_missing_addition=c['current_free_append_cells']-len(missing),
                geometric_cell_shortfall=max(0,len(missing)-c['current_free_append_cells']),unresolved13_not_allocated=True,
                actual_font_changed=False,geometric_only=True)
    bio_raw = read(BIO)
    bio_supply = codes(bio_raw)
    simple_original = read('extracted/jam/global_en/fe_font_simple.abc')
    simple002 = read(per_font['FONT_SIMPLE']['current_asset']['path'])
    assert bio_raw[:20] == simple002[:20]  # same format/metrics/dimensions; code bounds differ
    original_count = struct.unpack_from('<I',simple_original,24)[0]
    bio_count = struct.unpack_from('<I',bio_raw,24)[0]
    bio_used = bio_count-original_count
    simple_demand = set(per_font['FONT_SIMPLE']['demand']['characters'])
    bio_missing = simple_demand-bio_supply
    bio_comparison = dict(path=BIO,sha256=hashes[BIO],scope='Separate standalone candidate supply only; never treated as integrated or approved.',
        demand_records=per_font['FONT_SIMPLE']['record_count'],demand=rep(simple_demand),explicit_codepoints=rep(bio_supply),
        missing=rep(bio_missing),append_capacity=675,used_append_cells=bio_used,free_append_cells=675-bio_used,
        free_after_missing_addition=675-bio_used-len(bio_missing),geometric_only=True,integrated=False,
        biography_text_not_part_of_audit_demand=True)
    option = next(o for o in expansion['proposed_options']if o['label']=='preferred_next_static_candidate')
    assert (option['width'],option['height'],option['appended_capacity'],option['source_v_scale']) == (512,2048,756,'512/2048')
    assert expansion['observed_source_usage']['maximum_width'] == expansion['observed_source_usage']['maximum_height'] == 1024
    ornate_needed = capacity['FONT_ORNATE']['current_used_append_cells']+per_font['FONT_ORNATE']['missing_from_current']['count']
    planned = dict(source_report=EXPANSION,source_sha256=hashes[EXPANSION],status='PROVISIONAL_GEOMETRY_NOT_RUNTIME_APPROVED',
        width=512,height=2048,append_capacity=756,required_append_cells_including_retained_candidate002=ornate_needed,
        free_after_proven372_demand=756-ornate_needed,source_v_scale='512/2048 = 1/4',
        bc3_payload_bytes=option['bc3_payload_bytes'],largest_observed_source_dimension=1024,
        runtime_peak_budget=None,allocation_success='UNKNOWN',gpu_acceptance='UNKNOWN',built_by_this_audit=False,
        limits=expansion['limits'])
    unresolved = copy.deepcopy(old['unresolved'])
    unresolved['standalone_biography_simple_membership_only'] = dict(
        raw_absent=rep(set(unresolved['raw_repertoire']['characters'])-bio_supply),
        hypothetical_prose_absent=rep(set(unresolved['hypothetical_command_excluded_prose_repertoire']['characters'])-bio_supply),
        not_a_font_assignment=True)
    result = dict(schema_version=1,audit_id='ui_font_requirements_010',unique_draft_count=372,
        known_consumer_draft_count=359,unresolved_consumer_draft_count=13,baseline_primary_records=1115,
        excluded_biography_logical_units=True,excluded_lam_instruction_new6=True,excluded_combo_alternative=True,
        human_approval_count=0,runtime_verified=False,font_changed=False,iso_changed=False,game_operation_pass=False,
        current_font_draft_count=170,selected_by_existing_development_catalog=63,
        catalog_path=CAT,catalog_sha256=hashes[CAT],catalog_bindings=cat['records'],
        previous_audit=OLD,previous_audit_sha256=hashes[OLD],supersession=old['supersession'],
        miniseries_supersession=draft['explicit_supersession_for_future_draft_catalog'],
        entries=entries,per_font_requirements=per_font,capacity_profiles=capacity,
        standalone_biography_SIMPLE_comparison=bio_comparison,provisional_ORNATE_geometry=planned,
        rendered_union=rep(''.join(e['rendered_glyph_repertoire']['characters']for e in known)),
        rendered_union_scope='proven359 only; unresolved13 do not have an allocated family or interpreted control contract',
        raw_union=rep(''.join(e['draft_text']for e in entries)),
        current_missing_union=rep(''.join(f['missing_from_current']['characters']for f in per_font.values())),
        unresolved=unresolved,bounded_unresolved_follow_on=follow_on,new_routes=routes,new_instruction_evidence=evidence,
        vtable_evidence=data('level_list_vtable_through_getter',0x2e99a0,0x28),
        instruction_anchors=[dict(va=hex(v),bytes_hex=h)for v,h in anchors.items()],
        new_style_evidence={s:old['new_consumed_style_definitions'][s]for s in ['3','14']},
        decoder=dict(name='capstone',version=capstone.__version__,arch='x86',mode=32),
        limits=old['limits']+[
            'Scope010 supersedes the009 count only: current372,359 known conditional-family records and13 unresolved. All318 previous row meanings remain unchanged.',
            'Miniseries descriptions are conditional on the getter returning this record: +0x1C=0 and +0x0C=0; nonzero flag selects lock text. Last qualifying getter record and first qualifying title record can differ if state is malformed or multiply selected.',
            'Old miniseries draft001 wording is explicitly superseded by002 and is not unioned into demand. All54 source lines and current draft rows are exact catalog009 joins.',
            'The bounded enum investigation did not close dynamic type/serializer/value-domain joins. All13 remain unknown and the three difficulty prefixes retain unresolved control interpretation.',
            'Standalone biography SIMPLE supply has matching code membership only in this comparison. No integration, runtime, visual adoption or new biography demand is implied.',
            'Current ORNATE geometric overflow is a real limit of the unchanged appendix. Proposed512x2048 capacity is conditional analysis, not a built font, supported GPU dimension or known available memory.',
            'No instructions6, combo alternative, biographies, shorter prose, font changes, product changes or UI/process actions are included.',
        ],source_hashes=dict(sorted(hashes.items())),source_disc_slices=[object_identity],
        preservation=dict(all_tracked_inputs_rechecked=True,prior318_entries_unchanged=True,write_targets=[OUT,DOC],prior_reports_replaced=False))
    recheck(result)
    return result


def recheck(r):
    for p,h in r['source_hashes'].items():
        assert sha((ROOT/p).read_bytes()) == h,p
    for e in r['source_disc_slices']:
        with (ROOT/e['path']).open('rb') as f:
            f.seek(e['offset'])
            raw=f.read(e['size_bytes'])
        assert sha(raw)==e['sha256']


def markdown(r):
    u=r['rendered_union']; lines=['# UI font requirements010: current372','',
        'Current catalog009:318 prior candidates plus54 miniseries title/description drafts002. Biographies, new6 LAM instructions and the combo alternative are excluded. All wording is unapproved.','',
        f'- **359** have proven conditional font families; **13** remain unresolved.',
        f'- Proven rendered union: **{u["count"]} codepoints / {u["hangul_count"]} Hangul**.',
        f'- Missing union against unchanged expanded170 candidate002: **{r["current_missing_union"]["count"]}**.','',
        '## Actual family demand','']
    for name,f in r['per_font_requirements'].items():
        d,m=f['demand'],f['missing_from_current'];lines += [f'- {name}: {f["record_count"]} records, {d["count"]} codepoints/{d["hangul_count"]} Hangul; missing **{m["count"]}**.', '  Missing: '+(m['characters']or'(none)')]
        c=r['capacity_profiles'][name]
        if c['append_capacity'] is not None:
            lines += [f'  Appendix {c["current_used_append_cells"]}/{c["append_capacity"]} used; {c["current_free_append_cells"]} free. After missing additions: {c["free_after_proven_missing_addition"]}; shortfall **{c["geometric_cell_shortfall"]}**.']
    bio=r['standalone_biography_SIMPLE_comparison'];plan=r['provisional_ORNATE_geometry']
    lines += ['', '## Separate supply and provisional capacity','',
        f'- Standalone biography SIMPLE leaves **{bio["missing"]["count"]} missing** for current372 SIMPLE demand. {bio["used_append_cells"]}/675 cells used, {bio["free_append_cells"]} free; adding these gaps would leave {bio["free_after_missing_addition"]}. It is not integrated.',
        '  Missing: '+bio['missing']['characters'],
        f'- ORNATE512×2048 proposal:756 appendix cells; current372 demand plus retained candidate002 uses {plan["required_append_cells_including_retained_candidate002"]}, leaving {plan["free_after_proven372_demand"]}. SourceV/4 preserves exact source endpoint sampling in the separate analysis. No original texture exceeded1024; allocation, GPU acceptance and peak budget remain unknown.', '',
        '## Exact miniseries routes','',
        '- Mode1 calls0x156820, indexes0x35F520+60*(3*actor+episode), copies15 dwords, and appends each of three episodes as list-node payload+8. All27 exact source records and title/description pointers are joined.',
        '- Title+8 reaches0x15999E with style14/ORNATE. Original literal backslash+n is interpreted by the initial enabled key factory; the27 source tokens remain unchanged in drafts.',
        '- Constructor vtable0x2E99A0 has slot+0x24=0x15A950. Its last qualifying selection record(+0x1C=0) returns description+0x2C only with flag+0x0C=0; otherwise mode1 returns lock+0x30. The screen selected-object getter result flows to0x140B50, style3/SIMPLE.',
        '- Actual screen entry, accepted actor state, single-selection invariant, map/font residency and later writers remain conditional.', '',
        '## Bounded remaining13 investigation','',
        '- Exact objects.txt enum declarations and TOGGLE game/global property bindings were inspected alongside the generic32-byte value serializer→key-factory path. The dynamic type/serializer/value-domain joins remain open; enum labels are not promoted into actual font demand.',
        '- PLAY remains distinct from PLAY_FILM. Negative exact-literal/FES searches do not establish unused text. The three difficulty<0.8> prefixes still have unresolved control state.',
        '- Remaining: '+', '.join(r['unresolved']['ids']), '',
        '## Reproduce','',
        '- `python -B workspace/scripts/analyze_ui_font_requirements_010.py --check` recomputes009, constructs010 and compares published010 bytes without writing.',
        '- `python -B tests/test_ui_font_requirements_010.py` runs focused tests. `--write` only creates missing010 outputs and refuses overwrite.',
        f'- {len(r["source_hashes"])} files plus the pinned objects.txt disc slice are rechecked. No fullISO rehash is claimed here.', '', '## Limits','']
    lines += ['- '+s for s in r['limits'][-7:]]
    return '\n'.join(lines)+'\n'


def encoded(r):
    return [(json.dumps(r,ensure_ascii=False,indent=2)+'\n').encode(),markdown(r).encode()]


def main():
    if not __debug__:raise RuntimeError('Assertions required; no -O.')
    ap=argparse.ArgumentParser(description=__doc__);g=ap.add_mutually_exclusive_group()
    g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true');a=ap.parse_args()
    paths=[ROOT/OUT,ROOT/DOC]
    if a.write and any(p.exists()for p in paths):raise FileExistsError('Existing reports are immutable.')
    r=audit();raws=encoded(r)
    if a.write:
        for p,raw in zip(paths,raws):
            with p.open('xb')as f:f.write(raw)
    if a.check or any(p.exists()for p in paths):
        for p,raw in zip(paths,raws):assert p.read_bytes()==raw,p
    recheck(r)
    print(json.dumps(dict(records=372,known=359,unresolved=13,rendered_codepoints=r['rendered_union']['count'],hangul=r['rendered_union']['hangul_count'],
        missing_union=r['current_missing_union']['count'],per_font={k:dict(records=v['record_count'],glyphs=v['demand']['count'],missing=v['missing_from_current']['count'])for k,v in r['per_font_requirements'].items()},
        biography_SIMPLE_missing=r['standalone_biography_SIMPLE_comparison']['missing']['count'],ORNATE_shortfall=r['capacity_profiles']['FONT_ORNATE']['geometric_cell_shortfall'],
        json_sha256=sha(raws[0]),markdown_sha256=sha(raws[1]),tracked_files=len(r['source_hashes'])),indent=2))


if __name__=='__main__':main()
