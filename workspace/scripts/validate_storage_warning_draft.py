"""Validate six authored warning drafts, with no game-data or source writes."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from audit_inf_escape_policy import validate_preservation

ROOT = Path(__file__).resolve().parents[2]


def sha(b): return hashlib.sha256(b).hexdigest()


def literal_buttons(text):
    # Korean particles can directly follow a Latin button label (A를/B를).
    # Unicode \b would incorrectly hide that label because Hangul is a word character.
    return [button for segment in text.split('\\n')
            for button in re.findall(r'(?<![A-Za-z0-9_])[A-B](?![A-Za-z0-9_])', segment)]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--revision', default='001'); args = ap.parse_args()
    if not re.fullmatch(r'\d{3}', args.revision): raise ValueError('Revision must be three digits')
    out = ROOT / f'work/analysis/ui_storage_warnings_draft_checks_{args.revision}.json'
    doc = ROOT / f'docs/ui_storage_warnings_draft_{args.revision}.md'
    if out.exists() or doc.exists(): raise FileExistsError('Preserve previous evidence')
    base_raw = (ROOT / 'workspace/text/source/global_en_strings.json').read_bytes(); base = json.loads(base_raw)
    source = (ROOT / base['source_path']).read_bytes()
    draft_path = ROOT / 'workspace/text/translation/ui_storage_warnings_draft_001.json'
    draft_raw = draft_path.read_bytes(); draft = json.loads(draft_raw)
    context_raw = (ROOT / draft['context_package']).read_bytes(); context = json.loads(context_raw)
    policy_raw = (ROOT / draft['control_policy']).read_bytes(); policy = json.loads(policy_raw)
    if sha(base_raw) != draft['source_baseline_sha256'] or sha(source) != base['source_sha256']:
        raise ValueError('Source identity mismatch')
    if policy['source_identity']['strings_inf_sha256'] != sha(source) or context['source_inf_sha256'] != sha(source):
        raise ValueError('Control/context baseline mismatch')
    index = {r['id']: r for r in base['records']}; contexts = {r['id']: r for r in context['entries']}
    ids = [e['id'] for e in draft['entries']]
    if len(ids) != 6 or len(set(ids)) != 6 or set(ids) != set(contexts): raise ValueError('Warning selection changed')
    results = []
    for e in draft['entries']:
        r, c = index[e['id']], contexts[e['id']]
        raw = bytes.fromhex(r['raw_line_hex'])
        if source[r['line_offset']:r['line_offset']+r['line_size']] != raw or c['source_line_sha256'] != sha(raw):
            raise ValueError('Protected raw source differs')
        target = e['draft_text']
        validate_preservation(r['raw_value'], target)
        src_lines, dst_lines = r['raw_value'].split('\\n'), target.split('\\n')
        for a, b in zip(src_lines, dst_lines):
            if re.findall(r'\d+', a) != re.findall(r'\d+', b): raise ValueError('Numbers changed/moved across source line boundary')
            if literal_buttons(a) != literal_buttons(b): raise ValueError('Literal A/B labels changed/moved')
        if r['raw_value'].count('Xbox') != target.count('Xbox'): raise ValueError('Hardware label changed')
        results.append(dict(id=e['id'], wording_id=draft['draft_id'] + ':' + e['id'], source_line_sha256=sha(raw),
            newline_tokens=target.count('\\n'), source_lines=src_lines, target_lines=dst_lines,
            numbers=re.findall(r'\d+', target), literal_buttons=literal_buttons(target),
            checks='PASS', semantic_segment_correspondence='INDEPENDENT_REVIEW_REQUIRED',
            target_utf16_units_by_line=[len(s.encode('utf-16le'))//2 for s in dst_lines],
            source_utf16_units_by_line=[len(s.encode('utf-16le'))//2 for s in src_lines]))
    result = dict(schema_version=1, report_revision=args.revision, status='MECHANICAL_PASS_NOT_BUILD_INPUT', source_baseline_sha256=sha(base_raw),
        source_inf_sha256=sha(source), draft_sha256=sha(draft_raw), context_sha256=sha(context_raw), policy_sha256=sha(policy_raw),
        draft_entries=6, original_newline_tokens=11, preserved_newline_tokens=sum(r['newline_tokens'] for r in results),
        records=results, human_approval=False, runtime='NOT_RUN', distribution_eligible=False,
        button_summary_rule='Recognized newline tokens split segments before ASCII button-boundary matching; Korean particles may touch labels.',
        limits=['Line lengths are stored usage, not display capacity.',
                'Equal tokens/line count do not prove sentence meaning or safe layout.',
                'The existing token-free text builder must continue rejecting this warning batch.'])
    with out.open('xb') as f: f.write((json.dumps(result, ensure_ascii=False, indent=2)+'\n').encode('utf-8'))
    if json.loads(out.read_text(encoding='utf-8')) != result: raise ValueError('Readback failed')
    md = ['# 저장·불러오기 경고 초안 검증 ' + args.revision, '', '미승인 초안 001의 6개 문구를 검사한 기록입니다. 원문의 줄바꿈 토큰11개·17개 구간·숫자·A/B 표기를 기계 검사했습니다. 구간별 의미 보존은 별도 검토 대상입니다. 게임 파일에 삽입하거나 경고를 실행하지 않았습니다.', '']
    for r in results:
        md += ['## ' + r['id'].split(':',1)[1], '', '원문 구간:'] + ['- ' + s for s in r['source_lines']]
        md += ['', '초안 구간:'] + ['- ' + s for s in r['target_lines']] + ['']
    md += ['각 목록 구분은 원본의 논리적 줄바꿈입니다. 실제 화면 배치 미리보기가 아닙니다. 독립 의미 검토, 줄 너비·글꼴·동작 경로 검증과 사람의 승인이 남아 있습니다.', '']
    with doc.open('x', encoding='utf-8', newline='\n') as f: f.write('\n'.join(md))
    if draft_path.read_bytes() != draft_raw or (ROOT / base['source_path']).read_bytes() != source: raise ValueError('Input changed')
    print('PASS 6 drafts, 11 newline tokens, 17 ordered prose segments, per-line numeric and A/B preservation')


if __name__ == '__main__': main()
