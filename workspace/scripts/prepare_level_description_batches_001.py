"""Frozen, file-only serialization of parent-authored 110 level descriptions/locks.

--prepare writes the source contract without translated prose.
--split serializes exact original whole-unit input into three flat author files.
--freeze binds the three complete author files in a new immutable manifest.
--validate-only checks that manifest and all 1,115 source records in memory.
--write emits new draft/context/document packages; --check-existing reproduces.
No mode edits source, old output, current catalogs, product resources or prose.
"""
from __future__ import annotations
import argparse
import copy
import re
import struct
from pathlib import Path

from draft_checkpoint import Inputs, json_bytes, require, sha, unique_index, write_new_outputs
from draft_checkpoint_002 import validate_instruction_text
from prepare_level_instruction_batches_001 import (
    BASELINE, BASELINE_SHA, SOURCE_CONTEXT, SOURCE_CONTEXT_SHA, DEPENDENCIES,
    load_sources, select_evidence, simulate, validate_authored)
from prepare_miniseries_instruction_batch_002 import strict_json, wording_baselines
from preflight_draft_text_001 import scan

ROOT = Path(__file__).resolve().parents[2]
SELF = 'workspace/scripts/prepare_level_description_batches_001.py'
HELPER = 'workspace/scripts/prepare_level_instruction_batches_001.py'
HELPER_SHA = '3a794c7dfcdbeace15b9ace11675fc0f9edb8756eb365f441f58eded549752c7'
PREPARED = 'work/analysis/level_description_context_001.json'
MANIFEST = 'workspace/text/translation/level_descriptions_authored_manifest_001.json'
CATALOG = 'workspace/text/reports/draft_worklist_010.json'
CATALOG_SHA = 'abc473278793ecddb15b75c4fabeb6cab401a25ae98664859481429dc486987b'
CURRENT = 'workspace/text/reports/draft_worklist_011.json'
CURRENT_SHA = 'e63744a66249dee30704d6c678965dd8579afe1cd4783edd841160590764db85'
ORIGINAL_AUTHORED = 'workspace/text/translation/level_descriptions_authored_001.json'
ORIGINAL_AUTHORED_SHA = 'b59866e30e0062d7a9b8bb76ec425faba4b44410b30437589141fe081fd9d7cf'
TRAINING = 'workspace/text/translation/character_training_names_draft_001.json'
TRAINING_SHA = 'cb5ce7509544b37a43326ddfd3dec32659bc79750dfe267aaab69d9a00315c61'
REVISIONS = 'workspace/text/translation/reference_consistency_candidates_001.json'
REVISIONS_SHA = 'a5ca04cc5cc47026a8a90203aba79c752957ad7a269e46d8b04392fc6e455283'
ROLES = ('description', 'description_at_3', 'description_at_4',
         'battle_description', 'championship_description', 'lock')
SPECS = {
    'titanic_dino': dict(families=('TITANIC', 'DINOSAUR'), count=30, units=6),
    'scifi_tomb_forest': dict(families=('SCIFI', 'ADVENTURE', 'FOREST'), count=45, units=9),
    'kungfu_studio_survival': dict(families=('KUNGFU', 'WAREHOUSE', 'NC_SURVIVAL'), count=35, units=8),
}
FALSE_FLAGS = dict(human_approval=False, selected_for_build=False,
                   distribution_eligible=False, runtime_verified=False)
CONSUMER_RANGES = (
    ('championship_description_getter', 0x1647f0, 0x1647fe),
    ('lock_or_description_getter', 0x15a950, 0x15a99e),
)


def contract(batch):
    require(batch in SPECS, 'Unknown whole description batch')
    stem = 'level_' + batch + '_descriptions'
    return dict(authored_path='workspace/text/translation/' + stem + '_authored_001.json',
                draft_id=stem.replace('_', '-') + '-draft-001',
                draft_path='workspace/text/translation/' + stem + '_draft_001.json',
                context_path='workspace/text/reports/' + stem + '_001/context.json',
                document_path='docs/' + stem + '_draft_001.md')


