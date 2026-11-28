"""Supplement exact XBE/FES evidence with all-key lexical config occurrences."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def occurrences(raw, keys):
    pattern = re.compile(rb'(?<![A-Za-z0-9_])(?:' + b'|'.join(re.escape(k.encode('ascii')) for k in sorted(keys, key=lambda k: (-len(k), k))) + rb')(?![A-Za-z0-9_])')
    return [{'key': m.group().decode('ascii'), 'byte_offset': m.start(),
             'line': raw.count(b'\n', 0, m.start()) + 1,
             'line_ascii': raw[raw.rfind(b'\n', 0, m.start()) + 1:raw.find(b'\n', m.end()) if b'\n' in raw[m.end():] else len(raw)].decode('ascii')}
            for m in pattern.finditer(raw)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', default='work/analysis/remaining_text_keys_001.json')
    args = parser.parse_args()
    out = (ROOT / args.output).resolve()
    if not out.is_relative_to((ROOT / 'work/analysis').resolve()) or out.exists():
        raise ValueError('Output must be new under work/analysis')
    paths = ('workspace/text/source/global_en_strings.json', 'workspace/text/reports/xbe_string_keys_001.json',
             'workspace/text/reports/translation_context_001/context_index.json', 'work/analysis/jam_containers.json')
    raw_inputs = {p: (ROOT / p).read_bytes() for p in paths}
    baseline, xbe, context, jam = [json.loads(raw_inputs[p]) for p in paths]
    if sha(raw_inputs[paths[0]]) != xbe['source_baseline_sha256'] or sha(raw_inputs[paths[2]]) != xbe['context_index_sha256']:
        raise ValueError('Context baselines do not match')
    if sha((ROOT / baseline['source_path']).read_bytes()) != baseline['source_sha256']:
        raise ValueError('Source INF changed')
    by_id = {r['id']: r for r in baseline['records']}
    unresolved = xbe['unresolved_ids']
    training = [i for i in unresolved if re.fullmatch(r'global_en:IDS_TRAIN_WOOD[12]_SUB\d+', i)]
    remaining = [i for i in unresolved if i not in training]
    if (len(unresolved), len(training), len(remaining)) != (105, 42, 63):
        raise ValueError('Evidence baseline scope changed')
    keys = {by_id[i]['key']: i for i in remaining}
    manifest = {m['extracted_path'].replace('\\', '/'): m['sha256'] for c in jam['containers'] for m in c['members']}
    files, hits = [], {i: [] for i in remaining}
    for group in ('global_common', 'global_en'):
        for p in sorted((ROOT / 'extracted/jam' / group).glob('*.txt')):
            rel = p.relative_to(ROOT).as_posix()
            raw = p.read_bytes()
            if sha(raw) != manifest[rel]:
                raise ValueError('TXT differs from JAM source manifest')
            files.append({'path': rel, 'sha256': sha(raw), 'bytes': len(raw)})
            for h in occurrences(raw, keys):
                hits[keys[h['key']]].append(dict(h, path=rel, evidence='lexical_enum_or_key_occurrence_not_display_lookup'))
    rows = []
    for i in remaining:
        r = by_id[i]
        annotations = []
        if not r['raw_value']: annotations.append('empty_source_slot')
        if r['raw_value'].startswith('TBD '): annotations.append('literal_TBD_prefix')
        if r['raw_value'].isdigit(): annotations.append('numeric_only_source')
        rows.append({'id': i, 'key': r['key'], 'source_line_sha256': sha(bytes.fromhex(r['raw_line_hex'])),
                     'source_text': r['raw_value'], 'observations': annotations, 'lexical_occurrences': hits[i],
                     'runtime_reachability': 'UNRESOLVED', 'excluded_from_scope': False})
    report = {'schema_version': 1, 'purpose': 'remaining_source_triage_not_dead_string_classification',
              'inputs': {p: sha(b) for p, b in raw_inputs.items()},
              'baseline_exact_unlinked': 105, 'dynamic_training_keys_separately_traced': 42,
              'remaining_records': 63, 'txt_files_scanned': len(files),
              'remaining_with_lexical_evidence': sum(bool(h) for h in hits.values()),
              'lexical_occurrences': sum(len(h) for h in hits.values()),
              'remaining_without_lexical_evidence': sum(not h for h in hits.values()),
              'empty_source_slots': sum('empty_source_slot' in r['observations'] for r in rows),
              'tbd_prefix': sum('literal_TBD_prefix' in r['observations'] for r in rows),
              'files': files, 'records': rows,
              'limits': ['Earlier TXT scan covered IDS_/LOCK_ lexical names only. This supplement scans every remaining exact key.',
                         'An enum-name occurrence is not proof that its localized string is looked up or displayed.',
                         'Comments are not filtered: occurrences preserve lexical context, not an interpreted config AST.',
                         'No entry is excluded or rewritten, including empty and TBD source slots.']}
    for p, b in raw_inputs.items():
        if (ROOT / p).read_bytes() != b: raise ValueError('Protected analysis input changed')
    with out.open('xb') as f:
        f.write((json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
    if json.loads(out.read_text(encoding='utf-8')) != report: raise ValueError('Readback failed')
    print(json.dumps({k: v for k, v in report.items() if k not in ('records', 'files', 'inputs', 'limits')}, indent=2))


if __name__ == '__main__':
    main()
