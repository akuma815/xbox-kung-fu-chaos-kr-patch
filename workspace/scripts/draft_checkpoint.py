"""Source-safe, append-only draft catalogs and memory-only lexical preflights.

This module never writes game resources, selects wording, or approves prose.
Historical review schemas are read without modifying their original artifacts.
"""
from __future__ import annotations
import copy
import hashlib
import json
from pathlib import Path

from catalog_ui_drafts import observed_selection, sha_file
from prepare_translation_context import validate_baseline, validate_ledger
from preflight_draft_text_001 import scan, validate, recompose, verify_parse


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def unique_index(entries, label):
    result = {}
    for entry in entries:
        identity = entry['id']
        require(identity not in result, 'Duplicate ' + label + ': ' + identity)
        result[identity] = entry
    return result


class Inputs:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.hashes = {}
        self.regions = {}

    def path(self, relative):
        path = (self.root / relative).resolve()
        path.relative_to(self.root)
        return path

    def bind(self, relative, actual, expected=None):
        require(expected is None or actual == expected, 'Input hash changed: ' + relative)
        require(relative not in self.hashes or self.hashes[relative] == actual,
                'Input changed during read: ' + relative)
        self.hashes[relative] = actual

    def read(self, relative, expected=None):
        raw = self.path(relative).read_bytes()
        self.bind(relative, sha(raw), expected)
        return raw

    def document(self, relative, expected=None):
        return json.loads(self.read(relative, expected))

    def stream(self, relative, expected):
        self.bind(relative, sha_file(self.path(relative)), expected)

    def region(self, label, relative, offset, size, expected):
        require(offset >= 0 and size >= 0, 'Invalid source region')
        with self.path(relative).open('rb') as stream:
            stream.seek(offset)
            raw = stream.read(size)
        require(len(raw) == size and sha(raw) == expected, 'Source region hash changed: ' + label)
        binding = dict(path=relative, offset=offset, size=size, sha256=expected)
        require(label not in self.regions or self.regions[label] == binding, 'Conflicting source region')
        self.regions[label] = binding

    def verify(self):
        for relative, expected in self.hashes.items():
            require(sha_file(self.path(relative)) == expected,
                    'Input changed before final publication: ' + relative)
        for label, binding in self.regions.items():
            self.region(label, binding['path'], binding['offset'], binding['size'], binding['sha256'])


def historical_pins(inputs, previous_path, expected_sha):
    """Follow hash-bound catalog ancestry, including older review hash fields."""
    pins, seen, first = {}, set(), None
    while previous_path:
        require(previous_path not in seen, 'Catalog ancestry cycle')
        seen.add(previous_path)
        catalog = inputs.document(previous_path, expected_sha)
        if first is None:
            first = catalog
        discovered = dict(catalog.get('inputs', {}))
        for batch in catalog.get('batches', []):
            if 'independent_review_sha256' in batch:
                discovered[batch['independent_review']] = batch['independent_review_sha256']
        if 'new_name_review_path' in catalog:
            discovered[catalog['new_name_review_path']] = catalog['new_name_review_sha256']
        for path, digest in discovered.items():
            require(path not in pins or pins[path] == digest, 'Conflicting historical hash: ' + path)
            pins[path] = digest
        previous_path = catalog.get('previous_catalog')
        expected_sha = catalog.get('previous_catalog_sha256')
        require(not previous_path or bool(expected_sha), 'Unbound catalog ancestry')
    return first, pins


def contains_hash_binding(obj, path, digest):
    if isinstance(obj, dict):
        if obj.get(path) == digest or (obj.get('path') == path and obj.get('sha256') == digest):
            return True
        return any(contains_hash_binding(value, path, digest) for value in obj.values())
    if isinstance(obj, list):
        return any(contains_hash_binding(value, path, digest) for value in obj)
    return False


def review_binding(review, draft_path, draft_sha, draft):
    require(review.get('draft_sha256') == draft_sha or
            contains_hash_binding(review, draft_path, draft_sha), 'Review does not bind draft hash')
    if 'draft_path' in review:
        require(review['draft_path'] == draft_path, 'Review draft path mismatch')
    entries = next((review[key] for key in ('entries', 'entry_checks', 'records')
                    if key in review), None)
    if entries is None:
        entries = [dict(id=identity) for identity in review['semantic_coverage_ids']]
    indexed = unique_index(entries, 'review ID')
    require(set(indexed) == set(unique_index(draft['entries'], 'draft ID')), 'Review scope mismatch')
    return indexed