def assign_units(source):
    """Select whole units by their explicit source IDs, never prose or asset names."""
    result = {batch: [] for batch in SPECS}
    for unit in source['functional_units']:
        name = unit['id'].removeprefix('level-unit:')
        owners = [batch for batch, spec in SPECS.items()
                  if any(name.startswith(family + '_') for family in spec['families'])]
        require(len(owners) == 1, 'Unassigned or overlapping functional unit: ' + name)
        result[owners[0]].append(unit)
    expected = set(source['primary_description_ids'])
    require(len(expected) == len(source['primary_description_ids']) == 88, 'Description denominator drift')
    locks = {unit['record_ids']['lock'] for unit in source['functional_units']} - {None}
    require(len(locks) == 22 and not locks & expected, 'Lock denominator drift')
    all_ids = []
    for batch, units in result.items():
        require(len(units) == SPECS[batch]['units'], 'Whole-unit denominator drift')
        ids = [unit['record_ids'][role] for unit in units for role in ROLES if unit['record_ids'][role] is not None]
        require(len(ids) == len(set(ids)) == SPECS[batch]['count'], 'Batch ID denominator drift')
        all_ids.extend(ids)
    require(len(all_ids) == len(set(all_ids)) == 110 and set(all_ids) == expected | locks, 'Exact110 union drift')
    return result


def bounded_consumer_evidence(raw):
    """Decode only exact function boundaries; no invented width or live-state claim."""
    import capstone
    u32 = lambda offset: struct.unpack_from('<I', raw, offset)[0]
    sections = [struct.unpack_from('<9I', raw, u32(0x120)-u32(0x104)+i*56)
                for i in range(u32(0x11c))]
    def offset(va, size):
        matches = [s for s in sections if s[1] <= va and va+size <= s[1]+s[4]]
        require(len(matches) == 1, 'Ambiguous XBE source range')
        return matches[0][3] + va-matches[0][1]
    decoder = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    evidence = []
    for name, start, end in CONSUMER_RANGES:
        at = offset(start, end-start); chunk = raw[at:at+end-start]
        instructions = list(decoder.disasm(chunk, start))
        require(sum(i.size for i in instructions) == end-start, 'Incomplete exact function decode')
        evidence.append(dict(id=name, source='extracted/disc/default.xbe', va_start=hex(start),
            va_end_exclusive=hex(end), file_offset=at, raw_hex=chunk.hex(), sha256=sha(chunk),
            instructions=[dict(va=hex(i.address), raw_hex=i.bytes.hex(), mnemonic=i.mnemonic,
                               operands=i.op_str) for i in instructions]))
    # The second getter's unsupported-mode fallback is a separate literal key.
    start = offset(0x2e9b04, 1); end = raw.index(0, start)+1; chunk = raw[start:end]
    return dict(decoder=dict(name='capstone', version=capstone.__version__, architecture='x86', mode=32),
        bounded_disassembly=evidence, other_mode_fallback=dict(va='0x2e9b04', file_offset=start,
            raw_hex=chunk.hex(), text=chunk[:-1].decode('ascii'), sha256=sha(chunk)),
        findings=[
            '0x1647F0 loads first stack argument, indexes 0x35DE54 by that index, and returns ret8. It does not multiply the index by three or inspect the second argument.',
            '0x15A950 iterates list owner+0x120. For every node with record+0x1C==0: byte+0x0C==0 selects description+0x2C; nonzero selects lock+0x30 only if owner+0x134 is 0 or1. Other modes use the separately recorded fallback literal.',
            'The getter overwrites its result while iterating and returns the last qualifying node. Actual selection, flag writers, live mode, lookup success and runtime residency remain unverified.',
            'The pinned full context binds ordinary getter0x1620C0 to0x35DD18 and BAT getter0x163FE0 to0x35DDB8 using3*first+second. At0x156701..0x156740, result3/4 of0x160BF0 selects DESC_3/DESC_4 tables0x35ED88/0x35EE28; other results call virtual+0x40.',
            'These exact pointer and consumer branches establish roles, not geometry, line wrap, glyph supply, truncation behavior or runtime fit.'],
        runtime_verified=False, layout_verified=False)


