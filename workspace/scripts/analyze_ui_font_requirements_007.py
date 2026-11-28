"""240-draft static demand audit. Writes only the new 007 JSON and Markdown.

No translation, font, source, ISO, prior report, process or UI modifications.
Unresolved formatted training-title consumers are not assigned a guessed font.
"""
from pathlib import Path
import collections
import copy
import hashlib
import json
import re
import struct
import capstone

R = Path(__file__).resolve().parents[2]
sha = lambda b: hashlib.sha256(b).hexdigest()
PINS = {
    'work/analysis/ui_font_requirements_006.json': '490e21f9ea53b207dd894bfd86fccaa689b2cc1328f597be6711291e8fef2b74',
    'work/font_expanded_candidates_002/verification.json': 'da3c7d9b178a80ca09abade265b2529ecfeb5a2ee42f1aad08b8d649dcaf5e79',
    'workspace/text/translation/ui_results_menu_draft_001.json': 'e02e5c53552a1906a67d4cb56cd62d7052c942d5bfe0cecd86d2ccff5b76823f',
    'workspace/text/reports/ui_results_menu_001/context.json': '3dc7af837ad3fb04d9396d7fa4e5c91fa6b27f8eaa07e48b6dcd5048ba33db71',
    'workspace/text/translation/character_training_names_draft_001.json': 'cb5ce7509544b37a43326ddfd3dec32659bc79750dfe267aaab69d9a00315c61',
    'workspace/text/reports/character_training_names_001/context.json': 'ecb33eecb1615c019a417c2360639fca6e5bbab7346ca8d87c5762901f104173',
    'work/analysis/remaining_name_context_001.json': '375c04c884ad0f69700b37f9e6454c74ce83563485e85029fdcc83ed22b6e291',
    'extracted/disc/default.xbe': 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635',
}


def repertoire(chars):
    s = ''.join(sorted(set(chars)))
    h = ''.join(c for c in s if '\uac00' <= c <= '\ud7a3')
    return dict(characters=s, codepoints=[f'U+{ord(c):04X}' for c in s],
                count=len(s), hangul_syllables=h, hangul_count=len(h))


