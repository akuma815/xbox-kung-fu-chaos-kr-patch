"""Serialize complete title+description proposals using independently checked groups."""
import hashlib
import json
from pathlib import Path
from preflight_draft_text_001 import scan,validate
ROOT=Path(__file__).resolve().parents[2]
PINS={
 'workspace/text/source/global_en_strings.json':'96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
 'work/analysis/miniseries_context_001.json':'f08376a578dfab4ec999512d636d4a19d6c2b8a35e027d23e62745748fc00012',
 'workspace/text/translation/character_names_draft_002.json':'086a0d2027358fb0ff2b1b69e1fdb5f47db2e73059d01a4375574352f0489764'
}
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 inputs={p:(ROOT/p).read_bytes()for p in PINS}
 if any(sha(b)!=PINS[p]for p,b in inputs.items()):raise ValueError('Pinned input changed')
 base=json.loads(inputs['workspace/text/source/global_en_strings.json']);source={r['id']:r for r in base['records']}
 srcraw=(ROOT/base['source_path']).read_bytes()
 if sha(srcraw)!=base['source_sha256']:raise ValueError('Source INF changed')
 fullctx=json.loads(inputs['work/analysis/miniseries_context_001.json']);groups={g['group_id'].split(':')[1]:g for g in fullctx['functional_groups']}
 ap='workspace/text/translation/miniseries_titles_authored_001.json';ar=(ROOT/ap).read_bytes();auth=json.loads(ar)['groups']
 if len(auth)!=27 or {g['group']for g in auth}!=set(groups):raise ValueError('Complete group scope')
 entries=[];context=[]
 for a in auth:
  g=groups[a['group']]
  for role in ['title','description']:
   evidence=g['english'][role];r=source[evidence['id']];text=a[role]
   if any(evidence[k]!=v for k,v in r.items()):raise ValueError('Source context differs')
   raw=bytes.fromhex(r['raw_line_hex']);offset=r['line_offset']
   if raw!=srcraw[offset:offset+r['line_size']]or sha(raw)!=evidence['raw_line_sha256']:raise ValueError('Source raw differs')
   validate(r['raw_value'],text)
   if '"'in text or any(ord(c)<32 for c in text):raise ValueError('Physical delimiter introduced')
   if a['group']=='SHAO_2'and role=='title'and not text.endswith(' )'):raise ValueError('Protected inner-parenthesis space')
   entries.append(dict(id=r['id'],draft_text=text))
   context.append(dict(id=r['id'],wording_id='miniseries-titles-draft-001:'+r['id'],source_record=r,
    source_line_sha256=sha(raw),source_context_group=g['group_id'],functional_role=role,
    protected_controls=scan(r['raw_value'])[0],full_english_functional_group=g['english'],
    title_referent=g['title_referent'],config_refs=g['config_refs'],
    semantic_note=a['note'],proposed_layout='source_token_count_and_blank_structure_preserved_not_approved',
    human_approval=False,distribution_eligible=False,selected_for_build=False))
 if len(entries)!=54 or len({e['id']for e in entries})!=54:raise ValueError('54 unique records')
 old=json.loads((ROOT/'workspace/text/reports/draft_worklist_008.json').read_bytes())
 if {e['id']for e in entries}&{r['id']for r in old['records']}:raise ValueError('Unresolved prior wording conflict')
 draft=dict(schema_version=1,draft_id='miniseries-titles-draft-001',purpose='27_contextual_title_and_description_pairs',
  source_baseline='workspace/text/source/global_en_strings.json',source_baseline_sha256=PINS['workspace/text/source/global_en_strings.json'],
  context_package='workspace/text/reports/miniseries_titles_001/context.json',entries=entries,
  state='in_progress_unapproved',human_approval='not_received',independent_review='pending',selected_for_build=False,distribution_eligible=False,runtime_verified=False)
 db=(json.dumps(draft,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
 ctx=dict(schema_version=1,draft_path='workspace/text/translation/miniseries_titles_draft_001.json',draft_sha256=sha(db),input_sha256=PINS,authored_sha256=sha(ar),entries=context,
  limits=['27 complete title+description pairs are54 new primary records;27 instruction and27 lock source records are context only and not translated in this batch.',
   'Full target instructions and opponent/team/script configs, not owner enums, inform actor and generic-noun references.',
   'Source instruction/config timing differences and FR/DE contradictions remain unchanged and unresolved.',
   'All wording,adaptation,layout and presentation are unapproved; font supply/consumer/runtime verification is separate.',
   'No original,canonical ledger,font,INF,JAM,ISO or earlier draft is modified.'])
 cb=(json.dumps(ctx,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
 md=['# 미니 시리즈 제목·소개문 초안001','','27편의 제목·짧은 소개문54개를 전체 경기 안내와 실제 상대 설정을 바탕으로 작성한 개발용 후보입니다. 안내문·잠금 해제 문구54개는 문맥으로만 읽었으며 이 묶음에서 번역하지 않았습니다.','']
 for a in auth:md+=['## '+a['group'],'',a['title'],'',a['description'],'','- 검토: '+a['note'],'']
 md+=['기존318개 초안과 겹치지 않는54개입니다. 이 파일 작성만으로 진행표008이나 게임 빌드 선택이 바뀌지는 않습니다. 독립 검토·사람 판단·글꼴·배치·실행 확인은 별도입니다.','']
 out=[('workspace/text/translation/miniseries_titles_draft_001.json',db),('workspace/text/reports/miniseries_titles_001/context.json',cb),('docs/miniseries_titles_draft_001.md','\n'.join(md).encode('utf-8'))]
 if any((ROOT/p).exists()for p,_ in out):raise FileExistsError('Use new versioned output')
 if any((ROOT/p).read_bytes()!=b for p,b in inputs.items()):raise ValueError('Input changed')
 for p,b in out:
  (ROOT/p).parent.mkdir(parents=True,exist_ok=True)
  with(ROOT/p).open('xb')as f:f.write(b)
  if(ROOT/p).read_bytes()!=b:raise ValueError('Final readback')
 print(json.dumps(dict(entries=54,pairs=27,draft_sha256=sha(db),context_sha256=sha(cb)),indent=2))
if __name__=='__main__':main()
