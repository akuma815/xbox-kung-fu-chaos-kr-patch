"""Versioned append support for reviewed instruction/lock batches.

The original draft_checkpoint.py remains frozen. This extension never edits
wording or previous packages and cannot replace a current catalog identity.
"""
import copy
import re
from draft_checkpoint import (enrich_record, require, review_binding, sha,
                              unique_index, verify_reviewed_entry)
from preflight_draft_text_001 import scan, validate


def review_view(review):
    """Read the bounded-source review schema without rewriting its artifact."""
    if 'reviewed_entries' not in review or not isinstance(review['reviewed_entries'], list):
        return review
    baseline = review['baseline']
    result = copy.deepcopy(review)
    result['reviewed_draft'] = dict(path=baseline['draft_path'], sha256=baseline['draft_sha256'])
    result['reviewed_context'] = dict(path=baseline['context_path'], sha256=baseline['context_sha256'])
    result['entries'] = copy.deepcopy(review['reviewed_entries'])
    mechanics = review['mechanical_checks']
    reviewed_groups = {entry['group'] for entry in review['reviewed_entries']}
    semantic_groups = [group['group'] for group in review['semantic_group_reviews']]
    require(len(semantic_groups) == len(set(semantic_groups)) and set(semantic_groups) == reviewed_groups,
            'Bounded-source semantic group review incomplete')
    result['summary'] = dict(mechanical_checks_passed=mechanics['status'] == 'PASS',
        reviewed_entries=len(result['entries']), complete_groups=len(semantic_groups),
        protected_controls=mechanics['protected_tokens'],
        confirmed_semantic_issues=len(review['confirmed_semantic_issues']),
        human_judgment_candidates=len(review['human_judgment_candidates']),
        summary_derived_from_exact_original_review_fields=True)
    return result


def load_current_002(inputs, previous, pins, rows, baseline_sha):
    """Load current records, including the bounded-source review schema."""
    source = unique_index(rows, 'source ID')
    positions = {row['id']: index for index, row in enumerate(rows)}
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
            digest = record.get('independent_review_sha256', pins.get(review_path))
            require(bool(digest), 'Missing historical review hash')
            reviewed = review_view(inputs.document(review_path, digest))
            reviews[review_path] = review_binding(reviewed, path, record['draft_sha256'], draft)
        require(identity in source and identity in entries, 'Unknown catalog identity')
        text = entries[identity]['draft_text']
        require(record['wording_id'] == draft['draft_id'] + ':' + identity, 'Catalog wording identity mismatch')
        verify_reviewed_entry(reviews[review_path][identity], source[identity], text, record['wording_id'])
        current[identity] = enrich_record(record, source[identity], text, positions[identity], inputs.hashes[review_path])
    require(list(records) == [row['id'] for row in rows if row['id'] in records], 'Catalog source order changed')
    return current


def segment_trailing_spaces(text):
    return [segment[len(segment.rstrip(' ')):] for segment in text.split(r'\n')]


def validate_instruction_text(source, text):
    validate(source, text)
    require(source.count('"') == text.count('"'), 'Internal literal quote count changed')
    require(segment_trailing_spaces(source) == segment_trailing_spaces(text),
            'Source per-segment trailing spaces changed')
    return dict(source_integer_sequence=re.findall(r'\d+', source),
                source_segment_trailing_spaces=segment_trailing_spaces(source),
                literal_quote_count=source.count('"'))


def verify_manifest(inputs, manifest):
    for path, digest in manifest.items():
        if path.startswith('source-disc:'):
            require(path in inputs.regions and inputs.regions[path]['sha256'] == digest,
                    'Unbound source-disc review dependency: ' + path)
        else:
            inputs.read(path, digest)


def verify_context_dependencies(inputs, context, review):
    for label, region in context.get('input_regions', {}).items():
        inputs.region(label, region['path'], region['offset'], region['size'], region['sha256'])
    verify_manifest(inputs, context['input_sha256'])
    for field in ('input_sha256', 'input_sha256_observed'):
        if field in review:
            verify_manifest(inputs, review[field])
    if 'source_guard' in review:
        require(review['source_guard']['status'] == 'PASS', 'Review source guard failed')
        verify_manifest(inputs, review['source_guard']['files'])
    for guard in review.get('file_hash_guards', []):
        require(guard['match'] is True, 'Review file guard mismatch')
        inputs.read(guard['path'], guard['sha256'])
    if 'source_disc_member_guard' in review:
        region = review['source_disc_member_guard']
        require(region['sha256'] == region['verified_sha256'], 'Review disc guard mismatch')
        inputs.region('source-disc:objects.txt', region['path'], region['offset'], region['size'], region['sha256'])


def require_completed_review(review):
    require(review.get('human_approval') is False or review.get('human_approval') == 'not_received',
            'Unexpected independent review human approval')
    for field in ('selected_for_build', 'distribution_eligible', 'runtime_verified'):
        require(review.get(field) is False, 'Unexpected independent review state: ' + field)
    summary = review['summary']
    completion = [summary[key] for key in ('mechanical_checks_passed', 'protected_structure_checks_pass',
                                           'all_source_and_semantic_baselines_match') if key in summary]
    require(bool(completion) and all(value is True for value in completion), 'Independent mechanical review incomplete')
    if 'all_recorded_dependencies_match' in summary:
        require(summary['all_recorded_dependencies_match'] is True, 'Current review dependency drift')
    if 'serializer_dependency_drift_count' in summary:
        require(summary['serializer_dependency_drift_count'] == 0, 'Current serializer drift remains')


