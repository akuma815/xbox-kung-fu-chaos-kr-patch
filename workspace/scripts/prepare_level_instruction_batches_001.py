"""Serialize the three exact authored level-instruction batches without editing prose.

From project root:
  python workspace/scripts/prepare_level_instruction_batches_001.py --validate-only
  python workspace/scripts/prepare_level_instruction_batches_001.py
  python workspace/scripts/prepare_level_instruction_batches_001.py --check-existing

All three inputs are validated on every run. --batch selects which complete
package to publish, never changes the frozen 37-ID authoring scope.
"""
from __future__ import annotations
import argparse
import copy
from pathlib import Path

from draft_checkpoint import Inputs, json_bytes, require, sha, unique_index, write_new_outputs
from draft_checkpoint_002 import validate_instruction_text
from prepare_miniseries_instruction_batch_002 import strict_json, verify_source_record, wording_baselines
from prepare_translation_context import validate_baseline
from preflight_draft_text_001 import scan, recompose, verify_parse

ROOT = Path(__file__).resolve().parents[2]
SELF = 'workspace/scripts/prepare_level_instruction_batches_001.py'
BASELINE = 'workspace/text/source/global_en_strings.json'
BASELINE_SHA = '96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149'
SOURCE_CONTEXT = 'work/analysis/level_instruction_context_001.json'
SOURCE_CONTEXT_SHA = '21cad12a89148a241259730ad4399a6fcd90a603770454932ac2d4997cdaf1c6'
ADMINISTRATIVE = ('README.md', 'docs/STATUS.md')
ROLES = ('ordinary_instruction', 'ninja_instruction')
SPECS = {
    'titanic_dino': dict(authored_revision='001', count=10, units=6, tokens=61,
        sha256='4793e3966411dcf3cc180c139cd9bc2a3dd8cae1bc01b2e3c4bce487757a1e38'),
    'scifi_tomb_forest': dict(authored_revision='002', count=15, units=9, tokens=88,
        sha256='27e2c29b197808d48215489e07abdf404963d060c6435dfd72017960510e4e6a'),
    'kungfu_studio_survival': dict(authored_revision='002', count=12, units=8, tokens=78,
        sha256='8afcf6e1cc4add2d964228d4191f9bca17142d709c575f98390ab61dcded9bcf'),
}
DEPENDENCIES = {
    'draft_checkpoint.py': 'c9b78a859506bd01fe455b0ca2d578351e7d5d2a61e072b0eecdf4e44b90135c',
    'draft_checkpoint_002.py': 'b525c4f74789b577f1589c1d47f193cb5565f7546388593d1669c253e71ac108',
    'prepare_miniseries_instruction_batch_002.py': 'c8aa75415397043cdaa8f0210ecf7000ef7fcb4f352a1a8f80cb1dee241d31af',
    'prepare_translation_context.py': '77d9196d0725bf2bf94d045f5b78f8dc0862c5dd443676592d64308f655b63d0',
    'preflight_draft_text_001.py': '044b12b3ad47e45b778c93e57c390d5220130875d9561e5307879d29df8685a8',
    'catalog_ui_drafts.py': '4766323380bacbd610d79e808a69b0d6142c51c9cb39f688618dac54320ff0b0',
}


def contract(batch):
    require(batch in SPECS, 'Unknown complete batch')
    stem = 'level_' + batch + '_instructions'
    return dict(authored_path='workspace/text/translation/' + stem + '_authored_' + SPECS[batch]['authored_revision'] + '.json',
        draft_id=stem.replace('_', '-') + '-draft-001',
        draft_path='workspace/text/translation/' + stem + '_draft_001.json',
        context_path='workspace/text/reports/' + stem + '_001/context.json',
        document_path='docs/' + stem + '_draft_001.md')


def verify_extended_record(record, data):
    raw = data[record['source_path']]
    verify_source_record(record, raw)
    require(record['source_sha256'] == sha(raw), 'Extended record source hash mismatch')
    require(record['raw_value_utf16le_hex'] == record['raw_value'].encode('utf-16le').hex(), 'Source value UTF16 bytes changed')
    require(record['empty_value'] == (record['raw_value'] == ''), 'Source empty value changed')
    for token in record['controls_in_source_order']:
        value, offset = token['token'], token['character_offset']
        require(record['raw_value'][offset:offset + len(value)] == value, 'Source control offset changed')
        require(value.encode('utf-16le').hex() == token['raw_utf16le_hex'], 'Source control bytes changed')


