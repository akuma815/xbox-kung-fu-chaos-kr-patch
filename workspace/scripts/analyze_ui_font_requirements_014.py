"""Frozen current668 source-route and actual-font audit. File-only, fail-closed.

Only new audit outputs may be written, once. No prose, font, canonical, game,
old-report, process, emulator or UI writes. A numeric total is never a route proof.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import importlib.util
import json
import re
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = 'workspace/scripts/analyze_ui_font_requirements_014.py'
TEST = 'tests/test_ui_font_requirements_014.py'
PINFILE = 'workspace/scripts/ui_font_requirements_014_pins.json'
OUT = 'work/analysis/ui_font_requirements_014.json'
DOC = 'docs/ui_font_requirements_014.md'
OLD = 'work/analysis/ui_font_requirements_013.json'
CAT = 'workspace/text/reports/draft_worklist_013.json'
HELPER = 'workspace/scripts/draft_checkpoint_005.py'
SHORT = 'work/analysis/short_ui_consumers_001/report.json'
SIMPLEMAN = 'work/simple_expanded_candidate_003/assets/manifest.json'
ORNMAN = 'work/ornate_expanded_candidate_003/assets/manifest.json'
SIMPLE_REVIEW = 'work/simple_expanded_candidate_003_independent_verify/verification_report.json'
ERRATUM = 'work/combat_training_context_erratum_001/erratum.json'
NC = 'work/epilogue_reward_context_001/consumer_trace/nc_success_font_reference.json'
NC_JOIN = 'work/epilogue_reward_context_001/consumer_trace/nc_success_unlock_registration_adjunct.json'
sys.path.insert(0, str(ROOT / 'workspace/scripts'))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def rep(chars):
    chars = ''.join(sorted(set(chars)))
    return dict(characters=chars, codepoints=[f'U+{ord(c):04X}' for c in chars],
                count=len(chars), hangul_count=sum('\uac00' <= c <= '\ud7a3' for c in chars))


def controlled(text):
    """Only the proven shared initial control grammar, never applied to unknowns."""
    prefix = re.match(r'^<0\.[789]>', text)
    multiplier = float(prefix.group()[1:-1]) if prefix else 1.0
    body = text[prefix.end():] if prefix else text
    assert not re.search(r'[<>{}\r\n]', body), 'Unproved control grammar'
    controls = re.findall(r'\\.', body)
    assert all(t in ['\\n'] + ['\\' + c for c in 'hfarsjtgbx'] for t in controls)
    assert body.count('\\') == len(controls)
    return body, multiplier, ([prefix.group()] if prefix else []) + controls


def styles_for(entry):
    result = set()
    for r in entry.get('references', []):
        for i in r.get('style_indices', []):
            result.add(i)
        for key in ['style_index', 'initial_style', 'pause_style']:
            if key in r:
                result.add(r[key])
    return sorted(result)


def recheck(result):
    for p, digest in result['source_hashes'].items():
        assert sha((ROOT / p).read_bytes()) == digest, ('Input changed', p)
    for s in result['source_disc_slices']:
        with (ROOT / s['path']).open('rb') as f:
            f.seek(s['offset'])
            assert sha(f.read(s['size_bytes'])) == s['sha256'], s


def build():
    hashes = {}
    def read(path, expected=None):
        raw = (ROOT / path).read_bytes()
        digest = sha(raw)
        assert expected is None or digest == expected, (path, digest, expected)
        assert path not in hashes or hashes[path] == digest
        hashes[path] = digest
        return raw
    def load(path, expected=None):
        return json.loads(read(path, expected))
    pins = load(PINFILE)
    assert pins['frozen_catalog_records'] == 668 and pins['publication_gate'] == 'catalog013_frozen'
    for p, h in pins['pins'].items():
        read(p, h)
    read(SCRIPT); read(TEST)
    prev = module('font_audit013_for014', 'workspace/scripts/analyze_ui_font_requirements_013.py')
    old = load(OLD)
    assert prev.encoded(prev.build())[0] == read(OLD), 'Inherited audit no longer reproduces'
    for p, h in old['source_hashes'].items():
        read(p, h)
    cat = load(CAT)
    helper = module('checkpoint005_for014', HELPER)
    inputs = helper.PackageInputs(ROOT)
    src = load('workspace/text/source/global_en_strings.json', cat['source_baseline_sha256'])
    current = helper.load_current_005(inputs, cat, {}, src['records'], cat['source_baseline_sha256'])
    for p, h in inputs.hashes.items():
        read(p, h)
    for p, h in inputs.external_hashes.items():
        read(p, h)
    assert list(current.values()) == cat['records']
    assert len(current) == cat['authored_unique_primary_records'] == cat['independent_reviewed_primary_records'] == 668
    assert cat['human_approved_records'] == 0
    old_catalog = {r['id']: r for r in old['catalog_bindings']}
    assert all(current[id] == r for id, r in old_catalog.items())
    assert len(old_catalog) == 573 and cat['previous_catalog_sha256'] == old['catalog_sha256']

    # Rebuild the independently researched short-label source chain, including
    # enum serializers, exact descriptor memberships and initial prefix parsing.
    sys.path.insert(0, str(ROOT / 'work/analysis/short_ui_consumers_001'))
    sm = module('short_ui_for014', 'work/analysis/short_ui_consumers_001/build_report.py')
    short = load(SHORT)
    assert sm.encode(sm.build()) == read(SHORT)
    for p, h in short['source_hashes'].items():
        read(p, h)
    short_by = {e['id']: e for e in short['rows']}
    nc_success=load(NC)
    nc_registration=load(NC_JOIN)
    for report,script in [(NC,'generate_nc_success_font_reference.py'),
                          (NC_JOIN,'generate_nc_success_unlock_registration_adjunct.py')]:
        producer=module(script[:-3], 'work/epilogue_reward_context_001/consumer_trace/'+script)
        assert (json.dumps(producer.build(),indent=2)+'\n').encode()==read(report)
    for path,binding in nc_success['sources'].items():
        read(path,binding['sha256'])
    fes=nc_registration['source_fes']
    assert read(fes['path'],fes['sha256']).hex()==fes['raw_hex']
    assert nc_registration['list_model_pass']

    packs = {}
    for name, binding in pins['packages'].items():
        context = load(binding['context'])
        draft = load(binding['draft'])
        review = load(binding['review'])
        assert context['draft_sha256'] == hashes[binding['draft']]
        for p, h in context['input_sha256'].items():
            # Historical administrative identities remain explicitly historical
            # in package002; only this authoritative live-input map is rehashed.
            read(p, h)
        packs[name] = context
        assert len(context['entries']) == binding['records']
    combat, train, panel = (packs[k] for k in ['combat', 'training', 'character'])
    tc = train['corrected_source_context']
    pc = panel['exact_source_context']
    assert train['exact_source_erratum'] == load(ERRATUM)
    assert train['required_context_correction']['applied']
    assert pc == load(panel['source_context_binding']['path'], panel['source_context_binding']['sha256'])
    for x in tc['inherited_evidence']:
        read(x['report'], x['sha256'])
    inst = load('work/analysis/instruction_text_consumer_002.json')
    icon_report = load('work/analysis/instruction_text_consumer_001.json')

    # Re-read exact executable source bytes and independently map VA to file.
    xbe = read('extracted/disc/default.xbe', pc['xbe']['source_sha256'])
    u32 = lambda p: struct.unpack_from('<I', xbe, p)[0]
    sections = [struct.unpack_from('<9I', xbe, u32(0x120)-u32(0x104)+i*56)
                for i in range(u32(0x11c))]
    def off(va, n=1):
        matches = [s for s in sections if s[1] <= va and va+n <= s[1]+s[4]]
        assert len(matches) == 1, (hex(va), n)
        return matches[0][3] + va-matches[0][1]
    def cstring(va):
        pos = off(va)
        return xbe[pos:xbe.index(b'\0', pos)].decode('ascii')
    verified_ranges = []
    import capstone
    decoder = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    def validate_xbe_tree(obj, path):
        if isinstance(obj, list):
            for i, item in enumerate(obj):
                validate_xbe_tree(item, f'{path}/{i}')
        elif isinstance(obj, dict):
            h = obj.get('raw_hex', obj.get('bytes_hex'))
            if 'file_offset' in obj and h is not None:
                raw = bytes.fromhex(h)
                p = obj['file_offset']
                assert xbe[p:p+len(raw)] == raw, path
                if 'sha256' in obj:
                    assert sha(raw) == obj['sha256'], path
                va = obj.get('va_start', obj.get('va'))
                if va is not None:
                    va = int(va, 0) if isinstance(va, str) else va
                    assert off(va, len(raw)) == p
                if 'instructions' in obj:
                    assert b''.join(bytes.fromhex(i.get('bytes_hex', i.get('raw_hex'))) for i in obj['instructions']) == raw
                    if va is not None:
                        ds = list(decoder.disasm(raw, va))
                        assert b''.join(d.bytes for d in ds) == raw
                        assert len(ds) == len(obj['instructions'])
                verified_ranges.append(dict(path=path, file_offset=p, size_bytes=len(raw), sha256=sha(raw)))
            for k, v in obj.items():
                if k != 'instructions':
                    validate_xbe_tree(v, path + '/' + k)
    for key in ['pointer_tables', 'bounded_disassembly', 'subtitle_exact_refs', 'nc_training_units']:
        validate_xbe_tree(tc[key], 'training/' + key)
    validate_xbe_tree(pc['xbe'], 'character/xbe')
    validate_xbe_tree(inst['bounded_disassembly'], 'instruction/bounded')
    validate_xbe_tree(combat['combat_pointer_table'], 'combat/table')
    for key in ['entries','evidence','vtable','level_dispatch_table']:
        validate_xbe_tree(nc_success[key], 'nc_success/'+key)
    for key in ['evidence','unlock_tag','vtable']:
        validate_xbe_tree(nc_registration[key], 'nc_registration/'+key)
    for va,h in nc_registration['anchors'].items():
        raw=bytes.fromhex(h);p=off(int(va,0),len(raw))
        assert xbe[p:p+len(raw)]==raw
    nc_by={e['key']:e for e in nc_success['entries']}
    assert len(nc_by)==4
    for e in nc_success['entries']:
        va=0x35e228+20*e['reward_index']
        assert int(e['record']['va'],0)==va
        assert int(e['subtitle_pointer']['va'],0)==va+16
        assert cstring(u32(off(va+16,4)))==e['key']
        assert e['route']['font']=='FONT_SIMPLE' and e['route']['style_index']==3 and e['route']['scale']==.8
    assert u32(off(0x2ec428+0x24,4))==0x145fc0
    for r in tc['inherited_xbe_ranges_revalidated']:
        p = off(int(r['va_start'], 0), r['byte_size'])
        assert sha(xbe[p:p+r['byte_size']]) == r['sha256']
    for rows in tc['pointer_tables'].values():
        for row in rows:
            target = u32(row['file_offset'])
            if row.get('target'):
                assert target == int(row['target']['va'], 0)
                assert cstring(target) == row['target']['text']
    for r in tc['subtitle_consumers']:
        va = int(r['key_load_va'], 0)
        p = off(va, 5)
        assert xbe[p] == 0xbe and cstring(u32(p+1)) == r['key']  # mov esi,key
        call = int(r['receiver_call_va'], 0)
        p = off(call, 5)
        assert xbe[p] == 0xe8
        assert call+5+struct.unpack_from('<i', xbe, p+1)[0] == int(r['receiver'], 0)

    # Source keys enter route sets through indexed tables or exact calls only.
    new_routes = {}
    def route(id, role, styles, evidence, family='FONT_SIMPLE', **kw):
        assert id not in new_routes, ('Multiple unexpected new route classes', id)
        new_routes[id] = dict(role=role, styles=styles, family=family,
                              exact_source_joins=evidence, **kw)
    for e in combat['entries']:
        key = e['source_record']['key']
        rounds = [r for r in inst['round_source_records'] if r['id'] == e['id']]
        joins = [r for r in combat['combat_pointer_table'] if r.get('target', {}).get('text') == key]
        assert bool(rounds) != bool(joins), key
        route(e['id'], 'round_label' if rounds else 'combat_rule', [25, 26] if rounds else [24, 26], rounds or joins)
    training_counts = {}
    for e in train['entries']:
        key = e['source_record']['key']
        joins = []
        for stage in ['initial', 'fail', 'win']:
            for row in tc['pointer_tables'][stage]:
                if row.get('target', {}).get('text') == key:
                    joins.append(dict(stage=stage, pointer=copy.deepcopy(row)))
        subtitles = [r for r in tc['subtitle_consumers'] if r['key'] == key]
        nc = [dict(role=role, node=copy.deepcopy(u['source_node']), unit_ref=u['unit_ref'])
              for u in train['complete_nc_nodes'] for role in ['description', 'lock', 'unlock_success']
              if u['roles'][role] == key]
        assert sum(bool(x) for x in [joins, subtitles, nc]) == 1, key
        if joins:
            role = 'training_instruction'
            route(e['id'], role, [23, 26] if any(j['stage']=='fail' for j in joins) else [23], joins)
        elif subtitles:
            role = 'training_HUD_subtitle'
            route(e['id'], role, [4], subtitles + tc['subtitle_exact_refs'][key])
        elif nc[0]['role'] != 'unlock_success':
            role = 'NC_description_or_lock'
            for n in nc:
                field = n['node']['specialized_fields'][n['role']]
                assert cstring(u32(field['file_offset'])) == key
            route(e['id'], role, [3], nc)
        else:
            role = 'NC_unlock_success_subtitle'
            assert key in nc_by
            route(e['id'], role, [3], nc+[copy.deepcopy(nc_by[key])],
                  registration_evidence=NC_JOIN,
                  operative_screen_branch=nc_registration['actual_branch'],
                  original_reference_callsite_is_generic_not_used_UNLOCK_branch=True,
                  conditions=nc_success['unresolved']+nc_registration['conditions'])
        training_counts[role] = training_counts.get(role, 0) + 1
    assert training_counts == dict(NC_description_or_lock=8, training_instruction=33,
        training_HUD_subtitle=13, NC_unlock_success_subtitle=4)
    labels = pc['xbe']['label_table']
    for i, key in enumerate(labels['keys']):
        assert cstring(u32(labels['file_offset']+4*i)) == key
        route('global_en:' + key, 'character_panel_label', [34], [labels], family='FONT_ORNATE')
    for row in pc['xbe']['actor_table']['rows']:
        for col, key in enumerate(row['keys']):
            assert cstring(u32(row['file_offset']+4*col)) == key
            if col:
                route('global_en:' + key, 'character_panel_detail', [36], [row], family='FONT_ORNATE')
    assert set(new_routes) == set(current)-set(old_catalog) and len(new_routes) == 95

    # Preserve old evidence verbatim except exactly the12 formerly unknown joins.
    inf = read(src['source_path'], src['source_sha256'])
    source_by = {r['id']: r for r in src['records']}
    prior_by = {e['id']: e for e in old['entries']}
    entries = []
    changed = []
    for id, r in current.items():
        source = source_by[id]
        raw = inf[source['line_offset']:source['line_offset']+source['line_size']]
        assert raw.hex() == source['raw_line_hex'] and sha(raw) == r['source_line_sha256']
        assert sha(r['draft_text'].encode()) == r['draft_text_utf8_sha256']
        if id in prior_by:
            e = copy.deepcopy(prior_by[id])
            assert e['draft_text'] == r['draft_text'] and e['wording_id'] == r['wording_id']
            if id in short_by and short_by[id]['font_families']:
                c = short_by[id]
                assert e['required_font_families'] == [] and c['source_line'] == source
                assert c['draft_text'] == r['draft_text'] and c['wording_id'] == r['wording_id']
                e.update(required_font_families=['FONT_ORNATE'], font_demand_scope='conditional_enum_toggle_initial_route',
                    references=[dict(consumer_report=SHORT, consumer_sha256=hashes[SHORT],
                        exact_source_join=copy.deepcopy(c), font='FONT_ORNATE', style_indices=[11,13],
                        initial_control_disable_flag=0, conditional=True, later_writers_exhausted=False)],
                    initial_control_disable_flag=0, rendered_glyph_repertoire=rep(c['rendered_initial_text']),
                    controls=[dict(token=c['initial_scale_prefix'],offset=0,
                        interpretation='proven_initial_prefix_consumption_flag0',multiplier=c['initial_scale_multiplier'])]
                        if c['initial_scale_prefix'] else [],
                    unresolved=copy.deepcopy(c['conditions']))
                changed.append(id)
        else:
            c = new_routes[id]
            context_binding = next(b for b in pins['packages'].values()
                                   if any(x['id'] == id for x in packs[b['name']]['entries']))
            ctx_entry = next(x for x in packs[context_binding['name']]['entries'] if x['id'] == id)
            assert ctx_entry['source_record'] == source and ctx_entry['exact_authored_text'] == r['draft_text']
            assert r['draft_path'] == context_binding['draft'] and r['context_path'] == context_binding['context']
            assert r['independent_review_report'] == context_binding['review']
            e = dict(id=id, wording_id=r['wording_id'], draft_path=r['draft_path'], draft_sha256=r['draft_sha256'],
                draft_text=r['draft_text'], text_sha256=r['draft_text_utf8_sha256'], source_line_sha256=r['source_line_sha256'],
                source_record=copy.deepcopy(source), required_font_families=[c['family']] if c['family'] else [],
                font_demand_scope='exact_conditional_new_consumer' if c['family'] else 'unresolved_no_allocation',
                references=[dict(source_context=r['context_path'], source_context_sha256=r['context_sha256'],
                    font=c['family'], style_indices=c['styles'], exact_source_join=c,
                    initial_control_disable_flag=0 if c['family'] else None,
                    conditional=True, later_writers_exhausted=False)],
                raw_repertoire=rep(r['draft_text']), initial_control_disable_flag=0 if c['family'] else None,
                independent_review_report=r['independent_review_report'], independent_review_sha256=r['independent_review_sha256'],
                human_approved=False, runtime_verified=False, selected_for_iso_by_this_audit=False)
            if c['family']:
                body, multiplier, controls = controlled(r['draft_text'])
                e.update(controls=controls, rendered_glyph_repertoire=rep(re.sub(r'\\.', '', body)))
            else:
                e.update(controls=None, rendered_glyph_repertoire=None, unresolved_reason=c['unresolved_reason'])
        entries.append(e)
    assert len(changed) == 12
    known = [e for e in entries if e['required_font_families']]
    unknown = [e for e in entries if not e['required_font_families']]
    assert len(known) == 667 and len(unknown) == 1
    # Re-derive every known record's rendered ordinary-glyph demand. Nothing is
    # stripped from unknown consumers, and commands never become atlas cells.
    for e in known:
        body, _, _ = controlled(e['draft_text'])
        assert set(re.sub(r'\\.', '', body)) == set(e['rendered_glyph_repertoire']['characters']), e['id']

    manifests = {'FONT_SIMPLE': load(SIMPLEMAN), 'FONT_ORNATE': load(ORNMAN)}
    supply_paths = {'FONT_SIMPLE': 'work/simple_expanded_candidate_003/assets/fe_font_simple.abc',
                    'FONT_ORNATE': 'work/ornate_expanded_candidate_003/assets/fe_font_ornate.abc'}
    simple_review = load(SIMPLE_REVIEW)
    assert simple_review['status'] == 'PASS_STATIC_ONLY' and simple_review['findings'] == []
    assert simple_review['runtime_verified'] is False and simple_review['human_design_approval'] is False
    # Payload names/hashes are exact, not a claim that a manifest's old demand
    # scope automatically covers this newer catalog.
    for family, manifest in manifests.items():
        base = Path(supply_paths[family]).parent
        for name, h in manifest['payload_hashes'].items():
            raw = read((base/name).as_posix(), h)
            assert len(raw) == manifest['payload_sizes'][name]
    supply_paths.update({f:p['current_candidate']['path'] for f,p in old['per_font_requirements'].items()
                         if f not in supply_paths})
    assets, glyphs, per_font = {}, {}, {}
    BASE = prev.BASE
    for f, path in supply_paths.items():
        header, g = BASE.abc_metrics(read(path))
        chars = {chr(c) for c in g}
        glyphs[f] = (header, g)
        assets[f] = dict(path=path, sha256=hashes[path], record_count=header[6], mapped_codepoints=len(chars),
                         header_height=header[1], actual_supply=rep(chars), integrated=False, runtime_verified=False)
        selected = [e for e in known if f in e['required_font_families']]
        demand = set(''.join(e['rendered_glyph_repertoire']['characters'] for e in selected))
        old_demand = set(old['per_font_requirements'][f]['demand']['characters'])
        if f in manifests:
            profile = manifests[f]['profile']
            cap = profile['capacity']
            used = profile.get('used_append_cells', profile.get('used_cells'))
        else:
            cap = old['per_font_requirements'][f]['capacity']['append_capacity']
            used = old['per_font_requirements'][f]['capacity']['retained_used_append_cells']
        missing = demand-chars
        per_font[f] = dict(primary_record_count=len(selected), wording_ids=[e['wording_id'] for e in selected],
            demand=rep(demand), current_candidate=assets[f], missing=rep(missing),
            added_since_audit013=rep(demand-old_demand), removed_since_audit013=rep(old_demand-demand),
            capacity=dict(append_capacity=cap, retained_used_append_cells=used, additions_needed=len(missing),
                current_record_count=header[6], records_if_all_missing_added=header[6]+len(missing),
                used_after_all_missing_added=None if cap is None else used+len(missing),
                free_after_all_missing_added=None if cap is None else cap-used-len(missing),
                geometric_shortfall=None if cap is None else max(0, used+len(missing)-cap),
                runtime_capacity_verified=False, fonts_changed=False))
    assert {f:p['primary_record_count'] for f,p in per_font.items()} == dict(FONT_SIMPLE=409, FONT_ORNATE=252, FONT_SYSTEM=6, FONT_NUMBER=0)
    bios = copy.deepcopy(old['biography_units'])
    bio = set(''.join(e['draft_prose'] for e in bios))
    simple = set(per_font['FONT_SIMPLE']['demand']['characters'])
    combined = simple|bio
    combined_missing = combined-set(assets['FONT_SIMPLE']['actual_supply']['characters'])
    combined_simple = dict(primary_record_count=409, biography_profiles=9, biography_logical_units=119,
        primary_demand=rep(simple), biography_demand=rep(bio), overlap=rep(simple&bio), deduplicated_union=rep(combined),
        prior573_plus_biographies=old['combined_SIMPLE']['deduplicated_union'],
        added_since_audit013_union=rep(combined-set(old['combined_SIMPLE']['deduplicated_union']['characters'])),
        actual_SIMPLE003_missing=rep(combined_missing), biography_missing=rep(bio-set(assets['FONT_SIMPLE']['actual_supply']['characters'])),
        current_candidate=assets['FONT_SIMPLE'], manifest_path=SIMPLEMAN, manifest_sha256=hashes[SIMPLEMAN],
        independent_review=SIMPLE_REVIEW, independent_review_sha256=hashes[SIMPLE_REVIEW],
        reviewed_scope='Fixed catalog012/audit013:335 primary SIMPLE records plus119 biography units,723 codepoints. Not668 coverage.',
        retained_used_append_cells=692, append_capacity=1600, additions_needed=len(combined_missing),
        current_record_count=917, records_if_all_missing_added=917+len(combined_missing),
        required_cells_if_all_added=692+len(combined_missing), free_after_all_added=1600-692-len(combined_missing),
        geometric_shortfall=max(0,692+len(combined_missing)-1600), runtime_capacity_verified=False, supply_changed=False)
    assert len(combined) == 744 and len(combined_missing) == 20
    assert per_font['FONT_ORNATE']['demand']['count'] == 341 and per_font['FONT_ORNATE']['missing']['count'] == 41
    all_missing = set().union(combined_missing, *(set(p['missing']['characters']) for p in per_font.values()))
    runtime_insertions = dict(source='instruction_text_consumer_002 mode0/mode3 decimal objects',
        family='FONT_SIMPLE', glyph_demand=rep('-0123456789'),
        incremental_over_primary_demand=rep(set('-0123456789')-simple),
        valid_runtime_numeric_domain_proven=False,
        limit='Signed32-to-decimal repertoire is bounded. Actual valid gameplay counter range and accepted combinations are not established.')
    assert runtime_insertions['incremental_over_primary_demand']['count'] == 0

    # Numeric style identities are source manager slots, NOT fontstyle.txt order.
    legacy_styles = load('work/analysis/ui_font_requirements_002.json')
    style_names = {int(i):n for i,n in legacy_styles['style_numeric_identities'].items()}
    style_names[39] = 'STYLE_UNLOCK_LARGE'
    style_names.update({v['style_index']:n for n,v in pc['font_styles']['en'].items()})
    styleraw = read('extracted/jam/global_en/fontstyle.txt')
    styles = {}
    for i, name in style_names.items():
        pattern = rb'CFontStyleTemplate\s+' + name.encode() + rb'\s*\{[^}]*\}'
        match = re.search(pattern, styleraw)
        assert match
        raw = match.group()
        def scalar(key):
            return float(re.search(key.encode()+rb'\s*\(\s*([\d.]+)', raw).group(1))
        styles[i] = dict(index=i, name=name,
            font=re.search(rb'Font\s*\(\s*FONT\s+(\w+)',raw).group(1).decode(),
            scale=scalar('FontScale'), line_spacing=scalar('LineSpacing'),
            source_path='extracted/jam/global_en/fontstyle.txt', byte_offset=match.start(),
            raw_hex=raw.hex(), sha256=sha(raw))
    icon_widths = {a['token'][1]: sorted({r['measured_advance_at_SIMPLE_height23'] for r in a['alternatives']})
                   for a in icon_report['action_icon_evidence']['actions']}
    icon_configs = {}
    for action in icon_report['action_icon_evidence']['actions']:
        for alternative in action['alternatives']:
            key=(alternative['table'],alternative['configuration_selector'])
            icon_configs.setdefault(key,{})[action['token']]=alternative['measured_advance_at_SIMPLE_height23']
    f32 = BASE.f32
    def metrics(text, style):
        body, mult, controls = controlled(text)
        h, g = glyphs[style['font']]
        scale = f32(f32(style['scale'])*f32(mult))
        spacing = f32(style['line_spacing'])
        rows = []
        for n, row in enumerate(body.split('\\n')):
            ordinary = re.sub(r'\\.', '', row)
            missing = {c for c in ordinary if ord(c) not in g}
            tokens = re.findall(r'\\.|[^\\]',row)
            low = high = 0
            icons = []
            ordinary_advance=0
            for tok in tokens:
                if tok.startswith('\\'):
                    assert style['font'] == 'FONT_SIMPLE', 'Unreviewed non-SIMPLE action metric'
                    widths = icon_widths[tok[1]]
                    low += min(widths); high += max(widths)
                    icons.append(dict(token=tok, possible_unscaled_advances=widths))
                elif ord(tok) in g:
                    low += g[ord(tok)]['measured_advance']; high += g[ord(tok)]['measured_advance']
                    ordinary_advance += g[ord(tok)]['measured_advance']
            coherent=[]
            if icons:
                for (table,selector),mapping in sorted(icon_configs.items()):
                    value=ordinary_advance+sum(mapping[icon['token']] for icon in icons)
                    coherent.append(dict(table=table,configuration_selector=selector,
                        width=None if missing else f32(value*scale)))
            measured=None if missing else ([min(x['width'] for x in coherent),max(x['width'] for x in coherent)]
                                           if coherent else [f32(low*scale),f32(high*scale)])
            rows.append(dict(row_1based=n+1, text=row, protected_blank_row=not row,
                missing=rep(missing), action_icons=icons,
                coherent_controller_configuration_widths=coherent,
                measured_width_range=measured))
        complete = all(not row['missing']['count'] for row in rows)
        height = float(h[1])
        for _ in rows[1:]:
            height = f32(height+h[1]*spacing)
        return dict(style_index=style['index'], family=style['font'], source_style_scale=style['scale'],
            prefix_multiplier=mult, effective_scale=scale, line_spacing=spacing, protected_controls=controls,
            source_font_header_height=h[1], rows=rows, authored_row_count=len(rows),
            action_icon_scope='Coherent table/selector alternatives from the bounded source mappings. Current controller and upstream configuration domain are not proven.',
            all_glyph_metrics_supplied=complete,
            max_width_range=[max(row['measured_width_range'][j] for row in rows) for j in [0,1]] if complete else None,
            nominal_height_if_all_required_glyphs_exist=f32(height*scale),
            actual_height=None if not complete else f32(height*scale),
            no_missing_glyph_substitution=True, actual_layout_or_runtime_pass=False)
    metrics_by = {}
    metric_records = []
    for e in known:
        profiles = []
        for i in styles_for(e):
            assert styles[i]['font'] in e['required_font_families']
            profiles.append(metrics(e['draft_text'], styles[i]))
        assert profiles, e['id']
        record = dict(id=e['id'], wording_id=e['wording_id'], profiles=profiles,
            caveat='Initial default style metrics only. Conditional family joins, unknown later overrides and composed-screen visibility are not a fit pass.')
        metric_records.append(record); metrics_by[e['id']] = record
    # Include the existing full-name objects without counting them as new drafts.
    panel_units = []
    for unit in panel['complete_actor_units']:
        six = []
        for i, key in enumerate(unit['consumption_order']):
            row = current['global_en:'+key]
            style = styles[34 if i%2 == 0 else 35 if i == 1 else 36]
            six.append(dict(id=row['id'], style_index=style['index'], metric=metrics(row['draft_text'], style)))
        panel_units.append(dict(unit_id=unit['unit_id'], objects=six,
            all_six_objects_have_metrics=all(o['metric']['all_glyph_metrics_supplied'] for o in six),
            source_placement='Six X offsets[7,-200,-32,-32,-32,-32],baseX=640*cursor.x+270,baseY=480*cursor.y-70,Y step18 with extra pair gap6.',
            complete_screen_fit_verified=False))
    # Do not convert independent widths into a fictitious accepted game state.
    composition = dict(combat_and_round_modes=copy.deepcopy(inst['mode_composition']),
        instruction_layout=copy.deepcopy(inst['layout']), training_contracts=copy.deepcopy(tc['consumer_contracts']),
        character_units=panel_units, character_consumer_findings=copy.deepcopy(pc['consumer_findings']),
        short_ui_acceptance_and_visibility=copy.deepcopy(short['remaining_state_questions']),
        all_composed_screens_verified=False, runtime_verified=False,
        limits=['Rounds label plus signed decimal has combined width W0+15+W1; initial styles25/24/23 differ from pause26.',
            'Mode0 and ordinary mode3 assemble H0+H2+H3+30. Mode3 closing takes only slots0/3 and must not be combined with a combat rule.',
            'Unaccepted level/combat cross-products remain synthetic, not observed states. Per-row widths cannot clear the assembled screen.',
            'Training initial/fail/win are alternative stages, not one vertical stack. Initial and result centers differ.',
            'HUD style4 uses0.9 and NC description/lock style3 uses0.8. Four exact NC unlock-success records independently join style3 at0.8 through the UNLOCK special-list branch.',
            'Character six-object anchors are not bounding boxes or a512px text limit. Locked/manager state can suppress creation.',
            'No automatic wrapping/shrink, visibility, overscan, jitter, alpha blend, neighboring controls or runtime residency is verified.'])
    composition['training_contracts']['nc_unlock_success']=dict(font='FONT_SIMPLE',style=3,scale=.8,line_spacing=1,
        exact_key_reference=NC,registration_reference=NC_JOIN,
        operative_screen_branch=nc_registration['actual_branch'],
        historical_unresolved_contract=copy.deepcopy(tc['consumer_contracts']['nc_unlock_success']),
        conditional=True,runtime_verified=False)
    profiles = [p for e in metric_records for p in e['profiles']]
    summary = dict(primary_records_modeled=len(metric_records), primary_style_profiles=len(profiles),
        complete_style_profiles=sum(p['all_glyph_metrics_supplied'] for p in profiles),
        incomplete_style_profiles=sum(not p['all_glyph_metrics_supplied'] for p in profiles),
        unresolved_records_with_null_metrics=len(unknown),
        complete_primary_records=sum(all(p['all_glyph_metrics_supplied'] for p in e['profiles']) for e in metric_records),
        incomplete_primary_records=sum(not all(p['all_glyph_metrics_supplied'] for p in e['profiles']) for e in metric_records),
        complete_profile_width_over640=[dict(id=e['id'], style=p['style_index'], width=p['max_width_range'][1])
            for e in metric_records for p in e['profiles'] if p['max_width_range'] and p['max_width_range'][1] > 640],
        complete_panel_units=sum(u['all_six_objects_have_metrics'] for u in panel_units),
        no_missing_glyph_substitution=True, whole_screen_fit_verified=False)
    unresolved = dict(ids=[e['id'] for e in unknown], raw_repertoire=rep(''.join(e['draft_text'] for e in unknown)),
        entries=[dict(id=e['id'], wording_id=e['wording_id'], draft_text=e['draft_text'],
            required_font_families=[], rendered_demand=None, actual_width=None,
            reason=e.get('unresolved_reason', 'No exact PLAY key producer; PLAY_FILM does not resolve this key.')) for e in unknown],
        allocation_made=False, prefix_or_control_parsing_assumed=False)
    slices = {}
    for source_slice in old['source_disc_slices']+short['source_disc_slices']:
        s=copy.deepcopy(source_slice)
        if 'image' in s:
            s['path']=s.pop('image')
        key=(s['path'],s['offset'],s['size_bytes'])
        assert key not in slices or slices[key]['sha256']==s['sha256']
        slices[key]=s
    result = dict(schema_version=1, audit_id='ui_font_requirements_014', unique_draft_count=668,
        known_consumer_draft_count=667, unresolved_consumer_draft_count=1,
        biography_profile_count=9, biography_logical_unit_count=119, biographies_outside_primary_denominator=True,
        human_approval_count=0, runtime_verified=False, font_changed=False, iso_changed=False,
        catalog_path=CAT, catalog_sha256=hashes[CAT], catalog_helper=HELPER, catalog_helper_sha256=hashes[HELPER],
        helper_rebuilt_all668_exactly=True, previous_audit=OLD, previous_audit_sha256=hashes[OLD],
        catalog_bindings=cat['records'], current_selection_accounting=cat['selection_accounting'],
        entries=entries, new95_route_evidence=new_routes, training_route_counts=training_counts,
        NC_success_exact_source_evidence=nc_success,NC_success_registration_evidence=nc_registration,
        resolved_previous_unknown12=changed, short_ui_evidence=short,
        source_range_rechecks=verified_ranges, style_evidence=styles,
        per_font_requirements=per_font, primary_raw_union=rep(''.join(e['draft_text'] for e in entries)),
        primary_rendered_union=rep(''.join(e['rendered_glyph_repertoire']['characters'] for e in known)),
        missing_union_across_families=rep(all_missing),
        missing_font_glyph_pairs=sum(p['missing']['count'] for p in per_font.values()),
        runtime_insertion_repertoire=runtime_insertions, combined_SIMPLE=combined_simple,
        biography_catalog=old['biography_catalog'], biography_catalog_sha256=old['biography_catalog_sha256'],
        biography_profiles=old['biography_profiles'], biography_units=bios,
        actual_metric_models=metric_records, metric_summary=summary, composed_screen_limits=composition,
        unresolved=unresolved, unresolved_entries=unknown,
        candidate_sampling=dict(convention='W*U,H*V, never(W-1)*U or(H-1)*V',
            SIMPLE003_review=SIMPLE_REVIEW, SIMPLE003_review_sha256=hashes[SIMPLE_REVIEW],
            inherited_SIMPLE003='All878 records retain U/metrics/code; V/2 preserves exact sampled coordinates at doubled height.',
            new_endpoint_denominator_is_not_sample_position=True, deep_atlas_gpu_acceptance_verified=False,
            whole_runtime_memory_and_residency_verified=False),
        source_hashes=dict(sorted(hashes.items())), source_disc_slices=list(slices.values()),
        preservation=dict(old573_catalog_records_unchanged=True, prior561_audit_entries_unchanged=True,
            exactly12_previous_unknown_entries_refined=True, biography119_unchanged=True,
            new_fonts_built=False, previous_reports_replaced=False, no_UI_or_process_operations=True),
        limits=[
            '668 is the current independently reviewed draft catalog, not a human-approved or integrated product.667 records have at least one static/conditional family join;PLAY remains unknown.119 biography units remain separate.',
            'Old573 wording/catalog dictionaries are exact. Exactly12 previously unresolved audit entries gain conditional ORNATE routes; old561 audit entries remain unchanged. New95 derive from exact tables/calls, not key spelling.',
            'SIMPLE003 was independently reviewed only for frozen573 plus biographies. Current409 primary SIMPLE records plus119 biography units require744 codepoints/710 Hangul and still miss20. All retained cells plus20 would be712/1600; this is geometry, not runtime capacity.',
            'ORNATE003 requires341 codepoints/328 Hangul across252 primary records and misses41. Retaining287 cells plus41 would be328/756. Fonts are not modified; partial coverage is not accepted.',
            'Controls are consumed only on proven shared paths. Difficulty0.8 prefixes, character18 prefixes0.9, mapped action icons, authored line breaks and terminal blank rows are retained. Unknown consumers have no inferred parsing or allocation.',
            'Actual rows with any missing required glyph have null widths; incomplete objects have null width and actual height. Available rows are not a composed-screen, texture, readability, design or runtime pass.',
            'Source type loading, descriptor identity, accepted enum values, state/lock flags, later writers and visibility remain conditional. PLAY_FILM is not a PLAY producer. Four NC successes join exact reward records92..95 plus an independently verified UNLOCK registration branch; no suffix heuristic or borrowed title style is used.',
            'Sampling uses W*U and H*V. Historical endpoint denominators are storage choices, not a different sampling rule.2048 texture acceptance, transient allocation, residency and peak GPU memory remain unverified.',
            'No translation, canonical catalog, fonts, game assets, ISO, old report, README, STATUS, UI, emulator, process, window, focus or input state is changed.'])
    assert [e for e in entries if e['id'] in prior_by and e['id'] not in changed] == [e for e in old['entries'] if e['id'] not in changed]
    recheck(result)
    return result


def markdown(r):
    s=r['combined_SIMPLE']; o=r['per_font_requirements']['FONT_ORNATE']; m=r['metric_summary']
    lines=['# Font requirements014: current668 plus separate biographies','',
        'Frozen catalog013 contains668 current drafts.667 have exact static/conditional family joins;PLAY remains unresolved.9 biographies/119 logical units are separate. No human approval, game integration or runtime verification is implied.','',
        '## Exact current supply','',
        f"- SIMPLE003:409 primary records plus119 biography units require{s['deduplicated_union']['count']} codepoints/{s['deduplicated_union']['hangul_count']} Hangul. Missing20: {s['actual_SIMPLE003_missing']['characters']}",
        '- Retaining692 SIMPLE append cells and adding the complete missing20 would require712/1600 cells, leaving888 geometric cells. No glyph was added.',
        f"- ORNATE003:252 primary records require{o['demand']['count']} codepoints/{o['demand']['hangul_count']} Hangul. Missing41: {o['missing']['characters']}",
        '- Retaining287 ORNATE cells and adding41 would require328/756 cells, leaving428 geometric cells.',
        f"- Across families: {r['missing_font_glyph_pairs']} missing font/glyph pairs and{r['missing_union_across_families']['count']} distinct codepoints. A glyph supplied by SIMPLE cannot fill an ORNATE slot.",
        '- SYSTEM remains6 records with no missing glyph. NUMBER has no primary record in this scope.',
        '- The signed-decimal rounds object requires -0123456789, already present in SIMPLE demand and supply. Valid gameplay value range is still conditional.','',
        '## Consumer joins','',
        '- Combat16: three rounds labels plus13 combat rules. Initial styles25/24 and pause26 are separate; level instructions retain style23.',
        '- Training58:33 initial/fail/win instruction records,13 HUD subtitles(style4,0.9),8 NC descriptions/locks(style3,0.8),4 independently joined unlock-success subtitles(style3,0.8). Only the10 failure-table strings also have the pause26 model; initial/win-only strings retain23.',
        '- The four NC success keys are exact reward records92..95,field+16. UNLOCK factory sets screen+0x1BC and registers the object in the+0x10 list. CHAIN dispatch at0x14F773/77B/781 calls its virtual+0x24 ->getter0x145FC0 ->subtitle factory0x140B50. The generic screen+0x74 branch quoted in the first supplement is not used. Fresh list, successful allocations, rating>=3/still-locked producer conditions and no later overrides remain required.',
        '- Character21: three labels(style34,0.55) and18 details(style36,0.6 with protected0.9 multiplier). Existing full names use style35,0.8 in each complete six-object unit.',
        '- Twelve formerly unknown short labels now join ORNATE styles11/13: seven speeds,three difficulty labels,TAKES and SUDDEN_DEATH. Difficulty0.8 is parsed, nominal0.56 effective scale. Loaded tables, exact descriptor, accepted state, no later overwrite and visibility remain conditions.',
        '- PLAY remains unresolved. PLAY_FILM passes a different complete key and cannot close this route.','',
        '## Actual metrics and composed screens','',
        f"All667 joined primary records have initial-style models across{m['primary_style_profiles']} profiles. Complete primary records:{m['complete_primary_records']}; incomplete:{m['incomplete_primary_records']}. Unknown PLAY has null metrics. Missing glyphs never get fallback advances.",
        f"{len(m['complete_profile_width_over640'])} complete style profiles exceed nominal640 width. All six glyph sets are available for{m['complete_panel_units']}/9 character units. These are only metric diagnostics, not safe-area or whole-screen passes.",
        'Round label and decimal share W0+15+W1. Normal composed instruction height is H0+H2+H3+30; mode3 closing skips the decimal and combat rule and uses H0+H3+15. No accepted cross-product, wrapping or post-assembly fit guard is inferred. Training stages are alternatives, not simultaneous stacked text.',
        'Character placement uses six fixed anchors, not an independent512px text panel. Neighbor portraits, shadows, animation, lock/manager gating, overscan, rasterization and transitions remain open. HUD and selection subtitle rectangles extend near or beyond the480-high canvas.','',
        '## Source and asset integrity','',
        'Every old573 catalog record stays exact. Old561 audit entries are verbatim; only12 unresolved entries are refined. New95 join exact executable pointer tables/key calls, reviewed source records and immutable draft text. The taunt erratum is mandatory and bound.',
        'SIMPLE003 independent review applies to335 primary records plus119 biography units in frozen audit013, not enlarged668 coverage. Actual ABC has917 records and height23. All878 inherited records preserve W*U,H*V through V/2. New endpoint denominators remain historical profile choices. BC3 alpha is lossy; source support tests do not prove2048 GPU acceptance or peak residency.',
        'Input hashes, bounded byte-range checks, catalog loader reproduction, separate biographies and candidate payload identities are recorded in JSON. Full source-ISO rehash is not claimed.','',
        '## Reproduce','',
        'python -B '+SCRIPT+' --check',
        'python -B -m unittest discover -s tests -p test_ui_font_requirements_014.py','',
        '--write is exclusive first publication and refuses existing outputs. Changed pins, catalog, source bindings or assets fail closed.','',
        '## Unresolved records','']
    lines += ['- '+x['id'] for x in r['unresolved']['entries']]
    lines += ['','## Limits','']+['- '+x for x in r['limits']]
    return ('\n'.join(lines)+'\n').encode()


def main():
    if not __debug__:
        raise RuntimeError('Assertions are required')
    parser=argparse.ArgumentParser()
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--write',action='store_true')
    group.add_argument('--check',action='store_true')
    args=parser.parse_args()
    if args.write and any((ROOT/p).exists() for p in [OUT,DOC]):
        raise FileExistsError('Immutable audit outputs already exist')
    r=build(); outputs=[encode(r),markdown(r)]
    if args.write:
        for p,raw in zip([OUT,DOC],outputs):
            with (ROOT/p).open('xb') as f:
                f.write(raw)
    if args.write or args.check:
        for p,raw in zip([OUT,DOC],outputs):
            assert (ROOT/p).read_bytes()==raw,p
    recheck(r)
    print(json.dumps(dict(records=668,known=667,unknown=1,
        SIMPLE_union=r['combined_SIMPLE']['deduplicated_union']['count'],
        SIMPLE_missing=r['combined_SIMPLE']['actual_SIMPLE003_missing']['count'],
        ORNATE_missing=r['per_font_requirements']['FONT_ORNATE']['missing']['count'],
        metric_summary=r['metric_summary'],source_hashes=len(r['source_hashes']),
        output_sha256={p:sha(raw) for p,raw in zip([OUT,DOC],outputs)}),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
