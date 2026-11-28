"""Serialize 23 authored pairs; preserve exact originals and all token sequences."""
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
 inventory=json.loads(inputs['work/analysis/remaining_name_context_001.json'])
 records={r['id']:r for r in inventory['records']}
 ar=(ROOT/'workspace/text/translation/level_titles_authored_001.json').read_bytes()
 authored=json.loads(ar)['titles']; entries=[];context=[]
 if len(authored)!=23 or len({a['stem'] for a in authored})!=23:raise ValueError('Scope')
 for a in authored:
  for prefix,field in [('IDS_','formatted'),('TIT_','plain')]:
   id='global_en:'+prefix+a['stem']+'_TITLE';r=records[id];text=a[field];source=r['source_record']['raw_value']
   if any(ord(c)<32 for c in text) or '"' in text:raise ValueError('Raw line or quote introduced')
   if tokens(source)!=tokens(text):raise ValueError('Protected tokens differ: '+id)
   if sha(bytes.fromhex(r['source_record']['raw_line_hex']))!=r['source_line_sha256']:raise ValueError('Source raw hash')
   entries.append(dict(id=id,draft_text=text))
   context.append(dict(id=id,wording_id='level-titles-draft-001:'+id,
    source_record=r['source_record'],source_line_sha256=r['source_line_sha256'],
    languages=r['languages'],protected_controls=tokens(source),
    proposed_segments=re.split(r'\\n',re.sub(r'^<[0-9.]+>','',text)),
    source_inventory_record=id,source_evidence=r['xbe_exact_key_occurrences'],
    manual_printed_page=a.get('manual_page'),semantic_note=a['note'],
    consumer_state='NOT_EXHAUSTIVELY_JOINED_FOR_THIS_TITLE',
    layout_state='PROPOSED_ONLY_NOT_APPROVED_OR_RUNTIME_VERIFIED'))
  plain=re.sub(r'^<[0-9.]+>','',a['formatted']).replace('\\n',' ')
  if plain!=a['plain']:raise ValueError('Pair wording mismatch')
 draft=dict(schema_version=1,draft_id='level-titles-draft-001',purpose='23_provisional_paired_display_titles',
  source_baseline='workspace/text/source/global_en_strings.json',source_baseline_sha256=PINS['workspace/text/source/global_en_strings.json'],
  context_package='workspace/text/reports/level_titles_001/context.json',entries=entries,
  state='in_progress_unapproved',human_approval='not_received',independent_review='pending',
  selected_for_build=False,distribution_eligible=False,runtime_verified=False)
 db=(json.dumps(draft,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
 ctx=dict(schema_version=1,draft_path='workspace/text/translation/level_titles_draft_001.json',draft_sha256=sha(db),
  input_sha256=PINS,authored_sha256=sha(ar),entries=context,
  limits=['23 pairs are a bounded source-table population, not a claim that every playable level is represented.',
   'The four existing training title pairs are excluded; save aliases and miniseries labels are separate.',
   'Manual printed-title evidence is not wording/presentation approval or exact ISO revision proof.',
   'All source token sequences are preserved; proposed Korean line divisions require consumer/layout validation.',
   'No INF,JAM,font,ISO,canonical ledger,source extraction or prior draft is modified.'])
 cb=(json.dumps(ctx,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
 md=['# 레벨 제목 초안001','','훈련 제목을 제외한23쌍,46개 주 문자열의 개발용 후보입니다. 원본·제어 토큰·기존 번역·시험 ISO는 변경하지 않았습니다. 공식 매뉴얼 표현5개를 근거와 함께 반영했고, 나머지는 원문과 다국어 문맥에 따른 미승인 후보입니다.','']
 for a in authored:md+=['## '+a['stem'],'',a['plain'],'','- '+a['note'],'']
 md+=['실제 글꼴·배치·게임 소비 경로·문구와 표현 승인은 별도이며 이 파일은 배포 입력이 아닙니다.','']
 out=[('workspace/text/translation/level_titles_draft_001.json',db),('workspace/text/reports/level_titles_001/context.json',cb),('docs/level_titles_draft_001.md','\n'.join(md).encode('utf-8'))]
 if any((ROOT/p).exists() for p,_ in out):raise FileExistsError('Use new version')
 for p,b in out:
  (ROOT/p).parent.mkdir(parents=True,exist_ok=True)
  with (ROOT/p).open('xb') as f:f.write(b)
  if (ROOT/p).read_bytes()!=b:raise ValueError('Final readback')
 if any((ROOT/p).read_bytes()!=b for p,b in inputs.items()):raise ValueError('Inputs changed')
 print(json.dumps(dict(entries=len(entries),draft_sha256=sha(db),context_sha256=sha(cb),protected_tokens=sum(len(e['protected_controls'])for e in context)),indent=2))
if __name__=='__main__':main()
