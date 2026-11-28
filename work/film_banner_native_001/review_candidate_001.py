import sys,json
sys.dont_write_bytecode=True
import pipeline as p
import numpy as np
from PIL import Image
D=p.O/'candidate_001';s=json.loads((p.O/'normalized_selection_001.json').read_text('utf8'));metrics={}
for name,rec in s['assets'].items():
 a=np.asarray(Image.open(p.R/rec['path']),dtype=float);b=np.asarray(Image.open(D/(name+'_native.png')),dtype=float);visible=(a[:,:,3]>0)|(b[:,:,3]>0);strong=(a[:,:,3]>=128)|(b[:,:,3]>=128);r={'visible_union_pixels':int(visible.sum()),'strong_union_pixels':int(strong.sum()),'alpha_visible_mean_error':float(abs(a[:,:,3]-b[:,:,3])[visible].mean()),'alpha_source_nonzero_became_zero':int(((a[:,:,3]>0)&(b[:,:,3]==0)).sum()),'alpha_source_opaque_no_longer_opaque':int(((a[:,:,3]==255)&(b[:,:,3]!=255)).sum()),'composites':{}}
 for bg in [24,255]:
  comp=lambda x:(x[:,:,:3]*x[:,:,3,None]+bg*(255-x[:,:,3,None]))/255
  e=abs(comp(a)-comp(b));y,x,c=np.unravel_index(e.argmax(),e.shape);r['composites'][str(bg)]={'visible_mean_error':float(e[visible].mean()),'strong_mean_error':float(e[strong].mean()),'visible_p95_channel_error':float(np.percentile(e[visible],95)),'max_error':float(e.max()),'worst_xy_channel':[int(x),int(y),int(c)],'source_rgba':a[y,x].astype(int).tolist(),'native_rgba':b[y,x].astype(int).tolist()}
 metrics[name]=r
p.js(D/'visible_error_metrics.json',metrics)
p.js(D/'visual_review.json',{'reviewer':'encoder agent','method':'Viewed all_native_comparisons.png at supplied native-size rows, both dark24 and white255 backgrounds; compared selected art to standards-decoded BC3 output, and original source to selected art.','finding':'Five Korean labels remain readable in this static comparison. Warm gradient and shadow treatment broadly survive BC3. Small local edge/color changes and partial-alpha fringe loss occur; no visible spill, original-text residue or native-canvas clipping was observed.','quality_limits':['Rounded GamjaFlower design is visibly unlike the original angular brush lettering, and Korean words occupy much less horizontal space, especially the 512-wide wrap asset. These were already declared provisional by the parent selection.','New glyph highlights have lower contrast on white than dark backgrounds; game background, modulation, animated sizing and readability remain untested.','BC3 is lossy. Worst per-channel composite errors reach about80/255 at isolated mixed-color blocks, while whole-canvas averages are diluted by transparent margins. Consult visible_error_metrics.json for foreground-specific metrics.','Small decorative void/fringe changes remain possible and no numeric error threshold constitutes artwork approval.'],'status':'STATIC_COMPRESSION_COMPARISON_ONLY_NOT_HUMAN_APPROVAL','runtime':'NOT_RUN'})
print(json.dumps({k:{'visible_pixels':v['visible_union_pixels'],'dark_visible_mean':v['composites']['24']['visible_mean_error'],'light_visible_mean':v['composites']['255']['visible_mean_error']} for k,v in metrics.items()},indent=2))
