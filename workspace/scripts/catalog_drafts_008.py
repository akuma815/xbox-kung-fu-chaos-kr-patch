"""Current318 reviewed draft records, preserving explicit name-version lineage."""
import copy
import hashlib
import json
from pathlib import Path
from catalog_ui_drafts import observed_selection,sha_file
ROOT=Path(__file__).resolve().parents[2]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 out='workspace/text/reports/draft_worklist_008.json';doc='docs/translation_progress_008.md'
 if (ROOT/out).exists() or (ROOT/doc).exists():raise FileExistsError('Use new version')
 inputs={}
 def read(p):
  b=(ROOT/p).read_bytes();inputs[p]=sha(b);return b
 oldp='workspace/text/reports/draft_worklist_007.json';oldraw=read(oldp);old=json.loads(oldraw)
 br=read('workspace/text/source/global_en_strings.json');base=json.loads(br);rows={r['id']:r for r in base['records']}
 if sha(br)!=old['source_baseline_sha256']:raise ValueError('Baseline changed')
 if sha(read('workspace/text/translation/ko_strings.json'))!=old['production_ledger_sha256']:raise ValueError('Canonical ledger changed')
 current={r['id']:copy.deepcopy(r)for r in old['records']};texts={};loaded={}
 for r in current.values():
  path=r['draft_path']
  if path not in loaded:
   b=read(path)
   if sha(b)!=r['draft_sha256']:raise ValueError('Historical draft changed')
   loaded[path]={e['id']:e['draft_text']for e in json.loads(b)['entries']}
  texts[r['id']]=loaded[path][r['id']]
 new_ids=[]
 for stem,count in [('level_titles',46),('compact_ui',28)]:
  dp=f'workspace/text/translation/{stem}_draft_001.json';rp=f'work/analysis/{stem}_review_001.json'
  db=read(dp);rb=read(rp);d=json.loads(db);r=json.loads(rb)
  if stem=='level_titles':
   review_sha=r['input_sha256'][dp];review_ids={e['id']for e in r['entry_checks']}
   if not r['passed']:raise ValueError('Level mechanical review failed')
  else:
   if r['reviewed_draft']['path']!=dp:raise ValueError('Review path')
   review_sha=r['reviewed_draft']['sha256'];review_ids={e['id']for e in r['entries']}
  if review_sha!=sha(db) or review_ids!={e['id']for e in d['entries']} or len(review_ids)!=count:raise ValueError('Review binding/scope')
  if d['source_baseline_sha256']!=sha(br):raise ValueError('Draft source mismatch')
  for e in d['entries']:
   identity=e['id'];row=rows[identity]
   if identity in current:raise ValueError('Conflicting wording without explicit lineage')
   current[identity]=dict(id=identity,source_key=row['key'],source_line_sha256=sha(bytes.fromhex(row['raw_line_hex'])),wording_id=d['draft_id']+':'+identity,draft_path=dp,draft_sha256=sha(db),independent_review_report=rp,independent_review_sha256=sha(rb),state='draft_independently_reviewed_not_approved',selected_for_product_build=False,selected_for_development_build=False,selected_for_release_build=False,distribution_eligible=False,runtime='NOT_RUN',layout='unverified',human_approval='not_received')
   texts[identity]=e['draft_text'];new_ids.append(identity)
 if len(current)!=318 or len(new_ids)!=74:raise ValueError('Current scope')
 observed=old['observed_development_ISO'];vr=read(observed['report'])
 if sha(vr)!=observed['report_sha256'] or sha_file(ROOT/observed['path'])!=observed['sha256']:raise ValueError('Fixed ISO changed')
 selected=observed_selection(json.loads(vr),{r['wording_id']:texts[i]for i,r in current.items()})
 if len(selected)!=63:raise ValueError('Selected scope')
 for r in current.values():
  if r['selected_for_development_build']!=(r['wording_id']in selected):raise ValueError('Selection conflict')
 bio='workspace/text/reports/biography_worklist_001.json';biob=read(bio)
 pf='qa/logs/draft_text_preflight_002.json';pr=read(pf);pre=json.loads(pr)
 if pre['proposal_records']!=318 or pre['status']!='PASS':raise ValueError('Preflight scope')
 for b in pre['bindings']:
  r=current[b['id']]
  if any(b[k]!=r[k] for k in ('wording_id','draft_path','draft_sha256')):raise ValueError('Preflight binding')
 hangul={c for v in texts.values()for c in v if 0xac00<=ord(c)<=0xd7a3}
 batches=[]
 for path in dict.fromkeys(r['draft_path']for r in current.values()):
  members=[r for r in current.values()if r['draft_path']==path]
  batches.append(dict(draft_path=path,draft_sha256=members[0]['draft_sha256'],current_catalog_records=len(members),independent_review=members[0]['independent_review_report']))
 report=copy.deepcopy(old)
 report.update(previous_catalog=oldp,previous_catalog_sha256=sha(oldraw),authored_unique_primary_records=318,independent_reviewed_primary_records=318,unique_draft_hangul_syllables=len(hangul),new_primary_ids=new_ids,batches=batches,records=[current[r['id']]for r in base['records']if r['id']in current],
  separate_biography_catalog=dict(path=bio,sha256=sha(biob),profile_count=9,logical_units=119,not_in_primary_denominator=True),
  in_memory_preflight=dict(path=pf,sha256=sha(pr),untouched_source_rows=797,protected_tokens=84,INF_emitted=False),inputs=inputs,
  limits=['All earlier drafts/catalogs are preserved;14 historical name wordings remain explicitly superseded, not double counted.',
   'Current318 are proposed primary-table wordings, not approved/release-ready translations. All review choices remain open.',
   'Biographies119 logical units are separate; primary1115 is not the total-game denominator.',
   'Only63 historical development strings remain selected in ISO003, which was rehashed unchanged.',
   'Font demand008 covers244 only. New318 consumer/font work and actual biographyfont construction are separate.',
   'No canonical ledger,source INF,JAM,ISO,font or prior prose was changed by this catalog.'])
 if any(sha((ROOT/p).read_bytes())!=h for p,h in inputs.items()):raise ValueError('Input changed')
 data=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
 md=['# 한국어 초안 진행표008','','현재 고유 주 문자열 후보는318개입니다. 이전244개에 레벨 제목46개와 짧은 메뉴·규칙·로딩 문구28개를 추가했습니다. 전체318개에 독립 검토가 연결되어 있으나 사람 승인·배포 적격은0개이며 의미 선택이 남아 있습니다.','',
 '- 새 레벨 제목23쌍 중5개는 한국어 매뉴얼 표기를 반영했습니다. Cicantic/Gigantic의 영어 표기 차이도 그대로 기록했습니다.',
 '- 짧은 메뉴의5개 규칙명은 매뉴얼 근거를 연결했습니다. generic Play의 실제 용도 등은 미확인으로 남겼습니다.',
 '- 별도 인물 소개9개119단위는 [소개문 진행표](biography_progress_001.md)로 분리합니다. 이 수를318개나 주 문자열 분모1,115개에 합산하지 않습니다.',
 '- 비적용 검사에서797개 원문 행과84개 보호 토큰을 보존했습니다. 실제 INF를 저장하지 않았습니다.',
 f'- 현재 주 문자열 후보의 고유 한글 음절은{len(hangul)}개입니다. 글꼴002나 수요008이 이318개 전체를 지원한다고 주장하지 않습니다.',
 '- ISO003 해시는 그대로이며 기존63개 개발용 문구만 선택돼 있습니다. 현재 신규255개 및 소개문은 미반영입니다.','',
 '검토 문서: [레벨 제목](level_titles_review_001.md), [짧은 메뉴](compact_ui_review_001.md), [318개 비적용 검사](draft_text_preflight_002.md).','']
 for p,b in [(out,data),(doc,'\n'.join(md).encode('utf-8'))]:
  with(ROOT/p).open('xb')as f:f.write(b)
  if(ROOT/p).read_bytes()!=b:raise ValueError('Readback')
 print(json.dumps(dict(current_primary_records=318,new_records=74,independently_reviewed=318,human_approved=0,unique_hangul=len(hangul),iso_selected=63,biography_units_separate=119),indent=2))
if __name__=='__main__':main()
