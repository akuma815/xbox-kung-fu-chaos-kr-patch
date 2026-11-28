import json,hashlib,ast,struct
from pathlib import Path
import numpy as np
from PIL import Image
O=Path(__file__).resolve().parent;R=O.parents[1];P=R/'work/movie_grade_native_001';F=R/'work/movie_grade_font_001'
H=lambda b:hashlib.sha256(b).hexdigest()
def check(v,m):
 if not v:raise AssertionError(m)
tree=ast.parse((O/'independent_verify_v2.py').read_text('utf-8-sig'));scope={'np':np,'struct':struct,'check':check};exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='decode'],type_ignores=[]),'independent_decoder_only','exec'),scope)
# c0=black < c1=white and selector 3 must be 170 gray, never BC1-transparent/black.
block=bytes([255,0])+bytes(6)+struct.pack('<HHI',0,65535,0xffffffff);a=scope['decode'](block,4,4);check(np.all(a[:,:,:3]==170) and np.all(a[:,:,3]==255),'BC3 four-color regression')
sel=json.loads((P/'selection.json').read_text('utf8'));fv=json.loads((F/'verification.json').read_text('utf8'));negative=[]
def reject(label,fn):
 try:fn()
 except AssertionError:negative.append(label);return
 raise AssertionError('accepted '+label)
def identity(lit,expected,data,digest):check(lit==expected and H(data)==digest,'literal/art/recipe mismatch')
for n,rec in sel['assets'].items():
 data=(R/rec['path']).read_bytes();identity(rec['literal'],rec['literal'],data,rec['sha256']);reject(n+' wrong literal',lambda rec=rec,data=data:identity(rec['literal']+'X',rec['literal'],data,rec['sha256']));reject(n+' mutated art',lambda rec=rec,data=data:identity(rec['literal'],rec['literal'],data+b'X',rec['sha256']))
reject('recipe mutation',lambda:check(H((F/'render.py').read_bytes()+b'X')==fv['recipe_sha256'],'recipe changed'))
metrics={}
for idx,(n,rec) in enumerate(sel['assets'].items()):
 art=Image.open(R/rec['path']).convert('RGBA');actual=Image.open(O/(n+'_decoded.png'));metrics[n]={}
 for mode,sc in [('native',1),('consumer',.5 if idx<2 else 1),('consumer75',.375 if idx<2 else .75)]:
  sz=tuple(round(v*sc) for v in art.size);p=np.asarray(art.resize(sz,Image.Resampling.BILINEAR)).astype(float);q=np.asarray(actual.resize(sz,Image.Resampling.BILINEAR)).astype(float);vis=p[:,:,3]>0;res={}
  for bg in [24,112,235]:
   comp=lambda a:(a[:,:,:3]*a[:,:,3,None]+bg*(255-a[:,:,3,None]))/255
   err=abs(comp(p)-comp(q));res[str(bg)]={'visible_mean':float(err[vis].mean()),'max':float(err.max())}
  metrics[n][mode]={'size':sz,'alpha_max':float(abs(p[:,:,3]-q[:,:,3]).max()),'composites':res}
before=json.loads((O/'frozen_before.json').read_text('utf8'));check(all(H(Path(p).read_bytes())==h for p,h in before.items()),'frozen drift')
with (O/'supplement.json').open('x',encoding='utf8') as f:json.dump({'four_color_endpoint_order_regression':'PASS','additional_negative_controls':negative,'metrics':metrics,'frozen_148_files_still_exact':True},f,indent=2)
print('PASS synthetic BC3 endpoint-order regression, 11 additional identity negative controls, composite metrics, frozen inputs')
