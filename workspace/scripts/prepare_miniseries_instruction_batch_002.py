"""Serialize caller-authored whole instruction/lock groups without changing prose.

Example (run from the project root):
  python workspace/scripts/prepare_miniseries_instruction_batch_002.py \
    workspace/text/translation/miniseries_ninja_chop_instructions_authored_001.json \
    miniseries_ninja_chop_instructions_001 \
    --groups NINJA_1 NINJA_2 NINJA_3 CHOP_1 CHOP_2 CHOP_3

The explicit --groups order must match the authored groups array. No draft,
approval, checkpoint or build is inferred from an unlisted group.
"""
from __future__ import annotations
import argparse
import copy
import json
from pathlib import Path
import re

from draft_checkpoint import Inputs, json_bytes, require, sha, unique_index, write_new_outputs
from prepare_translation_context import validate_baseline
from preflight_draft_text_001 import scan, validate, recompose, verify_parse

ROOT = Path(__file__).resolve().parents[2]
BASELINE = 'workspace/text/source/global_en_strings.json'
SOURCE_CONTEXT = 'work/analysis/miniseries_context_001.json'
MANUAL = 'work/analysis/manual_combat_terms_001.json'
NAMES = 'workspace/text/translation/character_names_draft_002.json'
LEVELS = 'workspace/text/translation/level_titles_draft_001.json'
TITLES = 'workspace/text/translation/miniseries_titles_draft_002.json'
PINS = {
    BASELINE: '96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
    SOURCE_CONTEXT: 'f08376a578dfab4ec999512d636d4a19d6c2b8a35e027d23e62745748fc00012',
    MANUAL: '523ce5a52f94156f959885f7e55bb4244deb01e05575557d6bd3490de4575b84',
    NAMES: '086a0d2027358fb0ff2b1b69e1fdb5f47db2e73059d01a4375574352f0489764',
    LEVELS: '300030f79995c779fefa58ca1b268ce02e44be83439be9fb6cb6b88f9b2ad918',
    TITLES: '9111a779c65b754dbb1ffe4d4d0f81f7d44a3bb5d830bd1b8afcf078b8f4589b',
}
ROLES = ('instruction', 'lock')


def strict_json(raw):
    def object_hook(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, 'Duplicate JSON member: ' + key)
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=object_hook)


def output_contract(batch):
    match = re.fullmatch(r'(miniseries_[a-z0-9_]+_instructions)_([0-9]{3})', batch)
    require(match is not None, 'Batch must be miniseries_<label>_instructions_<three-digit revision>')
    stem, revision = match.groups()
    return dict(draft_id=stem.replace('_', '-') + '-draft-' + revision,
                draft_path='workspace/text/translation/' + stem + '_draft_' + revision + '.json',
                context_path='workspace/text/reports/' + batch + '/context.json',
                document_path='docs/' + stem + '_draft_' + revision + '.md')


def validate_authored(authored, selected_groups, available_groups):
    require(isinstance(authored, dict) and isinstance(authored.get('groups'), list), 'Expected authored groups array')
    require(isinstance(selected_groups, (list, tuple)) and 1 <= len(selected_groups) <= 27,
            'Explicit whole-group selection must contain 1 through 27 groups')
    require(all(isinstance(group, str) for group in selected_groups), 'Group identifiers must be strings')
    require(len(set(selected_groups)) == len(selected_groups), 'Duplicate caller group')
    require(set(selected_groups) <= set(available_groups), 'Unknown caller group')
    actual = []
    for group in authored['groups']:
        require(isinstance(group, dict) and set(group) == {'group', 'instruction', 'lock', 'notes'},
                'Each authored group must contain exactly group, instruction, lock and notes')
        require(isinstance(group['group'], str), 'Authored group identifier must be a string')
        require(all(isinstance(group[role], str) and group[role] for role in ROLES), 'Whole pair requires nonempty instruction and lock strings')
        require(isinstance(group['notes'], list) and all(isinstance(note, str) for note in group['notes']), 'Notes must be a string array')
        actual.append(group['group'])
    require(len(set(actual)) == len(actual), 'Duplicate authored group')
    require(actual == list(selected_groups), 'Authored group order/scope must match explicit caller groups')
    return authored['groups']


def validate_wording(source, target):
    validate(source, target)
    require(source.count('"') == target.count('"'), 'Literal quote count changed')


