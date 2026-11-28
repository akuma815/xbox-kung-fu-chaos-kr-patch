import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
import verify as v
from PIL import Image
import numpy as np
from resize_policy import convert_canvas,prepare_artwork_canvas,CONTAIN,STRICT
import prepare_current_candidate as p
R=v.R;O=Path(__file__).resolve().parent;P=R/'work/locked_label_native_codec_001';C=P/'current_baseline_noop_002'
db=(R/'work/expanded_font_dictionary_007_three_font/assets/global_en.txd').read_bytes();gb=(R/'work/expanded_text_resources_006/global_en.group').read_bytes();a,z=v.native(db);src=db[a:z]
plan=json.loads((C/'write_plan.json').read_text('utf8'));cd=(C/'global_en.txd').read_bytes();cg=(C/'global_en.group').read_bytes()
result={'persisted_noop':v.verify(db,gb,cd,cg,plan['writes']),'producer_reverify':p.verify_final(cd,cg,plan)}
v.req(cd==db and cg==gb and not plan['writes'],'not exact noop')
# Native 3:1 random bytes prove all original coordinates preserved including corners.
rng=np.random.default_rng(208);raw=rng.integers(0,256,(32,96,4),dtype=np.uint8);q=np.array(convert_canvas(Image.fromarray(raw),policy=CONTAIN))
v.req(np.array_equal(q[:,16:112],raw) and not q[:,:16].any() and not q[:,112:].any(),'native full canvas/padding')
# Constant near-transparent high-resolution input proves no alpha=1 threshold.
high=Image.new('RGBA',(192,64),(255,255,255,1));q=np.array(convert_canvas(high,policy=CONTAIN));v.req(np.all(q[:,16:112,3]==1) and np.all(q[:,16:112,:3]==255),'alpha one threshold/fringe')
rejects=[]
for x,y in [(0,0),(95,0),(0,31),(95,31),(42,3),(42,28)]:
 im=Image.new('RGBA',(96,32));im.putpixel((x,y),(255,255,255,1))
 try:prepare_artwork_canvas(im,src,policy=CONTAIN)
 except ValueError as e:v.req('spills' in str(e),'unexpected rejection');rejects.append([x,y])
 else:raise ValueError('alpha one spill accepted')
# Opaque image has nonzero output at every resized interior coordinate, no crop repair.
im=Image.new('RGBA',(192,64),(123,45,67,255));q=np.array(convert_canvas(im,policy=CONTAIN));v.req(np.all(q[:,16:112,3]==255),'full-canvas coverage')
# Safe interior accepted; all protected original bytes copied only after spill check.
im=Image.new('RGBA',(96,32));im.putpixel((40,12),(255,255,255,1));safe,record=prepare_artwork_canvas(im,src,policy=CONTAIN);ar=np.array(safe);old=np.array(v.c.source_pixels(src));mask=np.ones((32,128),bool);mask[4:28,12:116]=False
v.req(np.array_equal(ar[mask],old[mask]) and tuple(ar[12,56])==(255,255,255,1),'safe alpha one/protected restoration')
result['contain_checks']={'native_all_pixels_exact':True,'center':[16,0],'padding':[16,16],'high_resolution_alpha_one_retained':True,'full_canvas_coverage':True,'alpha_one_spill_rejections':rejects,'safe_alpha_one_preserved':True,'protected_rgba_exact':True}
result['identities']={str(f.relative_to(R)):v.H(f.read_bytes()) for f in [P/'resize_policy.py',P/'resize_policy_report.json',P/'prepare_current_candidate.py',C/'write_plan.json',C/'verification.json',Path(__file__)]}
print(json.dumps(result,indent=2))
