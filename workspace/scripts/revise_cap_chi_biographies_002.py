"""Two individual semantic corrections; preserve all previous revisions."""
import copy
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CHANGES={
 'cap':dict(sha='d8c37260f8e3c530b51773474fe25a368458c8151230ec729cb1421d1f15bd8a',key='film_history_value',
 text='캡틴 원톤이 지금까지 출연한 유일한 장편영화는 스페인의 눈 덮인 산에서 촬영한 액션 영화 "캡틴 원톤 대 랑고스타 옴브레"다. 그는 본인 역으로 주연을 맡았다. 영화 속 원톤은 경쟁자를 무찌르지 못하면 영원토록 가차 없이 꼬집혀야 한다. TV에서는 "유포리아 엠포리엄 밤비노 아워"에 특별 손님으로, 인기 실화 범죄 프로그램 "모티포"에 "시체" 역으로 출연했다. 캡틴 원톤은 TV 광고에서도 자주 보이는 인기 얼굴이다. "때에도 정의의 심판을!"이라는 문구의 모스타 코스타 울트라 세제 광고에서 대표 홍보 모델로도 활동한다.',
 rationale='독립 검토의 as himself를 본인 역으로 명확히 했고, rival에 없던 숙적의 오랜 원한 뉘앙스를 제거했다. spokesman의 대표 홍보 역할을 보완했다.',
 questions=['상대 이름 Langosta-Hombre와 TV·제품명은 미승인 음역이다. 꼬집기 농담의 상대 정체를 집게 괴물 등으로 단정하지 않았다.','대표 홍보 모델은 광고 맥락의 spokesman 후보다. 회사의 법적 대변인이나 소유자로 해석하지 않는다.','때에도 정의의 심판을!은 광고 말장난의 의역 후보다. 제목·제품명·문체는 여전히 사람 검토가 필요하다.']),
 'chi':dict(sha='8f555e7acaf87568104c0abadf50178c24f7e9cd3e483aa686c57bd72425ede3',key='life_history_value',
 text='아득히 먼 옛날, 산신은 동물 왕국의 모든 생물을 성대한 잔치에 초대했다. 하지만 동물 11마리와 손오공만 나타났다. 산신은 참석한 동물들에게 상으로 각자의 이름을 딴 해를 하나씩 주었다. 손오공은 술에 취해 산신이 가장 아끼는 식탁보에 오줌을 쌌다. 격분한 산신은 손오공을 불사신으로 만들어, 손오공이 저지른 일을 "반성할 시간을 아주 넉넉히" 주었다.',
 rationale='독립 검토에서 지적된 반성 주체의 지시 대상 혼동을 피하도록 자신이 대신 손오공이로 명시했다.',
 questions=['산신은 이름 없는 Mountain God이며 옥황상제나 부처로 바꾸지 않았다. 11마리와 손오공의 합계는12다.','불사는 잔치 참석의 상이 아니라 손오공의 음주 후 소변 행위에 대한 벌이다.','An infinity ago를 아득히 먼 옛날로 자연화한 후보다. 기존 신화의 사건이나 정확한 연대는 추가하지 않았다.'])
}
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 outputs=[];oldbytes={};summaries=[]
 for code,c in CHANGES.items():
  path=f'workspace/text/translation/bio_{code}_draft_001.json';raw=(ROOT/path).read_bytes();oldbytes[path]=raw
  if sha(raw)!=c['sha']:raise ValueError('Previous draft changed')
  old=json.loads(raw);new=copy.deepcopy(old)
  new['draft_id']=f'bio-{code}-draft-002';new['previous_draft']=path;new['previous_draft_sha256']=c['sha']
  new['previous_authored_input']={k:new.pop(k) for k in ('authored_input','authored_input_sha256')}
  new['revision_source']='workspace/scripts/revise_cap_chi_biographies_002.py'
  new['revision_source_sha256']=sha(Path(__file__).read_bytes())
  new['revision_rationale']=c['rationale'];new['independent_review']='pending_for_revision_002'
  changed=0
  for e in new['entries']:
   key=e['context_unit_id'].split('/')[-1];e['supersedes_wording_id']=e['wording_id'];e['wording_id']=f'bio-{code}-draft-002:'+key
   if key==c['key']:
    e['draft_prose']=c['text'];e['questions']=c['questions'];changed+=1
  if changed!=1:raise ValueError('Individual change scope mismatch')
  for a,b in zip(old['entries'],new['entries']):
   if a['original_row_ids']!=b['original_row_ids'] or a['source_raw_sha256']!=b['source_raw_sha256']:raise ValueError('Source changed')
   if a['context_unit_id'].split('/')[-1]!=c['key'] and a['draft_prose']!=b['draft_prose']:raise ValueError('Unplanned prose change')
  data=(json.dumps(new,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
  md=[f'# {new["entries"][0]["draft_prose"]} 소개문 초안002','',c['rationale'],'','001은 그대로 보존했습니다. 한 의미 단위만 수정했으며 줄 배치·폰트·게임 삽입·사람 승인·실행 검증은 별도입니다.','']
  for e in new['entries']:md+=['## '+e['context_unit_id'].split('/')[-1],'',e['draft_prose'],'']+['- 검토: '+q for q in e['questions']]+['']
  outputs +=[(f'workspace/text/translation/bio_{code}_draft_002.json',data),(f'docs/bio_{code}_draft_002.md','\n'.join(md).encode('utf-8'))]
  summaries.append(dict(code=code,changed_units=1,units=len(new['entries']),sha256=sha(data)))
 if any((ROOT/p).exists() for p,_ in outputs):raise FileExistsError('Use new versioned output')
 for p,b in outputs:
  with (ROOT/p).open('xb') as f:f.write(b)
  if (ROOT/p).read_bytes()!=b:raise ValueError('Final readback')
 if any((ROOT/p).read_bytes()!=b for p,b in oldbytes.items()):raise ValueError('Old inputs changed')
 print(json.dumps(summaries,indent=2))
if __name__=='__main__':main()
