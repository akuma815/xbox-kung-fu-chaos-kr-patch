"""Immutable file-only serialization of exactly 58 parent-authored training entries.

No prose generation, source rewrite, asset output, catalog update or UI work.
Freeze code first, then validate or write new review-only JSON artifacts.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SELF = 'work/training_lessons_package_001/serialize_package.py'
TEST = 'work/training_lessons_package_001/test_package.py'
FREEZE = 'work/training_lessons_package_001/frozen_code.json'
AUTH = 'workspace/text/translation/training_lessons_authored_002.json'
OLD_AUTH = 'workspace/text/translation/training_lessons_authored_001.json'
SOURCE = 'workspace/text/source/global_en_strings.json'
CONTEXT = 'work/combat_training_context_001/combat_training_context_001.json'
ERRATUM = 'work/combat_training_context_erratum_001/erratum.json'
ERRATUM_HELPER = 'work/combat_training_context_erratum_001/build_erratum.py'
CATALOG = 'workspace/text/reports/draft_worklist_012.json'
COMBAT = 'work/combat_rules_rounds_package_001/draft.json'
HELPER = 'workspace/scripts/preflight_draft_text_001.py'
TRANSITIVE = 'workspace/scripts/prepare_translation_context.py'
CODE_FILES = (SELF, TEST, HELPER, TRANSITIVE, ERRATUM_HELPER)
PINS = {
    AUTH: '0d2f066fe957a12a4d0de5559ff97f7df954e3d3f9a0d45352d5f58fda9e35b3',
    OLD_AUTH: '8795698699c5a7cd6e665778fd4be4a4ec7f8471b7fc05adf7c58187e9848fc9',
    SOURCE: '96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
    CONTEXT: 'ddd7b8515cd512d6b04d19e0c0c8f2c5a919cac0c3dd3b056633f6a6872686b6',
    ERRATUM: 'c346e8fd514fd2849bcb81d319ea5bfd20935d3684f3009f394af0b59d725778',
    ERRATUM_HELPER: 'bcd91fdb556e6f928e0c31763bbfa5753aa5227d9499f72675364b9ce2a72895',
    CATALOG: 'b2b3f18773c478d3199001e16a968bb408f464b721a97e5c56074cceb890e0ab',
    COMBAT: 'f642f73d4c6ebeacfbd6ce723c68215663e91be377712e83ac19aa86cd1a8706',
    HELPER: '044b12b3ad47e45b778c93e57c390d5220130875d9561e5307879d29df8685a8',
    TRANSITIVE: '77d9196d0725bf2bf94d045f5b78f8dc0862c5dd443676592d64308f655b63d0',
}
FALSE_FLAGS = dict(human_approval=False, wording_approved=False, layout_approved=False,
    presentation_approved=False, selected_for_build=False, selected_for_development_build=False,
    selected_for_release_build=False, distribution_eligible=False, runtime_verified=False)
EXTRA_REFERENCE_KEYS = (
    'TIT_NC_SURVIVAL_1_TITLE', 'IDS_KUNGFU_DELETED_TITLE', 'TIT_KUNGFU_DELETED_TITLE',
    'IDS_FOREST_DELETED_TITLE', 'TIT_FOREST_DELETED_TITLE',
    'IDS_ADVENTURE_DELETED_TITLE', 'TIT_ADVENTURE_DELETED_TITLE',
    'IDS_MAIN_MENU_BUTTON_FREE', 'IDS_PAUSE_BUTTON_CONTROL', 'CONTROLLER_AUTOBLOCK_TITLE',
)
LOCK_REFERENCES = {
    'LOCK_NC_TRAINING_1': 'TIT_NC_SURVIVAL_1_TITLE',
    'LOCK_NC_TRAINING_2': 'TIT_KUNGFU_DELETED_TITLE',
    'LOCK_NC_TRAINING_3': 'TIT_FOREST_DELETED_TITLE',
    'LOCK_NC_TRAINING_4': 'TIT_ADVENTURE_DELETED_TITLE',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON property: ' + key)
        result[key] = value
    return result


def strict(raw):
    return json.loads(raw, object_pairs_hook=unique)


def pinned_read(root, path, digest=None):
    raw = (root / path).read_bytes()
    require(digest is None or sha(raw) == digest, 'Pinned input changed: ' + path)
    return raw


def freeze_code():
    require(not (ROOT / FREEZE).exists(), 'Frozen code manifest already exists')
    require(not any((HERE / name).exists() for name in ('draft.json', 'context.json')),
            'Outputs exist before code freeze')
    records = {p: sha(pinned_read(ROOT, p, PINS.get(p))) for p in CODE_FILES}
    value = dict(schema_version=1, purpose='Freeze serializer and tests before outputs',
                 code_sha256=records, **FALSE_FLAGS)
    raw = encoded(value)
    with (ROOT / FREEZE).open('xb') as handle:
        handle.write(raw)
    require((ROOT / FREEZE).read_bytes() == raw, 'Freeze readback differs')
    return sha(raw)


def check_text(source, draft, scan):
    require(isinstance(draft, str) and bool(draft), 'Expected nonempty authored string')
    require(not any(ord(c) < 32 for c in draft), 'Physical control character not allowed')
    source_controls = re.findall(r'\\.', source)
    require(source_controls == re.findall(r'\\.', draft), 'Control tokens/order differ')
    require(re.findall(r'[0-9]+', source) == re.findall(r'[0-9]+', draft), 'Decimal sequences differ')
    require(source.count('"') == draft.count('"'), 'Internal ASCII quote count differs')
    a, b = source.split('\\n'), draft.split('\\n')
    require(len(a) == len(b), 'Logical row count differs')
    for x, y in zip(a, b):
        require((x == '') == (y == ''), 'Empty logical row differs')
        require(x.count('\xa0') == y.count('\xa0'), 'NBSP count differs per row')
        require(len(x) - len(x.rstrip(' ')) == len(y) - len(y.rstrip(' ')), 'Trailing spaces differ per row')
        require(x.count('"') == y.count('"'), 'Internal quote row differs')
    require(scan(source) == scan(draft), 'Project scanner token/blank-row identity differs')
    return dict(status='PASS', literal_controls=source_controls, ascii_quotes=source.count('"'),
        decimal_sequence=re.findall(r'[0-9]+', source), logical_rows=len(a),
        empty_row_indices=[i for i, x in enumerate(a) if not x],
        row_trailing_spaces=[len(x) - len(x.rstrip(' ')) for x in a],
        row_nbsp_counts=[x.count('\xa0') for x in a], nbsp_count=source.count('\xa0'),
        max_authored_row_utf16_units=max(len(x.encode('utf-16le')) // 2 for x in b),
        glyph_coverage_verified=False, layout_verified=False)


def validate_units(ctx, proposals, source_rows):
    """Reject partial units, reordered source scope, support overlap and empty inserts."""
    from build_erratum import validate_corrected_context
    validate_corrected_context(ctx)
    expected = ['global_en:' + key for key in ctx['authoring_scope']['new_authoring_candidate_keys']]
    require(len(expected) == len(set(expected)) == 58, 'Context exact58 scope differs')
    require(set(proposals) == set(expected), 'Authored exact scope differs')
    source_order = [r['id'] for r in source_rows if r['id'] in proposals]
    require(source_order == expected, 'Candidate order is not source order')
    records = {r['key']: r for r in ctx['records']}
    require(len(records) == len(ctx['records']) == 200, 'Complete corrected context record count differs')
    units = ctx['training_units']
    require(len(units) == 15 and [u['table_index'] for u in units] == list(range(15)), 'Partial training unit population')
    unit_keys = set()
    membership = {}
    for index, unit in enumerate(units):
        require(unit['id'] == 'training-slot:' + str(index), 'Training stable ID differs')
        require([r['role'] for r in unit['sequence']] == ['initial', 'fail', 'win'], 'Partial initial/fail/win unit')
        keys = [r['key'] for r in unit['sequence'] if r['key']]
        keys += unit['related_subtitle_keys'] + unit['dynamic_subtitle_source_order']
        for row in unit['sequence']:
            if not row['key']:
                require(row['presence'] == 'no_named_key', 'Unnamed key state differs')
            else:
                require(row['key'] in records, 'Unit source record missing')
                require(row['presence'] == records[row['key']]['languages']['en']['presence'], 'Unit presence differs')
        for key in keys:
            require(key in records, 'Complete training support missing: ' + key)
            unit_keys.add(key)
            membership.setdefault(key, []).append(unit['id'])
    nodes = ctx['nc_training_units']
    require(len(nodes) == 4, 'Partial NC unit population')
    for index, node in enumerate(nodes, 1):
        require(set(node['roles']) == {'formatted_title', 'plain_title', 'description', 'lock', 'unlock_success'},
                'Partial NC role population')
        require(node['roles']['lock'] == 'LOCK_NC_TRAINING_' + str(index), 'NC node source order differs')
        for key in node['roles'].values():
            require(key in records, 'Complete NC source record missing')
            unit_keys.add(key)
            membership.setdefault(key, []).append('nc-training-node:' + str(index))
    require(set(expected) <= {'global_en:' + key for key in unit_keys}, 'Orphan authored record')
    exclusions = ['existing_catalog_support_only', 'excluded_empty_source_keys',
                  'excluded_placeholder_keys', 'held_no_direct_key_consumer', 'pending_authored_combat_keys']
    for field in exclusions:
        require(not set(expected) & {'global_en:' + k for k in ctx['authoring_scope'][field]}, 'Scope overlaps ' + field)
    for identity in expected:
        require(records[identity.split(':', 1)[1]]['languages']['en']['presence'] == 'present_nonempty',
                'Empty/missing source cannot receive authored content')
    return membership


def build(root=ROOT):
    inputs = {}
    def read(path, digest=None):
        raw = pinned_read(root, path, digest)
        current = sha(raw)
        require(path not in inputs or inputs[path] == current, 'Input changed while reading: ' + path)
        inputs[path] = current
        return raw
    def load(path, digest=None):
        return strict(read(path, digest if digest is not None else PINS.get(path)))
    freeze = load(FREEZE)
    require(set(freeze['code_sha256']) == set(CODE_FILES), 'Code freeze incomplete')
    for path, digest in freeze['code_sha256'].items():
        read(path, digest)
    for path, digest in PINS.items():
        read(path, digest)
    # Import the established full-record lexer/recomposer only after byte binding.
    sys.path.insert(0, str(root / 'workspace/scripts'))
    from preflight_draft_text_001 import recompose, verify_parse, scan
    sys.path.insert(0, str(root / 'work/combat_training_context_erratum_001'))
    from build_erratum import apply_erratum
    authored, old, source, historical_ctx, catalog, combat = [load(p) for p in (AUTH, OLD_AUTH, SOURCE, CONTEXT, CATALOG, COMBAT)]
    erratum = load(ERRATUM)
    for path, digest in erratum['input_sha256'].items():
        read(path, digest)
    ctx = apply_erratum(historical_ctx, erratum)
    require(authored['human_approval'] is False and authored['selected_for_build'] is False, 'Author approval state differs')
    require(authored['context'] == CONTEXT and authored['context_sha256'] == PINS[CONTEXT], 'Author context binding differs')
    require(authored['supersedes_authored_file']['path'] == OLD_AUTH and
            authored['supersedes_authored_file']['sha256'] == PINS[OLD_AUTH], 'Historical author binding differs')
    for path, digest in ctx['input_sha256'].items():
        read(path, digest)
    raw = read(source['source_path'], source['source_sha256'])
    rows = source['records']
    require(len(rows) == source['record_count'] == 1115, 'Source denominator differs')
    by_id = {r['id']: r for r in rows}
    require(len(by_id) == 1115, 'Duplicate source identity')
    for r in rows:
        require(raw[r['line_offset']:r['line_offset'] + r['line_size']].hex() == r['raw_line_hex'], 'Source raw line differs')
        require((r['prefix'] + r['raw_value'] + r['suffix']).encode('utf-16le').hex() == r['raw_line_hex'], 'Source lexical framing differs')
    exact = copy.deepcopy(authored['entries'])
    require(len(exact) == 58 and all(set(e) == {'id', 'draft_text'} for e in exact), 'Exact author schema differs')
    proposals = {e['id']: e['draft_text'] for e in exact}
    require(len(proposals) == 58, 'Duplicate authored ID')
    membership = validate_units(ctx, proposals, rows)
    require(len(combat['entries']) == 16 and not set(proposals) & {r['id'] for r in combat['entries']}, 'Separate combat16 overlaps')
    require(len(catalog['records']) == 573, 'Current catalog012 denominator differs')
    current = {r['id']: r for r in catalog['records']}
    require(len(current) == 573 and not set(proposals) & set(current), 'Current catalog scope overlap')
    # Preserve all 200 corrected multilingual records, including missing/held context.
    context_by_key = {r['key']: r for r in ctx['records']}
    absence_checks = []
    for triple in ctx['records']:
        require(set(triple['languages']) == {'en', 'fr', 'de'}, 'Multilingual source incomplete')
        for lang, r in triple['languages'].items():
            if r['presence'] == 'missing_named_key':
                require(set(r) == {'key', 'presence'} and r['key'] == triple['key'], 'Missing-key marker differs')
                path = 'extracted/jam/global_' + lang + '/strings.inf'
                langraw = read(path, ctx['input_sha256'][path])
                require(not re.search(r'^' + re.escape(r['key']) + r'\s*=', langraw.decode('utf-16'), re.MULTILINE),
                        'Previously missing key exists: ' + r['key'])
                absence_checks.append(dict(key=r['key'], language=lang, source_path=path,
                                           source_sha256=sha(langraw), status='missing_named_key_verified'))
                continue
            langraw = read(r['source_path'], r['source_sha256'])
            chunk = langraw[r['line_offset']:r['line_offset'] + r['line_size']]
            require(chunk.hex() == r['raw_line_hex'] and sha(chunk) == r['raw_line_sha256'], 'Multilingual raw bytes differ')
            require((r['prefix'] + r['raw_value'] + r['suffix']).encode('utf-16le') == chunk, 'Multilingual framing differs')
            require(r['raw_value'].encode('utf-16le').hex() == r['raw_value_utf16le_hex'], 'Multilingual raw value differs')
            if lang == 'en':
                require(all(r[k] == v for k, v in by_id[r['id']].items()), 'Context EN/source identity differs')
    reference_keys = set(context_by_key) | set(EXTRA_REFERENCE_KEYS)
    references = []
    for index, src in enumerate(rows):
        if src['key'] not in reference_keys or src['id'] not in current:
            continue
        row = current[src['id']]
        require(row['source_text'] == src['raw_value'] and row['source_line_sha256'] == sha(bytes.fromhex(src['raw_line_hex'])),
                'Current wording source identity differs')
        doc = load(row['draft_path'], row['draft_sha256'])
        candidates = [e for e in doc['entries'] if e['id'] == src['id']]
        require(len(candidates) == 1 and candidates[0]['draft_text'] == row['draft_text'], 'Current wording artifact differs')
        require(row['wording_id'] == doc['draft_id'] + ':' + src['id'], 'Current wording stable ID differs')
        require(row['distribution_eligible'] is False, 'Support reference eligibility differs')
        reference_fields = ('id', 'wording_id', 'draft_path', 'draft_sha256', 'draft_text',
                            'source_key', 'source_text', 'source_line_sha256')
        references.append(dict(id=src['id'], source_record_index=index, source_record=copy.deepcopy(src),
            current_candidate_reference={field: copy.deepcopy(row[field]) for field in reference_fields},
            catalog_record_serialized_sha256=sha(encoded(row)), purpose='context_only_unchanged', **FALSE_FLAGS))
    reference_map = {r['id'].split(':', 1)[1]: r for r in references}
    require(set(EXTRA_REFERENCE_KEYS) <= set(reference_map), 'Current title/menu references missing')
    require(set(ctx['authoring_scope']['existing_catalog_support_only']) <= set(reference_map), 'WOOD/title support incomplete')
    title_links = []
    for lock, title in LOCK_REFERENCES.items():
        title_links.append(dict(authored_id='global_en:' + lock, reference_id='global_en:' + title,
            current_wording_id=reference_map[title]['current_candidate_reference']['wording_id'],
            current_text=reference_map[title]['current_candidate_reference']['draft_text'], human_approval=False))
    entries = []
    # The author file is lesson-grouped; never rewrite that history. Review
    # entries and the memory recomposition instead retain physical source order.
    for src in rows:
        if src['id'] not in proposals:
            continue
        e = dict(id=src['id'], draft_text=proposals[src['id']])
        src = by_id[e['id']]
        key = src['key']
        entries.append(dict(id=e['id'], wording_id='training-lessons-draft-001:' + e['id'],
            source_record=copy.deepcopy(src), source_record_index=rows.index(src),
            same_disc_comparison=copy.deepcopy(context_by_key[key]['languages']),
            exact_authored_text=e['draft_text'], exact_authored_text_utf8_sha256=sha(e['draft_text'].encode('utf-8')),
            unit_refs=membership[key], mechanical_checks=check_text(src['raw_value'], e['draft_text'], scan),
            state='needs_independent_review', **FALSE_FLAGS))
    noop, plan = recompose(raw, rows, {})
    require(noop == raw and verify_parse(noop, rows, {}, plan) == 1115, 'Exact no-op roundtrip failed')
    simulated, plan = recompose(raw, rows, proposals)
    untouched = verify_parse(simulated, rows, proposals, plan)
    require(untouched == 1057, 'Untouched record denominator differs')
    checks = dict(status='PASS', exact_authored_records=58, total_source_records=1115,
        untouched_source_records=untouched, complete_training_units=15, complete_nc_nodes=4,
        multilingual_context_records=200, current_context_reference_records=len(references),
        missing_language_records_verified=len(absence_checks),
        no_op_exact_roundtrip=True, memory_only_reparse=True, source_order_preserved=True,
        controls=sum(len(e['mechanical_checks']['literal_controls']) for e in entries),
        internal_ascii_quotes=sum(e['mechanical_checks']['ascii_quotes'] for e in entries),
        nbsp_count=sum(e['mechanical_checks']['nbsp_count'] for e in entries),
        max_authored_row_utf16_units=max(e['mechanical_checks']['max_authored_row_utf16_units'] for e in entries),
        simulation_sha256=sha(simulated), simulation_size=len(simulated), INF_emitted=False,
        glyph_coverage_verified=False, layout_verified=False, runtime_verified=False)
    require((checks['controls'], checks['internal_ascii_quotes'], checks['nbsp_count']) == (175, 6, 2),
            'Protected exact58 counters differ')
    draft_path = 'work/training_lessons_package_001/draft.json'
    context_path = 'work/training_lessons_package_001/context.json'
    draft = dict(schema_version=1, draft_id='training-lessons-draft-001',
        purpose='Exact parent-authored58 serialized without prose edits; review-only development candidates',
        source_baseline=SOURCE, source_baseline_sha256=PINS[SOURCE], context_package=context_path,
        authored_path=AUTH, authored_sha256=PINS[AUTH], entries=exact,
        entry_order='Exact authored whole-unit order; physical source order is separately retained in context and memory reparse',
        state='in_progress_unapproved', independent_review='pending', **FALSE_FLAGS)
    db = encoded(draft)
    package = dict(schema_version=1, package_id='training-lessons-package-001',
        serializer=SELF, serializer_sha256=inputs[SELF], frozen_code_path=FREEZE, frozen_code_sha256=inputs[FREEZE],
        draft_path=draft_path, draft_sha256=sha(db), exact_authored_input=copy.deepcopy(authored),
        historical_authored_input_binding=dict(path=OLD_AUTH, sha256=PINS[OLD_AUTH], changed=False),
        required_context_correction=dict(path=ERRATUM, sha256=PINS[ERRATUM], notice=erratum['prominent_notice'],
            applied=True, uncorrected_context_rejected=True),
        historical_source_context_binding=dict(path=CONTEXT, sha256=PINS[CONTEXT], requires_erratum=ERRATUM),
        exact_source_erratum=copy.deepcopy(erratum), corrected_source_context=copy.deepcopy(ctx),
        source_baseline_binding=dict(path=SOURCE, sha256=PINS[SOURCE]),
        multilingual_absence_checks=absence_checks,
        source_identity=copy.deepcopy(ctx['source_identity']), entries=entries,
        review_entry_order='Physical EN source record order; author input order is preserved separately without edits',
        complete_training_units=copy.deepcopy(ctx['training_units']), complete_nc_nodes=copy.deepcopy(ctx['nc_training_units']),
        current_catalog_binding=dict(path=CATALOG, sha256=PINS[CATALOG], record_count=573),
        current_context_references=references, exact_lock_title_references=title_links,
        separate_combat_draft_binding=dict(path=COMBAT, sha256=PINS[COMBAT], records=16, overlapping_authored_ids=0),
        mechanical_checks=checks, input_sha256=inputs, independent_review='pending', **FALSE_FLAGS,
        limits=[
            'Only exact authored58 is proposed. All source/context/title/WOOD1/2 and combat16 records are unchanged.',
            'Required source citation correction applied: FIVE-taunt miniseries is NINJA_3, not LAM_3. Frozen context001 remains historical and unchanged.',
            'All source tables, state/selection predicates, disassemblies and raw bytes remain in the corrected source context document. Only the cited taunt question and its supplemental source differ.',
            '15 co-indexed units are complete for source context, not an exhaustive per-lesson HUD state-transition chain or proof of runtime reachability.',
            'Initial/fail/win are alternate stages. Pause uses the failure table with the conditional state index; source order is not asserted temporal order.',
            'NC title headers use FONT_ORNATE; instruction/body/HUD paths use distinct FONT_SIMPLE styles. Unlock-success font remains unresolved.',
            'WOOD2 dynamic index15..26 is outside the conditional mystic0..14 bound. Empty, held and missing records remain unfilled.',
            'Current candidate title/menu references are exact catalog012 wording, not approved terminology or human acceptance.',
            'Protected information passed; row UTF-16 counts are descriptive only. Glyph coverage, font metrics, capacity and runtime fit are unproved.',
            'No INF, JAM, XBE, font, ISO, canonical, README or STATUS is written. No UI, process inspection, focus or input changes.',
            'No output is a product-build input or distribution candidate. Independent review and separate human decisions remain required.',
        ])
    for path, digest in inputs.items():
        require(sha((root / path).read_bytes()) == digest, 'Input changed during serialization: ' + path)
    return {HERE / 'draft.json': db, HERE / 'context.json': encoded(package)}, checks


def write_new(outputs):
    require(not any(path.exists() for path in outputs), 'Refusing existing package outputs')
    require(all(path.suffix == '.json' for path in outputs), 'Only review JSON outputs allowed')
    for path, raw in outputs.items():
        with path.open('xb') as handle:
            handle.write(raw)
        require(path.read_bytes() == raw, 'Output readback differs: ' + str(path))


def check_existing(outputs):
    for path, raw in outputs.items():
        require(path.read_bytes() == raw, 'Regeneration differs: ' + str(path))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--freeze', action='store_true')
    modes.add_argument('--write', action='store_true')
    modes.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.freeze:
        print(json.dumps(dict(frozen_code_sha256=freeze_code()), indent=2))
    else:
        outputs, checks = build()
        if args.write:
            write_new(outputs)
        if args.check:
            check_existing(outputs)
        print(json.dumps(dict(checks=checks, artifacts={str(p.relative_to(ROOT)): sha(b) for p, b in outputs.items()},
                              byte_exact_reproduction_verified=args.check), indent=2))
