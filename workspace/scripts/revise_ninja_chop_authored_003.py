"""Explicit full instructions retain source numeric order for the serializer."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
src=ROOT/'workspace/text/translation/miniseries_ninja_chop_instructions_authored_002.json'
dst=ROOT/'workspace/text/translation/miniseries_ninja_chop_instructions_authored_003.json'
raw=src.read_bytes();d=json.loads(raw);by={a['group']:a for a in d['groups']}
prior={g:by[g]['instruction']for g in ['NINJA_1','CHOP_1']}
by['NINJA_1']['instruction']='너는 가끔 밤이면 끔찍한 악몽을 꾼다!\\n이번엔 그림자 무리가 너를 덮친다!\\n두려움을 이겨 내고 그림자들을 물리쳐야만\\n잠에서 깨어날 수 있다! 실패하면\\n영영 깨어나지 못할지도 모른다!\\n\\n한 대만 맞혀도 그림자를 떨어뜨릴 수 있다!\\n별 5개를 90초 안에 받아라!\\n목숨은 5개다!'
by['CHOP_1']['instruction']='새로 발견된 옛 기록 영상이\\n로즈웰 UFO 추락 사건의 수수께끼를 풀어 준다!\\n추락 현장에 나타난 정체불명의 남자는\\n민망한 신체 검사를 당한 뒤 격분해서\\n외계인 5명을 쫓아다닌다!\\n\\n외계인 5명을 모두 60초 안에 \\g로 잡아라!\\n그리고 바구니 안으로 던져 넣어라!\\n옛 기록 영상은 아주 빠르게 재생된다!'
d['authored_revision_003']={'prior_path':src.relative_to(ROOT).as_posix(),'prior_sha256':hashlib.sha256(raw).hexdigest(),'changed_instruction_groups':['NINJA_1','CHOP_1'],'prior_instructions':prior,'all_lock_texts_unchanged':True,'reason':'Keep original Arabic number order without changing each number role, quantity or timer. Full individual candidate instructions, no prose transformation rule.'}
b=(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
if dst.exists():raise FileExistsError(dst)
assert src.read_bytes()==raw
with dst.open('xb')as f:f.write(b)
assert dst.read_bytes()==b
print(dst.relative_to(ROOT).as_posix(),hashlib.sha256(b).hexdigest())
