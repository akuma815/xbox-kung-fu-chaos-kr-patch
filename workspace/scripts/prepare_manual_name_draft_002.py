"""Serialize explicitly chosen new-draft names; preserve every earlier wording."""
import json
import hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CAND='workspace/text/translation/character_manual_candidates_001.json'
REVIEW='work/analysis/character_manual_candidates_001_review.json'
OUT='workspace/text/translation/character_names_draft_002.json'
CONTEXT='workspace/text/reports/character_names_002/context.json'
DOC='docs/character_names_draft_002.md'
CHOICES={
 'PLAYER_LAM':'마스터 쇼-유','IDS_PLAYER_LAM_SHORT':'쇼-유',
 'PLAYER_NINJA':'닌자 푸 히야','IDS_PLAYER_NINJA_SHORT':'닌자',
 'PLAYER_CHOP':'촙 & 스틱스','IDS_PLAYER_CHOP_SHORT':'촙',
 'PLAYER_SPANKY':'캔디 롤','IDS_PLAYER_SPANKY_SHORT':'캔디',
 'PLAYER_LUCY':'루시 캐논','IDS_PLAYER_LUCY_SHORT':'루시',
 'PLAYER_CHIKI':'손오공','IDS_PLAYER_CHIKI_SHORT':'손오공',
 'PLAYER_CAPTAIN':'캡틴 원톤','IDS_PLAYER_CAPTAIN_SHORT':'캡틴',
 'PLAYER_XUITAN':'쉬탄 사우어','IDS_PLAYER_XUITAN_SHORT':'쉬',
 'PLAYER_ANG_WU':'샤오 팅','IDS_PLAYER_ANG_WU_SHORT':'팅',
}
def sha(b):return hashlib.sha256(b).hexdigest()

