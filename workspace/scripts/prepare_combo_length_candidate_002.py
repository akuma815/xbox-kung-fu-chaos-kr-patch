"""One individual wording alternative informed by printed combo recipes."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 paths=['workspace/text/source/global_en_strings.json','workspace/text/translation/training_wood2_draft_001.json','work/analysis/training_wood2_review_001.json','work/analysis/manual_combat_terms_001.json','work/analysis/dynamic_training_text_001.json','work/analysis/training_text_consumers_002.json']
 inputs={p:(ROOT/p).read_bytes()for p in paths};base=json.loads(inputs[paths[0]]);old=json.loads(inputs[paths[1]])
 if sha(inputs[paths[0]])!='96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149'or sha(inputs[paths[1]])!='c960bda8ac1ee50cd892c85990d1a538bdc6f944dc0f5fdc238a46cfa83a138f':raise ValueError('Source/prior draft changed')
 id='global_en:IDS_TRAIN_WOOD2_SUB14';source=next(r for r in base['records']if r['id']==id);prior=next(e for e in old['entries']if e['id']==id)
 if source['raw_value']!='The Maximum Combo Length Is Four!':raise ValueError('Source meaning changed')
 text='콤보는 첫 공격 포함 최대 네 동작이다!'
 from preflight_draft_text_001 import validate
 validate(source['raw_value'],text)
 previous=old['draft_id']+':'+id;current='training-combo-length-candidate-002:'+id
 e=dict(id=id,draft_text=text,supersedes_unapproved_wording_id=previous,protected_quantity=dict(source_expression='Four',draft_expression='네 동작',value=4,interpretation='four total ordered moves including opener, not four successful hits or four extra moves'),questions=['매뉴얼 인쇄26쪽의 4연타 콤보는 시작 동작 포함 네 묶음이다. X+A 동시 누름은 한 묶음으로 세므로 물리 버튼 누름 네 번이라고 쓰지 않았다.','원문 Maximum Four의 수량을 번역한 것이며 매뉴얼만으로 이 XBE의 전체 콤보 최대치를 실행 검증했다고 주장하지 않는다.','첫 공격을 포함한다는 명확화는 매뉴얼 근거를 따른 새 의미 선택 후보다. 사람 승인과 실제 표시 검증은 별도다.'])
 d=dict(schema_version=1,draft_id='training-combo-length-candidate-002',purpose='single_manual_informed_unit_clarification_not_bulk_rewrite',source_baseline=paths[0],source_baseline_sha256=sha(inputs[paths[0]]),context_package='workspace/text/reports/training_combo_length_002/context.json',entries=[e],state='in_progress_unapproved',selected_for_build=False,distribution_eligible=False,human_approval='not_received',independent_review='pending',explicit_supersession_for_future_draft_catalog=[dict(id=id,prior_wording_id=previous,new_wording_id=current,prior_draft_path=paths[1],prior_draft_sha256=sha(inputs[paths[1]]))])
 data=(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
 ctx=dict(schema_version=1,draft_path='workspace/text/translation/training_combo_length_candidate_002.json',draft_sha256=sha(data),input_sha256={p:sha(b)for p,b in inputs.items()},source_record=source,source_line_sha256=sha(bytes.fromhex(source['raw_line_hex'])),complete_wood2_source_group=[r for r in base['records']if r['key'].startswith('IDS_TRAIN_WOOD2_SUB')],prior_wording=prior,prior_wording_id=previous,proposed_wording_id=current,manual_evidence_path=paths[3],manual_scope='printedp26 ordered 2/3/4-move recipes, not source-code maximum or confirmed successful hits',controls=[],selected_for_build=False,human_approval=False,distribution_eligible=False,runtime_verified=False)
 cdata=(json.dumps(ctx,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
 md=['# 콤보 길이 설명 후보002','','원문: The Maximum Combo Length Is Four!','','기존 미승인 초안: '+prior['draft_text'],'','새 개별 후보: '+text,'','매뉴얼의4연타 레시피는 첫 동작을 포함한 네 순서 묶음이며, X+A 같은 동시 누름은 한 동작이다. 그래서 추가로 네 번이나 네 번 적중으로 오해하지 않도록 동작 단위를 명시했다. 실제 엔진의 최대치를 매뉴얼만으로 검증한 것은 아니다.','','기존 초안·현재 진행표·게임 선택은 변경하지 않았다. 이 후보는 같은 원문 ID의 대안이므로 새 번역 항목으로 가산하지 않는다. 독립 검토·사람 판단·표시 확인 전이다.','']
 out=[('workspace/text/translation/training_combo_length_candidate_002.json',data),('workspace/text/reports/training_combo_length_002/context.json',cdata),('docs/training_combo_length_candidate_002.md','\n'.join(md).encode('utf-8'))]
 if any((ROOT/p).exists()for p,_ in out):raise FileExistsError('Use new version')
 if any((ROOT/p).read_bytes()!=b for p,b in inputs.items()):raise ValueError('Input changed')
 for p,b in out:
  (ROOT/p).parent.mkdir(parents=True,exist_ok=True)
  with(ROOT/p).open('xb')as f:f.write(b)
  if(ROOT/p).read_bytes()!=b:raise ValueError('Readback')
 print(json.dumps(dict(entries=1,unique_primary_delta=0,draft_sha256=sha(data),context_sha256=sha(cdata)),indent=2))
if __name__=='__main__':main()