def main():
    snapshots = {}

    def read(path, expected=None):
        path = str(path).replace('\\', '/')
        data = (R / path).read_bytes()
        digest = sha(data)
        assert expected is None or digest == expected, (path, digest, expected)
        assert path not in snapshots or snapshots[path] == digest, path
        snapshots[path] = digest
        return data

    def load(path, expected=None):
        return json.loads(read(path, expected))

    for p, h in PINS.items():
        read(p, h)
    base = load('work/analysis/ui_font_requirements_006.json')
    read('docs/ui_font_requirements_006.md')
    assert base['unique_draft_count'] == 170
    for p, h in base['source_hashes'].items():
        read(p, h)
    # Old fixed baselines are retained; no concurrent worker script/test or review
    # output is a dependency of this new report.
    result_ctx = load('workspace/text/reports/ui_results_menu_001/context.json')
    name_ctx = load('workspace/text/reports/character_training_names_001/context.json')
    inventory = load(name_ctx['inventory_path'], name_ctx['inventory_sha256'])
    inventory_records = {e['id']: e for e in inventory['records']}
    source = load('workspace/text/source/global_en_strings.json')
    inf = read(source['source_path'], result_ctx['source_inf_sha256'])
    records = {e['id']: e for e in source['records']}
    xbe = read('extracted/disc/default.xbe')
    u32 = lambda o: struct.unpack_from('<I', xbe, o)[0]
    sections = [struct.unpack_from('<9I', xbe, u32(0x120)-u32(0x104)+i*56)
                for i in range(u32(0x11C))]

    def file_offset(va):
        s = next(s for s in sections if s[1] <= va < s[1]+s[4])
        return s[3]+va-s[1]

    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    evidence = []

    def bounded(name, start, end):
        raw = xbe[file_offset(start):file_offset(start)+end-start]
        instructions = list(md.disasm(raw, start))
        assert sum(i.size for i in instructions) == len(raw), name
        evidence.append(dict(id=name, start=hex(start), end_exclusive=hex(end),
            file_offset=file_offset(start), bytes_hex=raw.hex(),
            instructions=[dict(va=hex(i.address), bytes_hex=i.bytes.hex(),
                               mnemonic=i.mnemonic, operands=i.op_str) for i in instructions]))

    for item in [
        ('cursortext_attribute_storage', 0x149D24, 0x149D4C),
        ('cursor_target_assignment', 0x13D340, 0x13D3F0),
        ('cursor_label_construction', 0x13E790, 0x13E8AA),
        ('cursor_target_lock_predicate', 0x13B7F0, 0x13B80D),
        ('cursor_style_loader', 0x137BCF, 0x137BF2),
        ('cursor_style_index_lookup', 0x138203, 0x138220),
        ('plain_training_title_dispatch', 0x14F2E0, 0x14F416),
    ]:
        bounded(*item)
    strings = []
    for label, va, expected in [
        ('cursortext_attribute', 0x2EBC20, 'cursortext'),
        ('cursor_style', 0x2EF718, 'STYLE_CURSOR_TITLE'),
        *[(f'plain_training_title_{i}', va, f'TIT_NC_TRAIN_{i}_TITLE')
          for i, va in enumerate([0x2EB4AC, 0x2EB494, 0x2EB47C, 0x2EB464], 1)],
    ]:
        raw = expected.encode('ascii') + b'\0'
        assert xbe[file_offset(va):file_offset(va)+len(raw)] == raw
        strings.append(dict(id=label, va=hex(va), file_offset=file_offset(va), bytes_hex=raw.hex(), text=expected))
    jump_raw = xbe[file_offset(0x14F418):file_offset(0x14F436)]
    assert struct.unpack_from('<5I', jump_raw) == (0x14F3BE, 0x14F3C5, 0x14F3CC, 0x14F3D3, 0x14F414)
    assert list(jump_raw[20:]) == [0, 1, 4, 4, 4, 4, 2, 4, 4, 3]
    title_switch = dict(va='0x14f418', file_offset=file_offset(0x14F418), bytes_hex=jump_raw.hex(),
                        incoming_values_to_title={'1': 1, '2': 2, '7': 3, '10': 4},
                        limit='This is a state-dependent dispatch, not proof of an executed menu route.')
    styles = read('extracted/jam/global_en/fontstyle.txt').decode('ascii')
    assert re.search(r'CFontStyleTemplate\s+STYLE_CURSOR_TITLE\s*\{\s*Font\s*\(\s*FONT\s+FONT_ORNATE\s*\)', styles)

    # Recheck all inherited recorded machine-code and vtable byte ranges.
    verified_old_ranges = 0
    def verify_ranges(obj):
        nonlocal verified_old_ranges
        if isinstance(obj, dict):
            if 'bytes_hex' in obj and 'file_offset' in obj:
                raw = bytes.fromhex(obj['bytes_hex'])
                off = obj['file_offset']
                if isinstance(off, str):
                    off = int(off, 0)
                assert xbe[off:off+len(raw)] == raw
                verified_old_ranges += 1
            for value in obj.values():
                verify_ranges(value)
        elif isinstance(obj, list):
            for value in obj:
                verify_ranges(value)
    for p in ['work/analysis/ui_font_consumers_001.json', 'work/analysis/inf_escape_policy_001.json',
              'work/analysis/storage_warning_consumers_001.json']:
        verify_ranges(load(p))
    verify_ranges(base['pause_instruction_evidence'])

    entries = copy.deepcopy(base['entries'])
    for e in entries:
        draft = load(e['draft_path'], e['draft_sha256'])
        assert next(x['draft_text'] for x in draft['entries'] if x['id'] == e['id']) == e['draft_text']
        assert sha(e['draft_text'].encode()) == e['text_sha256']
        e['inherited_from_audit'] = 'ui_font_requirements_006'
        e['font_demand_scope'] = 'inherited_static_and_conditional_routes'
    routes = {('SCREEN', 'title'): ([0], 'FONT_ORNATE'),
              ('OPTION', 'text'): ([6, 7], 'FONT_ORNATE'),
              ('OPTION', 'subtitle'): ([3], 'FONT_SIMPLE'),
              ('OPTION', 'cursortext'): ([8], 'FONT_ORNATE')}
    excluded_enum_refs = []
    new_reference_counts = collections.Counter()

    def verify_fes(ref, key, files):
        path = ref['path']
        expected = ref.get('sha256', files.get(path))
        assert expected
        raw = read(path, expected)
        tag = ref['raw_tag_ascii'].encode('ascii')
        assert raw.count(tag) == 1, (path, ref['line'])
        off = raw.index(tag)
        assert ref.get('byte_offset', off) == off
        assert raw[:off].count(b'\n') + 1 == ref['line']
        assert ref['attributes'][ref['attribute']] == key
        assert 'textstyle' not in ref['attributes']
        return off

    for batch, ctx, expected_count in [('results', result_ctx, 48), ('names', name_ctx, 22)]:
        draft = load(ctx['draft_path'], ctx['draft_sha256'])
        assert len(draft['entries']) == expected_count
        assert ctx['source_inf_sha256'] == snapshots[source['source_path']]
        assert ctx['source_baseline_sha256'] == snapshots['workspace/text/source/global_en_strings.json']
        contexts = {e['id']: e for e in ctx['entries']}
        assert set(contexts) == {e['id'] for e in draft['entries']}
        files = ctx.get('files', {})
        for p, h in files.items():
            read(p, h)
        for row in draft['entries']:
            c = contexts[row['id']]
            s = c['source_record']
            assert s == records[row['id']]
            raw = bytes.fromhex(s['raw_line_hex'])
            assert inf[s['line_offset']:s['line_offset']+s['line_size']] == raw
            assert sha(raw) == c['source_line_sha256']
            refs = []
            for r in c.get('references', c.get('fes_references', [])):
                off = verify_fes(r, s['key'], files)
                if r['attribute'] == 'gamevalue':
                    assert r['role'] == 'enum_or_state_selector_not_text_lookup_proof'
                    excluded_enum_refs.append(dict(id=row['id'], **r))
                    continue
                idx, font = routes[(r['tag'], r['attribute'])]
                refs.append(dict(kind='static_FES', source_path=r['path'],
                    source_sha256=snapshots[r['path']], byte_offset=off,
                    **{k:v for k,v in r.items() if k not in ['path','sha256','byte_offset']},
                    style_indices=idx, font=font,
                    conditional=r['attribute'] in ['subtitle','cursortext'],
                    unresolved=['Selection, lock state and later writers not exhaustively checked.']
                    if r['attribute'] in ['subtitle','cursortext'] else []))
                new_reference_counts[batch] += 1
            if batch == 'names':
                inv = inventory_records[row['id']]
                assert inv['source_record'] == s and inv['fes_references'] == c['fes_references']
                assert inv['xbe_exact_key_occurrences'] == c['xbe_exact_key_occurrences']
                for occurrence in c['xbe_exact_key_occurrences']:
                    assert occurrence['encoding'] == 'ascii'
                    off = occurrence['file_offset']
                    keyraw = s['key'].encode() + b'\0'
                    assert xbe[off:off+len(keyraw)] == keyraw
                    va = occurrence['mapping']['virtual_address']
                    assert file_offset(va) == off
                    for ptr in occurrence['absolute_pointer_byte_candidates']:
                        assert u32(ptr['file_offset']) == va
                if s['key'].startswith('TIT_NC_TRAIN_'):
                    i = int(s['key'].split('_')[-2])
                    refs.append(dict(kind='explicit_XBE_key_branch', key=s['key'],
                        evidence_id='plain_training_title_dispatch', title_number=i,
                        style_indices=[0], font='FONT_ORNATE', conditional=True,
                        unresolved=['State-dependent branch not executed; all other consumers not exhausted.']))
            text = row['draft_text']
            original_controls = re.findall(r'<[0-9]+\.[0-9]+>|\\n', s['raw_value'])
            controls = re.findall(r'<[0-9]+\.[0-9]+>|\\n', text)
            assert controls == original_controls == c['protected_controls']
            glyph_text = re.sub(r'^<0\.[0-9]>', '', text).replace('\\n', '')
            assert '<' not in glyph_text and '\\' not in glyph_text
            unresolved = not refs
            if unresolved:
                assert s['key'] in {f'IDS_NC_TRAIN_{i}_TITLE' for i in range(1,5)}
            entries.append(dict(id=row['id'], wording_id=c['wording_id'], draft_path=ctx['draft_path'],
                draft_sha256=ctx['draft_sha256'], draft_text=text, text_sha256=sha(text.encode()),
                source_line_sha256=c['source_line_sha256'], human_approved=False,
                xbe_exact_key_occurrences=c.get('xbe_exact_key_occurrences', []),
                independent_review='not_used_as_a_dependency; wording remains unapproved',
                selected_for_iso_by_this_audit=False, references=refs,
                required_font_families=sorted({r['font'] for r in refs}) if refs else ['UNRESOLVED'],
                controls=[dict(token=t, meaning='protected source command/token') for t in controls],
                control_interpretation='UNRESOLVED consumer; intended glyph-only and conservative raw unions both retained'
                    if unresolved else 'verified initial shared factory scale handler; no literal command glyph demand',
                raw_repertoire=repertoire(text), rendered_glyph_repertoire=repertoire(glyph_text),
                rendered_repertoire_is_conditional=unresolved,
                font_demand_scope='consumer_unresolved' if unresolved else 'inspected_static_route',
                unresolved=['Formatted IDS training-title table pointers verified, but no complete key-to-renderer/style join. '
                            'No font assigned; control interpretation not promoted to verified rendering.'] if unresolved else []))
    assert len(entries) == len({e['id'] for e in entries}) == 240
    assert len(excluded_enum_refs) == 140
    assert new_reference_counts == {'results':127, 'names':147}
    assert len(result_ctx['files']) == 23

    verification = load('work/font_expanded_candidates_002/verification.json')
    assert verification['draft_entries'] == 170
    assert verification['demand_sha256'] == snapshots['work/analysis/ui_font_requirements_006.json']
    for p, h in verification['payload_hashes'].items():
        read(f'work/font_expanded_candidates_002/{p}', h)

    def supplied_codes(raw):
        n = struct.unpack_from('<I', raw, 24)[0]
        assert len(raw) == 28 + n*24
        values = [struct.unpack_from('<H', raw, 28+i*24+22)[0] for i in range(n)]
        assert values[1:] == sorted(set(values[1:]))
        return set(map(chr, values[1:]))  # record0 fallback is NOT coverage

    per_font = {}
    capacities = {}
    for family, old in base['per_font_requirements'].items():
        rows = [e for e in entries if family in e['required_font_families']]
        chars = set(''.join(e['rendered_glyph_repertoire']['characters'] for e in rows))
        f = dict(demand=repertoire(chars), wording_ids=[e['wording_id'] for e in rows],
                 added_vs_170=repertoire(chars - set(old['demand']['characters'])))
        if family != 'UNRESOLVED':
            name = family[5:].lower()
            path = f'work/font_expanded_candidates_002/{name}/fe_font_{name}.abc' \
                if name in verification['families'] else old['original_asset']['abc_path']
            path = path.replace('\\', '/')
            supplied = supplied_codes(read(path))
            original = supplied_codes(read(old['original_asset']['abc_path']))
            assert not set(old['demand']['characters']) - supplied, family
            f.update(current_asset=dict(path=path, sha256=snapshots[path], explicit_codepoints=repertoire(supplied)),
                     original_asset=old['original_asset'], missing_from_current=repertoire(chars-supplied),
                     missing_from_original=repertoire(chars-original))
            if name in verification['families']:
                v = verification['families'][name]
                w,h = v['atlas']; cw,ch = v['allocation']
                cap = (w//cw)*((h-old['original_asset']['texture_height'])//ch)
                assert cap == v['capacity'] and cap-v['new_glyphs'] == v['unused_slots']
                missing = len(chars-supplied)
                capacities[family] = dict(append_capacity=cap, current_used_append_cells=v['new_glyphs'],
                    current_free_append_cells=v['unused_slots'], known_missing_codepoints=missing,
                    free_after_known_addition=v['unused_slots']-missing,
                    known_cell_shortfall=max(0,missing-v['unused_slots']),
                    unresolved_consumers_included=False, actual_font_changed=False, geometric_only=True)
        else:
            f.update(coverage_status='UNKNOWN_NOT_ASSIGNED_TO_ANY_FONT',
                     conservative_raw_repertoire=repertoire(''.join(e['draft_text'] for e in rows)),
                     intended_glyph_only_repertoire_is_conditional=True)
        per_font[family] = f
    unknown = [e for e in entries if 'UNRESOLVED' in e['required_font_families']]
    known = [e for e in entries if 'UNRESOLVED' not in e['required_font_families']]
    union = repertoire(''.join(e['rendered_glyph_repertoire']['characters'] for e in entries))
    known_union = repertoire(''.join(e['rendered_glyph_repertoire']['characters'] for e in known))
    unknown_raw = repertoire(''.join(e['draft_text'] for e in unknown))
    unknown_intended = repertoire(''.join(e['rendered_glyph_repertoire']['characters'] for e in unknown))
    unknown_delta = repertoire(set(unknown_intended['characters']) - set(known_union['characters']))
    conservative_union = repertoire(known_union['characters'] + unknown_raw['characters'])
    missing_union = repertoire(''.join(v.get('missing_from_current',{}).get('characters','') for v in per_font.values()))
    findings = [
        'OPTION cursortext: parser 0x149D24 compares the exact cursortext string and stores the key at option+0x15C. '
        'Cursor target assignment 0x13D340 stores the supplied object at cursor+0x8C and invokes 0x13E790. '
        'That routine reads target+0x15C, rejects locked/unavailable targets via 0x13B7F0, and calls 0x137FD0 '
        'with first argument 8 at 0x13E838. Loader 0x137BD1..0x137BEC stores STYLE_CURSOR_TITLE at manager+0x8C, '
        'which is +0x6C+8*4; name lookup 0x138203..0x138220 independently returns 8. '
        'Source STYLE_CURSOR_TITLE uses FONT_ORNATE. Seven short names/140 FES references have this conditional static binding.',
        'Plain TIT training titles: 0x14F3BE/0x14F3C5/0x14F3CC/0x14F3D3 explicitly select four exact TIT_NC_TRAIN_* '
        'keys and converge at 0x14F3FF. Push 0 at 0x14F407 selects STYLE_TITLE/FONT_ORNATE. '
        'The retained switch maps incoming values 1/2/7/10 to titles 1/2/3/4. Reachability is conditional on state branches, not executed.',
        'Formatted IDS training titles: the exact strings and pointer candidates in the fixed inventory are rechecked, '
        'but table membership does not establish a renderer. These four remain UNRESOLVED. No ORNATE, SIMPLE, or SYSTEM assignment is guessed.',
        'Seven full character labels use seven direct SCREEN.title references. Their 140 OPTION.gamevalue references are '
        'enum/state selectors and are excluded from displayed-text reference totals and font demand routing.',
        'Results 48 use 127 direct FES references in 23 files: SCREEN.title, OPTION.text and OPTION.subtitle reuse the '
        'byte-verified title/option/subtitle routes from 006. Selected subtitle and completed/locked states remain conditional.',
    ]
    limits = [
        '240 distinct source records are authored candidates, not 240 distinct strings and not the whole-game denominator.',
        'Known font demand covers 236 records; four formatted training titles retain unresolved consumer and control interpretation.',
        'Raw commands remain intact in drafts. Only verified known consumer paths exclude scale commands from glyph demand. '
        'For unresolved titles both intended token-free and conservative raw repertoires are reported.',
        'Matching glyph membership and geometric appendix capacity do not prove memory, GPU residency, rendering, clipping or layout.',
        'The compared font 002 assets are standalone and were not inserted into any ISO. Existing ISO003 selection is unchanged.',
        'Inherited conditional lock, training style 15 and other state/alias limits remain. This is not exhaustive discovery of every consumer.',
        'Wording, visual design and runtime are unapproved/unverified. No game-operation or release-readiness PASS.',
        'No source, wording, font, ISO, old report, test, window, emulator or input changes. Only new 007 report outputs are written.',
    ]
    out = dict(audit_id='ui_font_requirements_007', unique_draft_count=240, known_consumer_draft_count=len(known),
        unresolved_consumer_draft_count=len(unknown), new_batches=dict(results=48, character_training_names=22),
        new_direct_fes_references=dict(new_reference_counts), excluded_gamevalue_enum_reference_count=len(excluded_enum_refs),
        human_approval_count=0, runtime_verified=False, design_approved=False, game_operation_pass=False,
        font_changed=False, iso_changed=False, current_font_draft_count=170,
        font_comparison_scope='fixed standalone expanded170 candidate002; not an ISO or live-residency claim',
        entries=entries, per_font_requirements=per_font, known_rendered_union=known_union,
        intended_rendered_union=union, intended_rendered_union_includes_unresolved_consumer_entries=True,
        unresolved_conservative_raw_union=unknown_raw, conservative_known_plus_unresolved_raw_union=conservative_union,
        unresolved_intended_delta_vs_known_union=unknown_delta,
        unresolved_followup=dict(ids=[e['id'] for e in unknown],
            next_evidence='Trace actual reads of the recorded IDS title pointer fields into a string-key resolver and '
                          'style-bearing factory, including the initial command-enable flag and newline handler. '
                          'A neighboring TIT title or generic table match is not a renderer binding.',
            inspection_start='Exact XBE string/pointer coordinates retained in each unresolved entry; '
                             'training1 fields at VA0x35E960 and VA0x35EF0C are concrete initial trace points.',
            runtime='Deferred; no UI or emulator access requested or used.'),
        known_current_missing_union=missing_union, capacity_profiles=capacities,
        excluded_gamevalue_enum_references=excluded_enum_refs, instruction_evidence=evidence,
        xbe_string_evidence=strings, plain_training_title_switch=title_switch,
        verified_prior_instruction_or_vtable_ranges=verified_old_ranges, consumer_findings=findings,
        inherited_limits=base['limits'], limits=limits, source_hashes=snapshots)
    lines = ['# UI font requirements 007', '',
        '240 authored source records: existing 170 + results 48 + character/training names 22. '
        'This static audit compares actual wording against fixed standalone expanded170 font candidate002. '
        'No wording, font or ISO was changed. Human approvals 0.', '', '## Coverage', '',
        f'- Known consumer routes: {len(known)} records. Unresolved formatted training titles: {len(unknown)}.',
        f'- Intended token-free union: {union["count"]} codepoints / {union["hangul_count"]} Hangul. '
        'The four unresolved titles have conditional control interpretation.',
        f'- Known-path missing-codepoint union: {missing_union["count"]}. Missing glyphs are not fallback coverage.',
        f'- Separate unresolved intended union: {per_font["UNRESOLVED"]["demand"]["count"]} codepoints / '
        f'{per_font["UNRESOLVED"]["demand"]["hangul_count"]} Hangul. '
        f'Conservative raw union including unresolved tokens: {unknown_raw["count"]} codepoints. No font assigned.',
        f'- Known glyphs plus unresolved raw text: {conservative_union["count"]} codepoints / '
        f'{conservative_union["hangul_count"]} Hangul. This is a conservative text union, not a verified render repertoire.',
        f'- Unresolved intended characters absent from the known union: {unknown_delta["count"]}. '
        'That overlap does not establish which font must provide them.', '']
    for family, f in per_font.items():
        lines.append(f'- {family}: {len(f["wording_ids"])} records, {f["demand"]["count"]} codepoints / '
                     f'{f["demand"]["hangul_count"]} Hangul; missing '
                     f'{f["missing_from_current"]["count"] if "missing_from_current" in f else "UNKNOWN"}.')
        if 'missing_from_current' in f and f['missing_from_current']['count']:
            lines.append('  Missing characters: ' + f['missing_from_current']['characters'])
        if family in capacities:
            c = capacities[family]
            lines.append(f'  Appendix: {c["current_used_append_cells"]}/{c["append_capacity"]} cells used, '
                f'{c["current_free_append_cells"]} free; adding only known gaps would leave {c["free_after_known_addition"]}. '
                'Geometric count only; unresolved consumers excluded; no cells were added.')
    lines += ['', '## New consumer evidence', ''] + ['- ' + x for x in findings]
    lines += ['', '## Next evidence for the four unresolved titles', '',
        out['unresolved_followup']['next_evidence'], '', out['unresolved_followup']['inspection_start']]
    lines += ['', '## Fixed inputs and reproduction', '',
        '- Expanded170 candidate002 verification SHA-256: ' + PINS['work/font_expanded_candidates_002/verification.json'],
        '- Name inventory SHA-256: ' + PINS['work/analysis/remaining_name_context_001.json'],
        '- Run `python -B workspace/scripts/analyze_ui_font_requirements_007.py`.',
        '- The script pins finalized drafts/context, original XBE/source slices and existing 006; checks all 15 font payload hashes; '
        'rechecks old/new machine bytes and exact FES tags; and checks all read inputs unchanged before and after writing. '
        'Concurrent review/test outputs are not dependencies.', '', '## Limits', ''] + ['- ' + x for x in limits]
    for p,h in snapshots.items():
        assert sha((R/p).read_bytes()) == h, p
    jp = R/'work/analysis/ui_font_requirements_007.json'
    mp = R/'docs/ui_font_requirements_007.md'
    jp.write_text(json.dumps(out, ensure_ascii=False, indent=2)+'\n', 'utf-8')
    mp.write_text('\n'.join(lines)+'\n', 'utf-8')
    assert json.loads(jp.read_bytes()) == out
    for p,h in snapshots.items():
        assert sha((R/p).read_bytes()) == h, p
    print(json.dumps(dict(records=len(entries), known=len(known), unresolved=len(unknown),
        intended_union=union['count'], hangul=union['hangul_count'], known_missing_union=missing_union['count'],
        conservative_union=conservative_union['count'], unchanged_inputs=len(snapshots),
        json_sha256=sha(jp.read_bytes())), ensure_ascii=False))


if __name__ == '__main__':
    main()
