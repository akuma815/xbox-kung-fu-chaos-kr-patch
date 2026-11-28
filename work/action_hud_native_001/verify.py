"""Read-only verifier by default. --record creates review evidence once; never edits binaries."""
import sys,json,copy,ast,io,collections
sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import pipeline as p
O=Path(__file__).resolve().parent;D=O/'candidate_001';R=p.R
plan=json.loads((D/'write_plan.json').read_text('utf8'));out=(D/'global_en.txd').read_bytes();jam=(D/'global_en.group').read_bytes()
p.require(p.apply(plan)==(out,jam),'Persisted candidate does not equal applied plan')
result=p.verify(plan,out,jam);t,j,m,ms,assets=p.baseline()
# Recreate the selected art from exact recipe function definitions only. Never run producer main.
v=json.loads((p.F/'verification.json').read_text('utf8'))
tree=ast.parse((p.F/'render.py').read_text('utf8'));defs=ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef)],type_ignores=[])
ns={'Image':Image,'ImageDraw':ImageDraw,'ImageFont':ImageFont,'ImageFilter':ImageFilter,'ImageChops':ImageChops,'fonts':v['fonts'],'io':io,'shift':None};exec(compile(defs,'pinned_render_functions','exec'),ns)
for n in p.N:
 a=assets[n];rec=plan['selection']['assets'][n];im,mask,meta=ns['render'](rec['literal'],'Galmuri',(a['w'],a['h']),a['rect'],'cream',n=='hud_trip')
 p.require(ns['png'](im)==(R/rec['path']).read_bytes(),'Recipe reproduction mismatch')
# Restore expected source blocks and require exact full-container inverse.
back=bytearray(out)
for w in plan['writes']:back[w['txd_offset']:w['txd_offset']+16]=bytes.fromhex(w['before_hex'])
p.require(bytes(back)==t and jam[:m['offset']]+bytes(back)+jam[m['offset']+len(out):]==j,'Inverse full container mismatch')
neg=[]
def reject(label,fn):
 try:fn()
 except (ValueError,KeyError,IndexError,AssertionError):neg.append(label)
 else:raise ValueError('Negative accepted: '+label)
def flip(b,k):return b[:k]+bytes([b[k]^1])+b[k+1:]
for label,mutate in [('stale_source',lambda q:q.update(baseline_txd_sha256='0'*64)),('overlap',lambda q:q['writes'].append(q['writes'][0])),('invalid_block',lambda q:q['writes'][0].update(block=-1)),('stale_expected_bytes',lambda q:q['writes'][0].update(before_hex='00'*16)),('literal_mismatch',lambda q:q['selection']['assets'][p.N[0]].update(literal='invalid')),('art_mismatch',lambda q:q['selection']['assets'][p.N[0]].update(sha256='0'*64)),('font_recipe_mismatch',lambda q:q['selection']['pins'].update({'work/action_hud_font_001/render.py':'0'*64}))]:
 q=copy.deepcopy(plan);mutate(q);reject(label,lambda:p.apply(q))
