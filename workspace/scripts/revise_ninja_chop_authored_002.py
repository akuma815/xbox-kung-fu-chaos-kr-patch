"""Two individually authored context corrections; no rule-based prose rewrite."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
src=ROOT/'workspace/text/translation/miniseries_ninja_chop_instructions_authored_001.json'
dst=ROOT/'workspace/text/translation/miniseries_ninja_chop_instructions_authored_002.json'
raw=src.read_bytes(); d=json.loads(raw)
by={a['group']:a for a in d['groups']}
old=by['CHOP_2']['instruction']
by['CHOP_2']['instruction']='피를 반쯤 나눈 형제가 버려진 무덤을\\n발견했다며 연락해 왔다! 함께 찾아가 보니\\n안에는 도굴꾼 둘이 있다!\\n혼쭐을 내 주고 금을 되찾아라!\\n\\n무덤 안 연기로 체력 막대가 계속 가득 찬다!\\n무덤이 봉인되기까지 남은 시간은 3분이다!\\n누가 들을지 모르니 조롱할 수 없다!\\n입 함정이나 항아리로 적을 8번 쓰러뜨려라!'
by['CHOP_2']['notes']=[
 'half-brother는 부모 한쪽만 같다는 뜻이다. 피를 반쯤 나눈 형제는 의역 후보이며 친형/동생,어머니/아버지 어느 쪽인지 확정하지 않았다.',
 '무덤은 형제의 무덤이 아니라 함께 탐험하는 버려진 무덤이다. 도굴꾼 둘과 되찾을 금을 보존했다.',
 '독립 검토에 따라 fumes의 물리적 연무와 keep full의 지속 효과를 새 문장에서 명시했다. mouth traps는 입 함정으로 옮기되 입 모양이라는 검증되지 않은 시각 설명을 제거했다.',
 '3분 제한,소리가 들킬 수 있어 조롱 불가,입 함정이나 항아리로8번 쓰러뜨리는 조건을 보존했다. 각각8번이라고 추가하지 않았다.',
 '원문3분과 스크립트135초의 차이는 실제 유효 타이머 미검증으로 유지하며 한국어에서 임의로 정정하지 않는다.'
]
by['CHOP_3']['notes'].append('서술문 Xui는 공식 전체 이름 쉬탄 사우어의 첫 구성요소인 쉬탄을 사용한 범위 한정 후보이다. 짧은 UI 이름 Xui의 미승인 쉬 후보와 동일한 표기를 채택했다고 주장하지 않으며 기존 이름 초안은 변경하지 않는다.')
by['CHOP_1']['notes'].append('영문60초와 연결 스크립트95초의 차이를 보존했다. 원문 숫자를 임의로 수정하지 않았으며 유효 타이머는 미검증이다.')
d['authored_revision']={'prior_path':src.relative_to(ROOT).as_posix(),'prior_sha256':hashlib.sha256(raw).hexdigest(),'changed_instruction_groups':['CHOP_2'],'unchanged_instruction_groups':['NINJA_1','NINJA_2','NINJA_3','CHOP_1','CHOP_3'],'all_six_lock_texts_unchanged':True,'prior_chop2_instruction':old,'reason':'Independent semantic review: continuous full energy, physical fumes, unproved mouth shape. Supplemental notes clarify prose-name scope and source timing discrepancy.'}
b=(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
if dst.exists():raise FileExistsError(dst)
assert src.read_bytes()==raw
with dst.open('xb') as f:f.write(b)
assert dst.read_bytes()==b
print(dst.relative_to(ROOT).as_posix(),hashlib.sha256(b).hexdigest())
