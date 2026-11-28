"""Current primary244 demand against fixed expanded170 candidate002, file-only.

Default and --check are read-only (including byte-for-byte output reproduction).
--write creates only new 008 JSON/MD and refuses to replace existing outputs.
Run with python -B. No font, prose, INF, JAM, ISO, UI or process modifications.
"""
from pathlib import Path
import argparse
import collections
import copy
import hashlib
import json
import re
import struct

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = 'workspace/scripts/analyze_ui_font_requirements_008.py'
TEST_SCRIPT = 'tests/test_ui_font_requirements_008.py'
JSON_OUT = 'work/analysis/ui_font_requirements_008.json'
MD_OUT = 'docs/ui_font_requirements_008.md'
OLD = 'work/analysis/ui_font_requirements_007.json'
CATALOG = 'workspace/text/reports/draft_worklist_007.json'
NAMES = 'workspace/text/translation/character_names_draft_002.json'
TITLE = 'work/analysis/formatted_training_title_consumers_001.json'
INVENTORY = 'work/analysis/remaining_name_context_001.json'
FONT_VERIFY = 'work/font_expanded_candidates_002/verification.json'
PINS = {
    OLD: 'ac0d388ddb5d1756764cfad9cb6fe97f3c9f7b92f144c3bf6be76a42cc46bbf4',
    CATALOG: 'b526fb8417ce53839f85424377b5311b6ce40aee1fa08d5bf9a89b06907f22dc',
    NAMES: '086a0d2027358fb0ff2b1b69e1fdb5f47db2e73059d01a4375574352f0489764',
    TITLE: '5f0f65b90f58783dca877a12dfe9424617f6872e640e1ffcae2a39fe98550e6c',
    INVENTORY: '375c04c884ad0f69700b37f9e6454c74ce83563485e85029fdcc83ed22b6e291',
    FONT_VERIFY: 'da3c7d9b178a80ca09abade265b2529ecfeb5a2ee42f1aad08b8d649dcaf5e79',
    'workspace/scripts/catalog_drafts_007.py': 'd1fe36229c06af1e25c8570e57ecfd678317365a813b41a08c695235bd0a42ab',
}
TOKEN_RE = re.compile(r'<[0-9]+\.[0-9]+>|\\.')
sha = lambda raw: hashlib.sha256(raw).hexdigest()


def repertoire(chars):
    chars = ''.join(sorted(set(chars)))
    hangul = ''.join(c for c in chars if 0xAC00 <= ord(c) <= 0xD7A3)
    return dict(characters=chars, codepoints=[f'U+{ord(c):04X}' for c in chars],
                count=len(chars), hangul_syllables=hangul, hangul_count=len(hangul))


def glyph_text(text, controls):
    """Exclude exactly evidenced command occurrences, not their individual letters."""
    matches = list(TOKEN_RE.finditer(text))
    assert [m.group() for m in matches] == [c['token'] for c in controls]
    for match, control in zip(matches, controls):
        assert control.get('offset', match.start()) == match.start()
        token = match.group()
        assert token in ('\\n', '\\a', '\\b', '\\f', '\\h') or (
            re.fullmatch(r'<0\.[789]>', token) and match.start() == 0)
    clean = TOKEN_RE.sub('', text)
    assert '<' not in clean and '>' not in clean and '\\' not in clean
    assert not any(ord(c) < 32 for c in clean)
    return clean


def supplied_codes(raw):
    n = struct.unpack_from('<I', raw, 24)[0]
    assert n >= 1 and len(raw) == 28 + n * 24
    codes = [struct.unpack_from('<H', raw, 28 + i * 24 + 22)[0] for i in range(n)]
    assert codes[1:] == sorted(set(codes[1:]))
    return set(map(chr, codes[1:]))  # Fallback record0 is never glyph coverage.


