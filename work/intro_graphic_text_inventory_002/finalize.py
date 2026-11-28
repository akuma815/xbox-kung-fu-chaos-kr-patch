import pathlib,json,hashlib
from PIL import Image,ImageChops
D=pathlib.Path(__file__).parent;P=D.parent/'intro_en_transcription_001';O=D.parent/'intro_graphic_text_inventory_001';R=D.parent.parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,o):(D/n).write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
frames=J(D/'frames.json');f={r['frame']:r for r in frames};old=J(O/'samples.json');allframes=J(P/'ffmpeg_video_frames.json')
# Stable complete-wording windows. End denotes first excluded transition frame PTS.
rows=[('production',151,196,[40,308,600,350]),('film_credit',202,206,[275,308,605,350]),('master',468,470,[340,272,605,312]),('candi',696,699,[42,285,310,327]),('xui',696,699,[350,12,605,50]),('ninja',842,849,[40,220,295,262]),('chop',1137,1140,[42,331,310,363]),('monkey',1137,1140,[350,6,605,38]),('captain',1480,1483,[40,310,310,352]),('lucy',1480,1483,[350,12,605,50])]
cues=[]
for id,a,b,box in rows:
 cues.append({'id':id,'candidate_in_frame':a,'candidate_out_frame_exclusive':b,'in_pts_ms':f[a]['pts'],'out_pts_ms':f[b]['pts'],'candidate_duration_seconds':round((f[b]['pts']-f[a]['pts'])/1000,3),'basis':'Complete source wording, before selected transition onset; conservative review window, not adopted Korean reading cue. PTS hold-until-next-frame is a playback model not runtime evidence.','boundary_evidence':[f[n] for n in [a-1,a,b-1,b]],'candidate_region_xyxy':box,'region_status':'Source-coordinate visual free-space candidate on protected textured background; no font measurement, caption drawing or permission to cover pixels. Applicable only to this candidate window, not entering/exiting card.','region_height':box[3]-box[1]})
save('candidate_cues_and_regions.json',cues)
current=set(r['frame'] for r in frames[144:]);prior=set(r['frame'] for r in old);union=current|prior
save('coverage.json',{'source_frames':1544,'decoded_saved_frames':len(frames),'decoded_ranges_pts_seconds':J(D/'ranges.json'),'current_reviewed_frames':sorted(current),'current_reviewed_count':len(current),'method':'All frames on displayed half-size sheets04..15; 28 native boundary images reviewed. Sheets01..03 saved but not visually reviewed; early emblem not needed for ten English cues.','prior_reviewed_count':len(prior),'cumulative_reviewed_count':len(union),'cumulative_reviewed_percent':100*len(union)/1544,'cumulative_unreviewed_count':1544-len(union),'cumulative_indices':sorted(union),'no_exhaustive_text_claim':True})
checks=[]
for o in old:
 if o['frame'] in f:
  n=f[o['frame']];eq=ImageChops.difference(Image.open(O/o['file']).convert('RGB'),Image.open(D/n['file']).convert('RGB')).getbbox() is None;assert eq;checks.append({'frame':o['frame'],'pixel_equal':eq})
save('overlap_pixel_check.json',checks)
manifest=J(O/'artifact_hashes.json');bad=[p for p,h in manifest.items() if H(O/p)!=h];assert not bad;save('inventory001_preservation.json',{'manifest_sha256':H(O/'artifact_hashes.json'),'checked_files':len(manifest),'all_unchanged':True})
pins=J(D/'input_pins.json');s=R/'extracted/jam/front_end_en/specialtrailer.fes';g=R/'work/expanded_text_resources_005/spacing2/front_end_en.group';pins[str(s)]=H(s);pins[str(g)]=H(g);save('input_pins.json',pins);save('input_integrity_after.json',{p:{'before':h,'after':H(pathlib.Path(p)),'unchanged':H(pathlib.Path(p))==h} for p,h in pins.items()})
print('cues',len(cues),'reviewed',len(current),'union',len(union),'overlap',len(checks),'001 unchanged files',len(manifest))
