"""Bind authored battle UI wording to immutable source and actual FES evidence."""
import hashlib
import json
from pathlib import Path
import re
from prepare_translation_context import parse_fes, validate_baseline

ROOT = Path(__file__).resolve().parents[2]
NAMES = ['battlemode.fes', 'battlecharacters.fes', 'battlecharactersteam.fes',
         'battlelevelinitial.fes', 'battledetailsinitial.fes', 'battlelevel.fes', 'battledetails.fes']


def sha(b): return hashlib.sha256(b).hexdigest()


def main():
    target = ROOT / 'workspace/text/reports/ui_battle_flow_001'
    if target.exists(): raise FileExistsError('Use a new output; do not overwrite evidence')
    baseline_path = ROOT / 'workspace/text/source/global_en_strings.json'
    draft_path = ROOT / 'workspace/text/translation/ui_battle_flow_draft_001.json'
    baseline_raw, draft_raw = baseline_path.read_bytes(), draft_path.read_bytes()
    baseline, draft = json.loads(baseline_raw), json.loads(draft_raw)
    if sha(baseline_raw) != draft['source_baseline_sha256']: raise ValueError('Source baseline mismatch')
    source_raw = (ROOT / baseline['source_path']).read_bytes()
    rows = validate_baseline(baseline, source_raw)
    by_id = {r['id']: r for r in rows}; by_key = {r['key']: r for r in rows}
    jam = json.loads((ROOT / 'work/analysis/jam_containers.json').read_text(encoding='utf-8'))
    manifest = {m['extracted_path'].replace('\\', '/'): m['sha256'] for c in jam['containers'] for m in c['members']}
    ids = [e['id'] for e in draft['entries']]
    if len(ids) != 14 or len(set(ids)) != 14: raise ValueError('Unexpected authored scope')
    files, tags, references = [], {}, {}
    for name in NAMES:
        path = ROOT / 'extracted/jam/front_end_en' / name; raw = path.read_bytes()
        rel = path.relative_to(ROOT).as_posix()
        if sha(raw) != manifest[rel]: raise ValueError('FES does not match source manifest')
        files.append(dict(path=rel, sha256=sha(raw)))
        tags[name] = parse_fes(raw)
        for tag in tags[name]:
            for a, v in tag['attributes'].items():
                if v in by_key:
                    references.setdefault(by_key[v]['id'], []).append(dict(path=rel, line=tag['line'], attribute=a,
                        tag=tag['tag'], attributes=tag['attributes'], raw_tag_ascii=tag['raw_tag_ascii']))
    entries = []
    for e in draft['entries']:
        r = by_id[e['id']]
        if not references.get(e['id']): raise ValueError('Draft lacks scoped screen context')
        tokens = re.findall(r'\\.|<[^>]*>|[{}%\r\n]', r['raw_value'])
        if tokens or re.findall(r'\\.|<[^>]*>|[{}%\r\n]', e['draft_text']): raise ValueError('Batch must be token-free')
        if re.findall(r'\d+', r['raw_value']) != re.findall(r'\d+', e['draft_text']): raise ValueError('Numeric content changed')
        if len(r['raw_value']) - len(r['raw_value'].rstrip(' ')) != len(e['draft_text']) - len(e['draft_text'].rstrip(' ')):
            raise ValueError('Trailing source spaces changed')
        entries.append(dict(id=e['id'], source_key=r['key'], source_text=r['raw_value'],
                            source_line_offset=r['line_offset'], source_line_size=r['line_size'],
                            source_raw_line_hex=r['raw_line_hex'], source_line_sha256=sha(bytes.fromhex(r['raw_line_hex'])),
                            wording_id=draft['draft_id'] + ':' + e['id'], references=references[e['id']],
                            stored_source_utf16_units=len(r['raw_value'].encode('utf-16le'))//2,
                            stored_draft_utf16_units=len(e['draft_text'].encode('utf-16le'))//2,
                            token_policy='token-free bounded UI; no automatic escaping or substitutions'))
    deferred = sorted(set(references) - set(ids) - {r['id'] for r in draft['reused_wording']})
    report = dict(schema_version=1, kind='protected_context_package', baseline_path=str(baseline_path.relative_to(ROOT)),
                  baseline_sha256=sha(baseline_raw), source_inf_sha256=sha(source_raw), draft_sha256=sha(draft_raw),
                  files=files, entries=entries, selected_candidate_entries=14, reused_wording_entries=1,
                  other_referenced_keys_deferred=deferred, all_drafted_entries_token_free=True,
                  exact_source_identity_checks='PASS', trailing_spaces_preserved=True,
                  runtime='NOT_RUN', distribution_eligible=False,
                  limits=['Scoped FES evidence is not a proof of runtime reachability or geometry capacity.',
                          'Other shared consumers remain relevant to review; this scope does not override them.',
                          'Gamevalue/cursor/lock attributes may be indirect references, not literal display paths.'])
    if baseline_path.read_bytes() != baseline_raw or draft_path.read_bytes() != draft_raw: raise ValueError('Input changed')
    target.mkdir()
    raw = (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    with (target / 'context.json').open('xb') as f: f.write(raw)
    if (target / 'context.json').read_bytes() != raw: raise ValueError('Readback mismatch')
    md = ['# 대전 메뉴 번역 초안 001', '', '미승인 후보 14개. 선택 문구 1개는 이전 초안을 재사용합니다. 게임 파일·원장에는 반영하지 않았습니다.', '',
          '실제 대전 흐름의 FES 7개에 연결했으며 원문·제어 표기·마지막 공백을 검증했습니다. 저장 길이는 화면 표시 한도가 아닙니다.', '']
    for e, r in zip(draft['entries'], entries):
        md += ['## ' + r['source_key'], '', '- 원문: ' + r['source_text'].rstrip(), '- 초안: ' + e['draft_text'].rstrip(),
               '- 근거: ' + ', '.join(sorted({x['path'].split('/')[-1] + ':' + str(x['line']) for x in r['references']}))]
        md += ['- 검토: ' + q for q in e.get('questions', [])]
        md += ['']
    md += ['캐릭터 이름·레벨 이름·잠금 조건·동적 선택값은 별도 맥락/용어 검토 대상으로 남겼습니다. 한글 글꼴 수용량, 레이아웃, 실표시와 사람의 문구 승인은 미완료입니다.', '']
    doc = ROOT / 'docs/ui_battle_flow_draft_001.md'
    with doc.open('x', encoding='utf-8', newline='\n') as f: f.write('\n'.join(md))
    print(json.dumps(dict(drafted=14, reused=1, scoped_screens=7, deferred_referenced_keys=len(deferred),
                         new_hangul=len({c for e in draft['entries'] for c in e['draft_text'] if 0xAC00 <= ord(c) <= 0xD7A3})), indent=2))


if __name__ == '__main__': main()