def load_preparation(root=ROOT):
    inputs = Inputs(root)
    for name, digest in DEPENDENCIES.items():
        inputs.read('workspace/scripts/' + name, digest)
    inputs.read(HELPER, HELPER_SHA); inputs.read(SELF)
    rows, raw, source, spans = load_sources(inputs)
    batches = assign_units(source); by_id = unique_index(rows, 'baseline ID')
    target_ids = {unit['record_ids'][role] for units in batches.values() for unit in units
                  for role in ROLES if unit['record_ids'][role] is not None}
    current = strict_json(inputs.read(CATALOG, CATALOG_SHA))
    require(len(current['records']) == 426, 'Catalog010 scope drift')
    overlap = target_ids & set(unique_index(current['records'], 'catalog010 ID'))
    require(not overlap, 'Existing catalog010 wording overlaps proposed new IDs')
    current463 = strict_json(inputs.read(CURRENT, CURRENT_SHA))
    current_ids = set(unique_index(current463['records'], 'catalog011 ID'))
    require(len(current_ids) == 463 and not target_ids & current_ids, 'Current463 scope or target overlap drift')
    require(not target_ids & set(source['primary_instruction_ids']), 'Description/instruction scope overlap')
    references = wording_baselines(inputs, rows)
    prior = strict_json(inputs.read(TRAINING, TRAINING_SHA))
    revisions = strict_json(inputs.read(REVISIONS, REVISIONS_SHA))
    for doc in (prior, revisions):
        require(doc['source_baseline_sha256'] == BASELINE_SHA, 'Reference source baseline drift')
        require(doc['selected_for_build'] is False and doc['distribution_eligible'] is False, 'Reference state drift')
    prior_by_id = unique_index(prior['entries'], 'prior training reference ID')
    revised = unique_index(revisions['entries'], 'reference revision ID')
    reference_entries = []
    for identity, entry in prior_by_id.items():
        if 'TRAIN_' not in identity:
            continue
        replacement = revised.get(identity)
        selected = replacement or entry
        origin = revisions if replacement else prior
        current_record = next(record for record in current463['records'] if record['id'] == identity)
        require(current_record['draft_text'] == selected['draft_text'], 'Training reference differs from catalog011')
        require(current_record['wording_id'] == origin['draft_id']+':'+identity, 'Training reference wording identity drift')
        reference_entries.append(dict(id=identity, source_record=copy.deepcopy(by_id[identity]),
            current_candidate=copy.deepcopy(selected), candidate_wording_id=origin['draft_id']+':'+identity,
            path=REVISIONS if replacement else TRAINING,
            sha256=REVISIONS_SHA if replacement else TRAINING_SHA,
            prior_candidate=copy.deepcopy(entry) if replacement else None,
            relationship='explicit_parent_authored_revision' if replacement else 'existing_parent_authored_candidate',
            **FALSE_FLAGS))
    references['training_titles_with_explicit_revisions'] = reference_entries
    references['reference_revision_package'] = dict(path=REVISIONS, sha256=REVISIONS_SHA,
                                                     exact_document=revisions, **FALSE_FLAGS)
    for identity in target_ids:
        require(scan(by_id[identity]['raw_value'])[0] == [], 'Unexpected source control in exact110')
        require(by_id[identity]['raw_value'] != '', 'Unexpected empty target source value')
    # Source-only no-op simulation is explicit, not a translation candidate.
    noop = simulate(raw, rows, {}, 0)
    consumers = bounded_consumer_evidence(inputs.read('extracted/disc/default.xbe'))
    batch_contracts = {}
    for batch, units in batches.items():
        ids = {unit['record_ids'][role] for unit in units for role in ROLES if unit['record_ids'][role] is not None}
        batch_contracts[batch] = dict(**contract(batch), count=len(ids), units=len(units),
            unit_ids=[unit['id'] for unit in units], ids=[row['id'] for row in rows if row['id'] in ids])
    prepared = dict(schema_version=1, audit_id='level_description_context_001',
        purpose='exact_source_context_and_authoring_contract_no_new_translated_prose',
        serializer=SELF, serializer_sha256=inputs.hashes[SELF], source_context=SOURCE_CONTEXT,
        source_context_sha256=SOURCE_CONTEXT_SHA, source_baseline=BASELINE, source_baseline_sha256=BASELINE_SHA,
        source_identity=copy.deepcopy(source['source_identity']), input_sha256=dict(inputs.hashes),
        input_regions=copy.deepcopy(inputs.regions),
        summary=dict(description_records=88, existing_lock_records=22, total=110, whole_functional_units=23,
            primary_source_records=1115, verified_context_EN_records=325, verified_context_FR_DE_records=650,
            verified_xbe_spans=spans, catalog010_overlap=0, catalog011_overlap=0, primary_instruction_overlap=0,
            source_controls=0, new_translation_written=False),
        batches=batch_contracts,
        exact_target_records=[copy.deepcopy(record) for record in source['records'] if record['id'] in target_ids],
        full_functional_units=copy.deepcopy(source['functional_units']),
        full_functional_source_records=copy.deepcopy(source['records']),
        full_unit_source_evidence=select_evidence(source, source['functional_units']),
        global_source_evidence={key: copy.deepcopy(source[key]) for key in
            ('pointer_tables', 'missing_table_source_keys', 'source_progression_order', 'screens', 'consumer_findings',
             'token_policy_source', 'discrepancies_and_meaning_risks', 'bounded_disassembly', 'decoder', 'limits')},
        additional_consumer_evidence=consumers, exact_wording_and_manual_baselines=references,
        source_only_noop_roundtrip=noop, authored_entry_contract=['id', 'draft_text', 'notes'],
        meaning_risks=[
            'SURVIVAL1 lock is named by XBE but absent from INF. No source record or translation is invented. Empty C string, null pointer, missing key and present empty INF value remain distinct in exact tables/records.',
            'Warehouse MAIN instruction pass4 and MAIN_DESC_4/final-scene lock5 are distinct gates. Survival DESC_3 requires4 stars everywhere; DESC_4 contains playful no-unlock incentives and must not gain invented rewards.',
            'SCIFI_CS DE wording can imply escaping from experiments. EN/FR plus complete instruction unit establish escaped experiments to recapture and put in the crate.',
            'FOREST_CS protects the princess from invincible Ninjas, with the instruction using her as the thrown object to knock them off. Do not infer normal damage or an attack-the-princess objective.',
            'Training Taunt reference follows the exact explicit revision package, retaining the prior candidate separately. All names, wording, adaptation, presentation and release approval remain pending.',
            'Runtime threshold/template/wave selection remains unresolved. Preserve source advice and do not silently correct numbers from an unproven active configuration.'],
        **FALSE_FLAGS,
        limits=['Static file evidence only; no UI, emulator, process, window, input, product build or source modification.',
            'No source maximum is a consumer width limit. Layout, line wrap, glyph capacity and runtime fit are not established by this report.',
            'Source comparison is against exact current extracted EN/FR/DE bytes. Full ISO SHA is inherited; only size and objects.txt extent are reread.',
            'Catalog010/current463 catalog011, all previous packages, canonical ledger and administrative documents are not written.'])
    inputs.verify()
    return inputs, rows, raw, source, batches, prepared


