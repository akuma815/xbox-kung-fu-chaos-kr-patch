from pathlib import Path
import sys,json,hashlib,struct,io,importlib.util
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image,ImageDraw
O=Path(__file__).resolve().parent;R=O.parents[1]
H=lambda b:hashlib.sha256(b).hexdigest()
def ck(x,m):
 if not x:raise ValueError(m)
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
sys.path.insert(0,str(R/'work/locked_label_native_codec_001'))
from alpha_bc3 import AP,PAIRS
from bc3_reference import decode_bc3
pins={}
def read(p,h=None):
 p=Path(p);b=p.read_bytes();v=H(b);ck(h is None or h==v,'pin '+str(p));pins[str(p)]=v;return b
VERIFY='--verify' in sys.argv
def emit(p,b):
 if VERIFY:ck(p.read_bytes()==b,'replay '+p.name)
 else:p.write_bytes(b)
def js(n,x):emit(O/n,(json.dumps(x,indent=2,ensure_ascii=False)+'\n').encode('utf8'))
def png(im,n):
 st=io.BytesIO();im.save(st,format='PNG');emit(O/n,st.getvalue())
freeze=json.loads(read(R/'work/integrated_development_image_011/PACKAGE_FREEZE.json'))
t=read(R/'work/integrated_development_image_011/global_en.txd',freeze['files']['work/integrated_development_image_011/global_en.txd'])
j=read(R/'work/integrated_development_image_011/global_en.group',freeze['files']['work/integrated_development_image_011/global_en.group'])
words=read(R/'workspace/text/translation/lifeup_branch_wording_001.json','90a0d758c644a1a5e30878af1ec05de5f7d57007402121be51e205f29973b9aa')
for p,h in json.loads(read(R/'work/lifeup_atlas_proposal_001/input_pins.json')).items():read(R/p,h)
for p in ['alpha_bc3.py','bc3_reference.py','color_fit.py']:read(R/'work/locked_label_native_codec_001'/p)
read(R/'work/outcome_hud_native_001/pipeline.py')
mod=load('outcome',R/'work/outcome_hud_native_001/pipeline.py');ns=mod.natives(t);s,e=ns['hud_lifeup'];native=t[s:e]
ck(struct.unpack_from('<IHHHHBBBBI',native,72)==(1280,1,0,128,32,32,1,4,15,4096),'source format');ck(struct.unpack_from('<I',native)[0]==5,'Xbox platform')
ck(H(native)=='7cbb1eb2f5c5bed937a6e03a3eccb422d5c6737128f2bc931ed37005e2410365','native')
a=Image.new('RGBA',(128,64))
for i,n in enumerate(['life','energy']):
 p=R/f'work/life_hud_font_001/Galmuri/EXPERIMENTAL_lifeup_{n}_candidate.png';read(p);a.paste(Image.open(p).convert('RGBA'),(0,32*i))
arr=np.array(a);st=io.BytesIO();a.save(st,format='DDS',pixel_format='DXT5');orig=bytearray(st.getvalue()[128:]);protected=[]
for by in range(16):
 for bx in range(32):
  k=(by*32+bx)*16
  if bx<2 or bx>=31:orig[k:k+16]=native[92+((by%8)*32+bx)*16:108+((by%8)*32+bx)*16];protected.append(by*32+bx)
