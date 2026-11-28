"""One explicit full instruction removes an unproved defeat prerequisite."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
src=ROOT/'workspace/text/translation/level_kungfu_studio_survival_instructions_authored_001.json';dst=ROOT/'workspace/text/translation/level_kungfu_studio_survival_instructions_authored_002.json'
raw=src.read_bytes();d=json.loads(raw);r=next(e for e in d['entries']if e['id']=='global_en:IDS_INSTRUCT_NC_WAREHOUSE_MF');prior=r['draft_text']
r['draft_text']='너를 질투하는 동료 배우들이 너를 제치고\\n주연 자리를 빼앗으려 한다!\\n모든 실력을 발휘해 한 번에 둘씩 상대해라!\\n\\n이 스테이지의 통과 조건:\\n별 4개 이상을 받아라!\\n\\n힌트: 별 5개 평가를 원한다면\\n동료 배우에게 필살기를 써서 두 배 점수를 받아라!\\n'
r['notes']=['통과4개이상과 최고평가5개를 구별한다. 동료 배우에게 필살기를 써서 두 배 점수를 받으라는 힌트와 마지막 빈 구간을 보존했다.','독립 검토에 따라 원문에 명시되지 않은 격퇴라는 조건을 추가하지 않았다. FOREST의 명시적인 defeating 조건과 같은 점수 처리인지는 여기서 단정하지 않는다.','이 원문은4개 통과이며 후속 최종 장면 해제5개와 동일 조건이라고 주장하지 않는다.']
d['authored_revision']={'prior_path':src.relative_to(ROOT).as_posix(),'prior_sha256':hashlib.sha256(raw).hexdigest(),'changed_id':r['id'],'prior_text':prior,'unchanged_other_entries':11,'reason':'Independent review identified a narrowing from using Super Attacks against co-stars to defeating them; this full individual revision retains the original wider condition.'}
b=(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
if dst.exists():raise FileExistsError(dst)
assert src.read_bytes()==raw
with dst.open('xb')as f:f.write(b)
assert dst.read_bytes()==b
print(dst.relative_to(ROOT).as_posix(),hashlib.sha256(b).hexdigest())
