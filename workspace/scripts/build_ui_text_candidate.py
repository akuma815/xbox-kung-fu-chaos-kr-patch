"""Build a non-distributable, standalone INF candidate. Never modify an ISO."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
BASELINE = 'workspace/text/source/global_en_strings.json'
DRAFT = 'workspace/text/translation/ui_title_menu_draft_001.json'
LEDGER = 'workspace/text/translation/ko_strings.json'
BASELINE_SHA = '96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149'
DRAFT_SHA = '7cc4181ae2601cc9f3ca75fa7e7426a83168f13566f73871026333ac7e192b5f'
SOURCE_SHA = '7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def compile_candidate(source, records, entries):
    """Lossless variable-length splice plan against immutable source offsets."""
    if source[:2] != b'\xff\xfe':
        raise ValueError('Expected UTF-16LE BOM')
    index = {}
    previous_end = 2
    for r in records:
        if r['id'] in index or r['id'] != 'global_en:' + r['key']:
            raise ValueError('Duplicate or inconsistent source identity')
        start, size = r['line_offset'], r['line_size']
        raw = bytes.fromhex(r['raw_line_hex'])
        if start < previous_end or start % 2 or size % 2:
            raise ValueError('Overlapping or unaligned source record')
        if len(raw) != size or source[start:start + size] != raw:
            raise ValueError('Source record bytes differ')
        if raw != (r['prefix'] + r['raw_value'] + r['suffix']).encode('utf-16le'):
            raise ValueError('Source representation is not reversible')
        if not re.fullmatch(re.escape(r['key']) + r'\s*=\s*"', r['prefix']):
            raise ValueError('Unexpected source framing')
        if r['suffix'] != '"\r\n':
            raise ValueError('Unexpected source suffix')
        index[r['id']] = r
        previous_end = start + size
    selected = {}
    for e in entries:
        if e['id'] in selected or e['id'] not in index:
            raise ValueError('Duplicate or unknown selection')
        r = index[e['id']]
        if e['source_key'] != r['key'] or e['source_line_sha256'] != sha(bytes.fromhex(r['raw_line_hex'])):
            raise ValueError('Selection source identity differs')
        text = e['draft_text']
        # This deliberately narrow policy is ONLY for the 21 token-free UI entries.
        # Unknown text syntax fails closed instead of escaping or dropping it.
        for value in (r['raw_value'], text):
            if not value or any(ord(c) < 32 for c in value) or any(c in value for c in '\\"<>{}%'):
                raise ValueError('Outside token-free UI policy')
            value.encode('utf-16le', errors='strict')
        if re.findall(r'\d+', text) != re.findall(r'\d+', r['raw_value']):
            raise ValueError('Numeric condition changed')
        if 'START' in r['raw_value'] and text.count('START') != r['raw_value'].count('START'):
            raise ValueError('START button label changed')
        selected[e['id']] = e
    if not selected:
        raise ValueError('Empty selection')
    segments, chunks, source_cursor, output_cursor = [], [], 0, 0
    for r in records:
        if r['id'] not in selected:
            continue
        e = selected[r['id']]
        start, size = r['line_offset'], r['line_size']
        before = source[start:start + size]
        after = (r['prefix'] + e['draft_text'] + r['suffix']).encode('utf-16le')
        gap = source[source_cursor:start]
        if gap:
            segments.append({'kind': 'unchanged', 'source_offset': source_cursor,
                             'output_offset': output_cursor, 'size': len(gap), 'sha256': sha(gap)})
            chunks.append(gap)
            output_cursor += len(gap)
        segments.append({'kind': 'draft_line', 'id': r['id'], 'source_offset': start,
                         'output_offset': output_cursor, 'before_hex': before.hex(),
                         'after_hex': after.hex(), 'before_sha256': sha(before), 'after_sha256': sha(after)})
        chunks.append(after)
        output_cursor += len(after)
        source_cursor = start + size
    tail = source[source_cursor:]
    if tail:
        segments.append({'kind': 'unchanged', 'source_offset': source_cursor,
                         'output_offset': output_cursor, 'size': len(tail), 'sha256': sha(tail)})
        chunks.append(tail)
    out = b''.join(chunks)
    verify_candidate(source, out, segments, records, entries)
    return out, segments


def verify_candidate(source, output, segments, records, entries):
    # Semantic identity comes from separately pinned inputs, not the output manifest.
    source_index = {r['id']: r for r in records}
    if len(source_index) != len(records) or len({e['id'] for e in entries}) != len(entries):
        raise ValueError('Duplicate external contract identity')
    expected, seen = {}, set()
    for e in entries:
        if e['id'] not in source_index:
            raise ValueError('Selection absent from external source contract')
        r = source_index[e['id']]
        raw = bytes.fromhex(r['raw_line_hex'])
        if e['source_key'] != r['key'] or e['source_line_sha256'] != sha(raw):
            raise ValueError('External draft/source binding mismatch')
        expected[r['line_offset']] = (r['id'], raw, (r['prefix'] + e['draft_text'] + r['suffix']).encode('utf-16le'))
    if len(expected) != len(entries):
        raise ValueError('External source coordinates overlap')
    source_cursor = output_cursor = 0
    inverse = []
    for s in segments:
        if s['source_offset'] != source_cursor or s['output_offset'] != output_cursor:
            raise ValueError('Incomplete or overlapping segment coverage')
        if s['kind'] == 'unchanged':
            before = source[source_cursor:source_cursor + s['size']]
            after = output[output_cursor:output_cursor + s['size']]
            if before != after or sha(before) != s['sha256']:
                raise ValueError('Protected segment changed')
        elif s['kind'] == 'draft_line':
            before, after = bytes.fromhex(s['before_hex']), bytes.fromhex(s['after_hex'])
            if expected.get(source_cursor) != (s['id'], before, after) or s['id'] in seen:
                raise ValueError('Final segment does not match pinned wording identity')
            seen.add(s['id'])
            if source[source_cursor:source_cursor + len(before)] != before:
                raise ValueError('Expected source mismatch')
            if output[output_cursor:output_cursor + len(after)] != after:
                raise ValueError('Final candidate differs from expected line')
            if sha(before) != s['before_sha256'] or sha(after) != s['after_sha256']:
                raise ValueError('Segment hash mismatch')
        else:
            raise ValueError('Unknown segment type')
        inverse.append(before)
        source_cursor += len(before)
        output_cursor += len(after)
    if seen != {e['id'] for e in entries}:
        raise ValueError('Selected wording missing from final output')
    if source_cursor != len(source) or output_cursor != len(output) or b''.join(inverse) != source:
        raise ValueError('Full output coverage or inverse roundtrip failed')
    output.decode('utf-16le', errors='strict')


def write_new(path, data):
    with path.open('xb') as f:
        f.write(data)
    if path.read_bytes() != data:
        raise ValueError('Readback mismatch')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-dir', default='work/text_ui_candidate_001')
    args = parser.parse_args()
    out = (ROOT / args.output_dir).resolve()
    if not out.is_relative_to((ROOT / 'work').resolve()) or out == (ROOT / 'work').resolve():
        raise ValueError('Output must be a new child of work/')
    if out.exists():
        raise FileExistsError('Refuse existing output')
    protected = {r: (ROOT / r).read_bytes() for r in (BASELINE, DRAFT, LEDGER)}
    if sha(protected[BASELINE]) != BASELINE_SHA or sha(protected[DRAFT]) != DRAFT_SHA:
        raise ValueError('Pinned baseline or draft changed')
    baseline = json.loads(protected[BASELINE])
    draft = json.loads(protected[DRAFT])
    source_path = ROOT / baseline['source_path']
    source = source_path.read_bytes()
    if sha(source) != SOURCE_SHA or baseline['source_sha256'] != SOURCE_SHA:
        raise ValueError('Source INF differs')
    profile = json.loads((ROOT / 'workspace/config/source_profile.json').read_text(encoding='utf-8'))
    local = json.loads((ROOT / 'workspace/config/paths.local.json').read_text(encoding='utf-8'))
    iso = Path(local['source_image'])
    if not iso.is_absolute():
        iso = ROOT / iso
    if iso.stat().st_size != profile['source']['size_bytes'] or file_sha(iso) != profile['source']['sha256']:
        raise ValueError('Immutable ISO identity differs')
    disc = json.loads((ROOT / 'work/analysis/disc_inventory.json').read_text(encoding='utf-8'))
    jam = json.loads((ROOT / 'work/analysis/jam_containers.json').read_text(encoding='utf-8'))
    group = next(c for c in jam['containers'] if c['container'] == 'global_en.group')
    member = next(m for m in group['members'] if m['name'] == 'strings.inf')
    item = next(i for i in disc['entries'] if i['path'] == 'global_en.group')
    with iso.open('rb') as f:
        f.seek(item['offset'] + member['offset'])
        if f.read(member['size']) != source:
            raise ValueError('Extract differs from source ISO member')
    if len(draft['entries']) != 21 or len(baseline['records']) != 1115:
        raise ValueError('Unexpected bounded scope')
    if any(e['selected_for_build'] or e['distribution_eligible'] or e['human_approval'] != 'not_received' for e in draft['entries']):
        raise ValueError('Draft workflow state changed; reassess policy')
    candidate, segments = compile_candidate(source, baseline['records'], draft['entries'])
    required = sorted(set(ord(c) for e in draft['entries'] for c in e['draft_text']))
    unmapped_original = [c for c in required if c not in range(32, 256)]
    record = {
        'schema_version': 1, 'artifact_kind': 'standalone_text_tooling_candidate',
        'input_policy': 'development_only_explicit_selection', 'non_distribution': True,
        'release_candidate': False, 'human_approved': False, 'runtime': 'NOT_RUN',
        'source_iso_sha256': profile['source']['sha256'], 'source_inf_sha256': SOURCE_SHA,
        'draft_path': DRAFT, 'draft_sha256': DRAFT_SHA, 'baseline_sha256': BASELINE_SHA,
        'selected_wording_ids': [draft['draft_id'] + ':' + e['id'] for e in draft['entries']],
        'selected_records': 21, 'preserved_unselected_records': 1094,
        'source_bytes': len(source), 'candidate_bytes': len(candidate),
        'candidate_sha256': sha(candidate), 'required_codepoints': required,
        'unmapped_in_original_system_font': unmapped_original,
        'glyph_coverage': 'NOT_CLAIMED_118_ADDITIONAL_GLYPHS_REQUIRED',
        'full_segment_coverage': 'PASS', 'source_inverse_roundtrip': 'PASS',
        'source_input_unchanged': True, 'segments': segments,
        'limits': ['Not inserted into a JAM container or ISO.',
                   'Original controls and all unselected records remain byte-identical.',
                   'Word choice, layout, font coverage and runtime are not approved or proved.',
                   'This splice contract only admits the declared token-free UI subset.']}
    if len(unmapped_original) != 118:
        raise ValueError('Draft repertoire changed')
    for rel, before in protected.items():
        if (ROOT / rel).read_bytes() != before:
            raise ValueError('Protected input changed during analysis')
    if source_path.read_bytes() != source:
        raise ValueError('Source INF changed during analysis')
    out.mkdir()
    write_new(out / 'strings.inf', candidate)
    write_new(out / 'verification.json', (json.dumps(record, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
    write_new(out / 'NON_DISTRIBUTABLE.txt', b'DEVELOPMENT TEXT CANDIDATE ONLY. NOT A GAME PATCH. UNAPPROVED. RUNTIME NOT RUN.\r\n')
    verify_candidate(source, (out / 'strings.inf').read_bytes(), json.loads((out / 'verification.json').read_text(encoding='utf-8'))['segments'], baseline['records'], draft['entries'])
    print(json.dumps({k: v for k, v in record.items() if k not in ('segments', 'required_codepoints', 'unmapped_in_original_system_font', 'selected_wording_ids')}, indent=2))


if __name__ == '__main__':
    main()
