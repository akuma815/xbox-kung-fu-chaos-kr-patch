"""Package a bounded, token-free authored UI draft without selecting it for builds."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from prepare_translation_context import parse_fes, validate_baseline

ROOT = Path(__file__).resolve().parents[2]


def sha(b): return hashlib.sha256(b).hexdigest()


def validate_wording(source, draft):
    for text in (source, draft):
        if not text or any(ord(c) < 32 for c in text) or any(c in text for c in '\\"<>{}%'):
            raise ValueError('Outside bounded token-free policy')
        text.encode('utf-16le', errors='strict')
    if re.findall(r'\d+', source) != re.findall(r'\d+', draft): raise ValueError('Numeric content changed')
    if len(source) - len(source.rstrip(' ')) != len(draft) - len(draft.rstrip(' ')):
        raise ValueError('Trailing source spaces changed')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--draft', required=True); args = ap.parse_args()
    draft_path = (ROOT / args.draft).resolve()
    if not draft_path.is_relative_to((ROOT / 'workspace/text/translation').resolve()): raise ValueError('Draft outside translation/')
    raw_draft = draft_path.read_bytes(); draft = json.loads(raw_draft)
    out = (ROOT / draft['context_package']).resolve()
    if not out.is_relative_to((ROOT / 'workspace/text/reports').resolve()) or out.parent.exists():
        raise ValueError('Context must be a new child directory of reports/')
    if draft['selected_for_build'] or draft['distribution_eligible'] or draft['human_approval'] != 'not_received':
        raise ValueError('Unexpected draft policy')
    base_path = (ROOT / draft['source_baseline']).resolve(); base_raw = base_path.read_bytes(); base = json.loads(base_raw)
    if sha(base_raw) != draft['source_baseline_sha256']: raise ValueError('Source baseline mismatch')
    source = (ROOT / base['source_path']).read_bytes(); rows = validate_baseline(base, source)
    by_id, by_key = {r['id']: r for r in rows}, {r['key']: r for r in rows}
    authored = [e['id'] for e in draft['entries']]
    reused = [e['id'] for e in draft.get('reused_wording', [])]
    deferred = [e['id'] for e in draft.get('deferred', [])]
    if len(authored) != draft['authored_count'] or len(set(authored + reused + deferred)) != len(authored + reused + deferred):
        raise ValueError('Duplicate/mismatched scope')
    reuse_evidence = []
    for reuse in draft.get('reused_wording', []):
        path = ROOT / reuse['source_draft']; raw = path.read_bytes(); other = json.loads(raw)
        if sum(e['id'] == reuse['id'] for e in other['entries']) != 1 or reuse['wording_id'] != other['draft_id'] + ':' + reuse['id']:
            raise ValueError('Reuse identity does not resolve uniquely')
        reuse_evidence.append(dict(reuse, source_draft_sha256=sha(raw)))
    jam = json.loads((ROOT / 'work/analysis/jam_containers.json').read_text(encoding='utf-8'))
    manifest = {m['extracted_path'].replace('\\', '/'): m['sha256'] for c in jam['containers'] for m in c['members']}
    files, refs, screens = [], {}, []
    for name in draft['context_screens']:
        if Path(name).name != name: raise ValueError('Invalid screen basename')
        path = ROOT / 'extracted/jam/front_end_en' / name; raw = path.read_bytes(); rel = path.relative_to(ROOT).as_posix()
        if sha(raw) != manifest[rel]: raise ValueError('FES identity mismatch')
        files.append(dict(path=rel, sha256=sha(raw))); tags = parse_fes(raw)
        for tag in tags:
            if tag['tag'] == 'SCREEN': screens.append(dict(path=rel, attributes=tag['attributes']))
            for attr, value in tag['attributes'].items():
                if value in by_key:
                    refs.setdefault(by_key[value]['id'], []).append(dict(path=rel, line=tag['line'], attribute=attr,
                        tag=tag['tag'], attributes=tag['attributes'], raw_tag_ascii=tag['raw_tag_ascii']))
    if set(refs) != set(authored + reused + deferred): raise ValueError('Scoped exact references are not completely accounted for')
    entries = []
    for e in draft['entries']:
        r = by_id[e['id']]; validate_wording(r['raw_value'], e['draft_text'])
        entries.append(dict(id=e['id'], source_key=r['key'], source_text=r['raw_value'], source_raw_line_hex=r['raw_line_hex'],
            source_line_offset=r['line_offset'], source_line_size=r['line_size'], source_line_sha256=sha(bytes.fromhex(r['raw_line_hex'])),
            wording_id=draft['draft_id'] + ':' + e['id'], references=refs[e['id']],
            stored_source_utf16_units=len(r['raw_value'].encode('utf-16le'))//2,
            stored_draft_utf16_units=len(e['draft_text'].encode('utf-16le'))//2))
    context = dict(schema_version=1, purpose='protected_token_free_UI_context_not_layout_proof',
        baseline_sha256=sha(base_raw), source_inf_sha256=sha(source), draft_path=args.draft, draft_sha256=sha(raw_draft),
        files=files, screen_routes=screens, entries=entries, reuse_evidence=reuse_evidence,
        deferred=[dict(x, source_text=by_id[x['id']]['raw_value'], references=refs[x['id']]) for x in draft.get('deferred', [])],
        authored=len(entries), reused=len(reused), deferred_count=len(deferred), exact_refs_accounted_for=len(refs),
        mechanical_token_numeric_space_checks='PASS', runtime='NOT_RUN', distribution_eligible=False,
        limits=['Stored lengths and FES geometry are not confirmed consumer capacity.',
                'These source labels can have other shared consumers outside the local screen subset.',
                'No candidate is selected by a product or ISO build.'])
    if base_path.read_bytes() != base_raw or draft_path.read_bytes() != raw_draft: raise ValueError('Input changed')
    raw = (json.dumps(context, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    out.parent.mkdir()
    with out.open('xb') as f: f.write(raw)
    if out.read_bytes() != raw: raise ValueError('Readback mismatch')
    print(json.dumps({k: context[k] for k in ('authored', 'reused', 'deferred_count', 'exact_refs_accounted_for')}, indent=2))


if __name__ == '__main__': main()
