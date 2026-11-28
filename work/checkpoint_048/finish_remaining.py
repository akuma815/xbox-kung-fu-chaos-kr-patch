from pathlib import Path
import hashlib, json
from datetime import datetime, timezone
P=Path(__file__).resolve().parents[2]
def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def fresh(p,b):
    with p.open('xb') as f: f.write(b)
def jb(v): return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
old={'docs/STATUS.md':'d75ce7ed9b64d6d5c9c6f630e0da53df65a985fae5ce8886cbee6c73953fd0e0','README.md':'004516e8e582289cf128bd9cfceb0f2e76707c60127f99ed80ec7c6d8c2efc3d'}
for r,s in old.items(): assert h(P/r)==s,r
reports=['work/adventure_intro_speech_review_001/REPORT.md','work/adventure_intro_speech_review_001/artifact_hashes.json','work/adventure_intro_consumer_context_002/REPORT.md','work/adventure_intro_consumer_context_002/artifact_hashes.json']
pins={r:h(P/r) for r in reports}
assert pins[reports[0]]=='511366bcb0bd118cecd9de09ec9da15dbdb71247e1960b12136baddcb483fbd9'
status=(P/'docs/STATUS.md').read_text(encoding='utf-8').replace('진행 기록 048','진행 기록 049',1)
before='모험 장면의 두 intro 멤버는 현재 문맥·소비 경로와 원음 전사를 조사 중이며 완료를 주장하지 않습니다. 새 결과는 work/adventure_intro_speech_review_001에 별도로 기록합니다.'
after='모험 장면의 두 intro 멤버(_10/_11)는 각 1회 원음 전사를 완료했습니다. 정적 선택기는 (2,1) 행에서 하나씩 교대 선택하므로 두 문장을 연속 자막으로 엮지 않습니다. 기계 가설은 유령 무덤/금반지 안내와 미로에 갇힌 쥐 비유이며, 정확한 말·영어 원문·한국어 번역·자막 시간은 채택하지 않았습니다. 원음과 추론 증거는 work/adventure_intro_speech_review_001에 있습니다. 후속 문맥 조사는 work/adventure_intro_consumer_context_002에 보존했습니다. 생성자의 조건부 state 1과 공통 업데이트의 소비, 요청 후 state 2로 바뀌는 경로를 확인했으나 실제 장면 초기화와 재방문 시 카운터 상태는 보고서의 한계대로 남깁니다. 화면·소리 재생·HDD·게임 실행은 하지 않았습니다.'
assert status.count(before)==1
status=status.replace(before,after)
status += '\n## 이번 작업 종료 지점\n\nISO015 제작·독립 정적 검사, 재생 경로 준비, attract_en 분류와 모험 intro 두 음성의 전사/문맥 조사를 마쳤습니다. 현재 작업을 계속 실행 중이라고 표시하지 않습니다. 다음 핵심 판별은 별도 허가 후 ISO015 실제 재생이며, 원문이 불확실한 추가 음성은 정확한 클립 검토가 필요합니다. 반복 ASR로 확정하지 않고 원래 자막 표시 기능이 없는 장면의 구현·검증도 별도 진행해야 합니다. 전체 한글화 완료를 뜻하지 않습니다. 현재 후속 기록은 docs/post_iso015_work_001.json입니다.\n'
readme=(P/'README.md').read_text(encoding='utf-8').replace('[진행 기록048](docs/progress_checkpoint_048.md)','[진행 기록049](docs/progress_checkpoint_049.md)',1)
data={'schema_version':1,'created_utc':datetime.now(timezone.utc).isoformat(),'baseline':'docs/development_selection_015.json','baseline_sha256':h(P/'docs/development_selection_015.json'),'finished':['ISO015 source-first build and independent static audit','Exact version2 approval record and native video relocation','Finite15-WMV reconciliation and attract_en classification','Two adventure intro one-pass hypotheses and bounded consumer context'],'currently_running':[],'runtime':'NOT_RUN','next':['Obtain fresh permission for isolated local ISO015 playback; ordinary Ninja Challenge entry and natural completion/skip/reentry','Review uncertain audio clips or authoritative script without repeat ASR','Separately establish in-engine caption implementation and remaining localization scope'],'evidence_pins':pins,'release_eligible':False}
outputs=['docs/STATUS_before_049.md','docs/README_before_049.md','docs/progress_checkpoint_049.md','docs/post_iso015_work_001.json','docs/progress_checkpoint_049_pins.json']
for r in outputs: assert not (P/r).exists(),r
fresh(P/outputs[0],(P/'docs/STATUS.md').read_bytes());fresh(P/outputs[1],(P/'README.md').read_bytes())
fresh(P/outputs[2],status.encode('utf-8'));fresh(P/outputs[3],jb(data))
assert all(h(P/r)==s for r,s in old.items())
(P/'docs/STATUS.md').write_bytes(status.encode('utf-8'));(P/'README.md').write_bytes(readme.encode('utf-8'))
assert all(h(P/r)==s for r,s in pins.items())
result={'prior':old,'outputs':{r:h(P/r) for r in ['docs/STATUS.md','README.md']+outputs[:-1]},'evidence_pins':pins,'runtime':'NOT_RUN'}
fresh(P/outputs[4],jb(result));print(json.dumps(result,ensure_ascii=False,indent=2))
