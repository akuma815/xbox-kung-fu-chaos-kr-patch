import json
from pathlib import Path
import numpy as np
from PIL import Image
import alpha_bc3 as codec
from resize_policy import convert_canvas,prepare_artwork_canvas,STRICT,CONTAIN
O=Path(__file__).resolve().parent;R=O.parents[1]
def check(v,m):
 if not v:raise AssertionError(m)
# Native target-size 3:1 input must survive byte-for-byte, including transparent RGB.
a=np.arange(96*32*4,dtype=np.uint8).reshape(32,96,4);im=Image.fromarray(a);out=convert_canvas(im,policy=CONTAIN);q=np.array(out)
check(np.array_equal(q[:,16:112],a),'target-size contents changed');check(not q[:,:16].any() and not q[:,112:].any(),'side padding')
# Uniform 2x reduction: 24x24 central opaque square remains 12x12 at alpha>=128.
high=Image.new('RGBA',(192,64),(31,222,9,0));high.paste((255,255,255,255),(84,20,108,44))
r=convert_canvas(high,policy=CONTAIN);ar=np.array(r);coords=np.argwhere(ar[:,:,3]>=128);lo=coords.min(axis=0);hi=coords.max(axis=0)+1
check(tuple(hi-lo)==(12,12),'nonuniform scale');check(tuple(lo)==(10,58) and tuple(hi)==(22,70),'centering')
alt=np.array(high);alt[alt[:,:,3]==0,:3]=[255,0,99];check(convert_canvas(Image.fromarray(alt),policy=CONTAIN).tobytes()==r.tobytes(),'hidden RGB effect')
check(np.all(ar[:,:,:3][ar[:,:,3]>0]==255),'white edge fringe');check(not ar[:,:16].any() and not ar[:,112:].any(),'filtered padding changed')
# Fixed mask still rejects full-canvas content; conversion does not crop it away.
txd=(R/'extracted/jam/global_en/global_en.txd').read_bytes();s,e=codec.locate_native(txd);source=txd[s:e]
rejects=[]
for name,fn in [('aspect',lambda:convert_canvas(Image.new('RGBA',(128,32)),policy=CONTAIN)),('unknown_policy',lambda:convert_canvas(im,policy='auto')),('premultiplied',lambda:convert_canvas(im,policy=CONTAIN,alpha_mode='premultiplied')),('protected_spill',lambda:codec.prepare_payload(convert_canvas(Image.new('RGBA',(96,32),(255,255,255,255)),policy=CONTAIN),source)),('pre_restoration_spill',lambda:prepare_artwork_canvas(Image.new('RGBA',(96,32),(255,255,255,1)),source,policy=CONTAIN))]:
 try:fn()
 except ValueError:rejects.append(name)
 else:raise AssertionError('accepted '+name)
safe=Image.new('RGBA',(96,32));safe.paste((255,255,255,255),(40,8,56,24));prepared,policy_record=prepare_artwork_canvas(safe,source,policy=CONTAIN);check(policy_record['pre_restoration_alpha_spill_count']==0,'spill record');check(np.array(prepared)[8:24,56:72,3].min()==255,'interior changed');
native=codec.source_pixels(source);check(convert_canvas(native,policy=STRICT).tobytes()==native.tobytes(),'strict native no-op')
report={'status':'PASS','policy':CONTAIN,'source_aspect':[3,1],'uniform_resize':[96,32],'destination':[128,32],'placement':[16,0],'padding_left_right':[16,16],'source_native_bytes_preserved':True,'proportion_square_result':[12,12],'center_bounds':[58,10,70,22],'hidden_rgb_invariant':True,'white_edge_preserved':True,'strict_route_noop':True,'rejected':rejects,'pre_restoration_spill_gate':True,'scope':'Synthetic fixtures only, no artwork consumed or generated; no PNG/native output','code_sha256':{n:codec.H((O/n).read_bytes()) for n in ['resize_policy.py','test_resize_policy.py']}}
with (O/'resize_policy_report.json').open('w',encoding='utf8') as f:json.dump(report,f,indent=2)
print(json.dumps(report,indent=2))