def verify_block(block, data):
    start, size = block['byte_offset'], block['byte_size']
    chunk = data[block['source']][start:start + size]
    require(start >= 0 and len(chunk) == size and chunk == bytes.fromhex(block['raw_hex']), 'Source block bytes changed')
    require(sha(chunk) == block['sha256'], 'Source block hash changed')
    require(chunk.decode('ascii') == block['text'], 'Source block text changed')


def verify_xbe_spans(value, raw):
    count = 0
    if isinstance(value, dict):
        if 'file_offset' in value and 'raw_hex' in value:
            start, chunk = value['file_offset'], bytes.fromhex(value['raw_hex'])
            require(isinstance(start, int) and start >= 0 and raw[start:start + len(chunk)] == chunk,
                    'XBE evidence bytes changed')
            if 'sha256' in value:
                require(sha(chunk) == value['sha256'], 'XBE evidence hash changed')
            count += 1
        count += sum(verify_xbe_spans(child, raw) for child in value.values())
    elif isinstance(value, list):
        count += sum(verify_xbe_spans(child, raw) for child in value)
    return count


def load_sources(inputs):
    baseline = strict_json(inputs.read(BASELINE, BASELINE_SHA))
    raw = inputs.read(baseline['source_path'], baseline['source_sha256'])
    rows = validate_baseline(baseline, raw)
    require(len(rows) == 1115, 'Primary source denominator changed')
    source = strict_json(inputs.read(SOURCE_CONTEXT, SOURCE_CONTEXT_SHA))
    data = {}
    # These two hashes describe preservation during the historical audit. They
    # are not prose/source dependencies and the parent owns subsequent updates.
    for path, digest in source['input_sha256'].items():
        if path not in ADMINISTRATIVE:
            data[path] = inputs.read(path, digest)
    disc = source['source_identity']; member = disc['objects_member_inventory']
    require(inputs.path(disc['iso_relative_path']).stat().st_size == disc['iso_size'], 'Original ISO size changed')
    inputs.region('source-disc:objects.txt', disc['iso_relative_path'], member['offset'], member['size'], disc['objects_member_sha256'])
    with inputs.path(disc['iso_relative_path']).open('rb') as stream:
        stream.seek(member['offset']); data['source-disc:objects.txt'] = stream.read(member['size'])
    require(sha(data['source-disc:objects.txt']) == disc['objects_member_sha256'], 'Objects member changed')
    by_id = unique_index(rows, 'source ID')
    records = unique_index(source['records'], 'full-context ID')
    require(len(records) == 325 and len(source['functional_units']) == 23, 'Full source context scope changed')
    for record in records.values():
        actual = record['source_record']
        require(all(actual[k] == v for k, v in by_id[record['id']].items()), 'English context differs from baseline')
        for localized in [actual, *record['same_disc_comparison'].values()]:
            verify_extended_record(localized, data)
    for key in ('level_blocks', 'configuration_blocks', 'wave_files', 'screens'):
        for block in source[key]:
            verify_block(block, data)
    span_count = verify_xbe_spans(source, data['extracted/disc/default.xbe'])
    units = unique_index(source['functional_units'], 'functional unit')
    for unit in units.values():
        for record in unit['full_functional_english_context']:
            expected = records[record['id']]['source_record']
            require({k: v for k, v in record.items() if k != 'role'} == expected, 'Functional-unit record mismatch')
    return rows, raw, source, span_count


def validate_authored(authored, count):
    require(isinstance(authored, dict) and isinstance(authored.get('entries'), list), 'Expected authored entries')
    require(authored.get('source_baseline') == BASELINE and authored.get('source_baseline_sha256') == BASELINE_SHA,
            'Authored source baseline mismatch')
    require(authored.get('human_approval') is False and authored.get('selected_for_build') is False, 'Authored approval state changed')
    require(len(authored['entries']) == count, 'Authored batch count changed')
    for entry in authored['entries']:
        require(isinstance(entry, dict) and set(entry) == {'id', 'draft_text', 'notes'}, 'Authored entry contract changed')
        require(isinstance(entry['id'], str), 'Authored identity must be a string')
        require(isinstance(entry['draft_text'], str) and bool(entry['draft_text']), 'Expected nonempty authored text')
        require(isinstance(entry['notes'], list) and all(isinstance(note, str) for note in entry['notes']), 'Expected string-array notes')
    return unique_index(authored['entries'], 'authored ID')