def verify_reviewed_entry(reviewed, source, text, wording_id):
    for key in ('source_text', 'source'):
        if key in reviewed:
            require(reviewed[key] == source['raw_value'], 'Review source wording mismatch')
    for key in ('draft_text', 'reviewed_draft_text', 'draft_text_observed', 'candidate', 'draft'):
        if key in reviewed:
            require(reviewed[key] == text, 'Review draft wording mismatch')
    for key in ('wording_id', 'reviewed_wording_id'):
        if key in reviewed:
            require(reviewed[key] == wording_id, 'Review wording identity mismatch')
    if 'source_line_sha256' in reviewed:
        require(reviewed['source_line_sha256'] == sha(bytes.fromhex(source['raw_line_hex'])),
                'Review raw source hash mismatch')
    if 'source_record' in reviewed:
        require(reviewed['source_record'] == source, 'Review protected source record mismatch')


def enrich_record(record, row, text, source_index, review_sha):
    require(record['id'] == row['id'] and record['source_key'] == row['key'], 'Catalog source ID/key mismatch')
    require(record['source_line_sha256'] == sha(bytes.fromhex(row['raw_line_hex'])), 'Catalog source line mismatch')
    require(record['human_approval'] == 'not_received' and record['distribution_eligible'] is False
            and record['selected_for_release_build'] is False, 'Unexpected approval/release state')
    validate(row['raw_value'], text)
    result = copy.deepcopy(record)
    result.update(source_text=row['raw_value'], source_record_index=source_index,
                  source_line_offset=row['line_offset'], source_line_size=row['line_size'],
                  draft_text=text, draft_text_utf8_sha256=sha(text.encode('utf-8')),
                  independent_review_sha256=review_sha)
    return result


def load_current(inputs, previous, pins, rows, baseline_sha):
    sources = unique_index(rows, 'source ID')
    positions = {row['id']: i for i, row in enumerate(rows)}
    records = unique_index(previous['records'], 'catalog ID')
    drafts, reviews, current = {}, {}, {}
    for identity, record in records.items():
        path, review_path = record['draft_path'], record['independent_review_report']
        if path not in drafts:
            draft = inputs.document(path, record['draft_sha256'])
            require(draft['source_baseline_sha256'] == baseline_sha, 'Draft source baseline mismatch')
            drafts[path] = (draft, unique_index(draft['entries'], 'draft ID'))
        draft, entries = drafts[path]
        require(inputs.hashes[path] == record['draft_sha256'], 'Catalog draft hash conflict')
        if review_path not in reviews:
            expected = record.get('independent_review_sha256', pins.get(review_path))
            require(bool(expected), 'No historical review hash: ' + review_path)
            review = inputs.document(review_path, expected)
            reviews[review_path] = review_binding(review, path, record['draft_sha256'], draft)
        require(identity in sources and identity in entries, 'Unknown catalog identity')
        text = entries[identity]['draft_text']
        require(record['wording_id'] == draft['draft_id'] + ':' + identity, 'Catalog wording identity mismatch')
        verify_reviewed_entry(reviews[review_path][identity], sources[identity], text, record['wording_id'])
        current[identity] = enrich_record(record, sources[identity], text, positions[identity], inputs.hashes[review_path])
    require(list(records) == [row['id'] for row in rows if row['id'] in records], 'Catalog is not in source order')
    return current


def append_reviewed(current, rows, draft, draft_path, draft_sha, context,
                    review, review_path, review_sha, prior_draft):
    """Append disjoint IDs only; preserve explicit historical wording lineage."""
    sources = unique_index(rows, 'source ID')
    positions = {row['id']: i for i, row in enumerate(rows)}
    entries = unique_index(draft['entries'], 'draft ID')
    contexts = unique_index(context['entries'], 'context ID')
    reviews = review_binding(review, draft_path, draft_sha, draft)
    prior = unique_index(prior_draft['entries'], 'prior draft ID')
    lineage = unique_index(draft['explicit_supersession_for_future_draft_catalog'], 'lineage ID')
    require(set(entries) == set(contexts) == set(prior) == set(lineage), 'Append context/lineage scope mismatch')
    require(not set(entries).intersection(current), 'Append overlaps current IDs; explicit replacement requires another operation')
    require(set(entries) <= set(sources), 'Append contains unknown source IDs')
    require(draft['selected_for_build'] is False and draft['distribution_eligible'] is False
            and draft['human_approval'] == 'not_received', 'Unexpected append approval/build state')
    result = copy.deepcopy(current)
    replacements = []
    for identity, entry in entries.items():
        source, ctx, checked = sources[identity], contexts[identity], reviews[identity]
        text = entry['draft_text']
        old_id = prior_draft['draft_id'] + ':' + identity
        new_id = draft['draft_id'] + ':' + identity
        require(ctx['source_record'] == source, 'Append source record changed')
        require(ctx['source_line_sha256'] == sha(bytes.fromhex(source['raw_line_hex'])), 'Append source hash changed')
        require(ctx['wording_id'] == new_id and ctx['supersedes_wording_id'] == old_id
                and entry['supersedes_unapproved_wording_id'] == old_id
                and lineage[identity] == dict(id=identity, prior_wording_id=old_id, new_wording_id=new_id),
                'Broken explicit supersession')
        require(ctx['protected_controls'] == scan(source['raw_value'])[0], 'Context token mismatch')
        verify_reviewed_entry(checked, source, text, new_id)
        require(checked['lineage_check']['status'] == 'pass'
                and checked['lineage_check']['prior_wording_id'] == old_id
                and checked['lineage_check']['current_wording_id'] == new_id, 'Review lineage mismatch')
        record = dict(id=identity, source_key=source['key'], source_line_sha256=ctx['source_line_sha256'],
                      wording_id=new_id, draft_path=draft_path, draft_sha256=draft_sha,
                      independent_review_report=review_path, context_path=draft['context_package'],
                      state='draft_independently_reviewed_not_approved', selected_for_product_build=False,
                      selected_for_development_build=False, selected_for_release_build=False,
                      distribution_eligible=False, runtime='NOT_RUN', layout='unverified', human_approval='not_received')
        result[identity] = enrich_record(record, source, text, positions[identity], review_sha)
        replacements.append(dict(id=identity, prior_wording_id=old_id, current_wording_id=new_id,
                                 previous_draft_path=draft['previous_draft'], previous_draft_sha256=draft['previous_draft_sha256'],
                                 current_draft_path=draft_path, current_draft_sha256=draft_sha,
                                 text_changed=prior[identity]['draft_text'] != text,
                                 prior_in_primary_catalog=False, approval='not_received'))
    return result, replacements


