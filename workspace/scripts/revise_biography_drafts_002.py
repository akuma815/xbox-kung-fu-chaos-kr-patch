"""Three individually authored revisions after review; no bulk prose rule."""
import json
import hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OLD_HASHES={'shao':'5e0aec5cda65f92ff9f338e7a174eb856ecd7be753cebb0c86b4e9350dea3709','candi':'892d4dcdd721cc24e993bdfb68465ad5f7220cf510d645edf7b4f08bb8a1ce79'}
CANDI_FILM='캔디는 불과 다섯 살 때 "꼬마 태미와 마법의 버섯"에 주연으로 출연하며 배우 생활을 시작했다. 이 영화에서 태미(캔디)는 동네 히피의 정원에 우연히 발을 들인다. 최신 장편영화 "여대생 사교클럽 도살장"에서는 귀신 들린 티셔츠를 입은 룸메이트들이 귀신에 들린다. 이 티셔츠에는 언제나 축축함을 유지하는 영문 모를 힘이 있다. 이 작품은 제작 과정이 난항을 겪었고, 끝내 개봉되지 않았다. 캔디는 여러 편의 운동 및 자기계발 비디오에서도 주연을 맡았다. 그중에는 큰 성공을 거둔 "성질머리 피트니스: 분노 조절과 탄탄한 복근"도 있다.'
def sha(b):return hashlib.sha256(b).hexdigest()

def main():
    plans=[];summaries=[]
    consumer='work/analysis/character_bio_consumer_001.json';consumer_raw=(ROOT/consumer).read_bytes()
    for actor in ('shao','candi'):
        oldpath=f'workspace/text/translation/bio_{actor}_draft_001.json';oldraw=(ROOT/oldpath).read_bytes()
        if sha(oldraw)!=OLD_HASHES[actor]:raise ValueError('Prior draft changed')
        old=json.loads(oldraw);draft=json.loads(oldraw)
        rp=f'work/analysis/bio_{actor}_review_001.json';review_raw=(ROOT/rp).read_bytes();json.loads(review_raw)
        changes=[]
        for e in draft['entries']:
            key=e['context_unit_id'].split('/')[-1];before=e['draft_prose']
            e['previous_wording_id']=e['wording_id'];e['wording_id']=f'bio-{actor}-draft-002:'+key
            if key=='film_history_label':
                e['draft_prose']='영화 경력:'
                e['questions']=['원문 Film History에 맞춰 직무를 새로 단정하지 않는 넓은 라벨을 택했다. 영화와 비디오를 함께 다루는 제목으로서 자연스러움은 사람 검토 대상이다.']
                reason='Remove unsupported acting/production duties and avoid excluding video appearances.'
            elif actor=='candi' and key=='film_history_value':
                e['draft_prose']=CANDI_FILM
                e['questions'].append('001 검토 후 티셔츠의 빙의 사건과 축축한 힘을 두 문장으로 구분하고, 마지막 starred를 주연으로 명시했다.')
                reason='Preserve final starred as a starring role and split the dense T-shirt description without changing events.'
            else:continue
            changes.append(dict(context_unit_id=e['context_unit_id'],previous_wording_id=e['previous_wording_id'],current_wording_id=e['wording_id'],before=before,after=e['draft_prose'],reason=reason,decision='individual_author_revision_not_rule_based_bulk_transformation'))
        if len(changes)!=(1 if actor=='shao' else 2):raise ValueError('Unexpected revision scope')
        for a,b in zip(old['entries'],draft['entries']):
            if a['original_row_ids']!=b['original_row_ids'] or a['source_raw_sha256']!=b['source_raw_sha256']:raise ValueError('Protected context changed')
        draft.update(draft_id=f'bio-{actor}-draft-002',previous_draft_path=oldpath,previous_draft_sha256=sha(oldraw),independent_previous_review=rp,independent_previous_review_sha256=sha(review_raw),individual_revisions=changes,consumer_evidence=consumer,consumer_evidence_sha256=sha(consumer_raw),independent_review='pending_targeted_revision_check')
        data=(json.dumps(draft,ensure_ascii=False,indent=2)+'\n').encode('utf-8');path=f'workspace/text/translation/bio_{actor}_draft_002.json';doc=f'docs/bio_{actor}_draft_002.md'
        md=['# '+('샤오 팅' if actor=='shao' else '캔디 롤')+' 소개문 초안002','','001의 독립 검토를 반영한 개별 수정본입니다. 원래 파일은 보존했습니다. 두 소개문의 Film History 라벨은 영화 경력으로 바꿨고, 캔디 문단은 주연 역할을 명시하고 긴 티셔츠 설명을 나눴습니다.','']
        for e in draft['entries']:md+=['## '+e['context_unit_id'].split('/')[-1],'',e['draft_prose'],'']
        md+=['논리 문단은 게임의 물리 행이 아닙니다. FONT_SIMPLE·행79 UTF16+NUL·512행·폭425픽셀·자동 줄바꿈 없음이라는 소비 계약은 별도 분석으로 확인했지만, 이 문구의 실제 줄 배치나 글꼴 공급을 검증한 것은 아닙니다. 사람 승인·빌드 선택·배포 적격·런타임은 모두 미확인입니다.','']
        plans.extend([(path,data),(doc,'\n'.join(md).encode('utf-8'))]);summaries.append(dict(actor=actor,changed_units=len(changes),unchanged_units=13-len(changes),draft_sha256=sha(data)))
    if any((ROOT/path).exists() for path,_ in plans):raise FileExistsError('Use new revision')
    for path,data in plans:
        with (ROOT/path).open('xb') as f:f.write(data)
        if (ROOT/path).read_bytes()!=data:raise ValueError('Final readback')
    for actor,h in OLD_HASHES.items():
        if sha((ROOT/f'workspace/text/translation/bio_{actor}_draft_001.json').read_bytes())!=h:raise ValueError('Historical draft changed')
    print(json.dumps(summaries,indent=2))

if __name__=='__main__':main()
