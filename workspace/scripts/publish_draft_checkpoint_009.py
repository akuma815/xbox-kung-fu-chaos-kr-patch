"""Publish current 372 candidates and preflight003; no game-resource output."""
import argparse
import copy
import json
from pathlib import Path
from draft_checkpoint import (Inputs, append_reviewed, historical_pins, json_bytes,
    load_current, memory_preflight, require, sha, validate_baseline, validate_ledger,
    verify_selection, write_new_outputs)

ROOT = Path(__file__).resolve().parents[2]
PREVIOUS = 'workspace/text/reports/draft_worklist_008.json'
DRAFT = 'workspace/text/translation/miniseries_titles_draft_002.json'
CONTEXT = 'workspace/text/reports/miniseries_titles_002/context.json'
REVIEW = 'work/analysis/miniseries_titles_review_002.json'
PINS = {
    PREVIOUS: '778c61f35232a02cf879fe276f63e15e44d318b5a11bba3ed20c6815c9d6fb02',
    DRAFT: '9111a779c65b754dbb1ffe4d4d0f81f7d44a3bb5d830bd1b8afcf078b8f4589b',
    CONTEXT: 'ba68b691acc3cfba2739411835a08aca2fdf514478155765e600bd71b6ffc06e',
    REVIEW: 'fd61e90820d44eb1426396c4d5d69c78ecbbde03debfcdd35e74e5f0bcd6be07',
}
CATALOG_OUT = 'workspace/text/reports/draft_worklist_009.json'
PREFLIGHT_OUT = 'qa/logs/draft_text_preflight_003.json'


