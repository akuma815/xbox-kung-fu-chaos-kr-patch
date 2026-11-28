import pathlib,json,hashlib,sys
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=pathlib.Path(__file__).parent;sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for sub in ['nc_intro_partial_preview_001','nc_intro_partial_preview_002']:
 b=P/'work'/sub
 for name,m in json.loads((b/'artifact_manifest.json').read_text('utf-8')).items():assert sha(b/name)==m['sha256'],name
v=json.loads((O/'verification.json').read_text('utf-8'));old=json.loads((P/'work/nc_intro_partial_preview_002/verification.json').read_text('utf-8'))
for cue in old['cues']:assert cue==next(c for c in v['cues'] if c['cue_id']==cue['cue_id'])
def packets(p):
 c=av.open(str(p));r=[(x.pts,x.dts,x.duration,str(x.time_base),hashlib.sha256(bytes(x)).hexdigest()) for x in c.demux(audio=0) if x.size];c.close();return r
assert packets(P/'work/nc_intro_partial_preview_002/nc_intro_partial_review.mp4')==packets(O/'nc_intro_complete_review.mp4')
v.update(previous_001_002_manifest_files_unchanged=True,existing_seven_cue_frame_masks_identical=True,aac_packets_and_timing_identical_to_preview002=True,visual_review={'method':'Actual decoded individual 3a/3b screenshots and complete actual contact sheet inspected','all_nine_cards_seen':True,'no_clipping_or_glyph_omission_seen':True,'normal_speed_playback_or_listening':False})
(O/'verification.json').write_text(json.dumps(v,ensure_ascii=False,indent=2),'utf-8')
files={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in O.iterdir() if p.is_file() and p.name!='artifact_manifest.json'}
(O/'artifact_manifest.json').write_text(json.dumps(files,ensure_ascii=False,indent=2),'utf-8')
for name in ['nc_intro_complete_review.mp4','검토안내.txt','actual_preview_contact_sheet.jpg','preview_frame_300_10.010s.png','preview_frame_370_12.346s.png']:print(name,files[name])
