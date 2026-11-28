"""Build isolated reviewed font-label TXD/JAM candidate; never writes an ISO."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
import alpha_bc3 as c
import prepare_current_candidate as pipeline
from resize_policy import prepare_artwork_canvas,STRICT
from bc3_reference import decode_bc3
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
ART=R/'work/locked_label_font_001/fe_locked_ko.png'
EXPECTED='e74700bef574487a2cf17355de7396fb0245eac6c07ed99ae8339cf08b3a2b21'
OUT=O/'font_candidate_001'
require=c.require;H=c.H

def main():
 require(H(ART.read_bytes())==EXPECTED,'Reviewed art file drift')
 image=Image.open(ART);image.load();require(image.mode=='RGBA' and image.size==(128,32),'Reviewed dimensions/format drift')
 require(image.getchannel('A').getbbox()==(41,4,87,28),'Reviewed alpha bounds drift')
 identity={'reviewed_path':str(ART),'file_sha256':EXPECTED,'rgba_sha256':H(image.tobytes())}
 txd,jam,member,members,s,e=pipeline.baseline();source=txd[s:e]
 noop_plan,noop_payload=pipeline.create_plan();noop=pipeline.verify_final(txd,jam,noop_plan)
 require(noop_payload==source and not noop_plan['writes'] and noop['changed_bytes']==0,'Baseline no-op')
 plan,payload=pipeline.create_plan(image,identity,layout_policy=STRICT)
 plan2,payload2=pipeline.create_plan(image,identity,layout_policy=STRICT);require(plan==plan2 and payload==payload2,'Candidate repeatability')
 prepared,layout=prepare_artwork_canvas(image,source,policy=STRICT)
 require(layout==plan['layout'],'Layout repeatability')
 evidence=pipeline.materialize_create_only(OUT,plan,payload)
 native=Image.frombytes('RGBA',(128,32),decode_bc3(payload,128,32))
 pillow=Image.frombytes('RGBA',(128,32),payload,'bcn',(3,'DXT5'))
 p=np.array(prepared).astype(int);n=np.array(native).astype(int);delta=np.abs(np.array(pillow).astype(int)-n)
 require(int(delta.max())<=1,'Independent decode disagreement')
 outside=np.ones((32,128),bool);outside[4:28,12:116]=False
 require(np.array_equal(n[outside],np.frombuffer(decode_bc3(source,128,32),np.uint8).reshape(32,128,4)[outside]),'Protected pixels')
 metrics={'alpha_max_error':int(abs(p[:,:,3]-n[:,:,3]).max()),'alpha_mean_error':float(abs(p[:,:,3]-n[:,:,3]).mean()),'independent_pillow_max_delta':int(delta.max()),'source_art_alpha_bbox':list(image.getchannel('A').getbbox()),'native_alpha_bbox':list(native.getchannel('A').getbbox()),'native_alpha_values':sorted(set(native.getchannel('A').tobytes())),'composites':{}}
 for bg in [0,24,255]:
  def composite(a):return (a[:,:,:3]*a[:,:,3,None]+bg*(255-a[:,:,3,None]))/255
  diff=abs(composite(p)-composite(n));metrics['composites'][str(bg)]={'max_error':float(diff.max()),'mean_error':float(diff.mean())}
 # Raw decoded RGBA, plus labeled-by-filename technical composites only.
 with (OUT/'fe_locked_native.png').open('xb') as f:native.save(f,format='PNG')
 for name,bg in [('fe_locked_native_dark.png',24),('fe_locked_native_black.png',0),('fe_locked_native_white.png',255)]:
  preview=Image.alpha_composite(Image.new('RGBA',(128,32),(bg,bg,bg,255)),native).convert('RGB')
  with (OUT/name).open('xb') as f:preview.save(f,format='PNG')
 # Comparison rows, each kept at actual native 128x32 size; no label/art repainting.
 comparison=Image.new('RGB',(128,96),(24,24,24))
 for i,im in enumerate([c.source_pixels(source),prepared,native]):comparison.paste(Image.alpha_composite(Image.new('RGBA',(128,32),(24,24,24,255)),im).convert('RGB'),(0,i*32))
 with (OUT/'comparison_source_art_native_dark.png').open('xb') as f:comparison.save(f,format='PNG')
 with (OUT/'fe_locked.bc3').open('xb') as f:f.write(payload)
 manifest={'status':'DEVELOPMENT_CANDIDATE_NOT_SELECTED','art':identity,'layout':layout,'baseline_noop':noop,'candidate_verification':evidence,'metrics':metrics,'repeatability':True,'art_provenance_report_sha256':H((ART.parent/'verification.json').read_bytes()),'producer_script_sha256':H(Path(__file__).read_bytes()),'files':{p.name:{'bytes':p.stat().st_size,'sha256':H(p.read_bytes())} for p in sorted(OUT.iterdir()) if p.is_file()},'limits':['No ISO produced or edited','Original and dictionary007/resource006 unchanged','No upload','Native visual and independent container review pending','Not runtime or release approval']}
 with (OUT/'manifest.json').open('x',encoding='utf8') as f:json.dump(manifest,f,indent=2)
 # Re-read immutable baselines once more after complete output.
 pipeline.baseline()
 print(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
