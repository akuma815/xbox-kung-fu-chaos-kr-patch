from pathlib import Path
import json, hashlib, subprocess
import numpy as np
from PIL import Image
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=HERE/'measurements.json'
if OUT.exists(): raise FileExistsError(OUT)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
reg=ROOT/'work/title_region_plan_001'
m=json.loads((reg/'extraction_manifest.json').read_text())
inputs=[ROOT/'extracted/disc/video/kfc_logo_en.wmv',ROOT/'work/title_layer_candidate_002/generated_001.png',ROOT/'work/analysis/title_timing_002.json',reg/'extraction_manifest.json',reg/'region_plan.json']
inputs+=sorted((ROOT/'extracted/disc/video').glob('kfc_logo_*.wmv'))
inputs+=sorted((ROOT/'extracted/jam').glob('front_end_*/attracttitle*.fes'))
pins={str(p.relative_to(ROOT)):sha(p) for p in inputs}
assert pins['extracted\\disc\\video\\kfc_logo_en.wmv']=='0063e3c1594b0770d6a33b0c16b3a9ccc3702acb5480cfa69526759caf9e1e40'
assert pins['work\\title_layer_candidate_002\\generated_001.png']=='d16d8dd8786f72230dd4d19068195a6a672bcd77fc4ff63d0ff7a6dba38fda1f'
frames=[]; selected=[]
regions={'top_strip':[0,0,640,32], 'left_strip':[0,32,32,358], 'gap_above_copyright':[120,360,520,392], 'title_review':[46,42,593,358], 'TM_guard':[514,212,560,248], 'copyright_guard':[120,392,520,440]}
for f in m['frames']:
 p=reg/f['file']; assert sha(p)==f['png_sha256']; a=np.asarray(Image.open(p).convert('RGB')); assert hashlib.sha256(a.tobytes()).hexdigest()==f['rgb24_sha256']
 n=f['decode_index']; frames.append({'n':n,'pts_ms':f['normalized_pts_ms'],'sha256':f['png_sha256']})
 if 52<=n<=156: selected.append(a)
 if n in [0,35,52,82,100,156,181,195,204,216,223]:
  d={}
  for name,(x0,y0,x1,y1) in regions.items():
   v=a[y0:y1,x0:x1]; maximum=v.max(axis=2); d[name]={'pixels':int(maximum.size),'exact_black_pixels':int((maximum==0).sum()),'maxrgb_gt3_pixels':int((maximum>3).sum()),'maxrgb_gt12_pixels':int((maximum>12).sum()),'max_value':int(v.max()),'mean_rgb':float(v.mean())}
  frames[-1]['region_diagnostics']=d
stack=np.stack(selected); stable_bright=(stack.max(axis=3).min(axis=0)>40)
x0,y0,x1,y1=regions['title_review']; persistent=int(stable_bright[y0:y1,x0:x1].sum())
logo=np.asarray(Image.open(inputs[1])); alpha=logo[:,:,3]; ys,xs=np.where(alpha>0)
exe=imageio_ffmpeg.get_ffmpeg_exe(); commands={}
for label,args in [('version',['-version']),('encoders',['-encoders']),('wmv2',['-h','encoder=wmv2']),('wmav2',['-h','encoder=wmav2']),('asf',['-h','muxer=asf']),('source',['-i',str(inputs[0])])]:
 cmd=[exe,'-hide_banner','-nostdin']+args; p=subprocess.run(cmd,capture_output=True,text=True,errors='replace',creationflags=subprocess.CREATE_NO_WINDOW); (HERE/(label+'.txt')).write_text(p.stdout+p.stderr,encoding='utf-8'); commands[label]={'argv':cmd,'returncode':p.returncode}
result={'status':'analysis_only_no_edit_no_encode','input_hashes_before':pins,'ffmpeg_sha256':sha(Path(exe)),'commands':commands,'validated_source_frames':frames,'region_definitions_not_masks':regions,'settled_temporal_test':{'first_n':52,'last_n':156,'decoded_count':len(selected),'title_region_pixels_always_maxrgb_gt40':persistent,'interpretation':'Temporal minimum cannot supply a clean plate for these persistent bright pixels. Threshold is diagnostic, not English segmentation.'},'logo':{'shape':list(logo.shape),'alpha_min':int(alpha.min()),'alpha_max':int(alpha.max()),'alpha_nonzero_bbox':[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]},'input_hashes_after':{str(p.relative_to(ROOT)):sha(p) for p in inputs}}
assert result['input_hashes_before']==result['input_hashes_after']
OUT.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8'); assert json.loads(OUT.read_text())==result
print(json.dumps({'verified_frames':len(frames),'temporal_test':result['settled_temporal_test'],'n82':frames[82]['region_diagnostics']},indent=2))
