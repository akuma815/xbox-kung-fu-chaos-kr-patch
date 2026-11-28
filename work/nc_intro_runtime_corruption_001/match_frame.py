import pathlib,sys,json
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_runtime_corruption_001';sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av,numpy as np
from PIL import Image
shot=Image.open(r'C:\Users\akuma\kfc_intro_corruption_evidence_001\image(1).png').convert('RGB').crop((18,64,1475,878)).resize((640,368));ref=np.array(shot)[:235].astype(float)
c=av.open(str(P/'work/nc_intro_complete_wmv_diagnostic_002/nine_card_q2.wmv'));c.streams.video[0].codec_context.thread_count=1
scores=[];best=None
for i,f in enumerate(c.decode(video=0)):
 if 243<=i<330:
  im=f.to_image();score=float(np.mean((np.array(im)[:235].astype(float)-ref)**2));scores.append((score,i,float(f.pts*f.time_base)))
  if best is None or score<best[0]:best=(score,i,float(f.pts*f.time_base),im)
 if i==330:break
best[3].save(O/'offline_candidate_nearest.png');(O/'screenshot_match.json').write_text(json.dumps({'crop':[18,64,1475,878],'metric':'RGB MSE upper235rows after resize640x368; approximate alignment, not exact runtimePTS','best':best[:3],'top5':sorted(scores)[:5]},indent=2),'utf-8');print(best[:3])
c=av.open(str(P/'work/nc_intro_subtitles_001/source_verified.wmv'));c.streams.video[0].codec_context.thread_count=1
for i,f in enumerate(c.decode(video=0)):
 if i==best[1]:f.to_image().save(O/'offline_source_nearest.png');break