def split_documents(inputs, prepared):
    original = strict_json(inputs.read(ORIGINAL_AUTHORED, ORIGINAL_AUTHORED_SHA))
    require(original['context'] == SOURCE_CONTEXT and original['context_sha256'] == SOURCE_CONTEXT_SHA,
            'Original author context binding drift')
    require(isinstance(original.get('notes'), list) and all(isinstance(note, str) for note in original['notes']),
            'Original notes contract drift')
    require(isinstance(original.get('units'), list) and len(original['units']) == 23, 'Original whole-unit count drift')
    expected_units = {unit['id']:unit for unit in prepared['full_functional_units']}
    original_units, seen_ids = {}, set()
    for unit in original['units']:
        require(set(unit) == {'unit_id', 'entries'}, 'Original authored unit contract drift')
        identity = unit['unit_id']
        require(identity in expected_units and identity not in original_units, 'Duplicate or unknown original unit')
        expected = {expected_units[identity]['record_ids'][role] for role in ROLES} - {None}
        entries = unique_index(unit['entries'], 'original authored entry')
        require(set(entries) == expected and not set(entries) & seen_ids, 'Original incomplete or overlapping unit')
        for entry in entries.values():
            require(set(entry) == {'id', 'draft_text'} and isinstance(entry['draft_text'], str) and entry['draft_text'],
                    'Original authored entry contract drift')
        original_units[identity] = unit; seen_ids.update(entries)
    require(set(original_units) == set(expected_units) and len(seen_ids) == 110, 'Original exact110 scope drift')
    result = {}
    for batch in SPECS:
        wanted = set(prepared['batches'][batch]['unit_ids'])
        units = [unit for unit in original['units'] if unit['unit_id'] in wanted]
        result[batch] = dict(schema_version=1, source_baseline=BASELINE, source_baseline_sha256=BASELINE_SHA,
            purpose='mechanical_split_of_exact_parent_authored_input_no_prose_change',
            authoring_origin=dict(path=ORIGINAL_AUTHORED, sha256=ORIGINAL_AUTHORED_SHA,
                exact_original_metadata={key:copy.deepcopy(value) for key,value in original.items() if key != 'units'},
                original_unit_ids=[unit['unit_id'] for unit in units]),
            entries=[dict(id=entry['id'], draft_text=entry['draft_text'], notes=[])
                     for unit in units for entry in unit['entries']], **FALSE_FLAGS)
    return result


