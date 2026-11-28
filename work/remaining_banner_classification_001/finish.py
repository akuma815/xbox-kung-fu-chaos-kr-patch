import pathlib,json,hashlib,sys
O=pathlib.Path(__file__).parent;P=O.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
def save(n,d):(O/n).write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf8')
routes=[]
for lang in ['en','fr','de','ja']:
 for n in ['devmicrosoft.fes','devjam.fes','japanwarn.fes']:
  f=P/'extracted/jam'/('front_end_'+lang)/n
  if not f.exists():continue
  b=f.read_bytes();g=P/'extracted/disc'/('front_end_'+lang+'.group');gb=g.read_bytes()
  routes.append({'file':str(f.relative_to(P)),'sha256':sha(b),'text':b.decode(),'group':str(g.relative_to(P)),'group_sha256':sha(gb),'exact_extracted_bytes_in_group_at':gb.find(b)})
assert all(r['exact_extracted_bytes_in_group_at']>=0 for r in routes)
save('routes.json',routes)
pins=[]
for rel in ['work/remaining_subtitle_scope_002/matrix.json','work/attract_audio_classification_001/REPORT.md','work/intro_en_audio_classification_001/REPORT.md','work/nc_intro_insertion_preflight_001/loader/REPORT.md','work/video_subtitle_path_001/REPORT.md','extracted/disc/default.xbe']:
 p=P/rel;pins.append({'path':rel,'sha256':sha(p.read_bytes())})
save('reference_pins.json',pins)
checks=[]
m=json.loads((P/'work/remaining_subtitle_scope_002/matrix.json').read_text(encoding='utf8'))
with (P/m['source_iso']).open('rb') as f:
 for v in m['videos']:
  if v['family'] not in ['warning','jambanner','msbanner']:continue
  f.seek(v['iso_offset']);h=sha(f.read(v['bytes']));h2=sha((O/v['family']/'source.wmv').read_bytes());assert h==h2==v['sha256'];checks.append({'path':v['path'],'sha256':h,'matches_original_extent_and_prior':True})
save('final_source_integrity.json',checks)
save('draft_visible_text.json',{'status':'source-grounded draft, not approved or inserted','units':[{'source_asset':'video/warning_en.wmv','source_text':'このゲームには暴力・ホラー、その他グロテスクな表現などが含まれています。','ko_draft':'이 게임에는 폭력, 공포 및 그 밖의 잔혹한 표현 등이 포함되어 있습니다.','route':'front_end_ja/devjam.fes -> japanwarn.fes; actual selected group unresolved','timing':'visible decoded frames at 0, 0.066, 0.100 s; final hold/end unresolved'},{'source_asset':'video/jambanner_en.wmv','source_text':'part of the Argonaut Games PLC Group.','ko_draft':'Argonaut Games PLC 그룹 소속','timing':'legible in inspected frames 4.500, 5.000, 5.500, 6.000 s; exact entry/exit not established','route':'devjam.fes'}]})
print(json.dumps(routes,indent=2))
