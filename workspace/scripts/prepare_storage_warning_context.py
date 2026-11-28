"""Extract six storage-warning contexts without rewriting or translating them."""
import hashlib
import json
from pathlib import Path
import re
from prepare_translation_context import parse_fes, validate_baseline

ROOT = Path(__file__).resolve().parents[2]


def sha(b): return hashlib.sha256(b).hexdigest()


def main():
    out = ROOT / 'workspace/text/reports/storage_warning_context_001.json'
    if out.exists(): raise FileExistsError('Preserve previous context')
    base_raw = (ROOT / 'workspace/text/source/global_en_strings.json').read_bytes(); base = json.loads(base_raw)
    source = (ROOT / base['source_path']).read_bytes(); rows = validate_baseline(base, source)
    by_key = {r['key']: r for r in rows}
    jam = json.loads((ROOT / 'work/analysis/jam_containers.json').read_text(encoding='utf-8'))
    manifest = {m['extracted_path'].replace('\\', '/'): m['sha256'] for c in jam['containers'] for m in c['members']}
    contexts = []
    for f in sorted((ROOT / 'extracted/jam/front_end_en').glob('warn*.fes')):
        raw = f.read_bytes(); rel = f.relative_to(ROOT).as_posix()
        if sha(raw) != manifest[rel]: raise ValueError('FES identity differs')
        tags = parse_fes(raw); text = [t for t in tags if t['tag'] == 'STATIC' and t['attributes'].get('text') in by_key]
        if len(text) != 1 or text[0]['attributes'].get('textstyle') != 'STYLE_SYSTEM': raise ValueError('Unexpected warning layout')
        r = by_key[text[0]['attributes']['text']]
        tokens = [dict(text=m.group(), source_utf16_unit=m.start(), raw_utf16le_hex=m.group().encode('utf-16le').hex()) for m in re.finditer(r'\\.', r['raw_value'])]
        if any(t['text'] != '\\n' for t in tokens): raise ValueError('Non-newline control needs separate policy')
        contexts.append(dict(id=r['id'], source_key=r['key'], source_text=r['raw_value'],
            source_raw_line_hex=r['raw_line_hex'], source_line_sha256=sha(bytes.fromhex(r['raw_line_hex'])),
            source_line_offset=r['line_offset'], source_line_size=r['line_size'],
            source_line_segments=r['raw_value'].split('\\n'), newline_tokens=tokens,
            numbers=re.findall(r'\d+', r['raw_value']), literal_button_labels=re.findall(r'\b[A-B]\b', r['raw_value']),
            screen=dict(path=rel, sha256=sha(raw), tags=tags),
            context_limits=['OPTION ordering and commands are exact FES evidence; physical A/B dispatch is not independently proved here.',
                            'Source line count is observed usage, not a confirmed line-count/width capacity.',
                            'No warning is triggered and no save or deletion is performed.']))
    if len(contexts) != 6: raise ValueError('Unexpected warning scope')
    result = dict(schema_version=1, purpose='storage_warning_source_context', baseline_sha256=sha(base_raw),
        source_inf_sha256=sha(source), entries=contexts, warning_count=6,
        control_observation='One U+005C then U+006E in actual source and decoded baseline; JSON backslash escaping is serialization only.',
        runtime='NOT_RUN', source_changed=False, translation_written=False)
    with out.open('xb') as f: f.write((json.dumps(result, ensure_ascii=False, indent=2)+'\n').encode('utf-8'))
    if json.loads(out.read_text(encoding='utf-8')) != result: raise ValueError('Readback failed')
    print(json.dumps(dict(warnings=6, newline_tokens=sum(len(c['newline_tokens']) for c in contexts),
                         displayed_source_lines=sum(len(c['source_line_segments']) for c in contexts)), indent=2))


if __name__ == '__main__': main()