ck(H(orig)=='6bd0b4035eac446d61b695af341c567549e17ba4481e9cdab8f2f1d78952aac6','proposal reproduction')
# ONE bounded endpoint refit: established candidate003 constrained BC3 alpha,
# all 65536 pairs, exact zero and255, forbid positive->zero, preserve RGB blocks.
payload=bytearray(orig);cache={}
for by in range(16):
 for bx in range(32):
  k=by*32+bx
  if k in protected:continue
  values=arr[by*4:by*4+4,bx*4:bx*4+4,3].reshape(16).astype(np.int64);key=values.tobytes()
  if key not in cache:
   unique,counts=np.unique(values,return_counts=True);cost=np.zeros(65536,dtype=np.int64)
   for value,count in zip(unique,counts):
    errors=(AP.astype(np.int64)-int(value))**2
    if value>0:errors=np.where(AP>0,errors,10**12)
    err=errors.min(axis=1)
    if value in (0,255):cost+=np.where(err==0,0,10**12)
    cost+=err*int(count)
   ix=int(cost.argmin());v0,v1=map(int,PAIRS[ix]);err=(values[:,None]-AP[ix])**2;err=np.where((values[:,None]>0)&(AP[ix]==0),10**12,err);sel=err.argmin(axis=1)
   cache[key]=bytes([v0,v1])+sum(int(x)<<(3*q) for q,x in enumerate(sel)).to_bytes(6,'little')
  payload[k*16:k*16+8]=cache[key]
payload=bytes(payload);old=Image.frombytes('RGBA',(128,64),bytes(orig),'bcn',(3,'DXT5'));new=Image.frombytes('RGBA',(128,64),payload,'bcn',(3,'DXT5'));ref=Image.frombytes('RGBA',(128,64),decode_bc3(payload,128,64))
ck(max(abs(x-y) for x,y in zip(new.tobytes(),ref.tobytes()))<=1,'decoder disagreement')
metrics=[]
for i,n in enumerate(['life','energy']):
 src=np.array(a)[32*i:32*i+32];before=np.array(old)[32*i:32*i+32];after=np.array(new)[32*i:32*i+32]
 metrics.append(dict(name=n,old_max_alpha_error=int(np.abs(src[:,:,3].astype(int)-before[:,:,3]).max()),new_max_alpha_error=int(np.abs(src[:,:,3].astype(int)-after[:,:,3]).max()),old_alpha_squared_error=int(((src[:,:,3].astype(int)-before[:,:,3])**2).sum()),new_alpha_squared_error=int(((src[:,:,3].astype(int)-after[:,:,3])**2).sum())))
 ck(np.array_equal(src[:,:,3]>0,after[:,:,3]>0),'support');ck(np.all(after[:,:,3][src[:,:,3]==255]==255),'opaque')
 ck(all(not after[y,:,3].any() for y in [0,1,2,28,29,30,31]),'guard rows')
for k in protected:ck(payload[k*16:k*16+16]==orig[k*16:k*16+16],'protected blocks')
mask=np.zeros((64,128),bool);mask[:,:8]=True;mask[:,124:]=True
ck(np.array_equal(np.array(new)[mask],np.array(old)[mask]),'768 protected RGBA')
for k in range(512):ck(payload[k*16+8:k*16+16]==orig[k*16+8:k*16+16],'RGB block changed')
improved=all(m['new_max_alpha_error']<m['old_max_alpha_error'] and m['new_alpha_squared_error']<m['old_alpha_squared_error'] for m in metrics)
js('quality.json',dict(metrics=metrics,improved=improved,one_bounded_attempt=True,protected_blocks=48,protected_RGBA_pixels=768,alpha_support_exact=True,opaque_exact=True,seam_rows=list(range(28,35)),RGB_blocks_unchanged=True))
png(a,'selected.png');png(old,'proposal_decode.png');png(new,'candidate_decode.png');png(ref,'reference_decode.png')
board=Image.new('RGB',(820,280),(40,40,44));d=ImageDraw.Draw(board)
for i,(im,label) in enumerate([(a,'Exact selected artwork'),(old,'Original proposal BC3'),(new,'Constrained alpha BC3')]):
 d.text((12+270*i,8),label,fill='white');board.paste(im,(12+270*i,32),im);z=im.resize((256,128),Image.Resampling.NEAREST);board.paste(z,(12+270*i,112),z)
