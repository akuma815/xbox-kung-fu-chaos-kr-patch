"""Diagnostic region proposals, not masks authorized for replacement. No source writes."""
from pathlib import Path
import hashlib,json,csv,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
OUT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else HERE
assert OUT==HERE or HERE in OUT.parents
if (OUT/'region_plan.json').exists():raise FileExistsError('Choose a new extraction output subdirectory')
SRC=ROOT/'extracted/disc/video/kfc_logo_en.wmv'
EXPECTED='0063e3c1594b0770d6a33b0c16b3a9ccc3702acb5480cfa69526759caf9e1e40'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(SRC)==EXPECTED
manifest=json.loads((OUT/'extraction_manifest.json').read_text());audit=json.loads((ROOT/'work/analysis/title_timing_002.json').read_text())
assert manifest['source_sha256_after']==EXPECTED
assert sha(ROOT/'work/analysis/title_timing_002.json')==manifest['audit_sha256']
frames=manifest['frames'];assert len(frames)==224
# Inclusive decoded-picture-index partitions, visually reviewed. Boundaries are editorial bins.
phases=[
 ('initial_black',0,0,'Uniform black initial decoded picture. Entire frame protected.'),
 ('blurred_pullback',1,29,'Enlarged cropped blue/green logo pulls back and sharpens. Blur tails and initially offscreen letter extents are unresolved.'),
 ('entrance_fire_ring',30,45,'Ignition near center, animated logo scale/rotation and expanding ring. Flattened RGB effect, not recovered layers.'),
 ('settle_and_notice_fadein',46,81,'Ring recedes through n51; logo and two-line copyright become brighter. Notice first positively identified at n46 after inspecting n42-49; not proof of the first nonzero notice pixel.'),
 ('skip_picture_hold',82,82,'This picture supplies all 69 intentional skip objects until the next new picture at 5044 ms.'),
 ('aged_title_hold',83,156,'Title geometry is largely steady while grain, texture and color evolve. Not a whole-image frozen hold.'),
 ('logo_jitter',157,180,'Subtle expansion/drift progresses into vertical jitter/blur. Bin begins at observed geometry change, not a proven effect-layer boundary.'),
 ('film_edge_emergence',181,184,'Right film perforation/edge and top strip appear while the logo jitters; visible by n181 at 8341 ms.'),
 ('localized_film_burn',185,195,'Pale central hole/defect visible at n185; holes and bubbling grow over English letters. Copyright overlap possible in the lower vertical defect, clearly material by n195.'),
 ('broad_burn_and_occlusion',196,211,'Burn texture, holes and distorted English fragments dominate; effect overlaps source copyright. Source notice is retained only as it originally fades/occludes.'),
 ('white_washout',212,215,'White hole expands while fragments persist around its edges. Full-frame uncertainty; no safe logo-only rectangle established.'),
 ('full_white_flash',216,216,'Near-white full-field flash at 9509 ms. No positive identification of residual title; conservatively preserve whole frame.'),
 ('fade_to_black',217,222,'Full-field white/gray fades down. Entire frame protected; no replacement lettering should persist.'),
 ('final_black',223,223,'Uniform RGB black at 9743 ms; holds across seven final skip-picture objects through 9974 ms. Last duration endpoint not encoded/proven.')]
phase_by_n={n:key for key,start,end,_ in phases for n in range(start,end+1)}
assert sorted(phase_by_n)==list(range(224))
F=[0,0,640,480];NOTICE=[120,392,520,440]
def bbox(mask,pad=0):
 yy,xx=np.where(mask)
 if not len(xx):return None
 return [max(0,int(xx.min())-pad),max(0,int(yy.min())-pad),min(640,int(xx.max()+1)+pad),min(480,int(yy.max()+1)+pad)]
def complement(r):
 if not r:return [F]
 x0,y0,x1,y1=r
 return [q for q in [[0,0,640,y0],[0,y1,640,480],[0,y0,x0,y1],[x1,y0,640,y1]] if q[2]>q[0] and q[3]>q[1]]
