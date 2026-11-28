"""Individual preflight wording corrections, retaining the first authored version."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
src=ROOT/'workspace/text/translation/miniseries_candi_lucy_monkey_instructions_authored_001.json'
dst=ROOT/'workspace/text/translation/miniseries_candi_lucy_monkey_instructions_authored_002.json'
raw=src.read_bytes();d=json.loads(raw);by={a['group']:a for a in d['groups']}
prior={g:by[g]['instruction']for g in ['LUCY_2','LUCY_3','CHIKI_1']}
by['LUCY_2']['instruction']='이런! 에볼라를 옮기는 원숭이들이 탈출했다!\\n놈들이 네게 입을 맞추면 즉사한다!\\n그런데 캔디는 원숭이들이 귀엽다며\\n해칠 생각이 없다!\\n\\n너와 캔디는 한 팀이며\\n목숨은 10개다!\\n원숭이 팀의 목숨도 10개다!\\n입맞춤을 피하고 캔디를 지켜라!'
by['LUCY_3']['instruction']='몰래 철창 댄스를 연습하던 중,\\n마법사가 불청객으로 끼어들어\\n무적의 연기 유령 둘을 불러낸다!!\\n\\n연기 유령은 피하고 마법사를 물리쳐라!\\n너와 마법사의 목숨은 각각 1개다!\\n스핀 어택 \\s로 유령들이 다가오지 못하게 해라!\\n'
by['CHIKI_1']['instruction']='인간 고고학자로 변장한 너는\\n새로 발견된 고대 무덤에 잠입한다!\\n들키기 전에 금을 모두 훔쳐라!\\n어쨌든 넌 제대로 된 직장을\\n수천 년째 다니지도 않잖는가!\\n\\n30초가 되기 전에 금을 모두 훔쳐라!\\n원한다면 방향 패드를 써도 된다!'
d['authored_revision']={'prior_path':src.relative_to(ROOT).as_posix(),'prior_sha256':hashlib.sha256(raw).hexdigest(),'prior_instructions':prior,'changed_instruction_groups':list(prior),'all_nine_lock_texts_unchanged':True,'reason':'Clarify kissing agent, retain original Arabic1, and avoid implying an impossibly long continuous employment requirement. Individually authored full instructions.'}
b=(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
if dst.exists():raise FileExistsError(dst)
assert src.read_bytes()==raw
with dst.open('xb')as f:f.write(b)
assert dst.read_bytes()==b
print(dst.relative_to(ROOT).as_posix(),hashlib.sha256(b).hexdigest())
