"""Build a read-only context index; never author translations or change baselines."""
from __future__ import annotations
import argparse
import collections
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
KEY = re.compile(r'(?<![A-Za-z0-9_])(?:IDS|LOCK)_[A-Z0-9_]+(?![A-Za-z0-9_])')
TOKEN_CANDIDATE = re.compile(r'\\.|<[^<>\r\n]*>|%')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def validate_baseline(baseline, raw):
    if sha(raw) != baseline['source_sha256']:
        raise ValueError('Source INF identity mismatch')
    rows = baseline['records']
    if len(rows) != baseline['record_count']:
        raise ValueError('Source count mismatch')
    ids, keys = set(), set()
    last_end = 0
    for row in rows:
        match = re.fullmatch(r'([A-Za-z0-9_]+)\s*=\s*"', row['prefix'])
        if not match or match.group(1) != row['key'] or row['id'] != 'global_en:' + row['key']:
            raise ValueError('Protected key/id/prefix mismatch')
        if row['id'] in ids or row['key'] in keys:
            raise ValueError('Duplicate protected identity')
        ids.add(row['id']); keys.add(row['key'])
        start, size = row['line_offset'], row['line_size']
        blob = bytes.fromhex(row['raw_line_hex'])
        if start < last_end or size != len(blob) or raw[start:start+size] != blob:
            raise ValueError('Protected source range mismatch')
        if (row['prefix'] + row['raw_value'] + row['suffix']).encode('utf-16le') != blob:
            raise ValueError('Protected lexical reconstruction mismatch')
        last_end = start + size
    return rows


def validate_ledger(ledger, rows, baseline_sha):
    ids = [x['id'] for x in ledger['entries']]
    if (ledger['source_baseline_sha256'] != baseline_sha or len(ids) != len(rows)
            or len(set(ids)) != len(rows) or set(ids) != {r['id'] for r in rows}):
        raise ValueError('Translation ledger identity mismatch')


def validate_asset(raw, rel, manifest):
    if rel not in manifest or sha(raw) != manifest[rel]:
        raise ValueError('Extracted asset differs from JAM manifest: ' + rel)


class FesParser(HTMLParser):
    """Observe quoted FES attributes; retain exact ASCII tag bytes and positions."""
    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.text = text
        self.starts = [0]
        self.starts.extend(m.end() for m in re.finditer('\n', text))
        self.tags = []

    def handle_starttag(self, tag, attrs):
        names = [k for k, _ in attrs]
        if len(set(names)) != len(names):
            raise ValueError('Duplicate FES attribute')
        line, col = self.getpos()
        offset = self.starts[line-1] + col
        raw_tag = self.get_starttag_text()
        if self.text[offset:offset+len(raw_tag)] != raw_tag:
            raise ValueError('FES tag position mismatch')
        self.tags.append(dict(tag=tag.upper(), attributes=dict(attrs), line=line,
                              byte_offset=offset, raw_tag_ascii=raw_tag))

    handle_startendtag = handle_starttag


