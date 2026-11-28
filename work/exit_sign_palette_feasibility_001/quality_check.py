import json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
W=Path(__file__).parent;P=W.parent/'exit_sign_proposal_001';out=[]
for name in ('sci_exit','scics_exit'):
 src=np.array(Image.open(P/f'{name}_mip0_original.png'));tgt=np.array(Image.open(P/f'{name}_mip0_proposed.png'));ink=np.all(tgt[:,:,:3]==[123,133,130],2);rect=np.zeros(ink.shape,bool);rect[29:36,24:39]=True
 frame=np.zeros(ink.shape,bool);frame[27,16:50]=True;frame[39,16:50]=True;frame[27:40,16]=True;frame[27:40,49]=True
 for variant in ('exact','expanded'):
  sim=np.array(Image.open(W/f'{name}_mip0_{variant}_decoded_SIMULATION.png'));observed=(sim[:,:,:3].mean(2)>=80)&rect;assert np.array_equal(observed,ink)
  changed=np.any(src!=sim,2);pixels=[{'xy':[int(x),int(y)],'source':src[y,x].tolist(),'decoded':sim[y,x].tolist()} for y,x in np.argwhere(changed&frame)]
  if variant=='exact':assert not pixels
  out.append({'asset':name,'variant':variant,'threshold_mean_RGB':80,'glyph_pixels':int(ink.sum()),'missing':int((ink&~observed).sum()),'extra':int((observed&~ink).sum()),'ink_mean_range':[float(sim[ink,:3].mean(1).min()),float(sim[ink,:3].mean(1).max())],'background_max_mean':float(sim[rect&~ink,:3].mean(1).max()),'frame_changes':pixels})
(W/'quality.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(W.iterdir()) if p.is_file() and p.name!='output_hashes.json'}
(W/'output_hashes.json').write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in hashes.items() if k in ('REPORT.md','fit_palette.py','evidence.json','quality.json','sci_exit_native_enlarged_comparison.png')},indent=2))
