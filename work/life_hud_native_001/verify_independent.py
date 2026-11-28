"""Independent persisted-container decoder, inverse/diff gates and negative controls."""
import sys,json,struct,copy,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;R=O.parents[1];D=O/'candidate_001';H=lambda b:hashlib.sha256(b).hexdigest()
def check(ok,msg):
 if not ok:raise ValueError(msg)
def chunks(b,start,end):
 while start<end:
  typ,size,ver=struct.unpack_from('<III',b,start);check(start+12+size<=end,'chunk length');yield typ,start+12,start+12+size,ver;start+=12+size
 check(start==end,'chunk tail')
def parse(b):
 root=list(chunks(b,0,len(b)));check(len(root)==1 and root[0][0]==22,'TXD root');cs=list(chunks(b,root[0][1],root[0][2]));count=struct.unpack_from('<H',b,cs[0][1])[0];out={}
 for typ,a,z,ver in cs[1:]:
  if typ!=21:continue
  sub=list(chunks(b,a,z));check(sub[0][0]==1,'native struct');a,z=sub[0][1:3];name=b[a+8:a+40].split(b'\0')[0].decode();check(name not in out,'unique name');out[name]=(a,z)
 check(len(out)==count==73,'73 natives');return out
# Independent BC3 decoder always uses 4 RGB colors, regardless of endpoint ordering.
def decode(raw,w,h):
 arr=np.empty((h,w,4),np.uint8)
 for i in range(w*h//16):
  b=raw[i*16:i*16+16];a0,a1=b[:2];ap=[a0,a1]+([((7-k)*a0+k*a1)//7 for k in range(1,7)] if a0>a1 else [((5-k)*a0+k*a1)//5 for k in range(1,5)]+[0,255]);ai=int.from_bytes(b[2:8],'little');c0,c1,ci=struct.unpack_from('<HHI',b,8)
  def rgb(c):
   r=(c>>11)&31;g=(c>>5)&63;v=c&31;return np.array([(r<<3)|(r>>2),(g<<2)|(g>>4),(v<<3)|(v>>2)],np.int32)
  c0=rgb(c0);c1=rgb(c1);cp=[c0,c1,(2*c0+c1)//3,(c0+2*c1)//3];x=i%(w//4)*4;y=i//(w//4)*4
  for k in range(16):arr[y+k//4,x+k%4]=[*cp[(ci>>(2*k))&3],ap[(ai>>(3*k))&7]]
 return arr
sel=json.loads((O/'selection.json').read_text('utf8'));spec=json.loads((O/'adopted_spec.json').read_text('utf8'));plan=json.loads((D/'write_plan.json').read_text('utf8'));base=spec['current_baseline'];t=(R/base['txd']).read_bytes();j=(R/base['jam']).read_bytes();out=(D/'global_en.txd').read_bytes();jam=(D/'global_en.group').read_bytes();ns=parse(t);check(parse(out)==ns,'native structure invariant');off=base['member']['offset'];check(j[off:off+len(t)]==t,'named baseline TXD');check(jam[:off]==j[:off] and jam[off+len(t):]==j[off+len(t):] and jam[off:off+len(t)]==out,'JAM exact siblings metadata padding')
back=bytearray(out);allowed=set()
for wr in plan['writes']:
 o=wr['txd_offset'];check(t[o:o+16].hex()==wr['before_hex'],'source block');check(out[o:o+16].hex()==wr['after_hex'],'target block');check(not allowed.intersection(range(o,o+16)),'overlap');allowed.update(range(o,o+16));back[o:o+16]=bytes.fromhex(wr['before_hex'])
check(bytes(back)==t and jam[:off]+bytes(back)+jam[off+len(t):]==j,'full inverse');check(all(a==b or i in allowed for i,(a,b) in enumerate(zip(t,out))),'full diff allowlist')
metrics={};imgs={};siblings={}
for n,(a,z) in ns.items():
 if n not in sel['assets']:check(t[a:z]==out[a:z],'sibling '+n);siblings[n]=H(t[a:z]);continue
 s=next(e for e in spec['english'] if e['name']==n);w=s['format']['width'];h=s['format']['height'];check(out[a:a+92]==t[a:a+92],'header');raw=out[a+92:z];old=decode(t[a+92:z],w,h);new=decode(raw,w,h);pil=np.array(Image.frombytes('RGBA',(w,h),raw,'bcn',(3,'DXT5')));check(abs(new.astype(int)-pil.astype(int)).max()<=1,'Pillow agreement');art=np.array(Image.open(R/sel['assets'][n]['path']));l,u,r,d=s['proposed_edit']['rectangle_half_open'];mask=np.zeros((h,w),bool);mask[u:d,l:r]=True;prepared=old.copy();prepared[mask]=art[mask];check(np.array_equal(new[~mask],old[~mask]),'hidden protected RGBA');check(np.array_equal(new[:,:,3]>0,prepared[:,:,3]>0),'nonzero alpha support');check(np.all(new[:,:,3][prepared[:,:,3]==255]==255),'opaque endpoint');check(not np.any(new[:,:,3][~mask]),'source alpha residue');check(all(raw[i*16:i*16+16]==t[a+92+i*16:a+108+i*16] for i in s['proposed_edit']['protected_native_block_indices']),'protected blocks');x=prepared.astype(float);y=new.astype(float);vis=x[:,:,3]>0;ae=abs(x[:,:,3]-y[:,:,3]);check(ae.max()<=24,'alpha error ceiling');metrics[n]={'native_sha256':H(out[a:z]),'alpha_max_error':float(ae.max()),'alpha_mean_error':float(ae.mean()),'visible_rgb_MAE':float(abs(x[:,:,:3]-y[:,:,:3])[vis].mean()),'visible_rgb_max':float(abs(x[:,:,:3]-y[:,:,:3])[vis].max()),'visible_premultiplied_rgb_MAE':float(abs(x[:,:,:3]*x[:,:,3,None]/255-y[:,:,:3]*y[:,:,3,None]/255)[vis].mean()),'support_exact':True,'protected_hidden_RGBA_exact':True,'opaque_exact':True};imgs[n]=[Image.fromarray(v) for v in [old,prepared,new]]
 if '--record' in sys.argv:
  with (D/(n+'.native')).open('xb') as f:f.write(out[a:z])
check(len(siblings)==63 and 'hud_lives' in siblings and 'hud_lifeup' in siblings,'63 siblings')
# Mutation tests exercise producer gates but are not used as independent decode evidence.
import pipeline as p
neg=[]
def reject(label,fn):
 try:fn()
 except (ValueError,AssertionError,KeyError,IndexError):neg.append(label)
 else:raise ValueError('negative accepted '+label)
def flip(b,k):return b[:k]+bytes([b[k]^1])+b[k+1:]
for n,(a,z) in ns.items():
 altered=flip(out,a+72 if n in sel['assets'] else a+92);reject('header_or_sibling_'+n,lambda:p.verify(plan,altered,jam[:off]+altered+jam[off+len(t):]))
for s in spec['english']:
 n=s['name'];a,z=ns[n];k=a+92+16*s['proposed_edit']['protected_native_block_indices'][0];altered=flip(out,k);reject('protected_'+n,lambda:p.verify(plan,altered,jam[:off]+altered+jam[off+len(t):]))
for label,mut in [('overlap',lambda q:q['writes'].append(q['writes'][0])),('stale',lambda q:q.update(baseline_txd_sha256='0'*64)),('outside',lambda q:q['writes'][0].update(block=-1)),('wrong_art',lambda q:q['selection']['assets'][spec['scope'][0]].update(sha256='0'*64)),('wording',lambda q:q['selection']['assets'][spec['scope'][0]].update(literal='BAD'))]:
 q=copy.deepcopy(plan);mut(q);reject(label,lambda:p.apply(q))
reject('jam_padding',lambda:p.verify(plan,out,flip(jam,len(jam)-1)));reject('no_op_not_candidate',lambda:p.verify(plan,t,j))
for path,digest in sel['pins'].items():check(H((R/path).read_bytes())==digest,'before after pin '+path)
report={'txd_sha256':H(out),'jam_sha256':H(jam),'metrics':metrics,'siblings63':siblings,'negative_controls':neg,'inverse_full009':True,'diff_allowlist_exact':True,'pins_unchanged':True,'runtime':'NOT_RUN','unknown_consumers':['hud_bonus','hud_3_extra_lives','hud_4_extra_lives','hud_5_extra_lives']}
if '--record' in sys.argv:
 p.js(O/'independent_review.json',report)
 for mode in ['native','consumer','stress']:
  sheet=Image.new('RGB',(1620,len(imgs)*270+40),(40,43,48));dr=ImageDraw.Draw(sheet);dr.text((10,10),mode+' SOURCE / ART / INDEPENDENT BC3 | static diagnostic, not gameplay',fill='white')
  for row,(n,ims) in enumerate(imgs.items()):
   unknown=n in report['unknown_consumers'];size=ims[0].size;label=n
   if mode!='native':
    if n=='hud_lastlife':size=(384,48) if mode=='consumer' else (192,24);label+=' LAST style2 t=0' if mode=='consumer' else ' LAST style2 t=.5'
    elif unknown:size=ims[0].size if mode=='consumer' else (ims[0].width//2,ims[0].height//2);label+=' UNKNOWN consumer; native only' if mode=='consumer' else ' UNKNOWN consumer; half-native STRESS ONLY'
    else:size=(256,32) if mode=='consumer' else (128,16);label+=' banner base' if mode=='consumer' else ' half-base STRESS ONLY'
   for col,im in enumerate(ims):
    im=im.resize(size,Image.Resampling.BILINEAR);x=col*540;y=40+row*270;dr.text((x+5,y),label,fill='white')
    for k,bg in enumerate([24,112,235]):
     tile=Image.new('RGBA',size,(bg,bg,bg,255));tile.alpha_composite(im);sheet.paste(tile.convert('RGB'),(x+(540-size[0])//2,y+22+k*78))
  p.png(O/('comparison_'+mode+'.png'),sheet)
print(json.dumps({'sha':report['txd_sha256'],'negatives':len(neg),'metrics':metrics},indent=2))