def memory_preflight(raw, rows, records, expected_tokens):
    require(len(records) == len(unique_index(records, 'preflight ID')), 'Duplicate preflight ID')
    proposals = {record['id']: record['draft_text'] for record in records}
    bindings, tokens = [], 0
    for record in records:
        controls, blanks = scan(record['draft_text'])
        tokens += len(controls)
        binding = {key: record[key] for key in ('id', 'wording_id', 'draft_path', 'draft_sha256',
                   'source_line_sha256', 'draft_text_utf8_sha256', 'independent_review_report', 'independent_review_sha256')}
        binding.update(protected_tokens=controls, blank_segments=blanks)
        bindings.append(binding)
    require(tokens == expected_tokens, 'Protected token count mismatch')
    noop, plan = recompose(raw, rows, {})
    require(noop == raw and verify_parse(noop, rows, {}, plan) == len(rows), 'Full no-op roundtrip failed')
    simulated, plan = recompose(raw, rows, proposals)
    unchanged = verify_parse(simulated, rows, proposals, plan)
    require(unchanged == len(rows) - len(records), 'Untouched record count mismatch')
    return dict(schema_version=1, purpose='in_memory_lexical_feasibility_only_not_product_input',
                status='PASS', canonical_records=len(rows), proposal_records=len(records),
                untouched_records=unchanged, protected_token_count=tokens, no_op_exact_roundtrip=True,
                proposal_simulation_size=len(simulated), proposal_simulation_sha256=sha(simulated),
                simulated_INF_saved=False, product_selection_changed=False, bindings=bindings,
                human_approval=False, distribution_eligible=False, runtime_verified=False,
                semantic_or_layout_approval=False,
                checks=['actual_source_hash_and_raw_ranges', 'exact_source_wording_and_review_binding',
                        'control_sequence_and_empty_segments', 'numeric_sequence', 'trailing_spaces',
                        'UTF16LE_encoding', 'nonoverlapping_source_ranges', 'BOM_header_count',
                        'key_identity_order_uniqueness', 'exact_quote_framing', 'all_untouched_bytes',
                        'memory_only_reparse_and_full_noop_roundtrip'])


def verify_selection(inputs, observed, records):
    verification = inputs.document(observed['report'], observed['report_sha256'])
    inputs.stream(observed['path'], observed['sha256'])
    require(verification['output_sha256'] == observed['sha256'], 'ISO report output identity mismatch')
    selected = observed_selection(verification, {record['wording_id']: record['draft_text'] for record in records})
    for record in records:
        chosen = record['wording_id'] in selected
        require(record['selected_for_development_build'] == chosen
                and record['selected_for_product_build'] == chosen, 'Observed selection changed')
    return len(selected)


def write_new_outputs(inputs, outputs, check_existing=False):
    """JSON/Markdown-only final writes; reject every overwrite before writing."""
    require(len(outputs) == len(set(outputs)), 'Duplicate output path')
    for relative in outputs:
        require(Path(relative).suffix in ('.json', '.md'), 'Only report JSON/Markdown may be emitted')
        require(relative not in inputs.hashes, 'Output overlaps a protected input')
        if not check_existing and inputs.path(relative).exists():
            raise FileExistsError('Use a new report revision: ' + relative)
    inputs.verify()
    for relative, data in outputs.items():
        path = inputs.path(relative)
        if not check_existing:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as stream:
                stream.write(data)
        require(path.read_bytes() == data, 'Final output readback differs: ' + relative)
    inputs.verify()
    return {path: sha(data) for path, data in outputs.items()}
