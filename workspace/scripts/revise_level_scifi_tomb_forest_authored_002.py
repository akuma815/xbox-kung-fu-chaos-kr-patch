"""One explicitly authored instruction clarifies the damage action, not a batch rule."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
src=ROOT/'workspace/text/translation/level_scifi_tomb_forest_instructions_authored_001.json'
dst=ROOT/'workspace/text/translation/level_scifi_tomb_forest_instructions_authored_002.json'
raw=src.read_bytes();d=json.loads(raw);r=next(e for e in d['entries']if e['id']=='global_en:IDS_INSTRUCT_NC_ADVENTURE_MF');prior=r['draft_text']
r['draft_text']='유령 들린 무덤에서 마법의 등불을 따라가라!\\n치명적인 안개에 가까이 가지 마라!\\n튀어나오는 가시와 무적의 흡혈귀를 피해라!\\n\\n이 스테이지의 통과 조건:\\n별 3개 이상을 받고 마스터 쇼-유를 물리쳐라!\\n\\n힌트: 조롱 \\t을 활용하고 필살기 \\x로\\n보스에게 더 큰 피해를 줘라!'
r['notes']=['보스는 마스터 쇼-유이며 별3개이상도 필요하다. t조롱과x필살기는 각 원문 행동 토큰이고 물리 버튼에 고정하지 않았다.','조롱 자체가 직접 피해를 준다는 오독을 피하도록 개별 문장을 명확히 했다. 두 행동을 활용하라는 원문을 보존하며 별도의 실행 결과나 강제 순서를 주장하지 않는다.']
d['authored_revision']={'prior_path':src.relative_to(ROOT).as_posix(),'prior_sha256':hashlib.sha256(raw).hexdigest(),'changed_id':r['id'],'prior_text':prior,'unchanged_other_entries':14,'reason':'Individual clarity revision separates the damage-dealing Super Attack from taunt utilization.'}
b=(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
if dst.exists():raise FileExistsError(dst)
assert src.read_bytes()==raw
with dst.open('xb')as f:f.write(b)
assert dst.read_bytes()==b
print(dst.relative_to(ROOT).as_posix(),hashlib.sha256(b).hexdigest())
