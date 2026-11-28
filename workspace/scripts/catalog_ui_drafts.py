"""Create a read-only progress catalog; observe existing builds, never select wording."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BATCHES = [
    ('workspace/text/translation/ui_title_menu_draft_001.json', 'work/analysis/ui_title_menu_review_001.json', 'docs/ui_title_menu_review_001.md'),
    ('workspace/text/translation/ui_battle_flow_draft_001.json', 'work/analysis/ui_battle_flow_review_001.json', 'docs/ui_battle_flow_review_001.md'),
    ('workspace/text/translation/ui_settings_draft_001.json', 'work/analysis/ui_settings_review_001.json', 'docs/ui_settings_review_001.md')]


def sha(b): return hashlib.sha256(b).hexdigest()


def sha_file(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b''): h.update(block)
    return h.hexdigest()


def observed_selection(report, wording_text):
    if report.get('human_approved') is not False or report.get('distribution_eligible') is not False or report.get('runtime_verified') is not False:
        raise ValueError('Catalog accepts only explicit unapproved, unrun development builds')
    selected = set()
    for binding in report['wording_bindings']:
        wid = binding['wording_id']
        if wid in selected or wid not in wording_text or wording_text[wid] != binding['text']:
            raise ValueError('Unknown, duplicate or mismatched built wording')
        selected.add(wid)
    if len(selected) != 63: raise ValueError('Unexpected observed development selection')
    return selected


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--revision', default='001'); ap.add_argument('--include-warnings', action='store_true')
    ap.add_argument('--include-finalcut-menu', action='store_true'); ap.add_argument('--include-finalcut-dynamic', action='store_true')
    ap.add_argument('--include-training-basic', action='store_true'); ap.add_argument('--include-training-advanced', action='store_true')
    ap.add_argument('--include-pause-confirm', action='store_true')
    ap.add_argument('--iso-report'); ap.add_argument('--iso-path'); args = ap.parse_args()
    if bool(args.iso_report) != bool(args.iso_path): raise ValueError('ISO report and path must be supplied together')
    if len(args.revision) != 3 or not args.revision.isdigit(): raise ValueError('Revision must be three digits')
    batches_to_read = list(BATCHES)
    if args.include_warnings:
        batches_to_read.append(('workspace/text/translation/ui_storage_warnings_draft_001.json', 'work/analysis/ui_storage_warnings_review_001.json', 'docs/ui_storage_warnings_review_001.md'))
    expected_count = 69 if args.include_warnings else 63
    if args.include_finalcut_menu:
        batches_to_read.append(('workspace/text/translation/ui_finalcut_menu_draft_001.json', 'work/analysis/ui_finalcut_menu_review_001.json', 'docs/ui_finalcut_menu_review_001.md'))
        expected_count += 21
    if args.include_finalcut_dynamic:
        batches_to_read.append(('workspace/text/translation/ui_finalcut_dynamic_draft_001.json', 'work/analysis/ui_finalcut_dynamic_review_001.json', 'docs/ui_finalcut_dynamic_review_001.md'))
        expected_count += 11
    if args.include_training_basic:
        batches_to_read.append(('workspace/text/translation/training_wood1_draft_001.json', 'work/analysis/training_wood1_review_001.json', 'docs/training_wood1_review_001.md'))
        expected_count += 15
    if args.include_training_advanced:
        batches_to_read.append(('workspace/text/translation/training_wood2_draft_001.json', 'work/analysis/training_wood2_review_001.json', 'docs/training_wood2_review_001.md'))
        expected_count += 16
    if args.include_pause_confirm:
        batches_to_read.append(('workspace/text/translation/ui_pause_confirm_draft_001.json', 'work/analysis/ui_pause_confirm_review_001.json', 'docs/ui_pause_confirm_review_001.md'))
        expected_count += 38
    out = ROOT / f'workspace/text/reports/draft_worklist_{args.revision}.json'
    doc = ROOT / f'docs/translation_progress_{args.revision}.md'
    if out.exists() or doc.exists(): raise FileExistsError('Do not overwrite historical catalog')
    base_raw = (ROOT / 'workspace/text/source/global_en_strings.json').read_bytes(); base = json.loads(base_raw)
    index = {r['id']: r for r in base['records']}
    if sha((ROOT / base['source_path']).read_bytes()) != base['source_sha256']: raise ValueError('Source INF changed')
    ledger_raw = (ROOT / 'workspace/text/translation/ko_strings.json').read_bytes()
    items, batches, authored, hangul = {}, [], {}, set()
    for path, review_path, review_doc in batches_to_read:
        raw = (ROOT / path).read_bytes(); draft = json.loads(raw)
        if draft['source_baseline_sha256'] != sha(base_raw): raise ValueError('Draft baseline differs')
        review_raw = (ROOT / review_path).read_bytes(); json.loads(review_raw)
        batches.append(dict(draft=path, draft_sha256=sha(raw), draft_id=draft['draft_id'], authored=len(draft['entries']),
                            independent_review=review_path, independent_review_sha256=sha(review_raw), review_document=review_doc))
        for e in draft['entries']:
            if e['id'] not in index or e['id'] in items: raise ValueError('Unknown or conflicting authored identity')
            text = e['draft_text']; text.encode('utf-16le')
            items[e['id']] = dict(id=e['id'], source_key=index[e['id']]['key'],
                source_line_sha256=sha(bytes.fromhex(index[e['id']]['raw_line_hex'])),
                wording_id=draft['draft_id'] + ':' + e['id'], draft_path=path, draft_sha256=sha(raw),
                independent_review_report=review_path, state='draft_independently_reviewed_not_approved',
                selected_for_product_build=False, distribution_eligible=False,
                runtime='NOT_RUN', layout='unverified', human_approval='not_received')
            authored[e['id']] = text
            hangul.update(c for c in text if 0xAC00 <= ord(c) <= 0xD7A3)
    if len(items) != expected_count: raise ValueError('Unexpected catalog denominator')
    selected, observed = set(), None
    if args.iso_report:
        report_raw = (ROOT/args.iso_report).read_bytes(); report = json.loads(report_raw)
        selected = observed_selection(report, {e['wording_id']:authored[i] for i,e in items.items()})
        if sha_file(ROOT/args.iso_path) != report['output_sha256']: raise ValueError('Observed ISO hash differs')
        observed = dict(path=args.iso_path, sha256=report['output_sha256'], report=args.iso_report,
                        report_sha256=sha(report_raw), scope='existing explicit 63-entry development selection only',
                        runtime_verified=False, distribution_eligible=False)
    for entry in items.values():
        is_selected = entry['wording_id'] in selected
        entry['selected_for_product_build'] = is_selected
        entry['selected_for_development_build'] = is_selected
        entry['selected_for_release_build'] = False
    result = dict(schema_version=1, purpose='draft_progress_catalog_not_product_input',
        source_baseline_sha256=sha(base_raw), production_ledger_sha256=sha(ledger_raw),
        baseline_primary_records=len(index), authored_unique_UI_records=len(items),
        independent_reviewed_records=len(items), human_approved_records=0, release_eligible_records=0,
        selected_by_ISO_build_records=len(selected), observed_development_ISO=observed,
        unique_draft_hangul_syllables=len(hangul),
        batches=batches, records=[items[r['id']] for r in base['records'] if r['id'] in items],
        limits=['1115 is the primary string-table denominator, not the whole-game completion denominator.',
                'Drafted records are not a translation-completion or playthrough-success percentage.',
                'Draft state is cataloged without changing the original translation ledger or making a new selection.',
                'Existing development ISO selection is not human approval, release eligibility or runtime proof.',
                'A catalog without an ISO binding does not establish that no other builds exist.'])
    with out.open('xb') as f: f.write((json.dumps(result, ensure_ascii=False, indent=2)+'\n').encode('utf-8'))
    if json.loads(out.read_text(encoding='utf-8')) != result: raise ValueError('Catalog readback mismatch')
    md = ['# 한국어 UI 초안 진행표 ' + args.revision, '', f'**고유 UI 초안 {len(items)}개, 독립 검토 {len(items)}개, 사람 승인·배포 적격 0개입니다.**', '',
          '원문 표1,115개는 게임 전체 번역 분모가 아니며 이 수치로 전체 완성률을 계산하지 않습니다. 원본·정식 원장·기존 ISO는 변경하지 않았습니다. 초안은 각 원본 파일에 한 번만 보관하며 이 문서는 읽기용 모음입니다.', '',
          '실행 화면은 미확인입니다. 폰트 시험본은 해당 보고서에 지정된 문구·글꼴 범위만 다룹니다. 아래 전체 목록의 지원으로 자동 확대하지 않습니다.', '']
    if observed:
        md += [f'명시적으로 확인한 개발 시험본: {observed["path"]}. 이 중 {len(selected)}개만 선택되었고 나머지 {len(items)-len(selected)}개는 해당 시험본에 미반영입니다. 사람 승인·배포 적격과 별개의 개발용 선택입니다.', '']
    for batch in batches:
        md += ['## ' + batch['draft_id'], '', '검토: [' + batch['review_document'].split('/')[-1] + '](' + batch['review_document'].split('/')[-1] + ')', '']
        for i, e in items.items():
            if e['draft_path'] == batch['draft']:
                md += ['- ' + index[i]['key'] + ': ' + index[i]['raw_value'].rstrip() + ' → ' + authored[i].rstrip()]
        md += ['']
    md += ['## 중요한 판단 사항', '', '- 대전 전체에 개인전·팀전이 있으므로 모두가 적이라는 원작 소개와 기능을 구분합니다.',
           '- 라운드 수는 단순 플레이 수가 아니라 이겨야 하는 라운드 수임을 명확히 하는 대안을 검토합니다.',
           '- 원작의 뒤집힌 격언, 반복, 놀리는 말투는 무조건 고치거나 평탄화하지 않습니다.',
           '- 설정 화면의 고유명·카메라 효과·뜻이 모호한 일부 음향 설명은 별도 조사/판단 대상입니다.',
           '- 저장 경고 OPTION_SPACE 초안001의 구간 간 의미 이동은 수정 검토 대상이며, 별도의 구간 보존 대안이 있습니다. 토큰 수 일치만으로 이를 통과 처리하지 않습니다.',
           '- 고유 한글 음절 수: ' + str(len(hangul)) + '. 아직 전체 게임의 글리프 수요나 폰트별 수용량이 아닙니다.', '']
    with doc.open('x', encoding='utf-8', newline='\n') as f: f.write('\n'.join(md))
    if (ROOT / 'workspace/text/translation/ko_strings.json').read_bytes() != ledger_raw: raise ValueError('Ledger changed')
    print(json.dumps({k: result[k] for k in ('authored_unique_UI_records', 'independent_reviewed_records', 'human_approved_records', 'unique_draft_hangul_syllables')}, indent=2))


if __name__ == '__main__': main()