def verify_source_record(record, raw):
    start, size = record['line_offset'], record['line_size']
    line = bytes.fromhex(record['raw_line_hex'])
    require(start >= 0 and size == len(line) and raw[start:start + size] == line, 'Source record range/raw bytes changed')
    require((record['prefix'] + record['raw_value'] + record['suffix']).encode('utf-16le') == line, 'Source record framing changed')
    if 'raw_line_sha256' in record:
        require(record['raw_line_sha256'] == sha(line), 'Source line hash changed')
    if 'raw_value_utf16le_sha256' in record:
        require(record['raw_value_utf16le_sha256'] == sha(record['raw_value'].encode('utf-16le')), 'Source value hash changed')


def load_sources(inputs):
    baseline = inputs.document(BASELINE, PINS[BASELINE])
    raw = inputs.read(baseline['source_path'], baseline['source_sha256'])
    rows = validate_baseline(baseline, raw)
    require(len(rows) == 1115, 'Primary source scope changed')
    source = inputs.document(SOURCE_CONTEXT, PINS[SOURCE_CONTEXT])
    data = {baseline['source_path']: raw}
    disc = source['source_identity']
    for path, digest in source['input_hashes'].items():
        if path == 'source-disc:objects.txt':
            member = disc['objects_member_inventory']
            require(inputs.path(disc['iso_relative_path']).stat().st_size == disc['iso_size'], 'Source ISO size changed')
            inputs.region(path, disc['iso_relative_path'], member['offset'], member['size'], digest)
            with inputs.path(disc['iso_relative_path']).open('rb') as stream:
                stream.seek(member['offset']); data[path] = stream.read(member['size'])
            require(sha(data[path]) == digest, 'Source objects member changed')
        else:
            require(not path.startswith('source-disc:'), 'Unknown source-disc member')
            data[path] = inputs.read(path, digest)
    groups = {}
    for group in source['functional_groups']:
        name = group['group_id'].removeprefix('miniseries:')
        require(name not in groups, 'Duplicate source group')
        groups[name] = group
    require(len(groups) == 27, 'Expected complete 27-group source context')
    return baseline, rows, raw, source, data, groups


def wording_baselines(inputs, rows):
    by_id = unique_index(rows, 'source ID')
    manual = inputs.document(MANUAL, PINS[MANUAL])
    result = dict(manual=dict(path=MANUAL, sha256=PINS[MANUAL], exact_evidence=manual,
                             authority='evidence_only_not_terminology_adoption'))
    for label, path in [('character_names', NAMES), ('level_titles', LEVELS), ('miniseries_titles', TITLES)]:
        draft = inputs.document(path, PINS[path])
        require(draft['source_baseline_sha256'] == PINS[BASELINE], 'Candidate baseline mismatch')
        require(draft['human_approval'] == 'not_received' and draft['selected_for_build'] is False
                and draft['distribution_eligible'] is False, 'Unexpected candidate approval/build state')
        entries = unique_index(draft['entries'], 'candidate ID')
        copied = []
        for identity, entry in entries.items():
            require(identity in by_id, 'Unknown candidate source ID')
            copied.append(dict(id=identity, wording_id=draft['draft_id'] + ':' + identity,
                               source_text=by_id[identity]['raw_value'],
                               source_line_sha256=sha(bytes.fromhex(by_id[identity]['raw_line_hex'])),
                               draft_text=entry['draft_text'], exact_entry=copy.deepcopy(entry)))
        result[label] = dict(path=path, sha256=PINS[path], draft_id=draft['draft_id'],
                             entries=copied, human_approval=False, selected_for_build=False, distribution_eligible=False)
    return result


