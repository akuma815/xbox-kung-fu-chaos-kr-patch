"""Serialize an individually authored, unapproved results/menu batch with FES evidence."""
import hashlib
import json
import re
from pathlib import Path
from prepare_translation_context import parse_fes, validate_baseline

ROOT = Path(__file__).resolve().parents[2]
DRAFT = 'workspace/text/translation/ui_results_menu_draft_001.json'
CONTEXT = 'workspace/text/reports/ui_results_menu_001/context.json'
DOC = 'docs/ui_results_menu_draft_001.md'
# These are individually authored candidates, not a transformation of prior prose.
WORDING = {
 'IDS_STORY_RES_TITLE': '결과',
 'IDS_STORY_RES_BUTTON_AGAIN': '다시 도전',
 'IDS_STORY_RES_SUBTITLE_AGAIN': '한 번 더 해 봐!',
 'IDS_STORY_RES_BUTTON_CONTINUE': '라운드 선택',
 'IDS_STORY_RES_SUBTITLE_CONTINUE': '어서 계속해!',
 'IDS_STORY_RES_BUTTON_QUIT': '<0.7>메인 메뉴로 나가기',
 'IDS_STORY_RES_SUBTITLE_QUIT': '이제 나가 봐!',
 'IDS_B_RESULTS_TITLE': '결과',
 'IDS_B_RESULTS_BUTTON_CONTINUE': '다음 라운드',
 'IDS_B_RESULTS_SUBTITLE_CONTINUE': '어서 계속해!',
 'IDS_B_RESULTS_BUTTON_FINISH': '마치기',
 'IDS_B_RESULTS_SUBTITLE_FINISH': '이제 끝이다!',
 'IDS_B_RESULTS_BUTTON_VIEW_FC': '파이널 컷 보기',
 'IDS_B_RESULTS_SUBTITLE_VIEW_FC': '지난 대전의 영광스러운 장면을 다시 보며 만끽해라!',
 'IDS_B_RESULTS_BUTTON_QUIT': '<0.7>메인 메뉴로 나가기',
 'IDS_B_RESULTS_SUBTITLE_QUIT': '이제 나가 봐!',
 'IDS_B_RESULTS_BUTTON_DEL_FC': '<0.8>파이널 컷 삭제',
 'IDS_B_RESULTS_SUBTITLE_DEL_FC': '네 영화 중 가장 형편없는 걸 지워라!',
 'IDS_A_RESULTS_TITLE': '훈련 결과',
 'IDS_A_RESULTS_NEXT': '<0.8>다음 리허설',
 'IDS_A_RESULTS_NEXT_SUB': '잘했다, 이제 이것도 해 봐!',
 'IDS_A_RESULTS_AGAIN': '다시 도전',
 'IDS_A_RESULTS_AGAIN_SUB': '실패했지만 포기하지 마!',
 'IDS_A_RESULTS_CHOOSE': '<0.8>리허설 메뉴',
 'IDS_A_RESULTS_CHOOSE_SUB': '다른 동작도 해 봐!',
 'IDS_A_RESULTS_BUTTON_QUIT': '메인 메뉴',
 'IDS_A_RESULTS_SUBTITLE_QUIT': '이제 나가 봐!',
 'IDS_CHAMP_MODE_TITLE': '챔피언십 경기',
 'IDS_CHAMP_MODE_BUTTON_FREE': '개인전',
 'IDS_CHAMP_MODE_SUBTITLE_FREE': '오직 자신을 위해 싸워라!',
 'IDS_CHAMP_MODE_BUTTON_TEAM': '팀전',
 'IDS_CHAMP_MODE_SUBTITLE_TEAM': '조금은 마음에 드는 사람들을 위해 싸워라!',
 'IDS_CHAMP_TITLE': '챔피언십 세부 설정',
 'IDS_C_RESULTS_TITLE': '결과',
 'IDS_C_RESULTS_BUTTON_CONTINUE': '다음 라운드',
 'IDS_C_RESULTS_SUBTITLE_CONTINUE': '어서 계속해!',
 'IDS_C_RESULTS_BUTTON_FINISH': '마치기',
 'IDS_C_RESULTS_SUBTITLE_FINISH': '이제 끝이다!',
 'IDS_C_RESULTS_BUTTON_QUIT': '<0.7>메인 메뉴로 나가기',
 'IDS_C_RESULTS_SUBTITLE_QUIT': '이제 나가 봐!',
 'IDS_C_RESULTS_BUTTON_CON_RES': '계속',
 'IDS_VARIETY_TITLE': '미니시리즈 결과',
 'IDS_VARIETY_BUTTON_CONT_WIN': '라운드 선택',
 'IDS_VARIETY_SUBTITLE_CONTI_WIN': '다른 에피소드에도 도전해라!',
 'IDS_VARIETY_BUTTON_CONT_FAIL': '다시 도전',
 'IDS_VARIETY_SUBTITLE_CONT_FAIL': '한 번 더 도전해 봐!',
 'IDS_VARIETY_BUTTON_QUIT': '<0.7>메인 메뉴로 나가기',
 'IDS_VARIETY_SUBTITLE_QUIT': '이제 나가 봐!',
}
QUESTIONS = {
 'IDS_STORY_RES_BUTTON_CONTINUE': ['Choose Round는 storydetails.fes로 연결된다. 다음 라운드 자동 시작이 아니라 선택으로 구별했다.'],
 'IDS_B_RESULTS_BUTTON_FINISH': ['INITIALISE_PAYOFF와 battleslydeath.fes로 연결되므로 앱 종료나 메인 메뉴로 즉시 이동한다고 번역하지 않는다.'],
 'IDS_B_RESULTS_SUBTITLE_VIEW_FC': ['원문의 과장된 Glorious와 즐기는 의미를 유지한 후보. 길이와 조롱하는 어조는 화면 및 사람 검토가 필요하다.'],
 'IDS_B_RESULTS_BUTTON_DEL_FC': ['저장된 파이널 컷 삭제 메뉴로 이동한다. 현재 재생 종료나 전체 일괄 삭제와 혼동하지 않는다.'],
 'IDS_B_RESULTS_SUBTITLE_DEL_FC': ['Most의 최상급과 Rubbish의 놀리는 표현을 유지했다. 이 메뉴를 여는 것 자체가 삭제 완료라는 뜻은 아니다.'],
 'IDS_A_RESULTS_TITLE': ['원문 Training과 메뉴 이름 Rehearsal을 각각 훈련과 리허설로 구분한 후보. 용어 승인은 아직 받지 않았다.'],
 'IDS_A_RESULTS_AGAIN_SUB': ['실패 사실과 계속 시도하라는 격려를 모두 유지했다.'],
 'IDS_CHAMP_MODE_SUBTITLE_TEAM': ['조금 좋아한다는 A Little과 대전 모드의 Maybe Like를 합치지 않았다.'],
 'IDS_C_RESULTS_BUTTON_FINISH': ['INITIALISE_PAYOFF와 champslydeath.fes로 연결된다. 게임 앱을 종료하는 선택이 아니다.'],
 'IDS_C_RESULTS_BUTTON_CON_RES': ['원문 Continue와 Next Round를 구별했다. 전체 콜백의 실제 실행은 아직 확인하지 않았다.'],
 'IDS_VARIETY_BUTTON_CONT_WIN': ['varietylevel.fes의 라운드 선택으로 이동한다. 승리 직후의 자동 진행이라는 뜻으로 바꾸지 않았다.'],
}

