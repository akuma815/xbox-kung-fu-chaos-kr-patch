"""Publish current426 and memory-only preflight004 from four reviewed batches."""
import argparse
import copy
import json
from pathlib import Path

from draft_checkpoint import (Inputs, historical_pins, json_bytes, memory_preflight,
    require, sha, validate_ledger, verify_selection, write_new_outputs)
from draft_checkpoint_002 import (append_instruction_batch, historical_instruction_lineage,
    load_current_002, verify_context_dependencies)
from prepare_miniseries_instruction_batch_002 import load_sources

ROOT = Path(__file__).resolve().parents[2]
PREVIOUS = 'workspace/text/reports/draft_worklist_009.json'
PREVIOUS_SHA = '50d6af2fcee5b3b3aedb783e837c52ab6f805db7f74c2152fbbbd6be8d04a4d8'
CATALOG = 'workspace/text/reports/draft_worklist_010.json'
PREFLIGHT = 'qa/logs/draft_text_preflight_004.json'
TEST_LOG = 'qa/logs/draft_checkpoint_010_tests.json'
COMBO = 'workspace/text/translation/training_combo_length_candidate_002.json'
COMBO_SHA = '601f61cf291d9d609b68ce641055dd57e0d637ce0df77f1bc68c0dd7c2177b79'
BATCHES = [
    dict(stem='lam', revision='001', actors=['LAM'], count=6, tokens=23,
         draft_sha='ddb4922bc7a7268a2255f407106d52c31e65557e385392eb44127026e4345cf3',
         context_sha='dd50dc287c4627ea2ddef91eb3fe09aa7cdc6727911473b431ca1de3d1f2d8ba',
         review_sha='426498781a0cda36bf21a4961305ae093ea0eb7c7b31dc346ebfb04172ad694b'),
    dict(stem='ninja_chop', revision='002', actors=['NINJA', 'CHOP'], count=12, tokens=49,
         draft_sha='b5c1509ec66873560e97f647b1ad130654f9d16ecf53b62d934b717864e6f868',
         context_sha='7487c5907ca49e91659a4a915ce18455dbe28b2736d00702134aa4d3360b6910',
         review_sha='1b0efe633367f554f344b8a700044a9473a8abe24cca4e5c0660e4781fcf0d77',
         prior_draft_sha='a029852de6645d75d817edf81dc10bb2690c6d445d11cc2283b08fe22c7f0b24',
         prior_context_sha='7e2a4ac8422ad51fd1954992cea35244fdc63c9b33fed77e26dfeb64092ca29a',
         changed_ids=[]),
    dict(stem='candi_lucy_monkey', revision='002', actors=['SPANKY', 'LUCY', 'CHIKI'], count=18, tokens=67,
         draft_sha='c0f6a5b24e16f4fc89a5bef46a430830e2752e5425b3df52d216347aebb63dc7',
         context_sha='0617fc72e3cd317e8d87dd112f8d9fcec72a12358816ecbb93c92a82331db4c7',
         review_sha='1fdba305661088276b3a9935db8cabbcd1678d013c35910dcc24716e71efde28',
         prior_draft_sha='f38054042ba13eb4b74d642be934c8e4615559c27260b44a35e650725ccbd77b',
         prior_context_sha='9b689105164c9485ab5950ac0f974217811ed92973ed17af43a5f5034e13bf63',
         changed_ids=['global_en:IDS_INSTRUCT_VAR_LUCY_1', 'global_en:IDS_INSTRUCT_VAR_CHIKI_2']),
    dict(stem='captain_xui_shao', revision='001', actors=['CAPTAIN', 'XUI', 'SHAO'], count=18, tokens=66,
         draft_sha='ec485e30483cc2580a90a93599d0b0dbfe23e2ecb3b30708c46043d11883731a',
         context_sha='5ebc1c69ab98cf90c9a324c9030b9c467fa7d36a44d71f5575747ccbdfc74a55',
         review_sha='0058b47f21c8b12be9217064b50af7bccea0fbcecf5cf9895466b9dd443b89b6'),
]


def batch_paths(spec):
    name = 'miniseries_' + spec['stem'] + '_instructions'
    revision = spec['revision']
    return dict(draft_path=f'workspace/text/translation/{name}_draft_{revision}.json',
                context_path=f'workspace/text/reports/{name}_{revision}/context.json',
                review_path=f'work/analysis/{name}_review_{revision}.json')