def main():
    if any((ROOT/p).exists() for p in (OUT,CONTEXT,DOC)):raise FileExistsError('New revision required')
    cr=(ROOT/CAND).read_bytes();cand=json.loads(cr);rr=(ROOT/REVIEW).read_bytes();review=json.loads(rr)
    if review['candidate_sha256']!=sha(cr):raise ValueError('Independent source review identity')
    entries_by_id={e['id']:e for e in cand['entries']}
    if len(CHOICES)!=18 or set(entries_by_id)!={'global_en:'+key for key in CHOICES}:raise ValueError('Scope mismatch')
    br=(ROOT/cand['source_baseline']).read_bytes()
    if sha(br)!=cand['source_baseline_sha256']:raise ValueError('Canonical source changed')
    invpath='work/analysis/remaining_name_context_001.json';ir=(ROOT/invpath).read_bytes();inv={e['id']:e for e in json.loads(ir)['records']}
    entries=[];contexts=[];supersedes=[]
    for key,text in CHOICES.items():
        identity='global_en:'+key;c=entries_by_id[identity];i=inv[identity]
        if text!=c['candidate_text'] or c['source_record']!=i['source_record']:raise ValueError('Explicit choice/source differs')
        if any(ord(x)<32 or x in '\\<>{}%' for x in text):raise ValueError('Unexpected name control')
        text.encode('utf-16le')
        e=dict(id=identity,draft_text=text,derived_from_candidate_wording_id=c['wording_id'],evidence_kind=c['evidence_kind'])
        if c['previous_wording_id']:
            e['supersedes_unapproved_wording_id']=c['previous_wording_id'];supersedes.append(dict(id=identity,prior_wording_id=c['previous_wording_id'],new_wording_id='character-names-draft-002:'+identity,reason='New Korean-manual evidence; individual new-draft choice, no previous text overwritten'))
        if c.get('question'):e['questions']=[c['question']]
        if c.get('note'):e['notes']=[c['note']]
        entries.append(e)
        contexts.append(dict(id=identity,source_record=c['source_record'],source_line_sha256=c['source_line_sha256'],manual_candidate=c['wording_id'],evidence_kind=c['evidence_kind'],manual_printed_pages=c['manual_printed_pages'],fes_references=i['fes_references'],display_reference_count=sum(r['role']!='enum_or_state_selector_not_text_lookup_proof' for r in i['fes_references']),runtime='NOT_RUN'))
    draft=dict(schema_version=1,draft_id='character-names-draft-002',purpose='new_draft_using_verified_Korean_manual_names_with_explicit_inferred_short_forms',source_baseline=cand['source_baseline'],source_baseline_sha256=sha(br),context_package=CONTEXT,state='in_progress_unapproved',human_approval='not_received',independent_review='pending_new_artifact_check',selected_for_build=False,distribution_eligible=False,automatic_old_prose_transform=False,manual_candidate_path=CAND,manual_candidate_sha256=sha(cr),manual_candidate_review_path=REVIEW,manual_candidate_review_sha256=sha(rr),explicit_supersession_for_future_draft_catalog=supersedes,entries=entries)
    dr=(json.dumps(draft,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    context=dict(schema_version=1,draft_path=OUT,draft_sha256=sha(dr),source_inventory=invpath,source_inventory_sha256=sha(ir),manual_evidence='work/analysis/deferred_character_names_001.json',candidate_path=CAND,candidate_sha256=sha(cr),candidate_review_path=REVIEW,candidate_review_sha256=sha(rr),entries=contexts,authored_name_labels=18,prior_labels_explicitly_superseded_for_draft_only=14,previously_deferred_labels_now_proposed=4,inferred_short_form_ids=['global_en:IDS_PLAYER_LAM_SHORT','global_en:IDS_PLAYER_NINJA_SHORT','global_en:IDS_PLAYER_XUITAN_SHORT','global_en:IDS_PLAYER_ANG_WU_SHORT'],human_approval=False,distribution_eligible=False,build_selection_changed=False,limits=['No previous draft/canonical ledger/ISO was changed.','Worklist006 remains a historical240entry snapshot; a new catalog must explicitly resolve these14replacementwordingidentities.','Inferred shortforms are not quoted official short UI names.','All wording/layout/runtime remain unapproved.'])
    data=(json.dumps(context,ensure_ascii=False,indent=2)+'\n').encode('utf-8');(ROOT/CONTEXT).parent.mkdir()
    for path,b in ((OUT,dr),(CONTEXT,data)):
        with (ROOT/path).open('xb') as f:f.write(b)
        if (ROOT/path).read_bytes()!=b:raise ValueError('Final readback mismatch')
    md=['# 한국어 매뉴얼 반영 이름 초안002','','아홉 인물의 전체·짧은 이름18개를 새 초안에 반영했습니다. 기존14개 이름 문구는 덮어쓰지 않고 새 문구와의 대체 관계를 명시했습니다. 예전 보류4개 ID도 새 후보를 갖지만, 쉬 등4개 단축형은 전체 이름에서 대응시킨 추론임을 그대로 표시했습니다.','','사용자의 계속 진행 요청에 따른 개발 초안입니다. 사람의 최종 용어 승인이나 배포 적격으로 올리지 않았고, 기존240개 진행표·원장·ISO003 선택도 변경하지 않았습니다. 새 진행표를 만들 때14개 이전 문구를 명시적으로 대체하고4개 새 ID만 추가해야 합니다.','']
    for e in entries:md+=['- '+e['id'].split(':',1)[1]+': '+e['draft_text']+(' (단축형 추론)' if e['id'] in context['inferred_short_form_ids'] else '')]
    md+=['','근거: [매뉴얼 조사](deferred_character_names_001.md), [개별 대안](character_manual_candidates_001.md). 게임 자산에 대한 일괄 치환은 하지 않았습니다.','']
    with (ROOT/DOC).open('x',encoding='utf-8',newline='\n') as f:f.write('\n'.join(md))
    print(json.dumps(dict(authored=18,supersedes=14,new_ids=4,draft_sha256=sha(dr),context_sha256=sha(data)),indent=2))

if __name__=='__main__':main()