def build_checkpoint(root=ROOT):
    inputs = Inputs(root)
    previous, historical = historical_pins(inputs, PREVIOUS, PINS[PREVIOUS])
    baseline_path = 'workspace/text/source/global_en_strings.json'
    baseline = inputs.document(baseline_path, previous['source_baseline_sha256'])
    source_raw = inputs.read(baseline['source_path'], baseline['source_sha256'])
    rows = validate_baseline(baseline, source_raw)
    require(len(rows) == 1115, 'Primary denominator changed')
    ledger = inputs.document('workspace/text/translation/ko_strings.json', previous['production_ledger_sha256'])
    validate_ledger(ledger, rows, previous['source_baseline_sha256'])
    current = load_current(inputs, previous, historical, rows, previous['source_baseline_sha256'])
    require(len(current) == 318, 'Previous current scope changed')
    draft = inputs.document(DRAFT, PINS[DRAFT])
    context = inputs.document(CONTEXT, PINS[CONTEXT])
    review = inputs.document(REVIEW, PINS[REVIEW])
    require(draft['source_baseline_sha256'] == previous['source_baseline_sha256']
            and draft['context_package'] == CONTEXT, 'Append baseline/context mismatch')
    require(context['draft_path'] == DRAFT and context['draft_sha256'] == PINS[DRAFT]
            and review['reviewed_context'] == dict(path=CONTEXT, sha256=PINS[CONTEXT]), 'Context review binding mismatch')
    summary = review['summary']
    require(summary['entries_mechanically_revalidated'] == 54 and summary['mechanical_violations'] == 0
            and summary['changed_entries_freshly_semantically_reviewed'] == 2
            and summary['unchanged_entries_with_prior_semantic_review_revalidated'] == 52
            and summary['human_approved_entries'] == summary['distribution_eligible_entries'] == 0
            and review['mechanical_checks']['status'] == 'pass', 'Independent revision review incomplete')
    for item in review['mechanical_checks']['input_hashes']:
        require(item['match'] is True and item['expected_sha256'] == item['actual_sha256'], 'Review input did not pass')
        if not item['path'].startswith('source-disc:'):
            inputs.read(item['path'], item['expected_sha256'])
        else:
            require(item['path'] == 'source-disc:objects.txt', 'Unknown virtual source member')
            evidence = review['independent_source_context']
            source_context = inputs.document(evidence['path'], evidence['sha256'])
            disc = source_context['source_identity']
            member = disc['objects_member_inventory']
            require(disc['objects_member_sha256'] == item['expected_sha256'], 'Disc member binding mismatch')
            require(inputs.path(disc['iso_relative_path']).stat().st_size == disc['iso_size'], 'Source ISO size changed')
            inputs.stream(disc['iso_relative_path'], disc['iso_sha256_recomputed'])
            inputs.region(item['path'], disc['iso_relative_path'], member['offset'], member['size'], item['expected_sha256'])
    for path, digest in context['input_sha256'].items():
        inputs.read(path, digest)
    prior = inputs.document(draft['previous_draft'], draft['previous_draft_sha256'])
    inputs.read(draft['prior_independent_review'], draft['prior_independent_review_sha256'])
    inputs.read(context['previous_context'], context['previous_context_sha256'])
    current, supersessions = append_reviewed(current, rows, draft, DRAFT, PINS[DRAFT], context,
                                            review, REVIEW, PINS[REVIEW], prior)
    records = [current[row['id']] for row in rows if row['id'] in current]
    require(len(records) == 372 and len(supersessions) == 54, 'Current372 append scope changed')
    require(sum(item['text_changed'] for item in supersessions) == 2, 'Miniseries revision scope changed')
    shao_id = 'global_en:IDS_VARIETY_SHAO_TITLE_2'
    shao_source = next(row['raw_value'] for row in rows if row['id'] == shao_id)
    require(shao_source.endswith(' )') and current[shao_id]['draft_text'].endswith(' )'),
            'SHAO2 space inside closing parenthesis changed')
    require(len(previous['explicit_draft_replacements']) == 14, 'Name supersession scope changed')
    for item in previous['explicit_draft_replacements']:
        require(current[item['id']]['wording_id'] == item['current_wording_id']
                and current[item['id']]['draft_text'] == item['current_text'], 'Current names002 selection changed')
    selected = verify_selection(inputs, previous['observed_development_ISO'], records)
    bio_binding = previous['separate_biography_catalog']
    bio = inputs.document(bio_binding['path'], bio_binding['sha256'])
    require(bio['profile_count'] == 9 and bio['logical_units'] == 119
            and bio['human_approved_units'] == bio['build_selected_units'] == bio['release_eligible_units'] == 0,
            'Separate biography scope changed')
    for script in ('draft_checkpoint.py', 'publish_draft_checkpoint_009.py', 'preflight_draft_text_001.py',
                   'prepare_translation_context.py', 'catalog_ui_drafts.py'):
        inputs.read('workspace/scripts/' + script)
    test_path = 'qa/logs/draft_checkpoint_009_tests.json'
    tests = inputs.document(test_path)
    require(tests['status'] == 'PASS' and tests['failures'] == tests['errors'] == tests['skipped'] == 0,
            'Focused test run did not pass')
    for path, digest in tests['tested_source_sha256'].items():
        inputs.read(path, digest)
    limits = [
        '372 current primary-table candidates are independently reviewed but not human-approved or release-eligible.',
        '1115 is the primary-table denominator, not whole-game coverage. Biography9/119 remains separate.',
        '14 name001 wordings remain superseded by names002. Miniseries002 contributes54 IDs once;001 is historical only.',
        'The miniseries draft file retains its historical pending-review metadata; this catalog binds the later review002 explicitly.',
        'The new review revalidates52 unchanged wordings and freshly reviews2 changes;6 specific human-judgment candidates remain.',
        'Control/lexical success is not semantic, layout, font, consumer-capacity, runtime or human approval.',
        'Font demand008 covered244; any separate newer font study must be checked for its exact scope. This checkpoint claims no372 font coverage.',
        'Only63 historical development wordings are selected in unchanged ISO003;309 current candidates and biographies are not included.',
        'No prose, canonical ledger, source INF, JAM, ISO, font, earlier script/report, README or STATUS is modified.',
    ]
    preflight = memory_preflight(source_raw, rows, records, 111)
    require(preflight['untouched_records'] == 743, 'Current untouched denominator mismatch')
    preflight.update(inputs=dict(inputs.hashes), input_regions=copy.deepcopy(inputs.regions), limits=limits, shao2_internal_space_preserved=True,
                     appended_records=54, appended_literal_backslash_n_tokens=27,
                     retained_primary_records=318, retained_protected_tokens=84,
                     previous_catalog=PREVIOUS, previous_catalog_sha256=PINS[PREVIOUS])
    preflight_bytes = json_bytes(preflight)
    batches = []
    for path in dict.fromkeys(record['draft_path'] for record in records):
        group = [record for record in records if record['draft_path'] == path]
        batches.append(dict(draft_path=path, draft_sha256=group[0]['draft_sha256'],
                            current_catalog_records=len(group), independent_review=group[0]['independent_review_report'],
                            independent_review_sha256=group[0]['independent_review_sha256']))
    hangul = {char for record in records for char in record['draft_text'] if 0xac00 <= ord(char) <= 0xd7a3}
    catalog = copy.deepcopy(previous)
    catalog.update(previous_catalog=PREVIOUS, previous_catalog_sha256=PINS[PREVIOUS],
        authored_unique_primary_records=372, independent_reviewed_primary_records=372,
        human_approved_records=0, release_eligible_records=0, selected_by_ISO_build_records=selected,
        source_path=baseline['source_path'], source_inf_sha256=baseline['source_sha256'],
        unique_draft_hangul_syllables=len(hangul), new_primary_ids=[entry['id'] for entry in draft['entries']],
        batches=batches, records=records, inputs=dict(inputs.hashes), input_regions=copy.deepcopy(inputs.regions), limits=limits,
        explicit_appended_draft_supersessions=supersessions,
        focused_tests=dict(path=test_path, sha256=inputs.hashes[test_path], tests_run=tests['tests_run'],
                           new_tests=tests['new_tests'], status='PASS'),
        appended_review_summary=copy.deepcopy(summary),
        appended_context=dict(path=CONTEXT, sha256=PINS[CONTEXT]),
        appended_independent_review=dict(path=REVIEW, sha256=PINS[REVIEW]),
        in_memory_preflight=dict(path=PREFLIGHT_OUT, sha256=sha(preflight_bytes), untouched_source_rows=743,
                                 protected_tokens=111, INF_emitted=False))
    catalog['inputs'][PREFLIGHT_OUT] = sha(preflight_bytes)
    preflight_md = f'''# Draft text in-memory preflight003

PASS: 372 current proposals, 743 unchanged primary rows, 111 protected tokens.

- The actual source INF and all 1,115 protected source records were checked by hash, raw byte ranges, identity and exact wording.
- A complete no-op roundtrip was byte-identical. The 372-candidate simulation was composed and reparsed in memory only.
- Tokens, numeric order, blank segments, trailing spaces, UTF-16LE, nonoverlap, key order and quote framing passed.
- All 743 unselected source rows remained byte-identical. SHAO2 retains its space before the closing parenthesis.
- The append contributes 54 distinct IDs and 27 literal backslash+n tokens. No version001 duplicate credit is added.
- Simulated byte size: {preflight['proposal_simulation_size']}. SHA-256: {preflight['proposal_simulation_sha256']}.
- No INF or other game-resource file was emitted. Product selection is unchanged.

This is lexical feasibility, not semantic, layout, font, runtime, human or release approval. Biography9/119 uses a separate baseline and is excluded. ISO003 still selects only63 historical development wordings.
'''
    catalog_md = f'''# Current draft checkpoint009

372 current primary-table candidates are independently reviewed. Human-approved: 0. Release-eligible: 0.

- Previous318 + latest miniseries00254 = 372 distinct source IDs. The primary source table has1,115 records; this is not a whole-game completion percentage.
- The54 miniseries candidates form27 title/description pairs. Review002 freshly reviews2 wording changes and revalidates52 unchanged wordings. Six specific human-judgment candidates remain open.
- Names002 remains current. Its14 prior names001 identities are retained as explicit historical supersessions. All54 miniseries001-to002 links are retained, but001 is not counted again.
- Every catalog row binds its exact English source wording, source line hash/range, current Korean wording/hash, draft identity/hash and independent review/hash.
- Biography9/119 remains in its separate [catalog](../workspace/text/reports/biography_worklist_001.json), outside the primary denominator.
- [Preflight003](draft_text_preflight_003.md) passes with743 untouched source rows and111 protected tokens. No INF was saved.
- Current primary candidate repertoire: {len(hangul)} unique Hangul syllables. This does not establish font or consumer capacity.
- Existing ISO003 was rehashed unchanged: {previous['observed_development_ISO']['sha256']}. It still selects63 historical development wordings. The other309 current candidates and the biographies are not included.

[Machine-readable catalog](../workspace/text/reports/draft_worklist_009.json) · [Miniseries review002](miniseries_titles_review_002.md)

No prose, canonical ledger, INF, JAM, ISO, font or prior artifact was modified. Semantic choices, layout, font supply, consumer capacity and runtime checks remain separate gates. The miniseries draft keeps its historical pending-review field; this checkpoint binds the later independent review without rewriting that draft.
'''
    outputs = {PREFLIGHT_OUT: preflight_bytes, 'docs/draft_text_preflight_003.md': preflight_md.encode('utf-8'),
               CATALOG_OUT: json_bytes(catalog), 'docs/translation_progress_009.md': catalog_md.encode('utf-8')}
    return inputs, outputs, catalog, preflight


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check-existing', action='store_true', help='Recompute and compare without writing any reports')
    args = parser.parse_args()
    inputs, outputs, catalog, preflight = build_checkpoint()
    hashes = write_new_outputs(inputs, outputs, args.check_existing)
    print(json.dumps(dict(status='PASS', current_primary_records=372, new_records=54,
          independent_reviewed=372, human_approved=0, release_eligible=0, untouched_source_rows=743,
          protected_tokens=111, unique_hangul=catalog['unique_draft_hangul_syllables'],
          iso_selected=63, biography_profiles_separate=9, biography_units_separate=119,
          INF_emitted=False, output_sha256=hashes, check_existing=args.check_existing), indent=2))


if __name__ == '__main__':
    main()