def selected_source_context(source, data, selected, rows):
    source_by_id = unique_index(rows, 'source ID')
    original_groups = {group['group_id']: group for group in source['functional_groups']}
    for group in selected:
        require(group == original_groups.get(group['group_id']), 'Full functional group differs from pinned source context')
        require(set(group['english']) == {'title', 'description', 'instruction', 'lock'}, 'Incomplete source functional group')
        for record in group['english'].values():
            row = source_by_id[record['id']]
            require(all(record[key] == value for key, value in row.items()), 'Full-group protected source mismatch')
            verify_source_record(record, data[record['source_path']])
        for localized in group['supporting_languages'].values():
            for record in localized.values():
                verify_source_record(record, data[record['source_path']])
    config_names = {name for group in selected for role, name in group['config_refs'].items() if role != 'script'}
    script_names = {group['config_refs']['script'] for group in selected}
    level_names = {group['level_definition_candidate'] for group in selected}
    wave_paths = {group['wave_file'] for group in selected if group['wave_file'] is not None}
    evidence = {}
    for key, field, wanted in [('configuration_blocks', 'name', config_names), ('script_blocks', 'name', script_names),
                              ('level_blocks', 'name', level_names), ('wave_files', 'source', wave_paths)]:
        blocks = [block for block in source[key] if block[field] in wanted]
        found = {block[field] for block in blocks}
        if key == 'level_blocks':
            # This field is explicitly a candidate in the source audit. LUCY_3's
            # warehouse_deleted_scene has no corresponding bounded block there.
            evidence['unresolved_level_definition_candidates'] = sorted(wanted - found)
        else:
            require(found == wanted, 'Missing full-group evidence: ' + key)
        for block in blocks:
            chunk = data[block['source']][block['byte_offset']:block['byte_offset'] + block['byte_size']]
            require(chunk == bytes.fromhex(block['raw_hex']) and sha(chunk) == block['sha256'], 'Config/script evidence raw bytes changed')
        evidence[key] = copy.deepcopy(blocks)
    return evidence