d.text((12,252),'Development only. Native size and 2x nearest. Human approval false; runtime NOT_RUN.',fill='white');png(board,'quality_review.png')
print(json.dumps(metrics),flush=True)
ck(improved,'bounded attempt did not improve; stop without native')
emit(O/'hud_lifeup.bc3',payload)
# Header changes only height and payload length.
nh=bytearray(native[:92]);struct.pack_into('<H',nh,82,64);struct.pack_into('<I',nh,88,8192);nn=bytes(nh)+payload
ck(H(nn)=='df9073d9b8070f64cb2c863ba1b46660d2b70d3570e6f8665a760f540ab8050c','expected native bytes');emit(O/'hud_lifeup.native',nn)
def splice(tx,replacement):
 ns=mod.natives(tx);ss,ee=ns['hud_lifeup'];delta=len(replacement)-(ee-ss);out=bytearray(tx[:ss]+replacement+tx[ee:])
 for off in [4,ss-20,ss-8]:struct.pack_into('<I',out,off,struct.unpack_from('<I',tx,off)[0]+delta)
 return bytes(out)
newt=splice(t,nn);ck(len(newt)==len(t)+4096,'TXD growth');ck(splice(newt,native)==t,'exact TXD inverse');ck(splice(t,native)==t,'TXD noop')
newns=mod.natives(newt);rows=[]
for name,(ss,ee) in ns.items():
 nss,nee=newns[name];v=newt[nss:nee];ck(v==(nn if name=='hud_lifeup' else t[ss:ee]),'sibling '+name);rows.append(dict(name=name,old_offset=ss,new_offset=nss,before_sha256=H(t[ss:ee]),after_sha256=H(v)))
js('native_inventory.json',rows)
# JAM pack from original immutable source with all cumulative member replacements.
jammod=load('jam005',R/'work/integrated_development_image_005/jam005.py');read(R/'work/integrated_development_image_005/jam005.py')
sourcej=read(R/'extracted/disc/global_en.group');sj=jammod.parse(sourcej,(4096,58));curj=jammod.parse(j,(4096,58))
ck(curj['global_en.txd']['data']==t,'current member extraction')
replacement={n:m['data'] for n,m in curj.items() if m['data']!=sj[n]['data']};replacement['global_en.txd']=newt
newj,writes,body=jammod.pack(sourcej,replacement,(4096,58));parsed=jammod.parse(newj,(4096,58))
ck(len(newj)==len(j)+4096,'JAM growth');ck(parsed['global_en.txd']['data']==newt,'new extraction')
for n,m in curj.items():ck(parsed[n]['data']==(newt if n=='global_en.txd' else m['data']),'JAM sibling '+n)
back,_,_=jammod.pack(newj,{n:m['data'] for n,m in curj.items()},(4096,58));ck(back==j,'current JAM exact inverse')
backsrc,_,_=jammod.pack(newj,{n:m['data'] for n,m in sj.items()},(4096,58));ck(backsrc==sourcej,'source JAM exact inverse')
noop,_,_=jammod.pack(j,{},(4096,58));ck(noop==j,'JAM noop')
ck(H(newt)=='99dc7c90324abc347b247da675b6985f78a3e43d06302f37f0f6768ca74956b9','expected TXD bytes');ck(H(newj)=='74956bc14c000b86386beee8a55e99abd297a42fd40fbc1a4aff1da67c3465a4','expected JAM bytes');emit(O/'global_en.txd',newt);emit(O/'global_en.group',newj)
js('source_first_plan.json',dict(writes=writes,body=body,replacement_names=list(replacement),source_sha256=H(sourcej),current_sha256=H(j),output_sha256=H(newj)))
js('verification.json',dict(status='PASS_STATIC_DEVELOPMENT_ONLY',runtime='NOT_RUN',human_artwork_approval=False,human_quality_approval=False,requires_separate_code_A=True,runnable_claim=False,native_count=len(rows),unchanged_current_natives=72,TXD_bytes=len(newt),JAM_bytes=len(newj),TXD_sha256=H(newt),JAM_sha256=H(newj),native_sha256=H(nn),source_first=True,exact_source_inverse=True,exact_current_inverse=True,noop=True))
print('STATIC NATIVE TXD JAM DONE',flush=True)
# Additional closure checks before any final gate; all writes remain isolated here.
source_t=read(R/'extracted/jam/global_en/global_en.txd','07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194')
def cumulative_txd(src,target):
 srcs=mod.natives(src);dsts=mod.natives(target);ck(list(srcs)==list(dsts),'source native order')
 # Reconstruct every native enclosing chunk by stable name; preserve dictionary and tail.
 parts=[];pos=0;plans=[]
 for name,(ss,ee) in srcs.items():
  ds,de=dsts[name];cs=ss-24;ce=cs+12+struct.unpack_from('<I',src,cs+4)[0];dcs=ds-24;dce=dcs+12+struct.unpack_from('<I',target,dcs+4)[0]
  ck(cs>=pos and struct.unpack_from('<I',src,cs)[0]==21,'native chunk')
  parts.extend([src[pos:cs],target[dcs:dce]]);pos=ce
  plans.append(dict(name=name,source_offset=cs,source_bytes=ce-cs,source_sha256=H(src[cs:ce]),new_bytes=dce-dcs,new_sha256=H(target[dcs:dce])))
 parts.append(src[pos:]);b=bytearray(b''.join(parts));struct.pack_into('<I',b,4,len(b)-12)
 ck(bytes(b)==target,'source-first cumulative TXD exact')
 return plans