def assemble_current(root=ROOT):
    inputs = Inputs(root)
    inputs.read('workspace/scripts/draft_checkpoint.py', 'c9b78a859506bd01fe455b0ca2d578351e7d5d2a61e072b0eecdf4e44b90135c')
    inputs.read('workspace/scripts/prepare_miniseries_instruction_batch_002.py', 'c8aa75415397043cdaa8f0210ecf7000ef7fcb4f352a1a8f80cb1dee241d31af')
    previous, pins = historical_pins(inputs, PREVIOUS, PREVIOUS_SHA)
    baseline, rows, raw, full_context, _, _ = load_sources(inputs)
    require(inputs.hashes['workspace/text/source/global_en_strings.json'] == previous['source_baseline_sha256'], 'Catalog source baseline changed')
    ledger = inputs.document('workspace/text/translation/ko_strings.json', previous['production_ledger_sha256'])
    validate_ledger(ledger, rows, previous['source_baseline_sha256'])
    current = load_current_002(inputs, previous, pins, rows, previous['source_baseline_sha256'])
    require(len(current) == 372, 'Previous catalog372 scope changed')
    require(list(current.values()) == previous['records'], 'Previous current372 metadata/wording changed')
    appended, lineage, new_ids = [], [], []
    for spec in BATCHES:
        paths = batch_paths(spec)
        draft = inputs.document(paths['draft_path'], spec['draft_sha'])
        context = inputs.document(paths['context_path'], spec['context_sha'])
        review = inputs.document(paths['review_path'], spec['review_sha'])
        require(draft['source_baseline_sha256'] == previous['source_baseline_sha256'], 'Append source baseline mismatch')
        verify_context_dependencies(inputs, context, review)
        groups = [f'miniseries:{actor}_{episode}' for actor in spec['actors'] for episode in (1, 2, 3)]
        current, report = append_instruction_batch(current, rows, full_context, draft, context, review,
            **paths, draft_sha=spec['draft_sha'], context_sha=spec['context_sha'], review_sha=spec['review_sha'],
            expected_groups=groups, expected_tokens=spec['tokens'])
        require(report['current_catalog_records'] == spec['count'], 'Batch count changed')
        appended.append(report)
        new_ids.extend(entry['id'] for entry in draft['entries'])
        if 'prior_draft_sha' in spec:
            prior_path = paths['draft_path'].replace('_draft_002.json', '_draft_001.json')
            prior = inputs.document(prior_path, spec['prior_draft_sha'])
            prior_context_path = paths['context_path'].replace('_002/context.json', '_001/context.json')
            prior_context = inputs.document(prior_context_path, spec['prior_context_sha'])
            require([entry['source_record'] for entry in prior_context['entries']] ==
                    [entry['source_record'] for entry in context['entries']], 'Historical source context changed')
            lineage.extend(historical_instruction_lineage(prior, prior_path, spec['prior_draft_sha'],
                draft, paths['draft_path'], spec['draft_sha'], spec['changed_ids']))
    require(len(current) == 426 and len(new_ids) == len(set(new_ids)) == 54, 'Current426 unique scope mismatch')
    require(sum(batch['protected_tokens'] for batch in appended) == 205, 'New control count mismatch')
    require(sum(batch['literal_quotes'] for batch in appended) == 8, 'New quote count mismatch')
    require(len(lineage) == 30 and sum(item['text_changed'] for item in lineage) == 2, 'Instruction lineage count changed')
    all_miniseries_ids = [group['english'][role]['id'] for group in full_context['functional_groups']
                         for role in ('title', 'description', 'instruction', 'lock')]
    require(len(all_miniseries_ids) == len(set(all_miniseries_ids)) == 108
            and set(all_miniseries_ids) <= set(current), 'Full miniseries108 unique scope mismatch')
    for record in previous['records']:
        require(current[record['id']] == record, 'Prior current372 record changed')
    shao_group = next(group for group in full_context['functional_groups'] if group['group_id'] == 'miniseries:SHAO_1')
    shao = current[shao_group['english']['instruction']['id']]
    require(shao['source_segment_trailing_spaces'][0] == ' ' and shao['draft_text'].split(r'\n')[0].endswith(' '),
            'SHAO1 first-segment space changed')
    combo = inputs.document(COMBO, COMBO_SHA)
    require(len(combo['entries']) == 1, 'Separate combo alternative scope changed')
    entry = combo['entries'][0]
    require(current[entry['id']]['wording_id'] == entry['supersedes_unapproved_wording_id'],
            'Combo alternative replaced current wording')
    combo_binding = dict(path=COMBO, sha256=COMBO_SHA, id=entry['id'],
        alternative_wording_id=combo['draft_id'] + ':' + entry['id'],
        retained_current_wording_id=current[entry['id']]['wording_id'],
        included_in_current_primary_count=False, selected_for_build=False, human_approval=False,
        reason='Separate alternative; no current-catalog replacement authorized by this checkpoint')
    records = [current[row['id']] for row in rows if row['id'] in current]
    return inputs, previous, baseline, rows, raw, records, appended, lineage, new_ids, combo_binding