def nearlogo(n,a):
 if n==0 or n>=216:return None,'none_whole_frame_protected'
 if n<=25:return F,'full_frame_early_cropped_logo_uncertainty'
 if n<=29:return bbox(a.max(2)>3,12),'per_frame_signal_threshold_3_plus_12px_not_a_matte'
 if n<=38:return F,'full_frame_uncertainty_logo_and_ring_overlap'
 if n<=45:return [32,24,612,382],'manual_broad_envelope_not_layer_separation'
 if n<=51:return [40,36,600,368],'manual_settled_logo_envelope_ring_remains'
 if n<=180:return bbox((a.max(2)>40)&(np.indices(a.shape[:2])[0]<390),8),'per_frame_top390_signal_threshold_40_plus_8px_not_a_matte'
 if n<=184:return [32,20,606,388],'manual_logo_envelope_film_edge_separate_only_coarsely'
 if n<=195:return [32,24,612,400],'manual_moving_logo_envelope_burn_inside_it_unresolved'
 if n<=211:return [20,0,636,448],'broad_fragment_envelope_crosses_protected_notice_uncertain'
 return F,'full_frame_uncertainty_during_washout'
rows=[]
for f in frames:
 n=f['decode_index'];a=np.asarray(Image.open(OUT/f['file']));r,method=nearlogo(n,a)
 protected=[]
 if 44<=n<=215:protected.append(dict(kind='copyright_notice_guard',bbox=NOTICE,meaning='Preserve this same-source-frame crop and its original fade, damage and occlusion. Do not paste an earlier pristine copyright over the burn. Guard starts before positively identified notice.'))
 if 44<=n<=156:protected.append(dict(kind='trademark_guard',bbox=[514,212,560,248],meaning='Preserve source TM pixels; broad guard overlaps nearby logo/background and is not a segmented trademark matte.'))
 elif 157<=n<=215:protected.append(dict(kind='trademark_uncertainty_guard',bbox=[508,190,580,276],meaning='Motion/burn can hide or smear TM; preserve source composite, no reconstructed mark approved.'))
 if n>=216 or n==0:protected.append(dict(kind='whole_frame',bbox=F,meaning='No title edit proposed.'))
 effect=[]
 if 30<=n<=51:effect.append(dict(kind='entrance_fire_composite',bbox=F,status='Unresolved; ring/glow/logo/background mix. No exact independent flames recovered.'))
 if 181<=n<=215:
  effect += [dict(kind='film_top_strip_guard',bbox=[0,0,640,50],status='Protected source effect, can overlap moving logo.'),dict(kind='film_right_edge_guard',bbox=[584,0,640,480],status='Protected source effect, can overlap logo/washout.')]
 if 185<=n<=215:effect.append(dict(kind='burn_composite_uncertainty',bbox=F,status='Unresolved flattened burn/holes/letters/background. Review every frame; full-frame envelope is uncertainty, not an editable layer.'))
 row=dict(f,phase=phase_by_n[n],candidate_logo_review_bbox=r,candidate_method=method,approved_write_mask=None,protected_regions=protected,effect_regions=effect,outside_candidate_no_write_rectangles=complement(r),inner_background_status='Background and holes inside candidate remain protected but unsegmented; no adopted text-free comparison reference.',measurements=dict(fullframe_maxrgb_gt3_bbox=bbox(a.max(2)>3),fullframe_maxrgb_gt12_bbox=bbox(a.max(2)>12),top390_maxrgb_gt40_bbox=bbox((a.max(2)>40)&(np.indices(a.shape[:2])[0]<390)),rgb_min=int(a.min()),rgb_max=int(a.max())),overlap_flags=dict(entrance_effect_over_logo=30<=n<=51,burn_over_logo=185<=n<=215,notice_entrance_effect_uncertain=44<=n<=51,notice_burn_overlap_uncertain=185<=n<=215,notice_burn_clear_visual_evidence=195<=n<=204,film_edge_logo_overlap_uncertain=181<=n<=215),claim='Provisional review regions only; not human design approval, alpha extraction, clean plate, unchanged round trip, codec validation or runtime evidence.')
 rows.append(row)