def build_batch(authored_path, batch, selected_groups, root=ROOT):
    inputs = Inputs(root)
    contract = output_contract(batch)
    authored = strict_json(inputs.read(authored_path))
    baseline, rows, raw, source, data, groups = load_sources(inputs)
    authored_groups = validate_authored(authored, selected_groups, groups)
    selected = [groups[group] for group in selected_groups]
    evidence = selected_source_context(source, data, selected, rows)
    candidates = wording_baselines(inputs, rows)
    by_id = unique_index(rows, 'source ID')
    entries, contexts, proposals = [], [], {}
    for authored_group, group in zip(authored_groups, selected):
        for role in ROLES:
            record = by_id[group['english'][role]['id']]
            text = authored_group[role]
            require(record['id'] not in proposals, 'Duplicate proposal ID across groups')
            validate_wording(record['raw_value'], text)
            proposals[record['id']] = text
            entries.append(dict(id=record['id'], draft_text=text))
            controls, blanks = scan(record['raw_value'])
            contexts.append(dict(id=record['id'], wording_id=contract['draft_id'] + ':' + record['id'],
                source_record=copy.deepcopy(record), source_line_sha256=sha(bytes.fromhex(record['raw_line_hex'])),
                functional_role=role, full_context_group=group['group_id'], full_english_group=copy.deepcopy(group['english']),
                config_refs=copy.deepcopy(group['config_refs']), title_referent=copy.deepcopy(group['title_referent']),
                protected_controls=controls, blank_segments=blanks, literal_quote_count=record['raw_value'].count('"'),
                semantic_notes=copy.deepcopy(authored_group['notes']), authored_text_utf8_sha256=sha(text.encode('utf-8')),
                layout_state='proposed_token_positions_not_approved', human_approval=False,
                distribution_eligible=False, selected_for_build=False, runtime_verified=False))
    require(len(entries) == 2 * len(selected_groups), 'Whole-pair denominator mismatch')
    noop, plan = recompose(raw, rows, {})
    require(noop == raw and verify_parse(noop, rows, {}, plan) == 1115, 'Source no-op roundtrip failed')
    simulated, plan = recompose(raw, rows, proposals)
    untouched = verify_parse(simulated, rows, proposals, plan)
    require(untouched == 1115 - len(entries), 'Untouched source count mismatch')
    for path in ('workspace/scripts/prepare_miniseries_instruction_batch_002.py', 'workspace/scripts/draft_checkpoint.py',
                 'workspace/scripts/preflight_draft_text_001.py', 'workspace/scripts/prepare_translation_context.py'):
        inputs.read(path)
    draft = dict(schema_version=1, draft_id=contract['draft_id'], purpose='explicit_complete_instruction_and_lock_pairs',
                 source_baseline=BASELINE, source_baseline_sha256=PINS[BASELINE], context_package=contract['context_path'],
                 authored_path=authored_path, authored_sha256=inputs.hashes[authored_path], selected_groups=list(selected_groups),
                 entries=entries, state='in_progress_unapproved', human_approval='not_received', independent_review='pending',
                 selected_for_build=False, distribution_eligible=False, runtime_verified=False)
    draft_bytes = json_bytes(draft)
    context = dict(schema_version=2, serializer='prepare_miniseries_instruction_batch_002',
        draft_path=contract['draft_path'], draft_sha256=sha(draft_bytes), selected_groups=list(selected_groups),
        input_sha256=dict(inputs.hashes), input_regions=copy.deepcopy(inputs.regions), entries=contexts,
        full_functional_groups=copy.deepcopy(selected), full_group_source_evidence=evidence,
        exact_wording_and_manual_baselines=candidates,
        mechanical_checks=dict(status='PASS', whole_groups=len(selected), entries=len(entries),
            source_records=1115, untouched_records=untouched, no_op_exact_roundtrip=True,
            protected_token_count=sum(len(entry['protected_controls']) for entry in contexts),
            literal_quote_count=sum(entry['literal_quote_count'] for entry in contexts),
            exact_authored_wording_retained=True, simulation_size=len(simulated), simulation_sha256=sha(simulated),
            INF_emitted=False), human_approval=False, distribution_eligible=False, selected_for_build=False, runtime_verified=False,
        limits=['Serializer only: no prose is generated, normalized, replaced or approved.',
                'Instruction and lock are the only authored output roles; title/description and full configuration remain context.',
                'Literal internal double quotes are source content. Their count must match exactly; the NINJA_3 source contains eight.',
                'Token, blank-segment, numeric, trailing-space, quote-count and memory-only reparse checks do not approve semantics or layout.',
                'Manual evidence and current name/level/miniseries-title candidates are copied exactly; no terminology adoption is inferred.',
                'Missing candidate-level blocks remain explicitly unresolved in full_group_source_evidence; no block or runtime link is invented.',
                'Source ISO identity is inherited from the pinned context; only the objects member is reread and hashed here, not the whole ISO.',
                'No current-primary checkpoint, canonical ledger, INF, JAM, ISO, font or earlier artifact is changed.'])
    lines = ['# ' + contract['draft_id'], '',
             f'{len(selected)} caller-selected complete groups; {len(entries)} instruction/lock candidates.', '',
             'This file serializes existing authored wording without rewriting it. Independent review is pending. Human approval, build selection and release eligibility remain false.', '']
    for group in authored_groups:
        lines += ['## ' + group['group'], '', group['instruction'], '', group['lock'], '']
        lines += ['- Authored note: ' + note for note in group['notes']] + ['']
    lines += ['Exact sources, control tokens, literal quote counts, full functional groups, configuration evidence and frozen manual/name/level/title candidates are recorded in the context JSON.',
              'No game resource was emitted. This batch does not update the current372 checkpoint.', '']
    outputs = {contract['draft_path']: draft_bytes, contract['context_path']: json_bytes(context),
               contract['document_path']: '\n'.join(lines).encode('utf-8')}
    return inputs, outputs, context


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('authored_path', help='Project-relative JSON with groups [{group,instruction,lock,notes}]')
    parser.add_argument('batch', help='New miniseries_<label>_instructions_<three-digit revision>')
    parser.add_argument('--groups', nargs='+', required=True, help='Explicit complete groups in authored array order')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--validate-only', action='store_true', help='Validate and return planned hashes without writing')
    mode.add_argument('--check-existing', action='store_true', help='Recompute and compare existing outputs without writing')
    args = parser.parse_args()
    inputs, outputs, context = build_batch(args.authored_path, args.batch, args.groups)
    if args.validate_only:
        inputs.verify()
        hashes = {path: sha(blob) for path, blob in outputs.items()}
    else:
        hashes = write_new_outputs(inputs, outputs, check_existing=args.check_existing)
    print(json.dumps(dict(status='PASS', groups=args.groups, entries=len(context['entries']),
                         protected_tokens=context['mechanical_checks']['protected_token_count'],
                         literal_quotes=context['mechanical_checks']['literal_quote_count'],
                         validate_only=args.validate_only, check_existing=args.check_existing,
                         INF_emitted=False, output_sha256=hashes), indent=2))


if __name__ == '__main__':
    main()