def sha(data): return hashlib.sha256(data).hexdigest()

def controls(value):
    found = re.findall(r'\\.|<[^>]*>|[%{}\r\n]', value)
    if any(token not in ('<0.7>', '<0.8>') for token in found):
        raise ValueError('Unexpected control in this token-free menu scope')
    return found

def validate_text(source, translated):
    a, b = controls(source), controls(translated)
    if a != b: raise ValueError('Control mismatch')
    if a and not (source.startswith(a[0]) and translated.startswith(a[0])):
        raise ValueError('Scale prefix moved')
    if re.findall(r'\d+', source) != re.findall(r'\d+', translated):
        raise ValueError('Numeric mismatch')
    if source.endswith(' ') != translated.endswith(' '): raise ValueError('Trailing blank changed')
    translated.encode('utf-16le')
    return a

def main():
    if any((ROOT/p).exists() for p in (DRAFT, CONTEXT, DOC)):
        raise FileExistsError('Use new versioned outputs')
    base_path = 'workspace/text/source/global_en_strings.json'
    br = (ROOT/base_path).read_bytes(); base = json.loads(br)
    sr = (ROOT/base['source_path']).read_bytes(); rows = validate_baseline(base, sr)
    by_key = {r['key']: r for r in rows}
    previous = json.loads((ROOT/'workspace/text/reports/draft_worklist_005.json').read_bytes())
    previous_ids = {e['id'] for e in previous['records']}
    if len(WORDING) != 48: raise ValueError('Scope changed')
    if any(by_key[k]['id'] in previous_ids for k in WORDING): raise ValueError('Duplicate draft identity')
    manifest = {m['extracted_path'].replace('\\','/'): m['sha256'] for c in json.loads((ROOT/'work/analysis/jam_containers.json').read_bytes())['containers'] for m in c['members']}
    files, references, screens = {}, {}, []
    for folder in ('global_en', 'front_end_en', 'global_common'):
        for path in sorted((ROOT/'extracted/jam'/folder).glob('*.fes')):
            raw = path.read_bytes(); tags = parse_fes(raw); rel = path.relative_to(ROOT).as_posix()
            relevant = [(t,k,v) for t in tags for k,v in t['attributes'].items() if isinstance(v,str) and v in WORDING]
            if not relevant: continue
            if sha(raw) != manifest[rel]: raise ValueError('Changed source FES')
            files[rel] = sha(raw); screens.append(dict(path=rel,tags=tags))
            for t,k,v in relevant:
                references.setdefault(v,[]).append(dict(path=rel,line=t['line'],tag=t['tag'],attribute=k,attributes=t['attributes'],raw_tag_ascii=t['raw_tag_ascii']))
    entries, contexts = [], []
    for key, text in WORDING.items():
        source = by_key[key]; tokens = validate_text(source['raw_value'],text)
        if not references.get(key): raise ValueError('Missing direct FES context: '+key)
        entry = dict(id=source['id'],draft_text=text)
        if key in QUESTIONS: entry['questions'] = QUESTIONS[key]
        entries.append(entry)
        contexts.append(dict(id=source['id'],wording_id='ui-results-menu-draft-001:'+source['id'],source_record=source,source_line_sha256=sha(bytes.fromhex(source['raw_line_hex'])),protected_controls=tokens,references=references[key],mechanical_status='PASS'))
    draft = dict(schema_version=1,draft_id='ui-results-menu-draft-001',purpose='result_choices_and_championship_mode_with_exact_FES_destinations',source_baseline=base_path,source_baseline_sha256=sha(br),context_package=CONTEXT,state='in_progress_unapproved',selected_for_build=False,distribution_eligible=False,human_approval='not_received',independent_review='pending',candidate_decisions=[dict(decision_id='candidate.results.labels.001',candidate='결과 / 마치기 / 라운드 선택 / 다음 라운드 / 계속',scope='This batch only; source action distinctions retained',state='unapproved_candidate'),dict(decision_id='candidate.results.tone.001',candidate='어서 계속해! / 이제 나가 봐!',scope='Results menu prompt subtitles, not an asserted named speaker',state='unapproved_candidate')],entries=entries)
    dr = (json.dumps(draft,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    context = dict(schema_version=1,draft_path=DRAFT,draft_sha256=sha(dr),source_baseline_sha256=sha(br),source_inf_sha256=sha(sr),files=files,screens=screens,entries=contexts,authored=48,english_or_shared_fes=len(files),references=sum(len(e['references']) for e in contexts),semantic_review='pending',runtime='NOT_RUN',distribution_eligible=False,limits=['FES destination and active flag are static evidence, not executed callback proof.','Unresolved dynamic result labels and missing source IDs remain outside this authored batch.','Terms, tone, width and layout have no human or runtime approval.'])
    cr = (json.dumps(context,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    md = ['# 결과·챔피언십 메뉴 초안001','','새 문구 후보48개입니다. 재도전·라운드 선택·다음 라운드·계속·마치기·메인 메뉴 이동·저장 영상 삭제를 구분했습니다.','',f'영어 또는 공통 FES {len(files)}개, 직접 참조 {context["references"]}개와 연결했습니다. 실행 동작과 실제 화면은 미확인입니다.','']
    for e,c in zip(entries,contexts):
        md += ['## '+c['source_record']['key'],'','- 원문: '+c['source_record']['raw_value'],'- 초안: '+e['draft_text']]+['- 검토: '+q for q in e.get('questions',[])]+['']
    md += ['원본·정식 번역 원장·기존 초안·폰트·ISO003은 변경하지 않았습니다. 사람이 문구를 승인하거나 배포 적격으로 판정하지 않았습니다.','']
    (ROOT/CONTEXT).parent.mkdir()
    for path,data in ((DRAFT,dr),(CONTEXT,cr),(DOC,'\n'.join(md).encode('utf-8'))):
        with (ROOT/path).open('xb') as f: f.write(data)
        if (ROOT/path).read_bytes()!=data: raise ValueError('Final readback differs')
    if (ROOT/base_path).read_bytes()!=br or (ROOT/base['source_path']).read_bytes()!=sr:
        raise ValueError('Source changed while preparing batch')
    print(json.dumps(dict(authored=48,fes=len(files),references=context['references'],draft_sha256=sha(dr),context_sha256=sha(cr)),indent=2))

if __name__ == '__main__': main()