bypts={r['normalized_pts_ms']:r for r in rows}
objects=[x for x in audit['asf_payloads'] if x['stream']==2 and x['object_offset']==0]
assert len(objects)==300
schedule=[];active=None
for i,obj in enumerate(objects):
 pts=obj['normalized_ms'];fresh=pts in bypts
 if fresh:active=bypts[pts]
 assert active is not None
 if not fresh:assert obj['object_size']==6
 schedule.append(dict(source_object_index=i,source_object_number=obj['object'],asf_packet_index=obj['packet'],source_raw_presentation_ms=obj['presentation_ms'],source_normalized_pts_ms=pts,next_source_object_pts_ms=objects[i+1]['normalized_ms'] if i+1<len(objects) else None,kind='new_picture' if fresh else 'intentional_skip_picture',display_model='Hold most recent decoded picture; Xbox rendering/completion unverified',display_decode_index=active['decode_index'],display_picture_pts_ms=active['normalized_pts_ms'],display_picture_file=active['file'],phase=active['phase'],source_payload_bytes=obj['object_size'],small_skip_payload_hex=obj.get('small_payload_hex') if not fresh else None))
assert sum(s['kind']=='new_picture' for s in schedule)==224
assert sum(s['kind']=='intentional_skip_picture' for s in schedule)==76
for r in rows:
 os=[o for o in schedule if o['display_decode_index']==r['decode_index']]
 r['source_object_indices_using_picture']=[o['source_object_index'] for o in os]
 r['source_pts_using_picture_ms']=[o['source_normalized_pts_ms'] for o in os]
 r['display_interval_end_exclusive_ms']=os[-1]['next_source_object_pts_ms']
 r['last_source_object_pts_using_picture_ms']=os[-1]['source_normalized_pts_ms']
phase_rows=[]
for key,start,end,note in phases:
 os=[o for o in schedule if o['phase']==key]
 phase_rows.append(dict(id=key,first_decode_index=start,last_decode_index=end,first_source_pts_ms=os[0]['source_normalized_pts_ms'],last_source_object_pts_ms=os[-1]['source_normalized_pts_ms'],end_exclusive_ms=os[-1]['next_source_object_pts_ms'],new_picture_count=end-start+1,timed_object_count=len(os),skip_object_count=sum(o['kind']=='intentional_skip_picture' for o in os),observation=note,boundary_confidence='Analyst visual bins; source PTS exact, semantic onset can be earlier than first identified evidence.'))
