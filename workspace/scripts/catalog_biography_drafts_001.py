"""Pin current whole-profile drafts and their independent reviews, not approval."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
VERSIONS={'shao':'002','candi':'002','luc':'001','cap':'002','lam':'001','nin':'001','cho':'001','chi':'002','xui':'001'}
BASE='workspace/text/source/frontend_en_longtext_001.json'
BASE_SHA='d69e1fe98619208069358ccc2ac28f4526df8332c21780d7bade09e70d77478f'
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 br=(ROOT/BASE).read_bytes()
 if sha(br)!=BASE_SHA:raise ValueError('Source baseline changed')
 assets={a['name']:a for a in json.loads(br)['assets']};inputs={BASE:BASE_SHA};profiles=[];allunits=set();physical=set()
 for actor,version in VERSIONS.items():
  dp=f'workspace/text/translation/bio_{actor}_draft_{version}.json';rp=f'work/analysis/bio_{actor}_review_{version}.json'
  db=(ROOT/dp).read_bytes();rb=(ROOT/rp).read_bytes();d=json.loads(db);r=json.loads(rb)
  inputs.update({dp:sha(db),rp:sha(rb)})
  if r['reviewed_draft']['path']!=dp or r['reviewed_draft']['sha256']!=sha(db):raise ValueError('Review pin mismatch')
  if 'size' in r['reviewed_draft'] and r['reviewed_draft']['size']!=len(db):raise ValueError('Review size mismatch')
  if d['source_baseline_sha256']!=BASE_SHA or d['human_approval'] or d['selected_for_build'] or d['distribution_eligible']:raise ValueError('Source/state changed')
  asset=assets[d['source_asset']];sp='extracted/jam/front_end_en/'+asset['name'];raw=(ROOT/sp).read_bytes();inputs[sp]=sha(raw)
  if sha(raw)!=asset['sha256'] or d['source_asset_sha256']!=asset['sha256']:raise ValueError('Source asset changed')
  by={row['id']:row for row in asset['rows']};physical.update(by);seen=set()
  for e in d['entries']:
   if e['wording_id'] in allunits or seen.intersection(e['original_row_ids']):raise ValueError('Duplicate or overlapping unit')
   allunits.add(e['wording_id']);seen.update(e['original_row_ids'])
   if sha(b''.join(bytes.fromhex(by[i]['raw_hex'])for i in e['original_row_ids']))!=e['source_raw_sha256']:raise ValueError('Source group differs')
   if e['target_physical_rows'] is not None or any(ord(c)<32 or c in '{}\\<>' for c in e['draft_prose']):raise ValueError('Prose acquired controls/layout')
  if len(d['entries'])!=(15 if actor=='chi' else 13):raise ValueError('Unit scope')
  profiles.append(dict(actor=actor,display_name=d['entries'][0]['draft_prose'],draft_path=dp,draft_sha256=sha(db),independent_review=rp,review_sha256=sha(rb),logical_units=len(d['entries']),source_physical_rows=len(asset['rows']),source_asset=d['source_asset'],wording_ids=[e['wording_id']for e in d['entries']],state='independently_reviewed_draft_open_judgments_not_approved',human_approval=False,selected_for_build=False,distribution_eligible=False,runtime_verified=False))
 if len(allunits)!=119 or len(physical)!=434:raise ValueError('Combined scope')
 layout='work/analysis/biography_font_layout_plan_005.json';lb=(ROOT/layout).read_bytes();inputs[layout]=sha(lb)
 if sha(lb)!='e3173a1c40f829a5d2f25747eea48f1620b874dfb6a0b8067902cb606b998592':raise ValueError('Fixed layout plan changed')
 report=dict(schema_version=1,purpose='current_biography_draft_catalog_not_product_input',source_baseline=BASE,source_baseline_sha256=BASE_SHA,
  profiles=profiles,profile_count=9,logical_units=119,source_physical_rows=434,independent_review_complete_units=119,
  human_approved_units=0,build_selected_units=0,release_eligible_units=0,
  conditional_layout_plan=layout,conditional_layout_plan_sha256=sha(lb),
  inputs=inputs,limits=['119 logical prose units are separate from the primary1115-record string-table denominator.',
   'Source extraction row IDs/bytes/order and actual INF files remain unchanged.',
   'Current revisions explicitly supersede draft wording only, never a selected game input.',
   'Reviews leave material choices open: Lucy title/body wordplay, Monkey Sign label, Xui fans/his-her, titles/voice and other noted adaptations.',
   'The conditional layout uses missing-glyph metrics; font construction and independent decoded-ink checks are separate.',
   'No meaning,layout,presentation,runtime or release approval is granted.'])
 md=['# 인물 소개문 초안 진행표001','','9개 프로필,119개 산문 의미 단위의 전체 초안과 독립 검토가 연결되었습니다. 원본 물리 행434개는 그대로이며, 이119개를 주 문자열 표1,115개에 합산하지 않습니다. 사람 승인·게임 삽입·배포 적격은0개입니다.','']
 for p in profiles:md+=['- '+p['display_name']+f': {p["logical_units"]}단위, 원문{p["source_physical_rows"]}행, '+p['draft_path'].split('/')[-1]]
 md+=['','최신 캡틴002와 손오공002는 배역 및 반성 주체 표현을 명확히 했습니다. 루시의 제목 말장난, 손오공의 Sign 라벨, 쉬탄의 fans와 his/her를 비롯한 의미·표현 판단은 검토 보고서에 남아 있습니다.','','조건부 줄 배치005는9명 모두 계산 가능하며119개 산문을 손실 없이 복원합니다. 이 결과는 실제 새 글리프 잉크·게임 소비·스크롤·화면 품질의 실행 확인이 아닙니다.','']
 out=[('workspace/text/reports/biography_worklist_001.json',(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8')),('docs/biography_progress_001.md','\n'.join(md).encode('utf-8'))]
 if any((ROOT/p).exists()for p,_ in out):raise FileExistsError('Use new version')
 if any(sha((ROOT/p).read_bytes())!=h for p,h in inputs.items()):raise ValueError('Input changed')
 for p,b in out:
  with (ROOT/p).open('xb') as f:f.write(b)
  if (ROOT/p).read_bytes()!=b:raise ValueError('Final readback')
 print(json.dumps(dict(profiles=9,logical_units=119,source_physical_rows=434,reviewed=119,approved=0),indent=2))
if __name__=='__main__':main()
