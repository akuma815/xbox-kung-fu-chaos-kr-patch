"""Serialize28 authored compact UI proposals, with exact source identity."""
import hashlib
import json
import re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
PINS={
 'workspace/text/source/global_en_strings.json':'96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
 'work/analysis/remaining_name_context_001.json':'375c04c884ad0f69700b37f9e6454c74ce83563485e85029fdcc83ed22b6e291',
 'work/analysis/deferred_character_names_001.json':'b1ee04202100608ba825e75db098d6a5e3f68c62a1ec29bc9b3c60997a7cfd2b'
}
def sha(b):return hashlib.sha256(b).hexdigest()
def tokens(s):return re.findall(r'<[0-9.]+>|\\n',s)
def main():
 inputs={p:(ROOT/p).read_bytes() for p in PINS}
 if any(sha(b)!=PINS[p] for p,b in inputs.items()):raise ValueError('Pinned input changed')
 base=json.loads(inputs['workspace/text/source/global_en_strings.json']);source={r['id']:r for r in base['records']}
 inv=json.loads(inputs['work/analysis/remaining_name_context_001.json']);records={r['id']:r for r in inv['records'] if r['category']=='compact_UI_triage'}
 ar=(ROOT/'workspace/text/translation/compact_ui_authored_001.json').read_bytes();auth=json.loads(ar)['entries']
 if len(auth)!=28 or {'global_en:'+a['key'] for a in auth}!=set(records):raise ValueError('Scope differs')
 entries=[];ctx=[]
 for a in auth:
  id='global_en:'+a['key'];r=records[id];s=source[id];t=a['text']
  if r['source_record']!=s:raise ValueError('Inventory source differs')
  if any(ord(c)<32 for c in t) or '"' in t:raise ValueError('Unsafe physical delimiter')
  if tokens(s['raw_value'])!=tokens(t):raise ValueError('Token mismatch')
  if sha(bytes.fromhex(s['raw_line_hex']))!=r['source_line_sha256']:raise ValueError('Source hash')
  entries.append(dict(id=id,draft_text=t))
  ctx.append(dict(id=id,wording_id='compact-ui-draft-001:'+id,source_record=s,source_line_sha256=r['source_line_sha256'],
   languages=r['languages'],protected_controls=tokens(s['raw_value']),fes_references=r['fes_references'],
   source_pointer_candidates=r['xbe_exact_key_occurrences'],manual_printed_page=a.get('manual_page'),semantic_note=a['note'],
   dynamic_consumer_proof='NOT_EXHAUSTIVE',selected_for_build=False,human_approval=False,distribution_eligible=False))
 draft=dict(schema_version=1,draft_id='compact-ui-draft-001',purpose='28_compact_UI_wording_proposals',
  source_baseline='workspace/text/source/global_en_strings.json',source_baseline_sha256=PINS['workspace/text/source/global_en_strings.json'],
  context_package='workspace/text/reports/compact_ui_001/context.json',entries=entries,state='in_progress_unapproved',
  human_approval='not_received',independent_review='pending',selected_for_build=False,distribution_eligible=False,runtime_verified=False)
 db=(json.dumps(draft,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
 context=dict(schema_version=1,draft_path='workspace/text/translation/compact_ui_draft_001.json',draft_sha256=sha(db),input_sha256=PINS,authored_sha256=sha(ar),entries=ctx,
  limits=['FES absence is not proof of unused text; dynamic consumers need separate tracing.',
   'Five manual-backed rule names are candidates for this rule-label scope only, not global replacements.',
   'No original,canonical ledger,font,INF,JAM,ISO or earlier draft is modified.',
   'No runtime,layout,wording or presentation approval is granted.'])
 cb=(json.dumps(context,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
 md=['# 짧은 메뉴 문구 초안001','','28개 주 문자열의 개발용 후보입니다. 화면 연결, 실제 표시 용도, 문구와 배치 승인은 별도입니다. 이전 번역이나 게임 파일은 바꾸지 않았습니다.','']
 for a in auth:md+=['## '+a['key'],'',a['text'],'','- '+a['note'],'']
 out=[('workspace/text/translation/compact_ui_draft_001.json',db),('workspace/text/reports/compact_ui_001/context.json',cb),('docs/compact_ui_draft_001.md','\n'.join(md).encode('utf-8'))]
 if any((ROOT/p).exists() for p,_ in out):raise FileExistsError('Use new revision')
 for p,b in out:
  (ROOT/p).parent.mkdir(parents=True,exist_ok=True)
  with (ROOT/p).open('xb') as f:f.write(b)
  if (ROOT/p).read_bytes()!=b:raise ValueError('Readback')
 if any((ROOT/p).read_bytes()!=b for p,b in inputs.items()):raise ValueError('Inputs changed')
 print(json.dumps(dict(entries=28,draft_sha256=sha(db),context_sha256=sha(cb)),indent=2))
if __name__=='__main__':main()