result=dict(schema='kung_fu_chaos_title_region_plan_001',status='provisional_diagnostic_only',source=dict(path=SRC.relative_to(ROOT).as_posix(),sha256_before=EXPECTED,sha256_after=sha(SRC),bytes=SRC.stat().st_size),coordinates=dict(width=640,height=480,origin='top-left',bbox='[x0,y0,x1,y1], integer pixels, x1/y1 exclusive'),timing=dict(source_time_base='1/1000 seconds',raw_asf_minus_preroll_ms=6486,timed_objects=300,new_pictures=224,skip_pictures=76,last_video_object_pts_ms=9974,decoded_audio_endpoint_seconds=10.098526077,no_retime_to_seconds=12.970,final_display_interval_endpoint='Unknown; preserve source schedule and audio tail, do not infer 9743+33 ms is movie completion.'),scope=dict(target_asset='English title WMV only',other_localized_video_variants='Not analyzed here; no whole-game graphics population closure claimed.',concept_adopted=False,source_modified=False,independent_effect_layers_recovered=False,adopted_clean_plate=False,authorized_pixel_write_masks=0,runtime_tested=False,unchanged_codec_roundtrip_tested=False),phases=phase_rows,decoded_frames=rows,timed_objects=schedule)
assert result['source']['sha256_after']==EXPECTED
(OUT/'region_plan.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
with (OUT/'timed_object_schedule.csv').open('w',newline='',encoding='utf8') as f:
 w=csv.DictWriter(f,fieldnames=list(schedule[0]));w.writeheader();w.writerows(schedule)
font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',16)
(OUT/'annotated').mkdir(exist_ok=True)
representatives=[0,15,26,29,30,36,41,46,51,52,60,82,83,156,157,174,181,185,192,195,201,208,214,216,222,223]
for n in representatives:
 r=rows[n];im=Image.open(OUT/r['file']).convert('RGB');d=ImageDraw.Draw(im)
 if r['candidate_logo_review_bbox']:d.rectangle(r['candidate_logo_review_bbox'],outline=(0,255,255),width=3)
 for pr in r['protected_regions']:d.rectangle(pr['bbox'],outline=(255,70,180),width=2)
 for ef in r['effect_regions']:
  if ef['kind'].endswith('_guard'):d.rectangle(ef['bbox'],outline=(255,200,0),width=2)
 canv=Image.new('RGB',(640,544),(24,24,24));canv.paste(im,(0,0));d=ImageDraw.Draw(canv);d.text((5,484),f'n={n:03d} PTS={r["normalized_pts_ms"]}ms  {r["phase"]}',fill='white',font=font);d.text((5,505),'CYAN=review only  PINK=protected  YELLOW=film edge',fill='white',font=font);d.text((5,524),'NO APPROVED MASK; RGB EFFECT LAYERS NOT RECOVERED',fill='white',font=font);canv.save(OUT/'annotated'/f'regions_n{n:03d}_pts{r["normalized_pts_ms"]:05d}.png')
for b in range(0,len(representatives),8):
 ns=representatives[b:b+8];sheet=Image.new('RGB',(1280,4*272),(24,24,24))
 for j,n in enumerate(ns):
  im=Image.open(OUT/'annotated'/f'regions_n{n:03d}_pts{rows[n]["normalized_pts_ms"]:05d}.png');im=im.resize((640,544))
  # 2 columns of full-size frames; no visual squashing.
  if j==0:sheet=Image.new('RGB',(1280,544*((len(ns)+1)//2)),(24,24,24))
  sheet.paste(im,((j%2)*640,(j//2)*544))
 sheet.save(OUT/f'annotated_contact_{b//8+1:02d}.jpg',quality=95)
# Reproducible source-only onset strip; enhancement is diagnostic, not a new game asset.
s=Image.new('RGB',(1280,8*110),(25,25,25));d=ImageDraw.Draw(s)
for i,n in enumerate(range(42,50)):
 im=Image.open(OUT/frames[n]['file']).crop((0,390,640,440));s.paste(im,(0,i*110));s.paste(ImageEnhance.Brightness(im).enhance(6),(640,i*110));d.text((5,i*110+60),f'n={n} PTS={frames[n]["normalized_pts_ms"]}ms | source left, brightness x6 diagnostic right',font=font,fill='white')
s.save(OUT/'copyright_onset_diagnostic.png')
for name,indices in [('onset',list(range(44,57))),('jitter',list(range(160,185))),('burn',list(range(184,216)))]:
 sheet=Image.new('RGB',(640*3,500*((len(indices)+2)//3)),(30,30,30));d=ImageDraw.Draw(sheet)
 for i,n in enumerate(indices):
  im=Image.open(OUT/frames[n]['file']);x=i%3*640;y=i//3*500;sheet.paste(im,(x,y));d.text((x+5,y+480),f'n={n} PTS={frames[n]["normalized_pts_ms"]} ms',fill='white',font=font)
 sheet.save(OUT/f'detail_{name}.jpg',quality=94)
assert sha(SRC)==EXPECTED
assert json.loads((OUT/'region_plan.json').read_text())==result
print('Wrote 224 per-picture region records, 300 timed-object bindings,',len(phase_rows),'phase records; original unchanged:',sha(SRC))