def load_authored(inputs, prepared, frozen=None):
    result, bindings, union = {}, {}, {}
    exact_splits = split_documents(inputs, prepared)
    records = {record['id']: record['source_record'] for record in prepared['exact_target_records']}
    for batch, spec in SPECS.items():
        path = contract(batch)['authored_path']
        expected = frozen['batches'][batch]['sha256'] if frozen else None
        authored = strict_json(inputs.read(path, expected))
        require(authored == exact_splits[batch], 'Split author document differs from exact original: '+batch)
        indexed = validate_authored(authored, spec['count'])
        require(set(indexed) == set(prepared['batches'][batch]['ids']), 'Author input differs from exact complete unit scope: ' + batch)
        for flag in ('distribution_eligible', 'runtime_verified'):
            require(authored.get(flag, False) is False, 'Unexpected authored approval/build state')
        for identity, entry in indexed.items():
            validate_instruction_text(records[identity]['raw_value'], entry['draft_text'])
            require(identity not in union, 'Overlapping authored writer')
            union[identity] = entry['draft_text']
        result[batch] = authored
        bindings[batch] = dict(path=path, sha256=inputs.hashes[path], count=spec['count'], ids=list(indexed))
    require(len(union) == 110, 'Authored union denominator drift')
    return result, bindings, union


def freeze_manifest(root=ROOT, check=False):
    inputs, rows, raw, source, batches, prepared = load_preparation(root)
    inputs.read(PREPARED, sha(json_bytes(prepared)))
    authored, bindings, union = load_authored(inputs, prepared)
    checks = simulate(raw, rows, union, 0)
    manifest = dict(schema_version=1, purpose='immutable_binding_of_exact_parent_authored_input',
        serializer=SELF, serializer_sha256=inputs.hashes[SELF], source_context=PREPARED,
        source_context_sha256=inputs.hashes[PREPARED], source_baseline=BASELINE,
        source_baseline_sha256=BASELINE_SHA, batches=bindings, union_mechanical_checks=checks, **FALSE_FLAGS)
    return write_new_outputs(inputs, {MANIFEST: json_bytes(manifest)}, check)


