"""318 current proposals, in-memory serialization only. No game file output."""
import hashlib
import json
from pathlib import Path
from prepare_translation_context import validate_baseline
from preflight_draft_text_001 import scan,validate,recompose,verify_parse
ROOT=Path(__file__).resolve().parents[2]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 out='qa/logs/draft_text_preflight_002.json';doc='docs/draft_text_preflight_002.md'
 if (ROOT/out).exists() or (ROOT/doc).exists():raise FileExistsError('Use new version')
 inputs={}
 def read(p):
  b=(ROOT/p).read_bytes();inputs[p]=sha(b);return b
 bp='workspace/text/source/global_en_strings.json';br=read(bp);base=json.loads(br);sp=base['source_path'];sr=read(sp);rows=validate_baseline(base,sr);source={r['id']:r for r in rows}
 if sha(br)!='96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149':raise ValueError('Source changed')
 ledger=read('workspace/text/translation/ko_strings.json')
 if sha(ledger)!='d6086bbbfb8faa237c444ddcff95614c8f287e06523537d1f231b1f1e7045c24':raise ValueError('Canonical ledger changed')
 old=json.loads(read('workspace/text/reports/draft_worklist_007.json'));loaded={};proposals={};bindings=[]
 for r in old['records']:
  path=r['draft_path']
  if path not in loaded:
   b=read(path)
   if sha(b)!=r['draft_sha256']:raise ValueError('Catalog draft changed')
   loaded[path]={e['id']:e['draft_text']for e in json.loads(b)['entries']}
  if r['id'] in proposals:raise ValueError('Duplicate current ID')
  proposals[r['id']]=loaded[path][r['id']]
  bindings.append(dict(id=r['id'],wording_id=r['wording_id'],draft_path=path,draft_sha256=r['draft_sha256']))
 if len(proposals)!=244:raise ValueError('Current catalog scope')
 for path,count in [('workspace/text/translation/level_titles_draft_001.json',46),('workspace/text/translation/compact_ui_draft_001.json',28)]:
  b=read(path);d=json.loads(b)
  if len(d['entries'])!=count or d['source_baseline_sha256']!=sha(br):raise ValueError('New scope or source')
  for e in d['entries']:
   if e['id'] in proposals or e['id']not in source:raise ValueError('Conflict or new source ID')
   proposals[e['id']]=e['draft_text'];bindings.append(dict(id=e['id'],wording_id=d['draft_id']+':'+e['id'],draft_path=path,draft_sha256=sha(b)))
 if len(proposals)!=318:raise ValueError('Fixed318 scope')
 count=0
 for b in bindings:
  row=source[b['id']];t=proposals[b['id']];validate(row['raw_value'],t);ts,empty=scan(t);count+=len(ts)
  b.update(source_line_sha256=sha(bytes.fromhex(row['raw_line_hex'])),protected_tokens=ts,blank_segments=empty)
 no_op,p=recompose(sr,rows,{})
 if no_op!=sr or verify_parse(no_op,rows,{},p)!=1115:raise ValueError('No-op roundtrip')
 simulated,p=recompose(sr,rows,proposals);unchanged=verify_parse(simulated,rows,proposals,p)
 if unchanged!=797:raise ValueError('Untouched denominator')
 for helper in ['workspace/scripts/preflight_draft_text_001.py','workspace/scripts/prepare_translation_context.py']:read(helper)
 report=dict(schema_version=1,purpose='in_memory_lexical_feasibility_only_not_product_input',status='PASS',inputs=inputs,canonical_records=1115,proposal_records=318,untouched_records=unchanged,protected_token_count=count,no_op_exact_roundtrip=True,proposal_simulation_size=len(simulated),proposal_simulation_sha256=sha(simulated),simulated_INF_saved=False,product_selection_changed=False,bindings=bindings,human_approval=False,distribution_eligible=False,runtime_verified=False,semantic_or_layout_approval=False,
  limits=['The exact current244 catalog excludes14 superseded name wordings; new74 IDs are disjoint.',
   '119 biography logical units use another renderer/baseline and are excluded from this318 denominator.',
   'No INF,group,ISO,font or canonical ledger output is emitted.',
   'Token sequence and empty-segment checks do not approve the meaning of text placed around those tokens.',
   'OPTION_SPACE,FC_NONE,film-title adaptations and other review decisions remain open.',
   'Font demand008 applies to244, not all318; new consumer and font analysis is separate.',
   'Existing ISO003 still selects63 historical development strings only.'])
 if any(sha((ROOT/p).read_bytes())!=h for p,h in inputs.items()):raise ValueError('Concurrent input change')
 data=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
 md=['# 초안 텍스트 비적용 사전 검사002','','현재 주 문자열 초안318개를 메모리 안에서만 직렬화·재해석했습니다. 실제 게임 파일이나 제품 선택은 바꾸지 않았습니다.','',
 '- 원문1,115개 전체 무변경 왕복 바이트 일치.','-318개 후보 외797개 원문 행 바이트 일치.',f'- 보호 토큰{count}개와 빈 구간 구조 보존.','- 키·순서·프레이밍·숫자·후행 공백·UTF-16LE 검사 통과.',
 '- 이전 인물 이름14개를 중복 집계하지 않고 현재244개와 신규74개를 합쳤습니다.','- 별도 소개문119단위는 이 검사와 분모에 포함하지 않습니다.','','의미·줄 배치·글리프 공급·동적 소비·사람 승인·실제 실행은 독립된 검증 단계입니다. 폰트 수요008은244개용이며318개 전체 지원을 뜻하지 않습니다.','']
 for path,b in [(out,data),(doc,'\n'.join(md).encode('utf-8'))]:
  with(ROOT/path).open('xb')as f:f.write(b)
  if(ROOT/path).read_bytes()!=b:raise ValueError('Final readback')
 print(json.dumps({k:report[k]for k in ['status','proposal_records','untouched_records','protected_token_count','proposal_simulation_size','simulated_INF_saved']},indent=2))
if __name__=='__main__':main()