def append_instruction_batch(current, rows, full_source_context, draft, context, review,
                             draft_path, draft_sha, context_path, context_sha,
                             review_path, review_sha, expected_groups, expected_tokens):
    """Append complete, disjoint groups; unchanged previous records are retained."""
    review = review_view(review)
    source = unique_index(rows, 'source ID')
    positions = {row['id']: index for index, row in enumerate(rows)}
    groups = {group['group_id']: group for group in full_source_context['functional_groups']}
    require(len(groups) == 27, 'Complete source group denominator changed')
    require(len(set(expected_groups)) == len(expected_groups), 'Duplicate expected group')
    require(set(expected_groups) <= set(groups), 'Unknown expected group')
    entries = unique_index(draft['entries'], 'draft ID')
    contexts = unique_index(context['entries'], 'context ID')
    reviewed = review_binding(review, draft_path, draft_sha, draft)
    require_completed_review(review)
    require(context['draft_path'] == draft_path and context['draft_sha256'] == draft_sha,
            'Context draft binding mismatch')
    require(review['reviewed_context']['path'] == context_path
            and review['reviewed_context']['sha256'] == context_sha, 'Review context binding mismatch')
    require(draft['context_package'] == context_path, 'Draft context path mismatch')
    require(draft['human_approval'] == 'not_received' and draft['selected_for_build'] is False
            and draft['distribution_eligible'] is False and draft['runtime_verified'] is False,
            'Draft approval/build/runtime state changed')
    expected_ids = [groups[group]['english'][role]['id'] for group in expected_groups for role in ('instruction', 'lock')]
    require(list(entries) == expected_ids and list(contexts) == expected_ids,
            'Whole instruction/lock group order or scope mismatch')
    require(not set(entries).intersection(current), 'Append overlaps current catalog; replacement is not allowed')
    require(set(entries) <= set(source), 'Unknown append source ID')
    result = copy.deepcopy(current)
    token_count = quote_count = 0
    for identity, entry in entries.items():
        row, ctx = source[identity], contexts[identity]
        group_id, role = ctx['full_context_group'], ctx['functional_role']
        require(group_id in expected_groups and role in ('instruction', 'lock'), 'Unexpected group or functional role')
        group = groups[group_id]
        require(group['english'][role]['id'] == identity, 'Source group/role identity mismatch')
        require(ctx['source_record'] == row and ctx['source_line_sha256'] == sha(bytes.fromhex(row['raw_line_hex'])),
                'Context protected source mismatch')
        require(ctx['full_english_group'] == group['english'] and ctx['config_refs'] == group['config_refs']
                and ctx['title_referent'] == group['title_referent'], 'Full context/config reference mismatch')
        for original in group['english'].values():
            require(all(original[key] == value for key, value in source[original['id']].items()),
                    'Full group English source differs from actual baseline')
        text = entry['draft_text']
        wording_id = draft['draft_id'] + ':' + identity
        require(ctx['wording_id'] == wording_id, 'Context wording identity mismatch')
        require(ctx['protected_controls'] == scan(row['raw_value'])[0]
                and ctx['blank_segments'] == scan(row['raw_value'])[1], 'Context controls/blank segments differ')
        protected = validate_instruction_text(row['raw_value'], text)
        verify_reviewed_entry(reviewed[identity], row, text, wording_id)
        if 'authored_text_utf8_sha256' in ctx:
            require(ctx['authored_text_utf8_sha256'] == sha(text.encode('utf-8')), 'Authored text hash mismatch')
        record = dict(id=identity, source_key=row['key'], source_line_sha256=ctx['source_line_sha256'],
                      wording_id=wording_id, draft_path=draft_path, draft_sha256=draft_sha,
                      independent_review_report=review_path, context_path=context_path, context_sha256=context_sha,
                      functional_role=role, full_context_group=group_id,
                      state='draft_independently_reviewed_not_approved', selected_for_product_build=False,
                      selected_for_development_build=False, selected_for_release_build=False,
                      distribution_eligible=False, runtime='NOT_RUN', layout='unverified', human_approval='not_received')
        record.update(protected)
        result[identity] = enrich_record(record, row, text, positions[identity], review_sha)
        token_count += len(scan(text)[0]); quote_count += protected['literal_quote_count']
    require(token_count == expected_tokens, 'Appended batch protected-token denominator mismatch')
    return result, dict(draft_path=draft_path, draft_sha256=draft_sha, context_path=context_path,
        context_sha256=context_sha, independent_review=review_path, independent_review_sha256=review_sha,
        current_catalog_records=len(entries), complete_groups=list(expected_groups),
        protected_tokens=token_count, literal_quotes=quote_count, review_summary=copy.deepcopy(review['summary']))


def historical_instruction_lineage(prior, prior_path, prior_sha, current, current_path, current_sha,
                                   expected_changed_ids):
    old = unique_index(prior['entries'], 'historical draft ID')
    new = unique_index(current['entries'], 'current draft ID')
    require(list(old) == list(new), 'Historical/current instruction scope differs')
    changed = {identity for identity in old if old[identity]['draft_text'] != new[identity]['draft_text']}
    require(changed == set(expected_changed_ids), 'Unexplained historical wording differences')
    return [dict(id=identity, prior_wording_id=prior['draft_id'] + ':' + identity,
                 current_wording_id=current['draft_id'] + ':' + identity,
                 prior_draft_path=prior_path, prior_draft_sha256=prior_sha,
                 current_draft_path=current_path, current_draft_sha256=current_sha,
                 text_changed=identity in changed, prior_in_primary_catalog=False,
                 human_approval=False, distribution_eligible=False)
            for identity in new]