js('source_first_txd_plan.json',cumulative_txd(source_t,newt))
member_rows=[]
for n,m in curj.items():
 nm=parsed[n];delta=nm['offset']-m['offset'];ck(delta==(0 if n=='global_en.txd' else 4096),'member shift')
 member_rows.append(dict(name=n,old_offset=m['offset'],new_offset=nm['offset'],old_size=m['size'],new_size=nm['size'],sectors_shift=delta//2048))
js('member_shift_plan.json',member_rows)
# Final checker catches malformed metadata, changed protected bytes and undeclared data.
def validate(tt,jj):
 ck(tt==newt,'expected complete TXD bytes');p=jammod.parse(jj,(4096,58));ck(p['global_en.txd']['data']==tt,'extracted TXD');jammod.verify(sourcej,jj,replacement,(4096,58),writes,body)
validate(newt,newj);negative=[]
def rejected(label,tt,jj):
 try:validate(tt,jj)
 except (ValueError,struct.error):negative.append(dict(test=label,rejected=True));return
 raise ValueError('negative accepted '+label)
for label,off in [('protected_header',16),('directory_sector',564),('directory_size',568),('unrelated_member',parsed['pausecontrolleroptions.fes']['offset']),('padding',next(x['offset'] for x in body if x['kind']=='zero_padding'))]:
 b=bytearray(newj);b[off]^=1;rejected(label,newt,bytes(b))
rejected('JAM_truncated',newt,newj[:-1]);rejected('JAM_tail',newt,newj+b'\0'*2048)
for label,off in [('native_height',s+82),('native_payload_length',s+88),('native_payload',s+92),('TXD_root_length',4)]:
 b=bytearray(newt);b[off]^=1;rejected(label,bytes(b),newj)
js('negative_tests.json',negative)
# Replay BC3 bytes rather than rerendering the source font; invariants bind exact source PNGs.
for p,h in pins.items():ck(H(Path(p).read_bytes())==h,'final input drift '+p)
read(R/'docs/jam_loading_constraints_001.md');read(R/'work/analysis/jam_loading_constraints_001.json')
js('input_pins.json',pins)
js('output_pins.json',{p.name:H(p.read_bytes()) for p in sorted(O.iterdir()) if p.is_file() and p.name not in ['output_pins.json','repeat_test.json','REPORT.md','audit.py','audit.json','integration_extents.json','final_hashes.json']})