def build_packages(root=ROOT):
    inputs, rows, raw, source, batches, prepared = load_preparation(root)
    inputs.read(PREPARED, sha(json_bytes(prepared)))
    frozen = strict_json(inputs.read(MANIFEST))
    require(frozen['serializer_sha256'] == inputs.hashes[SELF], 'Frozen serializer identity changed')
    require(frozen['source_context_sha256'] == inputs.hashes[PREPARED], 'Frozen source context changed')
    require(frozen['source_baseline_sha256'] == BASELINE_SHA and frozen['source_baseline'] == BASELINE, 'Frozen source baseline drift')
    require(set(frozen['batches']) == set(SPECS), 'Frozen batch scope drift')
    require(all(frozen[flag] is False for flag in FALSE_FLAGS), 'Frozen approval/build state changed')
    authored, bindings, union = load_authored(inputs, prepared, frozen)
    require(bindings == frozen['batches'], 'Authored binding drift')
    checks = simulate(raw, rows, union, 0)
    require(checks == frozen['union_mechanical_checks'], 'Frozen roundtrip drift')
    source_by_id = unique_index(rows, 'baseline ID'); outputs, contexts = {}, {}
    for batch, doc in authored.items():
        paths, units = contract(batch), batches[batch]
        proposals = {entry['id']: entry['draft_text'] for entry in doc['entries']}
        entries = []
        for authored_entry in doc['entries']:
            identity = authored_entry['id']; record = source_by_id[identity]
            constraints = validate_instruction_text(record['raw_value'], authored_entry['draft_text'])
            refs = [dict(unit_id=unit['id'], roles=[role for role in ROLES if unit['record_ids'][role] == identity])
                    for unit in units if identity in [unit['record_ids'][role] for role in ROLES]]
            require(len(refs) == 1, 'Target must join exactly one complete functional unit')
            entries.append(dict(id=identity, wording_id=paths['draft_id']+':'+identity,
                source_record=copy.deepcopy(record), source_text=record['raw_value'],
                source_line_sha256=sha(bytes.fromhex(record['raw_line_hex'])),
                source_value_utf16le_hex=record['raw_value'].encode('utf-16le').hex(),
                source_value_utf16le_sha256=sha(record['raw_value'].encode('utf-16le')),
                full_functional_unit_refs=refs, protected_controls=[], blank_segments=[False], **constraints,
                exact_authored_entry=copy.deepcopy(authored_entry), semantic_notes=copy.deepcopy(authored_entry['notes']),
                authored_text_utf8_sha256=sha(authored_entry['draft_text'].encode('utf-8')),
                draft_value_utf16le_hex=authored_entry['draft_text'].encode('utf-16le').hex(), **FALSE_FLAGS))
        draft = dict(schema_version=1, draft_id=paths['draft_id'], purpose='serialize_exact_parent_authored_level_descriptions_and_locks',
            source_baseline=BASELINE, source_baseline_sha256=BASELINE_SHA, context_package=paths['context_path'],
            authored_path=paths['authored_path'], authored_sha256=bindings[batch]['sha256'],
            authored_manifest=MANIFEST, authored_manifest_sha256=inputs.hashes[MANIFEST],
            entries=[dict(id=entry['id'], draft_text=entry['draft_text']) for entry in doc['entries']],
            state='in_progress_unapproved', independent_review='pending', **FALSE_FLAGS)
        draft_bytes = json_bytes(draft)
        context_ids = {record['id'] for unit in units for record in unit['full_functional_english_context']}
        context = dict(schema_version=1, serializer=SELF, serializer_sha256=inputs.hashes[SELF],
            draft_path=paths['draft_path'], draft_sha256=sha(draft_bytes), source_context=PREPARED,
            source_context_sha256=inputs.hashes[PREPARED], source_identity=copy.deepcopy(source['source_identity']),
            input_sha256=dict(inputs.hashes), input_regions=copy.deepcopy(inputs.regions),
            exact_authored_input=copy.deepcopy(doc), entries=entries,
            full_functional_units=copy.deepcopy(units), full_unit_source_evidence=select_evidence(source, units),
            full_functional_source_records=[copy.deepcopy(record) for record in source['records'] if record['id'] in context_ids],
            global_source_evidence=copy.deepcopy(prepared['global_source_evidence']),
            additional_consumer_evidence=copy.deepcopy(prepared['additional_consumer_evidence']),
            exact_wording_and_manual_baselines=copy.deepcopy(prepared['exact_wording_and_manual_baselines']),
            mechanical_checks=dict(**simulate(raw, rows, proposals, 0), whole_functional_units=len(units),
                complete_audit_english_records_verified=325, complete_audit_localized_records_verified=650,
                exact_authored_wording_and_notes_retained=True),
            all_three_batch_union=dict(batches=copy.deepcopy(bindings), mechanical_checks=checks),
            meaning_risks=copy.deepcopy(prepared['meaning_risks']), **FALSE_FLAGS,
            limits=copy.deepcopy(prepared['limits'])+[
                'Exact authored text and notes are copied without normalization. Serialization does not choose or approve translated prose.',
                'Independent semantic review is pending. No checkpoint, INF, font, JAM or ISO is emitted.'])
        lines = ['# '+paths['draft_id'], '', f"{len(entries)} exact authored candidates across {len(units)} complete functional units.",
            '', 'Independent review pending. Human approval, product selection, distribution eligibility and runtime verification are false.',
            '', 'Authored source: '+paths['authored_path'], 'Authored SHA-256: '+bindings[batch]['sha256'],
            'Context: '+paths['context_path'], '']
        for entry in doc['entries']:
            lines += ['## '+entry['id'], '', entry['draft_text'], '']
            lines += ['- Authored note: '+note for note in entry['notes']]+['']
        outputs.update({paths['draft_path']:draft_bytes, paths['context_path']:json_bytes(context),
                        paths['document_path']:'\n'.join(lines).encode('utf-8')})
        contexts[batch] = context
    inputs.verify()
    return inputs, outputs, contexts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    for flag in ('prepare', 'check-prepared', 'split', 'check-split', 'freeze', 'check-frozen', 'validate-only', 'write', 'check-existing'):
        mode.add_argument('--'+flag, action='store_true')
    args = parser.parse_args()
    if args.prepare or args.check_prepared:
        inputs, rows, raw, source, batches, prepared = load_preparation()
        artifacts = write_new_outputs(inputs, {PREPARED:json_bytes(prepared)}, args.check_prepared)
        print(json_bytes(dict(artifacts=artifacts, summary=prepared['summary'])).decode('utf-8'))
    elif args.split or args.check_split:
        inputs, rows, raw, source, batches, prepared = load_preparation()
        documents = split_documents(inputs, prepared)
        # Validate controls/numbers on the exact copied texts before any output.
        by_id = unique_index(rows, 'baseline ID')
        for batch, document in documents.items():
            indexed = validate_authored(document, SPECS[batch]['count'])
            for identity, entry in indexed.items():
                validate_instruction_text(by_id[identity]['raw_value'], entry['draft_text'])
        artifacts = write_new_outputs(inputs, {contract(batch)['authored_path']:json_bytes(doc)
            for batch,doc in documents.items()}, args.check_split)
        print(json_bytes(dict(artifacts=artifacts, prose_modified=False)).decode('utf-8'))
    elif args.freeze or args.check_frozen:
        print(json_bytes(dict(artifacts=freeze_manifest(check=args.check_frozen))).decode('utf-8'))
    else:
        inputs, outputs, contexts = build_packages()
        if not args.validate_only:
            write_new_outputs(inputs, outputs, args.check_existing)
        print(json_bytes(dict(mode='validate-only' if args.validate_only else 'check-existing' if args.check_existing else 'write',
            artifacts={path:sha(raw) for path,raw in outputs.items()},
            mechanical_checks={batch:context['mechanical_checks'] for batch,context in contexts.items()})).decode('utf-8'))


if __name__ == '__main__':
    main()
