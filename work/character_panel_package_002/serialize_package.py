"""Serialize exact parent-authored panel wording. No prose generation or game output.

The standalone serializer binds its code, test suite, all source/context inputs and
the exact authoring. Candidate INF bytes exist only in local Python memory.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PACKAGE = 'work/character_panel_package_002'
SELF = PACKAGE + '/serialize_package.py'
TEST = PACKAGE + '/test_package.py'
FREEZE = PACKAGE + '/frozen_code.json'
ADMIN = PACKAGE + '/administrative_evidence/snapshot_manifest.json'
ADMIN_REPORT = PACKAGE + '/administrative_evidence/preservation_report.json'
LIVE_ADMIN = ('README.md', 'docs/STATUS.md')
PREVIOUS = 'work/character_panel_package_001'
PREVIOUS_PINS = {
    PREVIOUS + '/draft.json': '34890b1d0200920b4cf82435cc10c73aa4abb11572bf3dc41a77b8128dbfa6b4',
    PREVIOUS + '/context.json': '494a88659ed3eef73376d652f4778b8ed0c624b3a1ceb3c9883404a7becd7595',
    PREVIOUS + '/README.md': '48909c136f40fc48b2cbedf43967ef6d2cb0d34024e43eb557b8b5e47559477c',
    PREVIOUS + '/serialize_package.py': 'ca14a99d4dcc384eff7c3ed182fa5ee8073952cd02fb8d07ca1e3cc7d7c4f025',
    PREVIOUS + '/test_package.py': 'd3173896d0e24c956cb49bc99f6a908f96378961d9409bb8e9ce0e81243ff854',
    PREVIOUS + '/frozen_code.json': '3cdae2251b6ff1fcc382028afc9eaffb014dde4f2d3330768d9d2de30797c922',
}
AUTH = 'workspace/text/translation/character_panel_authored_001.json'
SOURCE = 'workspace/text/source/global_en_strings.json'
CONTEXT = 'work/analysis/character_panel_context_001/context.json'
CATALOG = 'workspace/text/reports/draft_worklist_012.json'
COMBAT = 'workspace/text/translation/combat_rules_rounds_authored_001.json'
TRAINING = 'workspace/text/translation/training_lessons_authored_002.json'
PINS = {
    ADMIN: '73441ba6c8f87e72bd3801886f055f4dd72d083a0c138a343627e6168a7c0c1b',
    AUTH: 'f0d2182e43371d890d5dc112812e64b2823d76ede89d09015699660a4b8c4751',
    SOURCE: '96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
    CONTEXT: 'e05f7da03405ed82e2023e747ad56323af640925a31b11ab41fb183866b53b40',
    CATALOG: 'b2b3f18773c478d3199001e16a968bb408f464b721a97e5c56074cceb890e0ab',
    COMBAT: 'c79f7c5b4ef159f8cc2a4f37f23a9dc65c2070b819b242556e051440e0ae1c2a',
    TRAINING: '0d2f066fe957a12a4d0de5559ff97f7df954e3d3f9a0d45352d5f58fda9e35b3',
    'workspace/text/translation/ko_strings.json': 'd6086bbbfb8faa237c444ddcff95614c8f287e06523537d1f231b1f1e7045c24',
}
FALSE_FLAGS = dict(human_approval=False, wording_approved=False,
    presentation_approved=False, independent_review_completed=False,
    selected_for_build=False, selected_for_product_build=False,
    selected_for_development_build=False, selected_for_release_build=False,
    distribution_eligible=False, runtime_verified=False,
    glyph_coverage_verified=False, layout_verified=False)
ACTORS = ('LAM', 'NINJA', 'CHOP', 'SPANKY', 'LUCY', 'CHIKI', 'CAPTAIN', 'XUITAN', 'ANG_WU')
DETAIL_ACTORS = ('LAM', 'NINJA', 'CHOP', 'SPANKY', 'LUCY', 'MONKEY', 'CAPTAIN', 'XUI', 'SHAO')
LABEL_KEYS = ('IDS_SC_TITLE_NAME', 'IDS_SC_TITLE_STYLE', 'IDS_SC_TITLE_SPECIAL')
UNIT_KEYS = tuple((f'PLAYER_{actor}', f'IDS_SC_{detail}_STYLE',
    'IDS_SC_CAPTAIIN_SPECIAL' if actor == 'CAPTAIN' else f'IDS_SC_{detail}_SPECIAL')
    for actor, detail in zip(ACTORS, DETAIL_ACTORS))
EXPECTED_IDS = tuple('global_en:' + key for key in LABEL_KEYS) + tuple(
    'global_en:' + key for keys in UNIT_KEYS for key in keys[1:])
LINE = re.compile(r'(?P<prefix>(?P<key>[A-Za-z0-9_]+)\s*=\s*")(?P<value>.*)(?P<suffix>"\s*)', re.DOTALL)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode('utf-8')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON property: ' + key)
        result[key] = value
    return result


def strict(raw):
    def invalid(value):
        raise ValueError('Non-finite JSON value: ' + value)
    return json.loads(raw, object_pairs_hook=unique, parse_constant=invalid)


def freeze_code(root=ROOT):
    path = root / FREEZE
    require(not path.exists(), 'Refusing existing code freeze')
    payload = encoded(dict(schema_version=1, purpose='Freeze code before outputs and reproduction',
        files={p: sha((root / p).read_bytes()) for p in (SELF, TEST)}))
    with path.open('xb') as handle:
        handle.write(payload)
    require(path.read_bytes() == payload, 'Code freeze readback differs')
    return sha(payload)


def validate_units(ctx):
    units = ctx['whole_units']
    require(len(units) == 9, 'Exactly nine whole actor units required')
    for i, (unit, actor, keys) in enumerate(zip(units, ACTORS, UNIT_KEYS)):
        require(unit['unit_id'] == 'character_panel/' + actor and unit['actor_index'] == i,
                'Actor identity/order changed')
        require(unit['name_style_special_keys'] == list(keys), 'Whole-unit keys differ')
        require(unit['labels'] == list(LABEL_KEYS), 'Shared labels differ')
        order = [LABEL_KEYS[0], keys[0], LABEL_KEYS[1], keys[1], LABEL_KEYS[2], keys[2]]
        require(unit['consumption_order'] == order, 'Six-object consumption order differs')
        require(set(unit['name_source_by_language']) == {'en', 'fr', 'de'}, 'Name comparison incomplete')
        require(unit['existing_name_draft']['id'] == 'global_en:' + keys[0], 'Name identity differs')
        require(unit['biography_link'] in ctx['existing_context']['biographies'], 'Missing biography context')
    rows = ctx['source_records']
    require(len(rows) == 21 and {r['id'] for r in rows} == set(EXPECTED_IDS), 'Context panel scope differs')
    require(len(ctx['existing_context']['biographies']) == 9, 'Nine biographies required')
    require(len(ctx['existing_context']['names_artifact']['entries']) == 18, 'Eighteen existing names required')


def validate_authoring(authored, ctx):
    require(authored['human_approval'] is False and authored['selected_for_build'] is False,
            'Authored approval/build state changed')
    require(authored['context'] == CONTEXT and authored['context_sha256'] == PINS[CONTEXT],
            'Author context binding differs')
    entries = authored['entries']
    require(len(entries) == 21, 'Exactly 21 authored entries required; partial unit rejected')
    require(all(set(e) == {'id', 'draft_text'} for e in entries), 'Unexpected authored fields')
    require(tuple(e['id'] for e in entries) == EXPECTED_IDS, 'Authored scope/order/duplicate differs')
    validate_units(ctx)
    return {e['id']: e['draft_text'] for e in entries}


def check_text(source, target):
    require(isinstance(target, str) and bool(target), 'Nonempty exact authored string required')
    target.encode('utf-16le')
    require(not any(ord(c) < 32 for c in target), 'Raw control character forbidden')
    prefix = '<0.9>' if source.startswith('<0.9>') else ''
    require(target.startswith(prefix), 'Missing protected prefix')
    body = target[len(prefix):]
    require(body and not any(c in body for c in '<>\\{}%'), 'Unexpected, moved or repeated markup')
    require(source.count('"') == target.count('"'), 'Quote count differs')
    require(re.findall(r'[0-9]+', source) == re.findall(r'[0-9]+', target), 'Protected numeric sequence differs')
    require(len(source) - len(source.rstrip(' ')) == len(target) - len(target.rstrip(' ')),
            'Trailing spaces differ')
    require(source.count('\xa0') == target.count('\xa0'), 'Nonbreaking spaces differ')
    return dict(status='PASS', protected_tokens=[prefix] if prefix else [],
        token_at_value_start=bool(prefix), authored_utf16_units=len(target.encode('utf-16le')) // 2,
        prose_utf16_units=len(body.encode('utf-16le')) // 2,
        prose_utf8_sha256=sha(body.encode('utf-8')), exact_authored_utf8_sha256=sha(target.encode('utf-8')),
        measurement_scope='Code-unit count only; not measured width, coverage, capacity or screen fit',
        **FALSE_FLAGS)


def parse_inf(raw):
    require(raw[:2] == b'\xff\xfe', 'INF BOM differs')
    lines = raw[2:].decode('utf-16le').splitlines(keepends=True)
    require(lines and lines[0] == '[strings]\r\n', 'INF header differs')
    rows = []
    pos = 2 + len(lines[0].encode('utf-16le'))
    seen = set()
    for line in lines[1:]:
        match = LINE.fullmatch(line)
        require(match is not None, 'Unparseable physical record')
        key = match['key']
        require(key not in seen, 'Duplicate physical key')
        seen.add(key)
        size = len(line.encode('utf-16le'))
        rows.append(dict(key=key, prefix=match['prefix'], raw_value=match['value'], suffix=match['suffix'],
            line_offset=pos, line_size=size, raw_line_hex=raw[pos:pos + size].hex()))
        pos += size
    require(pos == len(raw), 'Unparsed source suffix')
    return rows


def validate_baseline(base, raw):
    require(base['source_sha256'] == sha(raw), 'Baseline source SHA differs')
    rows, parsed = base['records'], parse_inf(raw)
    require(base['record_count'] == len(rows) == len(parsed) == 1115, 'Full 1115-row denominator differs')
    seen = set()
    for row, actual in zip(rows, parsed):
        require(row['id'] == 'global_en:' + actual['key'] and row['id'] not in seen,
                'Baseline identity/order/duplicate differs')
        seen.add(row['id'])
        require(all(row[key] == value for key, value in actual.items()), 'Baseline raw/prose/framing differs')
    return rows


def recompose(raw, rows, proposals):
    require(not set(proposals) - {r['id'] for r in rows}, 'Unknown proposal ID')
    result, pos = bytearray(), 0
    for row in rows:
        start, end = row['line_offset'], row['line_offset'] + row['line_size']
        require(pos <= start <= end <= len(raw), 'Overlapping/out-of-range source spans')
        require(raw[start:end].hex() == row['raw_line_hex'], 'Source raw span differs')
        result.extend(raw[pos:start])
        if row['id'] in proposals:
            check_text(row['raw_value'], proposals[row['id']])
            result.extend((row['prefix'] + proposals[row['id']] + row['suffix']).encode('utf-16le'))
        else:
            result.extend(raw[start:end])
        pos = end
    result.extend(raw[pos:])
    return bytes(result)


def verify_reparse(raw, rows, proposals):
    parsed = parse_inf(raw)
    require(len(parsed) == len(rows) == 1115, 'Candidate denominator differs')
    untouched = 0
    for row, actual in zip(rows, parsed):
        for key in ('key', 'prefix', 'suffix'):
            require(row[key] == actual[key], 'Candidate identity/order/framing differs')
        require(actual['raw_value'] == proposals.get(row['id'], row['raw_value']), 'Candidate prose differs')
        if row['id'] not in proposals:
            require(row['raw_line_hex'] == actual['raw_line_hex'], 'Untouched source record changed')
            untouched += 1
    return untouched


def build(root=ROOT):
    inputs, cache = {}, {}

    def read(path, pin=None, size=None):
        if path not in cache:
            cache[path] = (root / path).read_bytes()
        raw = cache[path]
        digest = sha(raw)
        require(pin is None or digest == pin, 'Pinned input changed: ' + path)
        require(size is None or len(raw) == size, 'Input size changed: ' + path)
        require(path not in inputs or inputs[path] == digest, 'Conflicting input binding: ' + path)
        inputs[path] = digest
        return raw

    def load(path):
        return strict(read(path, PINS.get(path)))

    freeze = load(FREEZE)
    require(set(freeze['files']) == {SELF, TEST}, 'Frozen code file set differs')
    for path, digest in freeze['files'].items():
        read(path, digest)
    for path, digest in PINS.items():
        read(path, digest)
    for path, digest in PREVIOUS_PINS.items():
        read(path, digest)
    admin = load(ADMIN)
    require(admin['live_administrative_files_are_reproduction_dependencies'] is False,
            'Live progress documents must not be reproduction dependencies')
    require(tuple(item['live_path'] for item in admin['files']) == LIVE_ADMIN,
            'Administrative evidence scope differs')
    for item in admin['files']:
        require(item['snapshot_path'].startswith(PACKAGE + '/administrative_evidence/'),
                'Administrative snapshot outside immutable package')
        read(item['snapshot_path'], item['snapshot_sha256'], item['size'])
    authored, source, ctx, catalog, combat, training = [load(p) for p in (AUTH, SOURCE, CONTEXT, CATALOG, COMBAT, TRAINING)]
    previous_draft = load(PREVIOUS + '/draft.json')
    previous_context = load(PREVIOUS + '/context.json')
    require(previous_draft['entries'] == authored['entries'] and previous_draft['notes'] == authored['notes'],
            'Package revision must not change previous prose or notes')
    require(previous_context['exact_source_context'] == ctx and previous_context['exact_authored_input'] == authored,
            'Package revision source/context identity differs')
    require(len(ctx['inputs']) == 93, 'Source context dependency count differs')
    for item in ctx['inputs']:
        read(item['path'], item['sha256'], item['size'])
    proposals = validate_authoring(authored, ctx)
    raw = read(source['source_path'], source['source_sha256'])
    rows = validate_baseline(source, raw)
    byid = {r['id']: r for r in rows}
    context_by_id = {r['id']: r for r in ctx['source_records']}
    existing_ids = {r['id'] for r in catalog['records']}
    require(len(existing_ids) == len(catalog['records']) == catalog['authored_unique_primary_records'] == 573,
            'Catalog012 denominator differs')
    require(not existing_ids.intersection(proposals), 'Panel overlaps existing catalog')
    for excluded, count in ((combat, 16), (training, 58)):
        ids = [e['id'] for e in excluded['entries']]
        require(len(ids) == len(set(ids)) == count, 'Excluded batch denominator/duplicate differs')
        require(not set(ids).intersection(proposals), 'Panel overlaps excluded pending batch')

    def verify_record(row, lang, full=True):
        path = 'extracted/jam/global_' + lang + '/strings.inf'
        source_bytes = read(path)
        start, size = row['line_offset'], row['line_size']
        actual = source_bytes[start:start + size]
        require(actual.hex() == row['raw_line_hex'], 'Multilingual raw line differs: ' + row['id'])
        require(actual == (row['prefix'] + row['raw_value'] + row['suffix']).encode('utf-16le'),
                'Multilingual framing/value differs')
        require(row['id'] == 'global_' + lang + ':' + row['key'], 'Multilingual identity differs')
        if full:
            file = row['source_file']
            require(file['path'] == path, 'Source path differs')
            read(path, file['sha256'], file['size'])
            container = read('extracted/disc/' + file['container'], file['container_sha256'])
            offset = file['container_offset']
            require(container[offset:offset + len(source_bytes)] == source_bytes, 'Container source region differs')
            require(sha(actual) == row['raw_line_sha256'], 'Source line hash differs')
            value = row['raw_value'].encode('utf-16le')
            require(value.hex() == row['value_utf16le_hex'] and sha(value) == row['value_utf16le_sha256'],
                    'Source value bytes/hash differ')
            controls = [dict(token='<0.9>', utf16le_hex='<0.9>'.encode('utf-16le').hex(),
                policy='preserve_exact_prefix_in_this_package')] if row['raw_value'].startswith('<0.9>') else []
            prose = row['raw_value'][5:] if controls else row['raw_value']
            require(row['controls'] == controls and row['prose_body'] == prose,
                    'Source control/prose boundary differs')
            require(row['prose_utf8_sha256'] == sha(prose.encode('utf-8')), 'Source prose hash differs')

    entries = []
    for index, row in enumerate(rows):
        if row['id'] not in proposals:
            continue
        triple = context_by_id[row['id']]
        require(set(triple['languages']) == {'en', 'fr', 'de'}, 'Incomplete comparison languages')
        for lang, record in triple['languages'].items():
            verify_record(record, lang)
        require(all(triple['languages']['en'][key] == value for key, value in row.items()),
                'Context vs baseline source identity differs')
        value = proposals[row['id']]
        entries.append(dict(id=row['id'], wording_id='character-panel-draft-001:' + row['id'],
            source_record_index=index, source_record=copy.deepcopy(row), same_disc_comparison=copy.deepcopy(triple['languages']),
            exact_authored_text=value, mechanical_checks=check_text(row['raw_value'], value),
            source_context_record_index=next(i for i, r in enumerate(ctx['source_records']) if r['id'] == row['id']),
            authored_entry_index=EXPECTED_IDS.index(row['id']), state='needs_independent_review', **FALSE_FLAGS))

    name_refs = []
    catalog_by_id = {r['id']: r for r in catalog['records']}
    names = {r['id']: r for r in ctx['existing_context']['names_artifact']['entries']}
    for unit in ctx['whole_units']:
        for lang, row in unit['name_source_by_language'].items():
            verify_record(row, lang, full=False)
        for field in ('existing_name_draft', 'existing_short_name_draft'):
            name = unit[field]
            require(names[name['id']] == name, 'Existing name context differs')
            require(catalog_by_id[name['id']]['draft_text'] == name['draft_text'], 'Current catalog name prose differs')
            name_refs.append(copy.deepcopy(catalog_by_id[name['id']]))
    require(len(name_refs) == len({r['id'] for r in name_refs}) == 18, 'Name context reference scope differs')
    for bio in ctx['existing_context']['biographies'].values():
        for lang, record in bio['source_by_language'].items():
            source_info = record['source']
            data = read(source_info['path'], source_info['sha256'], source_info['size'])
            require(data.hex() == record['raw_hex'], 'Complete biography bytes differ')

    noop = recompose(raw, rows, {})
    require(noop == raw and verify_reparse(noop, rows, {}) == 1115, 'Exact no-op roundtrip failed')
    candidate = recompose(raw, rows, proposals)
    untouched = verify_reparse(candidate, rows, proposals)
    require(untouched == 1094, 'Untouched denominator differs')
    controls = sum(len(e['mechanical_checks']['protected_tokens']) for e in entries)
    require(controls == 18, 'Exactly 18 protected prefixes required')
    checks = dict(status='PASS', authored_records=21, shared_labels=3, complete_actor_units=9,
        style_special_records=18, protected_prefixes=controls, comparison_source_records=63,
        existing_name_context_records=18, complete_biographies=9, total_source_records=1115,
        untouched_source_records=untouched, no_op_exact_roundtrip=True, memory_only_reparse=True,
        physical_source_order_preserved=True, exact_authored_unit_order_preserved=True,
        current_catalog_records=573, overlapping_catalog_ids=0, excluded_combat_records=16,
        excluded_training_records=58, pending_batches_included=False,
        simulation_sha256=sha(candidate), simulation_size=len(candidate), INF_emitted=False,
        max_authored_utf16_units=max(e['mechanical_checks']['authored_utf16_units'] for e in entries),
        independent_semantic_review=False, **FALSE_FLAGS)
    draft = dict(schema_version=1, draft_id='character-panel-draft-001',
        purpose='Exact parent-authored 21 serialized without prose edits; isolated unapproved review package',
        source_baseline=SOURCE, source_baseline_sha256=PINS[SOURCE],
        context_package=PACKAGE + '/context.json', authored_path=AUTH, authored_sha256=PINS[AUTH],
        authored_by=authored['authored_by'], entries=copy.deepcopy(authored['entries']), notes=copy.deepcopy(authored['notes']),
        packaging_revision='002; same wording identity as package001, no new wording choice',
        entry_order='Exact authored whole-actor-unit order, not physical INF order',
        state='in_progress_unapproved', independent_review_status='pending', **FALSE_FLAGS)
    draft_bytes = encoded(draft)
    package = dict(schema_version=1, package_id='character-panel-package-002',
        serializer=SELF, serializer_sha256=inputs[SELF], tests=TEST, tests_sha256=inputs[TEST],
        frozen_code_path=FREEZE, frozen_code_sha256=inputs[FREEZE],
        draft_path=PACKAGE + '/draft.json', draft_sha256=sha(draft_bytes),
        authored_binding=dict(path=AUTH, sha256=PINS[AUTH]), exact_authored_input=copy.deepcopy(authored),
        source_context_binding=dict(path=CONTEXT, sha256=PINS[CONTEXT]),
        previous_package_binding=dict(package_path=PREVIOUS, files=PREVIOUS_PINS,
            unchanged=True, exact_prose_notes_and_source_context_preserved=True,
            reason='Make administrative dependency classification and simulated-progress tests explicit; package001 already excluded live progress-file pins'),
        administrative_evidence_binding=dict(manifest_path=ADMIN, manifest_sha256=PINS[ADMIN],
            exact_snapshot_manifest=copy.deepcopy(admin),
            snapshots_are_semantic_inputs=False, immutable_snapshot_integrity_checked=True,
            live_progress_files=list(LIVE_ADMIN), live_progress_files_read_by_reproduction=False,
            live_progress_files_pinned_by_reproduction=False,
            preservation_report_path=ADMIN_REPORT, preservation_report_required_for_reproduction=False,
            contract='Before/after evidence is a historical observation of this packaging run. Later live progress updates are nonsemantic and do not invalidate reproduction.'),
        exact_source_context=copy.deepcopy(ctx), source_baseline_binding=dict(path=SOURCE, sha256=PINS[SOURCE]),
        entries=entries, entry_order='Physical EN INF order. Exact embedded source context retains its original logical actor order.',
        authored_order=list(EXPECTED_IDS), physical_source_order=[e['id'] for e in entries],
        complete_actor_units=copy.deepcopy(ctx['whole_units']),
        current_catalog_binding=dict(path=CATALOG, sha256=PINS[CATALOG], record_count=573, overlapping_ids=0),
        existing_name_context_references=name_refs,
        excluded_pending_batches=[dict(path=p, sha256=PINS[p], record_count=n, overlapping_ids=0, included=False)
            for p, n in ((COMBAT, 16), (TRAINING, 58))],
        mechanical_checks=checks, input_sha256=inputs, independent_review_status='pending', **FALSE_FLAGS,
        limits=[
            'Live project README.md and docs/STATUS.md are progress files, not semantic or reproduction dependencies. Their immutable snapshots support audit evidence only.',
            'The separate administrative preservation report records the packaging-run before/after observation; it does not require later live progress files to match.',
            'Package001 remains unchanged, including its code, frozen bindings and review outputs. This revision preserves its wording identity and exact 21 prose strings.',
            'No Korean prose is drafted, edited, normalized, selected or approved by this serializer.',
            'The complete original authoring and context, including every note and source limit, are preserved unchanged as data.',
            'New proposal and review records contain only panel21. Existing names and biographies are supporting context, not new selections.',
            'All 18 <0.9> prefixes and the structural CAPTAIIN key typo are exact. Manual evidence gives generic terminology, not exact technique translations.',
            'Mechanical serialization validation is not independent semantic review, human approval or an attestation of official translations.',
            'Real ORNATE styles and fixed geometry are source evidence, not safe Korean width, glyph coverage or final screen-fit proof.',
            'No animation, damage, homing, count, exact gameplay effect or runtime behavior is inferred.',
            'The candidate INF is memory only; no INF, JAM, XBE, font, ISO, canonical, catalog or project README/STATUS is written.',
            'The package creates only new review files. No UI, emulator, process, window, focus or input operations are performed.',
            'Physical source order and authored logical unit order are explicitly distinct. Every one of 1094 unselected source records remains byte-exact.',
            'All current package approval, build-selection, runtime, coverage, layout and distribution flags remain false; independent review is pending.',
        ])
    doc = '\n'.join([
        '# Character panel draft package 002', '',
        'Exact parent-authored 21-entry review package: 3 shared labels and 18 style/special names across 9 whole actors. No wording edits or selection.', '',
        'draft.json retains exact authored actor-unit order and notes. context.json retains the complete authoring and complete source-context object, plus review entries in physical English INF order. These orders intentionally differ.', '',
        'All EN/FR/DE panel values, existing full/short names and nine biographies, manual evidence and its limits, real ORNATE styles, geometry, consumer evidence and source hashes are retained. Existing context is not newly selected wording.', '',
        'Mechanical result: exact 1115-row no-op roundtrip and full candidate reparse in memory only; 1094 unselected raw rows unchanged, 18 protected <0.9> prefixes and CAPTAIIN key spelling preserved. Catalog012 remains 573 rows; pending combat16 and training58 are excluded.', '',
        'Validation is not independent semantic review. Named techniques are not official Korean-manual wording. No animation mechanics, glyph coverage, safe visual width, layout, runtime, human approval or distribution eligibility is claimed.', '',
        'All approval, build-selection, runtime, coverage, layout and distribution flags for this package are false. Independent semantic review remains pending.', '',
        'Package002 preserves package001 and the same character-panel-draft-001 wording identity. This is an explicit dependency/audit-contract revision, not a prose revision. Package001 already excluded live administrative pins.', '',
        'Live project README.md and docs/STATUS.md are administrative progress files, not semantic or reproduction inputs. Named immutable copies and their manifest under administrative_evidence preserve historical before-state evidence. Only these immutable copies are integrity-bound; --check never reads or pins the live progress documents.', '',
        'administrative_evidence/preservation_report.json separately records before/after preservation during this packaging run. It is not required for reproduction, and later progress-only updates do not invalidate this package. Source, context, exact prose, canonical text and frozen code guards remain enforced.', '',
        'No INF, JAM, XBE, font or ISO is emitted. No existing project file, canonical text, catalog, project README or STATUS is changed. Only files in this new review package are created. No UI/emulator/process/window/focus/input operations.', '',
        'Reproduction from the project root:',
        'python -B work/character_panel_package_002/serialize_package.py --check',
        'python -B work/character_panel_package_002/test_package.py', '',
        'The code and tests are frozen before output generation in frozen_code.json. --check recreates all three deliverables in memory and demands byte equality. Default validates without writing. --write creates all outputs only when all are absent; existing outputs are never overwritten. --freeze also refuses existing freeze records.', '',
        'Every source/context dependency, exact authoring, catalog012 and excluded batch is hash-bound. Drift or missing inputs fail closed. Retain the original inputs, including archival-manual files at their recorded paths, to reproduce this package.', '',
    ])
    require(not set(LIVE_ADMIN).intersection(inputs), 'Live administrative files leaked into reproduction inputs')
    for path, digest in inputs.items():
        require(sha((root / path).read_bytes()) == digest, 'Input changed during serialization: ' + path)
    return {root / PACKAGE / 'draft.json': draft_bytes,
            root / PACKAGE / 'context.json': encoded(package),
            root / PACKAGE / 'README.md': doc.encode('utf-8')}, checks


def write_new(outputs):
    require({p.name for p in outputs} == {'draft.json', 'context.json', 'README.md'}, 'Unexpected output set')
    require(not any(p.exists() for p in outputs), 'Refusing existing package outputs')
    for path, raw in outputs.items():
        with path.open('xb') as handle:
            handle.write(raw)
        require(path.read_bytes() == raw, 'Output readback differs: ' + str(path))


def check_existing(outputs):
    for path, raw in outputs.items():
        require(path.read_bytes() == raw, 'Regeneration differs: ' + str(path))


def record_administrative_after(root=ROOT):
    """Separate one-time audit. Never called by build, --check or reproduction."""
    target = root / ADMIN_REPORT
    require(not target.exists(), 'Refusing existing administrative preservation report')
    raw = (root / ADMIN).read_bytes()
    require(sha(raw) == PINS[ADMIN], 'Administrative snapshot manifest drift')
    manifest = strict(raw)
    rows = []
    for item in manifest['files']:
        require(item['live_path'] in LIVE_ADMIN, 'Unexpected live administrative file')
        before = (root / item['snapshot_path']).read_bytes()
        require(sha(before) == item['snapshot_sha256'], 'Immutable administrative snapshot drift')
        after = (root / item['live_path']).read_bytes()
        rows.append(dict(live_path=item['live_path'], immutable_before_snapshot=item['snapshot_path'],
            before_sha256=sha(before), after_sha256=sha(after), unchanged_during_packaging=before == after,
            later_live_updates_invalidate_reproduction=False))
    report = dict(schema_version=1, kind='historical_administrative_preservation_observation',
        package_id='character-panel-package-002', source_snapshot_manifest=ADMIN,
        source_snapshot_manifest_sha256=PINS[ADMIN], files=rows,
        all_unchanged_during_packaging=all(r['unchanged_during_packaging'] for r in rows),
        semantic_validation=False, required_for_package_reproduction=False,
        observation_scope='Only the before/after moments of this packaging run; not a future pin on live progress documents',
        frozen_output_sha256={str(path.relative_to(root)).replace('\\', '/'): sha(path.read_bytes())
            for path in (root / PACKAGE / 'draft.json', root / PACKAGE / 'context.json', root / PACKAGE / 'README.md')})
    payload = encoded(report)
    with target.open('xb') as handle:
        handle.write(payload)
    require(target.read_bytes() == payload, 'Administrative report readback differs')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--freeze', action='store_true')
    modes.add_argument('--write', action='store_true')
    modes.add_argument('--check', action='store_true')
    modes.add_argument('--record-administrative-after', action='store_true')
    args = parser.parse_args()
    if args.freeze:
        print(json.dumps(dict(frozen_code_sha256=freeze_code()), indent=2))
    elif args.record_administrative_after:
        print(json.dumps(record_administrative_after(), indent=2))
    else:
        outputs, checks = build()
        if args.write:
            write_new(outputs)
        if args.check:
            check_existing(outputs)
        print(json.dumps(dict(checks=checks,
            artifacts={str(p.relative_to(ROOT)): sha(raw) for p, raw in outputs.items()},
            byte_exact_reproduction_verified=args.check), indent=2))
