"""Two explicit per-unit semantic clarifications; all previous artifacts preserved."""
import copy
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CHANGES={
 'global_en:IDS_VARIETY_CHOP_TITLE_2':('형제와 함께 무덤 탐험\\n(보통)','형제와 함께 탐험한다는 뜻을 명시해 형제가 묻힌 무덤이라는 오해를 줄였다. 탐험을 덧붙인 제목 의역과 문체는 여전히 미승인이다.'),
 'global_en:IDS_VARIETY_CAPTAIN_DESC_3':('유령조차 네 엉덩이 앞에선 안전하지 않다','안전하지 않다는 원문을 회피가 불가능하다는 보장으로 강화하지 않도록 고쳤다. 엉덩이 공격의 농담은 유지한다.')
}
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 dp='workspace/text/translation/miniseries_titles_draft_001.json';cp='workspace/text/reports/miniseries_titles_001/context.json';rp='work/analysis/miniseries_titles_review_001.json'
 db=(ROOT/dp).read_bytes();cb=(ROOT/cp).read_bytes();rb=(ROOT/rp).read_bytes()
 if sha(db)!='2009e88abb874082dec4481db27f0ffd8bb1b5e977f10641ceb04007e16ca12b'or sha(cb)!='285c06fdca30df0a8ed6e489727b2b10905c728a9f00d9d2f970e83053b1c866'or sha(rb)!='2116e74922f7991b513c0f3885ac8179055e5b1c6fb04ec1ce5c9eb05a7673a8':raise ValueError('Pinned input changed')
 old=json.loads(db);d=copy.deepcopy(old);ctx=copy.deepcopy(json.loads(cb));changed=[]
 d['draft_id']='miniseries-titles-draft-002';d['context_package']='workspace/text/reports/miniseries_titles_002/context.json';d['previous_draft']=dp;d['previous_draft_sha256']=sha(db);d['prior_independent_review']=rp;d['prior_independent_review_sha256']=sha(rb);d['independent_review']='pending_revision_002';d['explicit_supersession_for_future_draft_catalog']=[]
 for e in d['entries']:
  id=e['id'];prior=old['draft_id']+':'+id;now=d['draft_id']+':'+id
  e['supersedes_unapproved_wording_id']=prior
  d['explicit_supersession_for_future_draft_catalog'].append(dict(id=id,prior_wording_id=prior,new_wording_id=now))
  if id in CHANGES:e['draft_text']=CHANGES[id][0];changed.append(id)
 if set(changed)!=set(CHANGES):raise ValueError('Changed scope')
 for a,b in zip(old['entries'],d['entries']):
  if a['id']not in CHANGES and a['draft_text']!=b['draft_text']:raise ValueError('Unplanned change')
 from preflight_draft_text_001 import validate
 for e in ctx['entries']:
  e['supersedes_wording_id']=e['wording_id'];e['wording_id']=d['draft_id']+':'+e['id']
  if e['id']in CHANGES:e['semantic_note']=CHANGES[e['id']][1]
  target=next(t['draft_text']for t in d['entries']if t['id']==e['id'])
  validate(e['source_record']['raw_value'],target)
 newdp='workspace/text/translation/miniseries_titles_draft_002.json';data=(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
 ctx.update(draft_path=newdp,draft_sha256=sha(data),previous_context=cp,previous_context_sha256=sha(cb),revision_source='workspace/scripts/revise_miniseries_titles_002.py',revision_source_sha256=sha(Path(__file__).read_bytes()),changed_wording_ids=changed,unchanged_wording_count=52)
 cdata=(json.dumps(ctx,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
 md=['# 미니 시리즈 제목·소개문 초안002','','54개 중2개 의미 단위를 개별 수정했습니다. 이전001과 검토 보고서는 그대로 보존했습니다. 나머지52개 문구는 동일하며54개 이전 문구 연결을 명시했습니다.','']
 for id,(text,note)in CHANGES.items():md+=['## '+id,'',text,'','- '+note,'']
 md+=['원문·제어문자·기존 빌드 선택은 그대로입니다. 이 수정은 사람 승인·배치 승인·실행 검증·배포 적격을 부여하지 않습니다. 전체54개는 새 JSON에 있으며 기존318개와 겹치지 않습니다.','']
 out=[(newdp,data),('workspace/text/reports/miniseries_titles_002/context.json',cdata),('docs/miniseries_titles_draft_002.md','\n'.join(md).encode('utf-8'))]
 if any((ROOT/p).exists()for p,_ in out):raise FileExistsError('Use new version')
 for p,b in out:
  (ROOT/p).parent.mkdir(parents=True,exist_ok=True)
  with(ROOT/p).open('xb')as f:f.write(b)
  if(ROOT/p).read_bytes()!=b:raise ValueError('Readback')
 if (ROOT/dp).read_bytes()!=db or(ROOT/cp).read_bytes()!=cb or(ROOT/rp).read_bytes()!=rb:raise ValueError('Prior inputs changed')
 print(json.dumps(dict(entries=54,changed=2,unchanged=52,draft_sha256=sha(data),context_sha256=sha(cdata)),indent=2))
if __name__=='__main__':main()
