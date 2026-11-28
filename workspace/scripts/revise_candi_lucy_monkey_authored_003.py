"""Two independent-review-driven individual wording corrections."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
src=ROOT/'workspace/text/translation/miniseries_candi_lucy_monkey_instructions_authored_002.json'
dst=ROOT/'workspace/text/translation/miniseries_candi_lucy_monkey_instructions_authored_003.json'
raw=src.read_bytes();d=json.loads(raw);by={a['group']:a for a in d['groups']}
prior={g:by[g]['instruction']for g in ['LUCY_1','CHIKI_2']}
by['LUCY_1']['instruction']='사방치기에서 너에게 진 닌자는\\n잔뜩 토라져서 방금 만든 놀이로\\n다시 겨뤄 보자고 한다!\\n이름하여 대포 닌자들을 피하고\\n나를 물리치면 승리하는 놀이!\\n\\n대포 닌자들을 피해라!\\n닌자를 물리치면 승리한다!\\n목숨은 3개다!'
by['CHIKI_2']['instruction']='축구 팬 무리가 몰려와 맥주를 내놓으라 한다!\\n뭘 쳐다보느냐며 시비가 붙고\\n아수라장이 된다!\\n\\n이 분 안에 훌리건들을 물리치고\\n별 5개를 받아라!\\n조심해라! 놈들은 한꺼번에 덤빈다!\\n스핀 어택 \\s로 흩어 놓고 각개격파해라!'
by['CHIKI_2']['notes']=[
 '축구 팬들의 맥주 요구와 시선 시비가 난투로 번지는 장면이다. 축구 경기를 치르거나 팀을 이끄는 내용으로 바꾸지 않았다.',
 '원문 two minutes와 별5개, 모두 동시에 공격한다는 위험과 스핀 어택으로 분리한다는 대응을 보존했다. FR의 lead team 뉘앙스를 가져오지 않았다.',
 '독립 검토에 따라 분 단위 시간의 수사는 이 분으로 바로잡았다. 원문처럼 수량을 글자로 표기하고 새 아라비아 숫자를 넣지 않았다. 실제 시간 제한 적용은 미검증이다.'
]
d['authored_revision_003']={'prior_path':src.relative_to(ROOT).as_posix(),'prior_sha256':hashlib.sha256(raw).hexdigest(),'prior_instructions':prior,'changed_instruction_groups':list(prior),'all_nine_lock_texts_unchanged':True,'reason':'Independent review corrected hopscotch case construction and Korean duration numeral form. Seven other full instructions unchanged.'}
b=(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
if dst.exists():raise FileExistsError(dst)
assert src.read_bytes()==raw
with dst.open('xb')as f:f.write(b)
assert dst.read_bytes()==b
print(dst.relative_to(ROOT).as_posix(),hashlib.sha256(b).hexdigest())
