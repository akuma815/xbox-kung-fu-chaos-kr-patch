import sys,json
sys.dont_write_bytecode=True
import pipeline as p
import numpy as np
from PIL import Image,ImageDraw
D=p.O/'candidate_001';plan=json.loads((D/'write_plan.json').read_text('utf8'));t,j,m,ms,assets=p.baseline();out=(D/'global_en.txd').read_bytes();jam=(D/'global_en.group').read_bytes();rt=bytearray(out);rj=bytearray(jam)
for w in plan['writes']:
 a=w['txd_offset'];b=w['jam_offset'];new=bytes.fromhex(w['after_hex']);old=bytes.fromhex(w['before_hex']);p.require(out[a:a+16]==new and jam[b:b+16]==new,'Inverse source mismatch');rt[a:a+16]=old;rj[b:b+16]=old
p.require(bytes(rt)==t and bytes(rj)==j,'Inverse not exact')
sheet=Image.new('RGB',(560,6*220),(48,48,48));draw=ImageDraw.Draw(sheet);metrics={}
for row,name in enumerate(p.N):
 for col,bg in enumerate(['dark','light']):
  im=Image.open(D/(name+'_source_art_native_'+bg+'.png'));sheet.paste(im,(col*280,row*220+24));draw.text((col*280+4,row*220+4),name+' / '+bg+' / source, art, BC3',fill='white')
 a=assets[name];art=np.array(Image.open(p.R/plan['identities'][name]['path'])).astype(float);native=np.array(Image.open(D/(name+'_native.png'))).astype(float);mask=art[:,:,3]>0;delta=abs(native-art);alpha=delta[:,:,3];prem=abs(native[:,:,:3]*native[:,:,3,None]/255-art[:,:,:3]*art[:,:,3,None]/255)
 metrics[name]={'art_foreground_pixels':int(mask.sum()),'foreground_alpha_max_error':float(alpha[mask].max()),'foreground_alpha_mean_error':float(alpha[mask].mean()),'foreground_premultiplied_rgb_mean_error':float(prem[mask].mean()),'foreground_premultiplied_rgb_max_error':float(prem[mask].max()),'nonzero_art_pixels_decoded_to_zero_alpha':int(((native[:,:,3]==0)&mask).sum()),'transparent_art_pixels_decoded_to_nonzero_alpha':int(((native[:,:,3]>0)&~mask).sum()),'blocks_changed':sum(w['writer']==name for w in plan['writes'])}
p.png(D/'all_native_comparisons.png',sheet)
# Diagnostic resampling only; untouched native inputs/candidate retained. Unknown game sampler.
small=Image.new('RGB',(840,4*170+30),(48,48,48));draw=ImageDraw.Draw(small);draw.text((4,3),'DIAGNOSTICS ONLY: art / actual BC3; 38, 40, 48px; nearest and bilinear; no runtime proof',fill='white')
for row,name in enumerate(p.N[:4]):
 for col,(bg,label) in enumerate([(24,'dark'),(255,'light')]):
  for mode,(filt,fn) in enumerate([(Image.Resampling.NEAREST,'nearest'),(Image.Resampling.BILINEAR,'bilinear')]):
   x=col*420;y=30+row*170+mode*85;draw.text((x,y),name+' '+label+' '+fn,fill='white')
   for k,size in enumerate([38,40,48]):
    for v,im in enumerate([Image.open(p.R/plan['identities'][name]['path']),Image.open(D/(name+'_native.png'))]):
     diag=im.resize((size,size),filt);comp=Image.alpha_composite(Image.new('RGBA',diag.size,(bg,bg,bg,255)),diag).convert('RGB');small.paste(comp,(x+k*135+v*55,y+18))
    draw.text((x+k*135,y+68),str(size)+'px art / BC3',fill='white')
p.png(D/'rank_native_38_40_48.png',small);p.png(D/'rank_native_38_40_48_zoom2.png',small.resize((1680,1420),Image.Resampling.NEAREST))
p.js(D/'foreground_metrics.json',metrics)
p.js(D/'inverse_verification.json',{'restored_txd_sha256':p.H(bytes(rt)),'restored_jam_sha256':p.H(bytes(rj)),'source_byte_exact':True,'all_registered_writes_inverted':len(plan['writes'])})
print(json.dumps(metrics))