def parse_fes(raw):
    text = raw.decode('ascii')
    parser = FesParser(text)
    parser.feed(text); parser.close()
    return parser.tags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', default='workspace/text/reports/translation_context_001')
    ap.add_argument('--check-existing', action='store_true', help='Recompute and compare without writing')
    args = ap.parse_args()
    out = (ROOT / args.output).resolve()
    out.relative_to((ROOT / 'workspace/text/reports').resolve())
    if out.exists() and not args.check_existing:
        raise FileExistsError('Use a new output directory; existing analysis is preserved')
    if args.check_existing and not out.is_dir():
        raise FileNotFoundError(out)
    source_path = ROOT / 'workspace/text/source/global_en_strings.json'
    ledger_path = ROOT / 'workspace/text/translation/ko_strings.json'
    source_bytes, ledger_bytes = source_path.read_bytes(), ledger_path.read_bytes()
    baseline = json.loads(source_bytes)
    raw_inf = (ROOT / baseline['source_path']).read_bytes()
    rows = validate_baseline(baseline, raw_inf)
    by_key = {r['key']: r for r in rows}
    ledger = json.loads(ledger_bytes)
    validate_ledger(ledger, rows, sha(source_bytes))
    jam = json.loads((ROOT / 'work/analysis/jam_containers.json').read_bytes())
    asset_manifest = {m['extracted_path'].replace('\\', '/'):m['sha256']
                      for c in jam['containers'] for m in c['members']}

    refs, lexical = collections.defaultdict(list), collections.defaultdict(list)
    files, screens, unresolved = [], [], []
    for group in ['front_end_en', 'global_en']:
        for path in sorted((ROOT / 'extracted/jam' / group).glob('*.fes')):
            raw = path.read_bytes(); rel = path.relative_to(ROOT).as_posix()
            validate_asset(raw, rel, asset_manifest)
            tags = parse_fes(raw)
            file_index = len(files)
            files.append(dict(path=rel, sha256=sha(raw), bytes=len(raw), kind='fes', tag_count=len(tags)))
            screen = next((x['attributes'] for x in tags if x['tag']=='SCREEN'), {})
            for tag in tags:
                for attribute, value in tag['attributes'].items():
                    if value in by_key:
                        refs[value].append(dict(file_index=file_index, line=tag['line'],
                            byte_offset=tag['byte_offset'], tag=tag['tag'], attribute=attribute,
                            attributes=tag['attributes'], raw_tag_ascii=tag['raw_tag_ascii'],
                            evidence_kind='exact_FES_attribute_reference'))
                    elif value and KEY.fullmatch(value):
                        unresolved.append(dict(path=rel, line=tag['line'], attribute=attribute, value=value))
            screens.append(dict(file_index=file_index, screen_attributes=screen,
                links=[dict(tag=x['tag'], attribute=k, target=v) for x in tags
                       for k,v in x['attributes'].items() if k in ['nextscreen','countdownscreen','textfile']]))

    for group in ['global_common', 'global_en']:
        for path in sorted((ROOT / 'extracted/jam' / group).glob('*.txt')):
            raw = path.read_bytes(); rel = path.relative_to(ROOT).as_posix()
            validate_asset(raw, rel, asset_manifest)
            text = raw.decode('ascii')
            file_index = len(files)
            files.append(dict(path=rel, sha256=sha(raw), bytes=len(raw), kind='txt_lexical_scan'))
            for match in KEY.finditer(text):
                key = match.group()
                occurrence = dict(file_index=file_index, byte_offset=match.start(),
                    line=text.count('\n',0,match.start())+1,
                    evidence_kind='lexical_occurrence_not_runtime_reachability')
                if key in by_key:
                    lexical[key].append(occurrence)
                else:
                    unresolved.append(dict(path=rel, byte_offset=match.start(), value=key,
                        evidence_kind='lexical_only'))

    records = []
    for index, row in enumerate(rows):
        value, key = row['raw_value'], row['key']
        candidates = [dict(text=m.group(), char_offset=m.start()) for m in TOKEN_CANDIDATE.finditer(value)]
        records.append(dict(id=row['id'], source_record_index=index, source_key=key,
            source_text_display_only=value, source_line_sha256=sha(bytes.fromhex(row['raw_line_hex'])),
            key_prefix_group='_'.join(key.split('_')[:3]),
            stored_utf16_code_units=len(value.encode('utf-16le'))//2,
            unicode_character_count=len(value), token_candidates=candidates,
            literal_backslash_n_count=value.count('\\n'),
            fes_references=refs[key], common_text_occurrences=lexical[key],
            context_state='static_attribute_linked' if refs[key] else ('lexical_reference_only' if lexical[key] else 'unlinked_in_scanned_scope'),
            consumer_capacity='UNRESOLVED: source length/geometry is not a proven limit',
            translation_eligibility='NOT_GRANTED_BY_THIS_INDEX', distribution_eligible=False))
    summary = dict(source_records=len(records), fes_files=len(screens),
        scanned_text_files=sum(x['kind']=='txt_lexical_scan' for x in files),
        fes_linked_records=sum(bool(x['fes_references']) for x in records),
        fes_reference_occurrences=sum(len(x['fes_references']) for x in records),
        lexical_linked_records=sum(bool(x['common_text_occurrences']) for x in records),
        any_linked_records=sum(bool(x['fes_references'] or x['common_text_occurrences']) for x in records),
        unlinked_records=sum(not(x['fes_references'] or x['common_text_occurrences']) for x in records),
        records_with_token_candidates=sum(bool(x['token_candidates']) for x in records),
        unresolved_key_occurrences=len(unresolved),
        max_observed_stored_utf16_units=max(x['stored_utf16_code_units'] for x in records),
        not_whole_game_denominator=True, runtime_performed=False)
    result = dict(schema_version=1, purpose='translation_preparation_not_build_input',
        source_baseline=source_path.relative_to(ROOT).as_posix(), source_baseline_sha256=sha(source_bytes),
        source_inf_sha256=sha(raw_inf), ledger_sha256_before=sha(ledger_bytes),
        scope='global_en 1115 records; front_end_en/global_en FES and global_common/global_en TXT only',
        limitations=['Links are static observations, not runtime reachability.',
            'Tokens remain candidates until the separate consumer audit establishes semantics.',
            'Source lengths and FES attributes are observations, not translation capacity limits.',
            'Unlinked entries are not automatically unused or out of scope.',
            'No translation wording, terminology approval, or distribution eligibility is generated.'],
        summary=summary, source_files=files, screens=screens, unresolved_references=unresolved, records=records)
    batch = [x for x in records if any(files[y['file_index']]['path'].endswith('/mainmenu.fes') or
        files[y['file_index']]['path'].endswith('/attracttitlemovie.fes') or
        files[y['file_index']]['path'].endswith('/attracttitledemo.fes') for y in x['fes_references'])]
    batch_obj = dict(schema_version=1, purpose='representative_review_package_no_translation',
        source_baseline_sha256=sha(source_bytes), context_index='context_index.json',
        evaluation_approval='NOT_YET_REQUESTED', wording_approval='NONE',
        instructions=['Read source by stable ID in the protected baseline.',
            'Review title/menu terms and unlock conditions together.',
            'Before substantial delegated free-prose drafting, evaluate a representative sample with the user.'],
        entries=[dict(id=x['id'], source_text_display_only=x['source_text_display_only'],
            source_line_sha256=x['source_line_sha256'], source_record_index=x['source_record_index'],
            context_state=x['context_state'], authoring_state='not_started', questions=[]) for x in batch])
    if source_path.read_bytes()!=source_bytes or ledger_path.read_bytes()!=ledger_bytes:
        raise RuntimeError('Protected source/ledger changed during analysis')
    if args.check_existing:
        for name,obj in [('context_index.json',result),('title_menu_review_package.json',batch_obj)]:
            if json.loads((out/name).read_bytes()) != obj:
                raise ValueError('Recomputed output differs: ' + name)
        print(json.dumps(dict(existing_output_verified=True, source_and_ledger_unchanged=True,
                              jam_asset_identities_verified=len(files), summary=summary), indent=2))
        return
    out.mkdir(parents=True)
    for name,obj in [('context_index.json',result),('title_menu_review_package.json',batch_obj)]:
        blob=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
        (out/name).write_bytes(blob)
        if json.loads((out/name).read_bytes()) != obj: raise ValueError('Output readback failed')
    verification=dict(source_baseline_unchanged=True,translation_ledger_unchanged=True,
        source_inf_baseline_validated=True, source_ids_complete_and_unique=True,
        output_readback=True, summary=summary,review_package_records=len(batch),
        output_sha256={p.name:sha(p.read_bytes()) for p in out.glob('*.json')})
    (out/'verification.json').write_text(json.dumps(verification,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(verification,indent=2))


if __name__=='__main__':
    main()