def bind_units(source, authored_by_batch):
    expected = source['primary_instruction_ids']
    require(len(expected) == len(set(expected)) == 37, 'Expected exactly 37 unique primary source instruction IDs')
    union = [identity for entries in authored_by_batch.values() for identity in entries]
    require(len(union) == len(set(union)) == 37 and set(union) == set(expected), 'Authored union must equal exact 37 source IDs')
    result = {batch: [] for batch in authored_by_batch}
    role_ids = []
    for unit in source['functional_units']:
        ids = {unit['record_ids'][role] for role in ROLES if unit['record_ids'][role] is not None}
        require(bool(ids) and ids <= set(expected), 'Invented or missing functional-unit instruction')
        owners = [batch for batch, entries in authored_by_batch.items() if ids <= set(entries)]
        require(len(owners) == 1, 'Functional unit is split across batches or unassigned')
        result[owners[0]].append(unit)
        role_ids.extend(unit['record_ids'][role] for role in ROLES if unit['record_ids'][role] is not None)
    require(set(role_ids) == set(expected) and len(role_ids) == 43, 'Shared ordinary/NC closing source scope changed')
    for batch, units in result.items():
        require(len(units) == SPECS[batch]['units'], 'Batch whole-unit count changed')
    return result


def select_evidence(source, units):
    config_names = {name for unit in units for name in unit['configuration_block_names']}
    level_names = {unit['full_level_block_ref']['name'] for unit in units}
    wave_paths = {ref['path'] for unit in units for ref in unit['full_level_block_ref']['wave_references'] if ref['file_present']}
    result = {}
    for key, field, wanted in [('configuration_blocks', 'name', config_names), ('level_blocks', 'name', level_names),
                              ('wave_files', 'source', wave_paths)]:
        result[key] = copy.deepcopy([block for block in source[key] if block[field] in wanted])
        require({block[field] for block in result[key]} == wanted, 'Missing whole-unit evidence: ' + key)
    for unit in units:
        ref = unit['full_level_block_ref']
        block = next(block for block in result['level_blocks'] if block['name'] == ref['name'])
        require(all(block[key] == ref[key] for key in ('name', 'source', 'byte_offset', 'sha256')), 'Level-block reference changed')
    return result


def simulate(raw, rows, proposals, expected_tokens):
    noop, plan = recompose(raw, rows, {})
    require(noop == raw and verify_parse(noop, rows, {}, plan) == 1115, 'No-op exact roundtrip failed')
    simulated, plan = recompose(raw, rows, proposals)
    untouched = verify_parse(simulated, rows, proposals, plan)
    require(untouched == 1115 - len(proposals), 'Untouched source count changed')
    tokens = sum(len(scan(text)[0]) for text in proposals.values())
    require(tokens == expected_tokens, 'Protected token denominator changed')
    return dict(status='PASS', source_records=1115, candidate_records=len(proposals), untouched_records=untouched,
        protected_token_count=tokens, no_op_exact_roundtrip=True, memory_only_reparse=True,
        simulation_size=len(simulated), simulation_sha256=sha(simulated), INF_emitted=False)


