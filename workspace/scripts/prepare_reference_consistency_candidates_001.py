"""Serialize four explicitly authored candidate revisions with exact prior lineage."""
import hashlib,json
from pathlib import Path
from preflight_draft_text_001 import validate,scan,recompose,verify_parse
ROOT=Path(__file__).resolve().parents[2]
def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(j):return(json.dumps(j,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def main():
 ap='workspace/text/translation/reference_consistency_authored_001.json'
 cp='workspace/text/reports/draft_worklist_010.json';sp='workspace/text/source/global_en_strings.json';ep='work/analysis/current_reference_consistency_001.json'
 inputs={p:(ROOT/p).read_bytes()for p in [ap,cp,sp,ep,'work/analysis/manual_combat_terms_001.json','workspace/text/translation/level_titles_draft_001.json']}
 assert sha(inputs[cp])=='abc473278793ecddb15b75c4fabeb6cab401a25ae98664859481429dc486987b'
 assert sha(inputs[ep])=='af7ac9f5c84d30abbabecf0d6056d41139350f0ee5c31f6698932db6c4c37da8'
 src=json.loads(inputs[sp]);by={r['id']:r for r in src['records']};raw=(ROOT/src['source_path']).read_bytes();assert sha(raw)==src['source_sha256'];inputs[src['source_path']]=raw
 old={r['id']:r for r in json.loads(inputs[cp])['records']};auth=json.loads(inputs[ap])['entries'];expected={'global_en:LOCK_GAME_CHAMPIONSHIP','global_en:IDS_POWER_UP_TITLE','global_en:IDS_NC_TRAIN_2_TITLE','global_en:TIT_NC_TRAIN_2_TITLE'}
 assert len(auth)==4 and{r['id']for r in auth}==expected
 entries=[];ctx=[];proposals={}
 for a in auth:
  identity=a['id'];r=by[identity];prior=old[identity];text=a['draft_text'];validate(r['raw_value'],text);assert text!=prior['draft_text'];assert text.count('"')==r['raw_value'].count('"')
  line=raw[r['line_offset']:r['line_offset']+r['line_size']];assert line==bytes.fromhex(r['raw_line_hex'])
  inputs[prior['draft_path']]=(ROOT/prior['draft_path']).read_bytes();assert sha(inputs[prior['draft_path']])==prior['draft_sha256']
  entries.append({'id':identity,'draft_text':text});proposals[identity]=text
  ctx.append({'id':identity,'wording_id':'reference-consistency-candidates-001:'+identity,'source_record':r,'source_line_sha256':sha(line),'previous_catalog_record':prior,'new_text':text,'semantic_notes':a['notes'],'tokens':scan(text)[0],'blank_segments':scan(text)[1],'change_scope':'one_explicitly_authored_whole_record','human_approval':False,'selected_for_build':False,'distribution_eligible':False,'runtime_verified':False})
 draft={'schema_version':1,'draft_id':'reference-consistency-candidates-001','source_baseline':sp,'source_baseline_sha256':sha(inputs[sp]),'entries':entries,'context_package':'workspace/text/reports/reference_consistency_001/context.json','state':'individually_authored_alternatives_pending_review','human_approval':False,'independent_review':'pending','selected_for_build':False,'distribution_eligible':False,'runtime_verified':False,'unique_primary_id_delta':0}
 db=encoded(draft);sim,plan=recompose(raw,src['records'],proposals);untouched=verify_parse(sim,src['records'],proposals,plan);assert untouched==1111
 audit=json.loads(inputs[ep]);context={'schema_version':1,'draft_path':'workspace/text/translation/reference_consistency_candidates_001.json','draft_sha256':sha(db),'input_sha256':{p:sha(b)for p,b in inputs.items()},'entries':ctx,'prior_audit_findings':audit['findings'],'individual_record_queue':audit['individual_record_queue'],'memory_only_preflight':{'untouched_records':untouched,'simulated_sha256':sha(sim),'INF_emitted':False},'limits':['These four records propose supersession but do not change current catalog010 or any product selection.','Two prior exact wordings are in historical UI63; both new replacements are absent from ISO003.','If later selected into a current catalog, distinguish63 historical selected IDs from61 exact-current wording matches, rather than claiming all63 new current wordings are in the ISO.','No human term, typography, layout, runtime or release approval is implied.','A new candidate is not a rule-based prose replacement and the prior files remain intact.']}
 md=['# 네 문장의 참조·용어 수정 후보001','','현재426개 진행표나 시험 ISO를 바꾸지 않은 개별 전체 문장 후보입니다. 서로 다른 버전을 같은 현재 문구로 집계하지 않습니다.','']
 for c in ctx:md+=['## '+c['id'],'','- 이전: '+c['previous_catalog_record']['draft_text'],'- 후보: '+c['new_text']]+['- 근거: '+x for x in c['semantic_notes']]+['']
 md+=['이전 두 문장은 UI63에 있지만 새 문장은 아직 없습니다. 후속 진행표에서 채택한다면 역사적63개 ID와 현재 문구가 정확히 같은61개를 구별해야 합니다. 기존 시험 ISO와 사람이 승인한 문구 수는 변하지 않습니다.']
 outputs={draft['context_package']:encoded(context),context['draft_path']:db,'docs/reference_consistency_candidates_001.md':'\n'.join(md).encode('utf-8')}
 assert not any((ROOT/p).exists()for p in outputs),'Use a new version'
 assert all((ROOT/p).read_bytes()==b for p,b in inputs.items())
 for p,b in outputs.items():
  q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open('xb')as f:f.write(b)
  assert q.read_bytes()==b
 print(json.dumps({'entries':4,'unique_id_delta':0,'output_sha256':{p:sha(b)for p,b in outputs.items()}},indent=2))
if __name__=='__main__':main()