for n,a in assets.items():
 protected=sorted(set(range(len(a['payload'])//16))-set(a['edit']))
 k=a['s']+92+16*protected[0] if protected else a['s']
 altered=flip(out,k);jj=jam[:m['offset']]+altered+jam[m['offset']+len(out):]
 reject(n+('_protected_block' if protected else '_header_zero_protected_payload'),lambda:p.verify(plan,altered,jj))
reject('candidate_identity_source_noop',lambda:p.verify(plan,t,j))
reject('sibling',lambda:p.verify(plan,flip(out,1000),jam))
reject('jam_metadata',lambda:p.verify(plan,out,flip(jam,20)))
reject('truncated',lambda:p.verify(plan,out[:-1],jam))
# Actual decoded native geometry and error on visible support, not just canvas averages.
terms=[{'name':n} for n in p.N];metrics={};imgs={}
for n,a in assets.items():
 src=Image.frombytes('RGBA',(a['w'],a['h']),p.decode_bc3(a['payload'],a['w'],a['h']))
 new=Image.frombytes('RGBA',src.size,p.decode_bc3(out[a['s']+92:a['e']],a['w'],a['h']))
 layer=Image.open(R/plan['selection']['assets'][n]['path']).convert('RGBA');prepared,clean,_,_=p.art_pixels(layer,a);art=Image.fromarray(prepared);x=np.array(art).astype(float);y=np.array(new).astype(float);visible=(x[:,:,3]>0)|(y[:,:,3]>0)
 p.require(np.array_equal(x[:,:,3]==0,y[:,:,3]==0),'Alpha support spill/loss')
 p.require(new.getchannel('A').getbbox()==art.getchannel('A').getbbox(),'Clipped or expanded alpha bbox')
 l,u,r,d=a['rect'];outside=np.ones(visible.shape,bool);outside[u:d,l:r]=False;p.require(not np.any(y[:,:,3][outside]),'Old English or alpha outside edit')
 metrics[n]={'changed_blocks':sum(w['writer']==n for w in plan['writes']),'changed_bytes':sum(sum(a!=b for a,b in zip(bytes.fromhex(w['before_hex']),bytes.fromhex(w['after_hex']))) for w in plan['writes'] if w['writer']==n),'native_sha256':p.H(out[a['s']:a['e']]),'payload_sha256':p.H(out[a['s']+92:a['e']]),'decoded_rgba_sha256':p.H(new.tobytes()),'alpha_support_exact':True,'alpha_bbox':new.getchannel('A').getbbox(),'alpha_max_error':float(abs(x[:,:,3]-y[:,:,3]).max()),'visible_rgb_mean_error':float(abs(x[:,:,:3]-y[:,:,:3])[visible].mean()),'visible_rgb_max_error':float(abs(x[:,:,:3]-y[:,:,:3])[visible].max()),'visible_premultiplied_rgb_mean_error':float(abs(x[:,:,:3]*x[:,:,3,None]/255-y[:,:,:3]*y[:,:,3,None]/255)[visible].mean())}
 imgs[n]=[src,art,new]
siblings={}
for name,(a,z) in p.natives(t).items():
 if name not in p.N:
  p.require(t[a:z]==out[a:z],'Sibling identity '+name);siblings[name]=p.H(t[a:z])
p.require(len(siblings)==59,'All 59 non-target natives required')
# Wrong writer/name and header-only defects, including full-payload mask hud_double.
q=copy.deepcopy(plan);q['writes'][0]['writer']='hud_double';reject('wrong_native_writer',lambda:p.apply(q))
a=assets['hud_double'];p.require(len(a['edit'])==len(a['payload'])//16,'hud_double full mask expected')
reject('hud_double_header_explicit',lambda:p.verify(plan,flip(out,a['s']+72),jam[:m['offset']]+flip(out,a['s']+72)+jam[m['offset']+len(out):]))
for name in siblings:
 a,z=p.natives(t)[name];altered=flip(out,a+92);reject('sibling_'+name,lambda:p.verify(plan,altered,jam[:m['offset']]+altered+jam[m['offset']+len(out):]))
for n,a in assets.items():
 source=np.array(imgs[n][0]).astype(float);art=np.array(imgs[n][1]).astype(float);decoded=np.array(imgs[n][2]).astype(float)
 metrics[n]['source_to_selected_art_premultiplied_MAE']=float(abs(source[:,:,:3]*source[:,:,3,None]/255-art[:,:,:3]*art[:,:,3,None]/255).mean())
 metrics[n]['decoded_to_selected_art_premultiplied_MAE']=float(abs(decoded[:,:,:3]*decoded[:,:,3,None]/255-art[:,:,:3]*art[:,:,3,None]/255).mean())
report=result|{'siblings_59_native_sha256':siblings,'inverse_full_txd_jam_exact':True,'recipe_rerender_png_exact':True,'negative_rejections':neg,'metrics':metrics,'runtime':'NOT_RUN','independent_review':'PENDING','human_approval':False}
if '--record' in sys.argv:
 p.js(O/'review.json',report)
 for mode in ['native','consumer','smallest','consumer75']:
  cw=540 if mode=='native' else 300;rh=270 if mode=='native' else 175
  sheet=Image.new('RGB',(cw*3,rh*len(terms)+40),(38,42,48));draw=ImageDraw.Draw(sheet);draw.text((10,10),mode+' | SOURCE / SELECTED ART / DECODED BC3 | NOT GAMEPLAY',fill='white')
  for row,term in enumerate(terms):
   for col,im in enumerate(imgs[term['name']]):
    sz=im.size if mode=='native' else (round(im.width*({'consumer':.7,'smallest':.55,'consumer75':.55*.75}[mode])),round(im.height*({'consumer':.7,'smallest':.55,'consumer75':.55*.75}[mode])));im=im if im.size==sz else im.resize(sz,Image.Resampling.BILINEAR)
    x=col*cw;yy=40+row*rh;draw.text((x+8,yy),['Source ','Art ','BC3 '][col]+term['name'].replace('hud_',''),fill='white')
    for k,bg in enumerate([(20,23,28),(112,112,112),(235,235,227)]):
     b=Image.new('RGBA',sz,(*bg,255));b.alpha_composite(im);sheet.paste(b.convert('RGB'),(x+(cw-im.width)//2,yy+22+k*(im.height+10)))
  p.png(O/('comparison_'+mode+'.png'),sheet)
else:
 pins=json.loads((O/'final_hashes.json').read_text('utf8'))
 for name,h in pins.items():p.require(p.H((O/name).read_bytes())==h,'Frozen candidate artifact mismatch: '+name)
print(json.dumps(report,ensure_ascii=True,indent=2))
