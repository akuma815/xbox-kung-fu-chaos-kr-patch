"""Serializer for authored whole instruction/lock groups, not prose generation."""
import hashlib
import json
import sys
from pathlib import Path
from preflight_draft_text_001 import validate,scan
ROOT=Path(__file__).resolve().parents[2]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 authored_path=sys.argv[1];batch=sys.argv[2]
 if batch!='miniseries_lam_instructions_001':raise ValueError('This reviewed output contract is bounded to LAM1-3')
 bp='workspace/text/source/global_en_strings.json';cp='work/analysis/miniseries_context_001.json';mp='work/analysis/manual_combat_terms_001.json'
 inputs={p:(ROOT/p).read_bytes()for p in [bp,cp,mp,authored_path,'workspace/text/translation/level_titles_draft_001.json']}
 if sha(inputs[bp])!='96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149'or sha(inputs[cp])!='f08376a578dfab4ec999512d636d4a19d6c2b8a35e027d23e62745748fc00012':raise ValueError('Pinned source changed')
 base=json.loads(inputs[bp]);by={r['id']:r for r in base['records']};src=(ROOT/base['source_path']).read_bytes()
 if sha(src)!=base['source_sha256']:raise ValueError('Source INF changed')
 groups={g['group_id'].split(':')[1]:g for g in json.loads(inputs[cp])['functional_groups']};auth=json.loads(inputs[authored_path])['groups']
 if len(auth)!=3 or {a['group']for a in auth}!={'LAM_1','LAM_2','LAM_3'}:raise ValueError('Whole group scope')
 entries=[];contexts=[]
 for a in auth:
  g=groups[a['group']]
  for role in ['instruction','lock']:
   ev=g['english'][role];r=by[ev['id']];text=a[role];raw=bytes.fromhex(r['raw_line_hex'])
   if any(ev[k]!=v for k,v in r.items())or raw!=src[r['line_offset']:r['line_offset']+r['line_size']]:raise ValueError('Source row mismatch')
   validate(r['raw_value'],text)
   if '"'in text:raise ValueError('New quote delimiter')
   entries.append(dict(id=r['id'],draft_text=text))
   contexts.append(dict(id=r['id'],wording_id='miniseries-lam-instructions-draft-001:'+r['id'],source_record=r,source_line_sha256=sha(raw),functional_role=role,full_context_group=g['group_id'],full_english_group=g['english'],config_refs=g['config_refs'],title_referent=g['title_referent'],protected_controls=scan(r['raw_value'])[0],blank_segments=scan(r['raw_value'])[1],semantic_notes=a['notes'],layout_state='proposed_token_positions_not_approved',human_approval=False,distribution_eligible=False,selected_for_build=False))
 supplemental=[]
 for language in ['fr','de']:
  path=f'extracted/jam/global_{language}/strings.inf';raw=(ROOT/path).read_bytes();inputs[path]=raw;offset=2
  for line in raw[2:].decode('utf-16le').splitlines(keepends=True):
   b=line.encode('utf-16le')
   if line.startswith('IDS_INSTRUCT_VAR_LAM_3 '):
    supplemental.append(dict(language=language,path=path,line_offset=offset,line_size=len(b),raw_line_hex=b.hex(),raw_line_sha256=sha(b),exact_source_line=line,limit='Supporting localization only: FR squatter and DE kauernden differ; DE adds slow which is absent from target English.'))
   offset+=len(b)
 if len(supplemental)!=2:raise ValueError('Supporting excerpts scope')
 draft=dict(schema_version=1,draft_id='miniseries-lam-instructions-draft-001',purpose='three_complete_instruction_and_lock_pairs',source_baseline=bp,source_baseline_sha256=sha(inputs[bp]),context_package='workspace/text/reports/miniseries_lam_instructions_001/context.json',entries=entries,state='in_progress_unapproved',human_approval='not_received',independent_review='pending',selected_for_build=False,distribution_eligible=False,runtime_verified=False)
 data=(json.dumps(draft,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
 ctx=dict(schema_version=1,draft_path='workspace/text/translation/miniseries_lam_instructions_draft_001.json',draft_sha256=sha(data),input_sha256={p:sha(b)for p,b in inputs.items()},entries=contexts,supplemental_original_excerpts=supplemental,limits=['All controls,numbers,empty segments,trailing source blanks remain; these checks do not approve Korean segment meaning or layout.','KO retains source spelling; manual combat audit found no direct Korean KO term and cannot identify it with Super Attack.','This batch covers only three LAM instructions and three lock conditions, not all27 series.','No gameplay files,canonical ledger,fonts,previous prose or build selections are modified.'])
 cdata=(json.dumps(ctx,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
 md=['# 쇼-유 미니 시리즈 안내·잠금 조건 초안001','','세 편의 전체 안내와 해제 조건6개를 작성했습니다. 원문·버튼 동작 토큰·숫자·빈 행은 보존했으며 물리 버튼 이름을 추가하지 않았습니다. 글꼴·배치·실행·사람 승인은 별도입니다.','']
 for a in auth:md+=['## '+a['group'],'',a['instruction'],'',a['lock'],'']+['- 검토: '+n for n in a['notes']]+['']
 out=[('workspace/text/translation/miniseries_lam_instructions_draft_001.json',data),('workspace/text/reports/miniseries_lam_instructions_001/context.json',cdata),('docs/miniseries_lam_instructions_draft_001.md','\n'.join(md).encode('utf-8'))]
 if any((ROOT/p).exists()for p,_ in out):raise FileExistsError('Use new version')
 if any((ROOT/p).read_bytes()!=b for p,b in inputs.items()):raise ValueError('Input changed')
 for p,b in out:
  (ROOT/p).parent.mkdir(parents=True,exist_ok=True)
  with(ROOT/p).open('xb')as f:f.write(b)
  if(ROOT/p).read_bytes()!=b:raise ValueError('Readback')
 print(json.dumps(dict(entries=len(entries),tokens=sum(len(c['protected_controls'])for c in contexts),draft_sha256=sha(data),context_sha256=sha(cdata)),indent=2))
if __name__=='__main__':main()