def build_packages(root=ROOT):
    inputs = Inputs(root)
    for name, digest in DEPENDENCIES.items():
        inputs.read('workspace/scripts/' + name, digest)
    inputs.read(SELF)
    rows, raw, source, span_count = load_sources(inputs)
    by_id = unique_index(rows, 'source ID')
    authored, indexed = {}, {}
    for batch, spec in SPECS.items():
        path = contract(batch)['authored_path']
        authored[batch] = strict_json(inputs.read(path, spec['sha256']))
        indexed[batch] = validate_authored(authored[batch], spec['count'])
        revision = authored[batch].get('authored_revision')
        if revision:
            prior = strict_json(inputs.read(revision['prior_path'], revision['prior_sha256']))
            prior_entries = unique_index(prior['entries'], 'prior authored ID')
            require(set(prior_entries) == set(indexed[batch]), 'Authored revision identity drift')
            changed = [identity for identity in prior_entries if prior_entries[identity] != indexed[batch][identity]]
            require(changed == [revision['changed_id']], 'Authored revision differs outside its one recorded entry')
            require(prior_entries[changed[0]]['draft_text'] == revision['prior_text'], 'Authored prior wording mismatch')
    units_by_batch = bind_units(source, indexed)
    candidates = wording_baselines(inputs, rows)
    title_by_id = unique_index(candidates['level_titles']['entries'], 'level-title ID')
    for unit in source['functional_units']:
        for candidate in unit['title_candidates']:
            require(candidate['draft_text'] == title_by_id[candidate['id']]['draft_text'], 'Functional title candidate changed')
    union = {}
    for entries in indexed.values():
        for identity, entry in entries.items():
            validate_instruction_text(by_id[identity]['raw_value'], entry['draft_text'])
            union[identity] = entry['draft_text']
    union_checks = simulate(raw, rows, union, 227)
    outputs, contexts = {}, {}
    for batch, spec in SPECS.items():
        paths, units = contract(batch), units_by_batch[batch]
        entries, entry_contexts, proposals = [], [], {}
        for identity, entry in indexed[batch].items():
            record = by_id[identity]; text = entry['draft_text']
            constraints = validate_instruction_text(record['raw_value'], text)
            tokens, blanks = scan(record['raw_value'])
            refs = [dict(unit_id=unit['id'], roles=[role for role in ROLES if unit['record_ids'][role] == identity])
                    for unit in units if identity in [unit['record_ids'][role] for role in ROLES]]
            require(bool(refs), 'Instruction lacks whole functional unit')
            proposals[identity] = text
            entries.append(dict(id=identity, draft_text=text))
            entry_contexts.append(dict(id=identity, wording_id=paths['draft_id'] + ':' + identity,
                source_record=copy.deepcopy(record), source_text=record['raw_value'],
                source_line_sha256=sha(bytes.fromhex(record['raw_line_hex'])),
                source_value_utf16le_hex=record['raw_value'].encode('utf-16le').hex(),
                source_value_utf16le_sha256=sha(record['raw_value'].encode('utf-16le')),
                full_functional_unit_refs=refs, protected_controls=tokens, blank_segments=blanks, **constraints,
                semantic_notes=copy.deepcopy(entry['notes']), exact_authored_entry=copy.deepcopy(entry),
                authored_text_utf8_sha256=sha(text.encode('utf-8')), draft_value_utf16le_hex=text.encode('utf-16le').hex(),
                human_approval=False, selected_for_build=False, distribution_eligible=False, runtime_verified=False))
        checks = simulate(raw, rows, proposals, spec['tokens'])
        checks.update(whole_functional_units=len(units), complete_audit_english_records_verified=325,
            complete_audit_localized_records_verified=650, xbe_byte_spans_verified=span_count,
            exact_authored_wording_and_notes_retained=True,
            literal_quote_count=sum(entry['literal_quote_count'] for entry in entry_contexts))
        draft = dict(schema_version=1, draft_id=paths['draft_id'], purpose='serialize_exact_authored_level_instructions',
            source_baseline=BASELINE, source_baseline_sha256=BASELINE_SHA, context_package=paths['context_path'],
            authored_path=paths['authored_path'], authored_sha256=spec['sha256'], entries=entries,
            state='in_progress_unapproved', human_approval='not_received', independent_review='pending',
            selected_for_build=False, distribution_eligible=False, runtime_verified=False)
        draft_bytes = json_bytes(draft)
        context_ids = {record['id'] for unit in units for record in unit['full_functional_english_context']}
        context = dict(schema_version=1, serializer=SELF, serializer_sha256=inputs.hashes[SELF],
            draft_path=paths['draft_path'], draft_sha256=sha(draft_bytes), source_context=SOURCE_CONTEXT,
            source_context_sha256=SOURCE_CONTEXT_SHA, source_identity=copy.deepcopy(source['source_identity']),
            input_sha256=dict(inputs.hashes), input_regions=copy.deepcopy(inputs.regions),
            historical_administrative_hashes={path: source['input_sha256'][path] for path in ADMINISTRATIVE},
            administrative_hash_limit='Historical audit preservation only; parent-owned README/STATUS are not current semantic inputs or reproduction gates.',
            exact_authored_input=copy.deepcopy(authored[batch]), entries=entry_contexts,
            full_functional_units=copy.deepcopy(units), full_unit_source_evidence=select_evidence(source, units),
            full_functional_source_records=copy.deepcopy([record for record in source['records'] if record['id'] in context_ids]),
            global_source_evidence={key: copy.deepcopy(source[key]) for key in
                ('pointer_tables', 'missing_table_source_keys', 'source_progression_order', 'screens', 'consumer_findings',
                 'token_policy_source', 'discrepancies_and_meaning_risks', 'bounded_disassembly', 'decoder', 'limits')},
            exact_wording_and_manual_baselines=candidates, mechanical_checks=checks,
            all_three_batch_union=dict(primary_instruction_ids=copy.deepcopy(source['primary_instruction_ids']),
                batches={name: dict(authored_path=contract(name)['authored_path'], sha256=SPECS[name]['sha256'],
                    ids=list(indexed[name])) for name in SPECS}, mechanical_checks=union_checks),
            human_approval=False, selected_for_build=False, distribution_eligible=False, runtime_verified=False,
            limits=['Serialization only. Exact authored prose and notes are copied, never normalized or rewritten.',
                'Independent semantic review is pending. Mechanical checks do not approve wording, layout, terminology or runtime behavior.',
                'The six NC closing roles share ordinary instruction IDs and receive no duplicate translation credit.',
                'Missing source keys, empty values, selector uncertainty and threshold discrepancies remain explicit source evidence.',
                'Full ISO identity is inherited from the pinned audit; this run rereads the objects member and ISO size, not the whole ISO.',
                'Source titles, character names and manual terms are evidence/current unapproved candidates, not newly adopted terminology.',
                'Current426 catalog, biography catalog, combo alternatives, ISO003 selection and every prior artifact remain unchanged.',
                'No canonical ledger, INF, JAM, ISO, font, emulator, UI, approval or build state is modified.'])
        lines = ['# ' + paths['draft_id'], '',
            str(spec['count']) + ' exact authored instruction candidates across ' + str(len(units)) + ' complete functional units.', '',
            'Independent review is pending. Human approval, build selection and release eligibility remain false.', '',
            'Authored input: ' + paths['authored_path'], 'Authored SHA-256: ' + spec['sha256'],
            'Serializer SHA-256: ' + inputs.hashes[SELF], 'Context: ' + paths['context_path'], '']
        for entry in authored[batch]['entries']:
            lines += ['## ' + entry['id'], '', entry['draft_text'], '']
            lines += ['- Authored note: ' + note for note in entry['notes']] + ['']
        lines += ['Exact source bytes, control tokens, integers, quotes, blank segments, trailing spaces, full functional units, configurations and current wording candidates are bound in the context JSON.',
            '37 unique source instruction IDs across all three batches; shared NC closing roles are counted once. No checkpoint or game resource was published.', '']
        outputs.update({paths['draft_path']: draft_bytes, paths['context_path']: json_bytes(context),
                        paths['document_path']: '\n'.join(lines).encode('utf-8')})
        contexts[batch] = context
    inputs.verify()
    return inputs, outputs, contexts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--batch', choices=['all', *SPECS], default='all')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--validate-only', action='store_true')
    modes.add_argument('--check-existing', action='store_true')
    args = parser.parse_args()
    inputs, outputs, contexts = build_packages()
    selected = list(SPECS) if args.batch == 'all' else [args.batch]
    selected_paths = {contract(batch)[key] for batch in selected for key in ('draft_path', 'context_path', 'document_path')}
    outputs = {path: raw for path, raw in outputs.items() if path in selected_paths}
    if not args.validate_only:
        write_new_outputs(inputs, outputs, args.check_existing)
    print(json_bytes(dict(mode='validate-only' if args.validate_only else 'check-existing' if args.check_existing else 'published',
        serializer_sha256=inputs.hashes[SELF], artifacts={path: sha(raw) for path, raw in outputs.items()},
        mechanical_checks={batch: contexts[batch]['mechanical_checks'] for batch in selected})).decode('utf-8'))


if __name__ == '__main__':
    main()