def build_checkpoint(root=ROOT):
    inputs, previous, baseline, rows, raw, records, appended, lineage, new_ids, combo = assemble_current(root)
    selected = verify_selection(inputs, previous['observed_development_ISO'], records)
    disc = inputs.document('work/analysis/miniseries_context_001.json')['source_identity']
    inputs.stream(disc['iso_relative_path'], disc['iso_sha256_recomputed'])
    bio_binding = previous['separate_biography_catalog']
    bio = inputs.document(bio_binding['path'], bio_binding['sha256'])
    require(bio['profile_count'] == 9 and bio['logical_units'] == 119, 'Separate biography denominator changed')
    test_log = inputs.document(TEST_LOG)
    require(test_log['status'] == 'PASS' and test_log['failures'] == test_log['errors'] == test_log['skipped'] == 0,
            'Focused checkpoint tests did not pass')
    for path, digest in test_log['tested_source_sha256'].items():
        inputs.read(path, digest)
    for path in ('workspace/scripts/draft_checkpoint_002.py', 'workspace/scripts/publish_draft_checkpoint_010.py'):
        inputs.read(path)
    limits = [
        '426 is the unique current primary-source-ledger candidate count, not whole-game translation completion.',
        'All426 candidates have independent review bindings; human approval and release eligibility remain zero.',
        'The four new packages cover27 complete instruction/lock groups (54 IDs) once. Historical Ninja001/Candi001 are not counted again.',
        'Existing names002 and miniseries-title002 lineage is preserved. Training combo-length alternative002 remains separate and unselected.',
        'Source controls, eight literal quotes, source integer order, terminal blanks and SHAO1 first-segment space are preserved; meaning and layout are not approved by these checks.',
        'Source/configuration timing differences, KO terminology, bunny/other adaptation decisions and the LUCY3 candidate-level gap remain documented in the independent reviews.',
        'Biographies9/119 remain separate. Only63 historical development strings remain selected in unchanged ISO003;363 current primary candidates and biographies are not included.',
        'No INF, JAM, ISO, font, prose, canonical ledger, earlier script/report, README or STATUS is changed.',
        'The current426 font/consumer/layout/runtime requirements are not established by this lexical checkpoint.',
    ]
    preflight = memory_preflight(raw, rows, records, 316)
    require(preflight['untouched_records'] == 689, 'Untouched source denominator changed')
    preflight.update(inputs=dict(inputs.hashes), input_regions=copy.deepcopy(inputs.regions), limits=limits,
        previous_catalog=PREVIOUS, previous_catalog_sha256=PREVIOUS_SHA,
        retained_primary_records=372, retained_protected_tokens=111, appended_records=54,
        appended_protected_tokens=205, appended_literal_quotes=8,
        shao1_first_segment_space_preserved=True, current_combo_wording_unchanged=True,
        appended_batch_checks=copy.deepcopy(appended))
    record_by_id = {record['id']: record for record in records}
    for binding in preflight['bindings']:
        if binding['id'] in set(new_ids):
            record = record_by_id[binding['id']]
            binding.update({field: copy.deepcopy(record[field]) for field in
                ('source_integer_sequence', 'source_segment_trailing_spaces', 'literal_quote_count')})
    preflight_bytes = json_bytes(preflight)
    catalog = copy.deepcopy(previous)
    hangul = {char for record in records for char in record['draft_text'] if 0xac00 <= ord(char) <= 0xd7a3}
    # Old append evidence remains explicitly historical rather than being relabeled.
    history = dict(previous_catalog=PREVIOUS, previous_catalog_sha256=PREVIOUS_SHA,
        miniseries_title_context=catalog.pop('appended_context'),
        miniseries_title_review=catalog.pop('appended_independent_review'),
        miniseries_title_review_summary=catalog.pop('appended_review_summary'))
    catalog.update(previous_catalog=PREVIOUS, previous_catalog_sha256=PREVIOUS_SHA,
        authored_unique_primary_records=426, independent_reviewed_primary_records=426,
        human_approved_records=0, release_eligible_records=0, selected_by_ISO_build_records=selected,
        unique_draft_hangul_syllables=len(hangul), new_primary_ids=new_ids,
        batches=copy.deepcopy(previous['batches']) + appended, records=records,
        inputs=dict(inputs.hashes), input_regions=copy.deepcopy(inputs.regions), limits=limits,
        previous_append_evidence=history, appended_instruction_batches=appended,
        explicit_instruction_draft_supersessions=lineage, alternatives_not_selected=[combo],
        full_miniseries_scope=dict(groups=27, title_description_ids=54, instruction_lock_ids=54,
                                  all108_ids_distinct=True, not_runtime_or_release_approval=True),
        focused_tests=dict(path=TEST_LOG, sha256=inputs.hashes[TEST_LOG], tests_run=test_log['tests_run'],
                           new_tests=test_log['new_tests'], status='PASS'),
        in_memory_preflight=dict(path=PREFLIGHT, sha256=sha(preflight_bytes), untouched_source_rows=689,
                                 protected_tokens=316, INF_emitted=False))
    catalog['inputs'][PREFLIGHT] = sha(preflight_bytes)
    preflight_md = f'''# Draft text in-memory preflight004

PASS: 426 current proposals, 689 untouched source rows and 316 protected tokens.

- The complete 1,115-record English source baseline matches the actual INF bytes and hash. Its full no-op roundtrip is exact.
- The previous 372 candidates are unchanged. Four reviewed packages append 54 unique instruction/lock IDs across all 27 groups.
- New controls: LAM23 + Ninja/Chop49 + Candi/Lucy/Monkey67 + Captain/Xui/Shao66 = 205. Prior111 + new205 = 316.
- Eight source-internal literal quotes remain in NINJA_3. Source integer sequences, per-segment trailing spaces, terminal blanks and the SHAO1 first-segment space pass.
- Key order, framing, UTF-16LE encoding, overlap checks and memory-only reparse pass. All 689 unselected rows remain byte-identical.
- Simulation: {preflight['proposal_simulation_size']} bytes, SHA-256 {preflight['proposal_simulation_sha256']}. No INF was saved.

This verifies lexical structure, not semantics, layout, font capacity, runtime, human approval or release readiness. The combo alternative remains unselected. Biography9/119 remains separate; ISO003 still selects only63 historical development wordings.
'''
    progress_md = f'''# Current draft checkpoint010

426 unique primary-source-ledger candidates have independent review bindings. Human approval: 0. Release eligibility: 0.

Previous372 + LAM6 + latest Ninja/Chop12 + latest Candi/Lucy/Monkey18 + Captain/Xui/Shao18 = 426 distinct IDs. This is not whole-game completion.

- All 27 miniseries groups now have cataloged title/description and instruction/lock candidates: 108 distinct IDs within the 426 total.
- Prior name and miniseries-title supersessions are preserved. Ninja/Chop001 and Candi/Lucy/Monkey001 remain historical, with 30 explicit links and no extra translation credit.
- The combo-length alternative002 remains separate. Current training-wood2 wording is unchanged.
- [Preflight004](draft_text_preflight_004.md) passes with 689 untouched rows and 316 controls. Eight internal quotes and source spacing/numeric constraints are preserved.
- Current primary repertoire: {len(hangul)} unique Hangul syllables. No current426 font, consumer capacity, layout or runtime claim is added.
- Biography9/119 remains separate from the primary denominator.
- Original ISO and ISO003 were rehashed unchanged. ISO003 still selects63 historical development wordings; the other363 current primary candidates and biographies are not included.

Independent reviews: [LAM001](../work/analysis/miniseries_lam_instructions_review_001.json), [Ninja/Chop002](../work/analysis/miniseries_ninja_chop_instructions_review_002.json), [Candi/Lucy/Monkey002](../work/analysis/miniseries_candi_lucy_monkey_instructions_review_002.json), [Captain/Xui/Shao001](../work/analysis/miniseries_captain_xui_shao_instructions_review_001.json).

[Machine-readable catalog](../workspace/text/reports/draft_worklist_010.json). All reviewed wording/context files retain their original state metadata; the catalog binds their later independent reviews without modifying them.

Timing/configuration differences, KO and adaptation decisions, layout, font supply and runtime checks remain open. No prose, canonical ledger or game asset was changed.
'''
    outputs = {PREFLIGHT: preflight_bytes, CATALOG: json_bytes(catalog),
               'docs/draft_text_preflight_004.md': preflight_md.encode('utf-8'),
               'docs/translation_progress_010.md': progress_md.encode('utf-8')}
    return inputs, outputs, catalog, preflight


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check-existing', action='store_true')
    args = parser.parse_args()
    inputs, outputs, catalog, preflight = build_checkpoint()
    hashes = write_new_outputs(inputs, outputs, check_existing=args.check_existing)
    print(json.dumps(dict(status='PASS', current_primary_records=426, appended_records=54,
        untouched_source_rows=689, protected_tokens=316, appended_tokens=205, appended_literal_quotes=8,
        unique_hangul=catalog['unique_draft_hangul_syllables'], human_approved=0, release_eligible=0,
        iso_selected=63, biography_profiles_separate=9, biography_units_separate=119,
        combo_alternative_selected=False, INF_emitted=False, output_sha256=hashes,
        check_existing=args.check_existing), indent=2))


if __name__ == '__main__':
    main()
