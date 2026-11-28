import pathlib,sys,json,hashlib,shutil,ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_runtime_corruption_002';sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av,numpy as np
from PIL import Image
S=pathlib.Path(r'C:\Users\akuma\kfc_iso016_corruption_evidence_001\image(2).png');shutil.copyfile(S,O/'runtime_user_original.png')
shot=Image.open(S).convert('RGB');print('size',shot.size)
crop=(50,65,1488,873)
refim=shot.crop(crop).resize((640,368),Image.Resampling.LANCZOS);refim.save(O/'runtime_normalized.png');ref=np.array(refim).astype(float)
candidate=P/'work/nc_intro_microsoft_tail_dummy_002/nc_intro_microsoft_wmv8_tail7.wmv';source=P/'work/nc_intro_subtitles_001/source_verified.wmv'
ident={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (S,candidate,source)}
scores=[];best=None
c=av.open(str(candidate));c.streams.video[0].codec_context.thread_count=1
for i,f in enumerate(c.decode(video=0)):
 t=float(f.pts*f.time_base)
 if t<=12:
  a=f.to_ndarray(format='rgb24');score=float(np.mean((a[:240].astype(float)-ref[:240])**2));scores.append([score,i,t,f.pts])
  if best is None or score<best[0]:best=(score,i,t,f.pts,a)
 else:break
Image.fromarray(best[4]).save(O/'offline_candidate_nearest.png')
c.close();c=av.open(str(source));c.streams.video[0].codec_context.thread_count=1;srcbest=None
for i,f in enumerate(c.decode(video=0)):
 t=float(f.pts*f.time_base);d=abs(t-best[2])
 if srcbest is None or d<srcbest[0]:srcbest=(d,i,t,f.to_ndarray(format='rgb24'))
 if t>best[2]+0.1:break
Image.fromarray(srcbest[3]).save(O/'offline_source_nearest.png');c.close()
err=np.mean(np.abs(best[4].astype(float)-ref),axis=2)
result={'identities':ident,'screenshot_size':shot.size,'movie_crop_xyxy':crop,'comparison':'RGB MSE upper 240 rows after Lanczos resize to 640x368; approximate screenshot geometry','candidate_best':best[:4],'top10':sorted(scores)[:10],'source_closest_pts':[srcbest[1],srcbest[2]],'row_mean_abs_error':np.mean(err,axis=1).tolist()}
(O/'screenshot_match.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k!='row_mean_abs_error'},indent=2))