def audit():
    hashes, cache = {}, {}

    def read(path, expected=None):
        path = str(path).replace('\\', '/')
        raw = cache.get(path)
        if raw is None:
            raw = cache[path] = (ROOT / path).read_bytes()
        digest = sha(raw)
        assert expected is None or digest == expected, (path, digest, expected)
        assert hashes.get(path, digest) == digest
        hashes[path] = digest
        return raw

    def load(path, expected=None):
        return json.loads(read(path, expected))

    for path, digest in PINS.items():
        read(path, digest)
    read(SCRIPT)
    read(TEST_SCRIPT)
    old, catalog, names, title = map(load, (OLD, CATALOG, NAMES, TITLE))
    for report, key in ((old, 'source_hashes'), (title, 'input_hashes')):
        for path, digest in report[key].items():
            read(path, digest)
    base170 = load('work/analysis/ui_font_requirements_006.json')
    source = load('workspace/text/source/global_en_strings.json', catalog['source_baseline_sha256'])
    records = {e['id']: e for e in source['records']}
    inf = read(source['source_path'])
    read('workspace/text/translation/ko_strings.json', catalog['production_ledger_sha256'])
    read(catalog['previous_catalog'], catalog['previous_catalog_sha256'])
    read(catalog['new_name_review_path'], catalog['new_name_review_sha256'])
    xbe = read('extracted/disc/default.xbe')
    styles = read('extracted/jam/global_en/fontstyle.txt')
    inventory = {e['id']: e for e in load(INVENTORY)['records']}
    verification = load(FONT_VERIFY)
    assert verification['draft_entries'] == 170
    assert verification['demand_sha256'] == hashes['work/analysis/ui_font_requirements_006.json']
    for path, digest in verification['payload_hashes'].items():
        read('work/font_expanded_candidates_002/' + path, digest)

    range_counts = collections.Counter()

    def verify_ranges(obj, group):
        if isinstance(obj, dict):
            if 'bytes_hex' in obj and 'file_offset' in obj:
                raw = bytes.fromhex(obj['bytes_hex'])
                off = obj['file_offset']
                off = int(off, 0) if isinstance(off, str) else off
                assert xbe[off:off + len(raw)] == raw, (group, off)
                if 'sha256' in obj:
                    assert sha(raw) == obj['sha256']
                range_counts[group] += 1
            for value in obj.values():
                verify_ranges(value, group)
        elif isinstance(obj, list):
            for value in obj:
                verify_ranges(value, group)

    verify_ranges(old['instruction_evidence'], 'audit007_instruction_ranges')
    verify_ranges(old['xbe_string_evidence'], 'audit007_string_ranges')
    verify_ranges(old['plain_training_title_switch'], 'audit007_plain_title_switch')
    verify_ranges(base170['pause_instruction_evidence'], 'audit006_pause_ranges')
    for path in ('work/analysis/ui_font_consumers_001.json', 'work/analysis/inf_escape_policy_001.json',
                 'work/analysis/storage_warning_consumers_001.json'):
        verify_ranges(load(path), 'inherited_machine_ranges')
    verify_ranges(title, 'formatted_title_ranges')
    for name, style in title['style_definitions'].items():
        raw, off = bytes.fromhex(style['block_bytes_hex']), style['source_byte_offset']
        assert styles[off:off + len(raw)] == raw
        assert re.search(rb'Font\s*\(\s*FONT\s+FONT_ORNATE\s*\)', raw)
        assert style['index'] in (14, 39) and style['font'] == 'FONT_ORNATE'
    for name in ('STYLE_TITLE', 'STYLE_CURSOR_TITLE'):
        assert re.search(rb'CFontStyleTemplate\s+' + name.encode() +
                         rb'\s*\{\s*Font\s*\(\s*FONT\s+FONT_ORNATE\s*\)', styles)

    # Resolve only catalog007's current identities. History remains evidence, not demand.
    previous = {e['id']: e for e in old['entries']}
    current = {e['id']: e for e in catalog['records']}
    assert len(previous) == 240 and len(current) == len(catalog['records']) == 244
    assert catalog['authored_unique_primary_records'] == 244
    assert catalog['human_approved_records'] == catalog['release_eligible_records'] == 0
    replacements = {e['id']: e for e in catalog['explicit_draft_replacements']}
    lineage = {e['id']: e for e in names['explicit_supersession_for_future_draft_catalog']}
    name_entries = {e['id']: e for e in names['entries']}
    new_ids = set(current) - set(previous)
    assert len(replacements) == len(lineage) == 14 and len(name_entries) == 18
    assert new_ids == set(catalog['new_primary_ids']) and len(new_ids) == 4
    assert set(previous) <= set(current)
    for identity, replacement in replacements.items():
        assert replacement['previous_wording_id'] == previous[identity]['wording_id']
        assert replacement['previous_text'] == previous[identity]['draft_text']
        assert replacement['current_wording_id'] == current[identity]['wording_id']
        assert lineage[identity]['prior_wording_id'] == replacement['previous_wording_id']
        assert lineage[identity]['new_wording_id'] == replacement['current_wording_id']
        assert name_entries[identity]['supersedes_unapproved_wording_id'] == replacement['previous_wording_id']
        assert replacement['current_text'] == name_entries[identity]['draft_text']
    assert sum(r['text_changed'] for r in replacements.values()) == 8

    excluded = copy.deepcopy(old['excluded_gamevalue_enum_references'])
    new_reference_counts = collections.Counter()

    def new_name_refs(identity):
        item = inventory[identity]
        assert item['source_record'] == records[identity]
        refs = []
        for ref in item['fes_references']:
            raw = read(ref['path'], ref['sha256'])
            tag = ref['raw_tag_ascii'].encode('ascii')
            assert raw.count(tag) == 1
            off = raw.index(tag)
            assert off == ref['byte_offset'] and raw[:off].count(b'\n') + 1 == ref['line']
            assert ref['attributes'][ref['attribute']] == records[identity]['key']
            assert 'textstyle' not in ref['attributes']
            if ref['attribute'] == 'gamevalue':
                assert ref['role'] == 'enum_or_state_selector_not_text_lookup_proof'
                excluded.append(dict(id=identity, **ref))
                continue
            pair = (ref['tag'], ref['attribute'])
            assert pair in (('SCREEN', 'title'), ('OPTION', 'cursortext'))
            cursor = ref['attribute'] == 'cursortext'
            refs.append(dict(kind='static_FES', source_path=ref['path'], source_sha256=ref['sha256'],
                **{k: v for k, v in ref.items() if k not in ('path', 'sha256')},
                font='FONT_ORNATE', style_indices=[8 if cursor else 0], conditional=cursor,
                binding_evidence=OLD, unresolved=['Selection, lock state and later writers not exhaustively checked.']
                if cursor else []))
            new_reference_counts[ref['attribute']] += 1
        assert len(refs) == (20 if identity.endswith('_SHORT') else 1)
        return refs

    title_by_id = {e['id']: e for e in title['records']}
    assert set(title_by_id) == {f'global_en:IDS_NC_TRAIN_{i}_TITLE' for i in range(1, 5)}
    entries = []
    for row in catalog['records']:
        identity = row['id']
        draft = load(row['draft_path'], row['draft_sha256'])
        chosen = [e for e in draft['entries'] if e['id'] == identity]
        assert len(chosen) == 1
        text = chosen[0]['draft_text']
        assert row['wording_id'] == draft['draft_id'] + ':' + identity
        src = records[identity]
        raw = bytes.fromhex(src['raw_line_hex'])
        assert inf[src['line_offset']:src['line_offset'] + src['line_size']] == raw
        assert row['source_line_sha256'] == sha(raw)
        assert TOKEN_RE.findall(text) == TOKEN_RE.findall(src['raw_value'])
        if identity in previous:
            entry = copy.deepcopy(previous[identity])
            if identity not in replacements:
                assert text == entry['draft_text'] and row['wording_id'] == entry['wording_id']
            else:
                assert row['draft_path'] == NAMES and not row['selected_for_development_build']
                entry['replaces_historical_wording_id'] = entry['wording_id']
            entry['inherited_consumer_evidence'] = OLD
        else:
            assert row['draft_path'] == NAMES
            entry = dict(id=identity, references=new_name_refs(identity), controls=[],
                         required_font_families=['FONT_ORNATE'],
                         control_evidence='No source command syntax in current name.',
                         font_demand_scope='inspected_static_or_conditional_FES_route')
        entry.update(wording_id=row['wording_id'], draft_path=row['draft_path'], draft_sha256=row['draft_sha256'],
            draft_text=text, text_sha256=sha(text.encode('utf-8')), source_line_sha256=sha(raw),
            human_approved=False, runtime_verified=False, selected_for_iso_by_this_audit=False,
            current_catalog_selected_for_development_build=row['selected_for_development_build'],
            raw_repertoire=repertoire(text), independent_review_report=row['independent_review_report'])
        clean = glyph_text(text, entry['controls'])
        calculated = repertoire(clean)
        if identity in previous and identity not in replacements:
            assert calculated == previous[identity]['rendered_glyph_repertoire']
        entry['rendered_glyph_repertoire'] = calculated
        if identity in title_by_id:
            t = title_by_id[identity]
            assert t['source_record'] == src and t['draft_wording_id'] == row['wording_id']
            assert t['draft_text_sha256'] == entry['text_sha256']
            assert t['preserved_controls'] == [c['token'] for c in entry['controls']]
            assert t['rendered_glyph_repertoire'] == calculated
            assert t['initial_control_disable_flag'] == 0 and t['controls_interpreted_on_both_routes']
            assert {r['style_index'] for r in t['routes']} == {14, 39}
            entry['references'] = [dict(copy.deepcopy(route), conditional=True,
                style_indices=[route['style_index']], evidence_report=TITLE,
                unresolved=copy.deepcopy(title['limits'][3:7])) for route in t['routes']]
            entry.update(required_font_families=['FONT_ORNATE'], font_demand_scope=t['font_demand_scope'],
                rendered_repertoire_is_conditional=True, unresolved=copy.deepcopy(title['limits'][3:7]),
                control_interpretation='Verified initial enabled factory routes consume <0.9> and literal backslash-n; later writers not exhausted.',
                control_evidence=TITLE, initial_control_disable_flag=0)
        assert entry['required_font_families'] and 'UNRESOLVED' not in entry['required_font_families']
        entries.append(entry)
    assert len(excluded) == 180 and new_reference_counts == {'title': 2, 'cursortext': 40}
    assert sum(e['current_catalog_selected_for_development_build'] for e in entries) == 63
    assert len({e['wording_id'] for e in entries}) == 244
    assert not {r['previous_wording_id'] for r in replacements.values()} & {e['wording_id'] for e in entries}

    per_font, capacities = {}, {}
    for family, prior in old['per_font_requirements'].items():
        if family == 'UNRESOLVED':
            continue
        rows = [e for e in entries if family in e['required_font_families']]
        chars = set(''.join(e['rendered_glyph_repertoire']['characters'] for e in rows))
        path = prior['current_asset']['path']
        supplied = supplied_codes(read(path, prior['current_asset']['sha256']))
        original = prior['original_asset']
        original_codes = supplied_codes(read(original['abc_path'], original['abc_sha256']))
        baseline = set(base170['per_font_requirements'][family]['demand']['characters'])
        assert not baseline - supplied
        per_font[family] = dict(record_count=len(rows), wording_ids=[e['wording_id'] for e in rows],
            demand=repertoire(chars), current_asset=copy.deepcopy(prior['current_asset']),
            original_asset=copy.deepcopy(original), missing_from_current=repertoire(chars - supplied),
            missing_from_original=repertoire(chars - original_codes), added_vs_170=repertoire(chars - baseline),
            added_vs_historical240_known=repertoire(chars - set(prior['demand']['characters'])),
            removed_vs_historical240_known=repertoire(set(prior['demand']['characters']) - chars))
        name = family[5:].lower()
        if name in verification['families']:
            v = verification['families'][name]
            w, h = v['atlas']
            cw, ch = v['allocation']
            cap = (w // cw) * ((h - original['texture_height']) // ch)
            assert cap == v['capacity'] and cap - v['new_glyphs'] == v['unused_slots']
            missing = len(chars - supplied)
            capacities[family] = dict(append_capacity=cap, current_used_append_cells=v['new_glyphs'],
                current_free_append_cells=v['unused_slots'], missing_current244_codepoints=missing,
                free_after_current244_addition=v['unused_slots'] - missing,
                geometric_cell_shortfall=max(0, missing - v['unused_slots']),
                conditional_routes_included=True, actual_font_changed=False, geometric_only=True)
    union = repertoire(''.join(e['rendered_glyph_repertoire']['characters'] for e in entries))
    missing = repertoire(''.join(p['missing_from_current']['characters'] for p in per_font.values()))
    assert union['hangul_count'] == catalog['unique_draft_hangul_syllables'] == 328
    token_counts = collections.Counter(c['token'] for e in entries for c in e['controls'])
    inherited_limits = [
        'Only inspected static paths are covered; all incoming references, aliases and later writers are not exhausted.',
        'Selected subtitle, OPTION completed/locked states, cursor lock checks and training style15 remain conditional.',
        'Action icon tokens use controller-configuration-dependent resources; they are not text glyph codepoints.',
        'The original fallback record0 is not matching-glyph coverage.',
        'Historical JAM append-only001/002 was incompatible with the type0 sequential loader. This audit does not validate any JAM/ISO build.',
    ]
    limits = [
        '244 current primary source records only, not the whole-game denominator1115. Separate biography logical units are excluded.',
        'Fourteen historical name wordings are explicitly superseded, not unioned with the eighteen current name wordings. Eight texts changed and four IDs were added.',
        'All244 have an inspected static or conditional font family. This does not mean every consumer is discovered or every route is unconditional.',
        'Unlock titles require the correct queued index; level titles require mode0, preserved special record and a selected record with +0x1C==0. User transitions and queue generation are outside the trace.',
        'Text manager, English string map, style templates, font bindings and textures must be resident and lookup must succeed. Runtime residency, all later writers and state transitions remain unverified.',
        'Source commands remain verbatim in the drafts. Glyph demand excludes only exact evidenced commands on initial enabled routes; raw text repertoire is not font demand.',
        'Coverage compares explicit ABC code membership in unchanged expanded170 candidate002. Geometric cell room does not prove glyph ink, RAM/GPU residency, Korean metrics, line fit, clipping or safe layout.',
        'No wording, visual design, product build, game-operation or release approval is implied. Human approval0, runtime NOT_RUN; the historical development selection63 is unchanged and ISO identity is not rehashed here.',
        'File-only analysis. No UI, emulator, input, focus or process inspection/control. No font, prose, INF, JAM, ISO or prior report changes.',
    ]
    result = dict(schema_version=1, audit_id='ui_font_requirements_008',
        purpose='current_primary244_static_conditional_glyph_demand_not_product_or_runtime_approval',
        unique_draft_count=244, known_consumer_draft_count=244, unresolved_consumer_draft_count=0,
        baseline_primary_records=1115, excluded_biography_logical_units=True,
        human_approval_count=0, runtime_verified=False, design_approved=False, game_operation_pass=False,
        font_changed=False, iso_changed=False, current_font_draft_count=170,
        font_comparison_scope='unchanged standalone expanded170 candidate002; actual inspected consumer families including conditional routes',
        catalog_path=CATALOG, catalog_sha256=hashes[CATALOG], selected_by_existing_development_catalog=63,
        supersession=dict(replaced_ids=sorted(replacements), replaced_count=14, changed_text_count=8,
            new_ids=sorted(new_ids), new_count=4, current_name_count=18,
            historical_wordings_excluded=[replacements[i]['previous_wording_id'] for i in sorted(replacements)]),
        entries=entries, per_font_requirements=per_font, rendered_union=union,
        raw_union=repertoire(''.join(e['draft_text'] for e in entries)), current_missing_union=missing,
        capacity_profiles=capacities, protected_control_counts=dict(sorted(token_counts.items())),
        new_name_direct_fes_references=dict(sorted(new_reference_counts.items())),
        excluded_gamevalue_enum_reference_count=len(excluded), excluded_gamevalue_enum_references=excluded,
        formatted_training_title_evidence=dict(path=TITLE, sha256=hashes[TITLE],
            records=4, conditional_routes=8, style_indices=[14, 39], family='FONT_ORNATE',
            findings=title['findings'], limits=title['limits'], style_definitions=title['style_definitions']),
        preserved_style_evidence=dict(previous_audit=OLD, previous_sha256=hashes[OLD],
            inherited170_audit='work/analysis/ui_font_requirements_006.json',
            audit007_instruction_ids=[e['id'] for e in old['instruction_evidence']],
            scope='Existing row references, family assignments and command meanings retained except four explicitly resolved IDS titles.'),
        verified_machine_byte_ranges=dict(sorted(range_counts.items())), inherited_limits=inherited_limits,
        limits=limits, source_hashes=dict(sorted(hashes.items())),
        preservation=dict(all_tracked_inputs_rechecked_byte_identical=True, prior_reports_replaced=False,
                          write_targets=[JSON_OUT, MD_OUT]))
    recheck_inputs(result['source_hashes'])
    return result


def recheck_inputs(hashes):
    for path, digest in hashes.items():
        assert sha((ROOT / path).read_bytes()) == digest, path


def markdown(report):
    u, m = report['rendered_union'], report['current_missing_union']
    lines = ['# UI font requirements 008: current primary244', '',
        'Current catalog007 only: historical240 minus14 superseded names plus18 current names =244 records. '
        'Separate biographies are excluded. All wording remains unapproved.', '',
        f'- Required rendered union: **{u["count"]} codepoints / {u["hangul_count"]} Hangul syllables**.',
        '- Known static or conditional font family:244 records. Unresolved family within this scope:0. '
        'This is not unconditional visibility or exhaustive consumer coverage.',
        f'- Missing-codepoint union against unchanged candidate002: **{m["count"]}**. '
        'Per-family requirements overlap and must not be added as unique-record or unique-glyph totals.',
        '- Existing font candidate scope170 and development catalog selection63 remain unchanged. '
        'Human approvals0; runtime NOT_RUN.', '', '## Actual consumer font demand', '']
    for family, f in report['per_font_requirements'].items():
        d, gap = f['demand'], f['missing_from_current']
        lines += [f'- {family}: {f["record_count"]} records, {d["count"]} codepoints / '
                  f'{d["hangul_count"]} Hangul; missing **{gap["count"]}**.',
                  '  Missing: ' + (gap['characters'] or '(none)'),
                  '  Missing codepoints: ' + (', '.join(gap['codepoints']) or '(none)')]
        if family in report['capacity_profiles']:
            c = report['capacity_profiles'][family]
            lines += [f'  Appendix geometry: {c["current_used_append_cells"]}/{c["append_capacity"]} cells used; '
                      f'{c["current_free_append_cells"]} free; current244 gaps would leave '
                      f'{c["free_after_current244_addition"]}. No cells were added; this is not layout or residency proof.']
    lines += ['', '## Consumer and token evidence', '',
        '- The four IDS_NC_TRAIN_*_TITLE records now have eight exact conditional routes: '
        'style39 STYLE_UNLOCK_LARGE and style14 STYLE_LEVEL_NAME, both FONT_ORNATE. '
        'The exact report SHA-256 is ' + PINS[TITLE] + '.',
        '- Unlock record indices for TRAIN1/2/3/4 are92/95/94/93. Level-list record indices are1/5/9/14. '
        'Queue payload, English map residency, mode0, special-record flag1 and selected-record +0x1C==0 remain prerequisites.',
        '- Initial factory control-disable flag0 is evidenced on both routes. <0.9> multiplies source style scale '
        '(nominal0.81 at style39 and0.63 at style14); literal backslash-n pairs are newline commands. '
        'Neither command produces literal glyph demand. Later writers are not exhausted.',
        '- Four added Captain/Xui Tan full/short IDs use2 exact SCREEN.title references (style0) '
        'and40 conditional OPTION.cursortext references (style8). Their40 gamevalue references are enum selectors, '
        'not font consumers. Total excluded name gamevalue references180.',
        '- Existing controls, controller-action icons, styles and conditional limits from007 are preserved. '
        'Commands are checked occurrence-by-occurrence against source and previous evidence; tokens remain in original draft files.',
        '- Repertoire counts include distinct spaces/punctuation/Latin characters when actually present. '
        'Raw command characters are reported separately and never unioned into demand.', '',
        '## Reproduction and focused tests', '',
        '- Read-only reconstruction and byte-for-byte published output comparison: '
        '`python -B workspace/scripts/analyze_ui_font_requirements_008.py --check`.',
        '- Focused regression tests: `python -B tests/test_ui_font_requirements_008.py`.',
        '- Initial publication only: `python -B workspace/scripts/analyze_ui_font_requirements_008.py --write`. '
        'It refuses to overwrite either existing008 output. No build command is invoked.',
        f'- {len(report["source_hashes"])} exact inputs are hashed and rechecked, including catalog/drafts, '
        'prior consumer reports, XBE, source text/styles/FES, all15 font payload hashes, this script and focused tests. '
        'Recorded machine bytes and exact new FES tags are checked again. All input hashes are in the JSON.', '',
        '## Limits', ''] + ['- ' + line for line in report['inherited_limits'] + report['limits']]
    return '\n'.join(lines) + '\n'


def encoded_outputs(report):
    return ((json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode('utf-8'),
            markdown(report).encode('utf-8'))


def main():
    if not __debug__:
        raise RuntimeError('Run without -O; assertions are required audit checks.')
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    paths = [ROOT / JSON_OUT, ROOT / MD_OUT]
    if args.write and any(p.exists() for p in paths):
        raise FileExistsError('Use a new output revision; existing reports must remain unchanged.')
    report = audit()
    payloads = encoded_outputs(report)
    if args.write:
        for path, raw in zip(paths, payloads):
            with path.open('xb') as handle:
                handle.write(raw)
    existing = [p.exists() for p in paths]
    if any(existing):
        assert all(existing), 'Incomplete publication: one output is missing.'
        for path, raw in zip(paths, payloads):
            assert path.read_bytes() == raw, 'Published output differs: ' + str(path)
    elif args.check:
        raise FileNotFoundError('No published008 outputs to compare; default computes read-only without requiring outputs.')
    recheck_inputs(report['source_hashes'])
    print(json.dumps(dict(records=244, rendered_codepoints=report['rendered_union']['count'],
        hangul=report['rendered_union']['hangul_count'], missing_union=report['current_missing_union']['count'],
        per_font={k: dict(records=v['record_count'], glyphs=v['demand']['count'], missing=v['missing_from_current']['count'])
                  for k, v in report['per_font_requirements'].items()},
        unchanged_inputs=len(report['source_hashes']), published_outputs_match=all(existing),
        json_sha256=sha(payloads[0]), markdown_sha256=sha(payloads[1])), ensure_ascii=True, indent=2))


if __name__ == '__main__':
    main()
