import json,struct,hashlib,copy
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import numpy as np
from fontTools.ttLib import TTFont
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=R/'work/exit_door_independent_verify_001'; P=R/'work/exit_door_native_001'; C=P/'candidate'
def H(b):return hashlib.sha256(b).hexdigest()
def fh(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_bytes())
def need(v,s):
 if not v:raise ValueError(s)
def save(n,x):(O/n).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def u32(b,o):return struct.unpack_from('<I',b,o)[0]
source=R/'original/ Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'.replace('/ ','/')
current=R/'build/poc_integrated_1010_012/KungFuChaos_Integrated1010_HUD64_BioNames9_Dev_012.iso'
pins={P/'frozen_manifest.json':'d55bc5484c40f746b8d68964b3351f3a67ba4228487612b80e394d3e90d2980b',P/'REPORT.md':'4f6640746492148b91fe6ab85af1bff9c3b9d503236594d7580ae7aee37b67ad',R/'workspace/graphics/translated/exit_sign_development_selection_001.json':'e5b9513ebc564aeeb88932ecd2b036118363f104f6a579564ef6643454c2b8b0',source:'3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2',current:'dd057f72c341a6f55a7c6aaffb0d0164eb2789caf004d1a165ddcff167b6d4d4'}
sel=J(R/'workspace/graphics/translated/exit_sign_development_selection_001.json')
for p,h in sel['pins'].items():pins[R/p]=h
for p,v in J(P/'frozen_manifest.json')['files'].items():pins[P/p]=v['sha256']
fp=J(R/'work/exit_sign_proposal_001/font_pin.json');pins[Path(fp['path'])]=fp['sha256']
def pincheck():
 out={}
 for p,h in pins.items():
  actual=fh(p);need(actual==h,'pin '+str(p));out[str(p)]={'sha256':actual,'size':p.stat().st_size}
 return out
save('pins_before.json',pincheck());print('All initial pins verified',flush=True)
def iso_files(p):
 out={}
 with p.open('rb') as f:
  f.seek(32*2048);d=f.read(2048);need(d[:20]==b'MICROSOFT*XBOX*MEDIA','volume magic');rs,sz=struct.unpack_from('<II',d,20)
  def directory(sec,size,prefix):
   f.seek(sec*2048);b=f.read(size);seen=set()
   def entry(o):
    need(o not in seen and o+14<=len(b),'directory offset');seen.add(o)
    l,r,s,n,attr,ln=struct.unpack_from('<HHIIBB',b,o);need(o+14+ln<=len(b),'entry name');name=b[o+14:o+14+ln].decode('ascii');full=prefix+name
    if name:
     raw=b[o:o+14+ln];out[full]={'offset':s*2048,'size':n,'entry_offset':sec*2048+o,'entry_hex':raw.hex()}
     if attr&16:directory(s,n,full+'/')
    if l:entry(l*4)
    if r:entry(r*4)
   if size:entry(0)
  directory(rs,sz,'')
 return out
def level(b):
 need(b[:4]==b'JAM1','level signature');start,total=struct.unpack_from('<II',b,4);need(start+total==len(b) and start%2048==0,'level extent');n=u32(b,544);need(556+28*n<=start,'level table');out={}
 for i in range(n):
  off=556+i*28;v=struct.unpack_from('<7I',b,off);q=off+v[1];need(off+28<=q<start,'name extent');end=b.find(b'\0',q,start);need(end>=q,'name end');name=b[q:end].decode('ascii');a=v[2]*2048;z=a+v[3];need(start<=a<=z<=len(b) and name not in out,'member extent');out[name]=(a,z,b[off:off+28])
 ranges=sorted((a,z) for a,z,_ in out.values());need(all(ranges[i][1]<=ranges[i+1][0] for i in range(len(ranges)-1)),'member overlap');return out
def chunks(b,begin,end):
 res=[]
 while begin<end:
  need(begin+12<=end,'RW header');t,n,v=struct.unpack_from('<III',b,begin);stop=begin+12+n;need(stop<=end,'RW extent');res.append((t,begin+12,stop,v));begin=stop
 need(begin==end,'RW terminator');return res
def txd(b):
 roots=chunks(b,0,len(b));need(len(roots)==1 and roots[0][0]==22,'TXD root');children=chunks(b,roots[0][1],roots[0][2]);need(children[0][0]==1,'TXD dictionary');count=struct.unpack_from('<H',b,children[0][1])[0];out={}
 for t,a,z,v in children[1:]:
  if t==21:
   ns=chunks(b,a,z);need(ns[0][0]==1,'native struct');x,y=ns[0][1:3];need(y-x>=88,'native size');name=b[x+8:x+40].split(b'\0')[0].decode('ascii');need(name not in out,'native duplicate');out[name]=(x,y)
 need(len(out)==count,'native count');return out
def native(b):
 need(len(b)>=88,'native header');w,h=struct.unpack_from('<HH',b,80);depth,num,typ,fmt=struct.unpack_from('<BBBB',b,84);need((w,h,depth,num,typ,fmt)==(64,128,32,7,4,15),'native format');out=[];q=88
 for i in range(num):
  n=u32(b,q);ww=max(1,w>>i);hh=max(1,h>>i);need(n==((ww+3)//4)*((hh+3)//4)*16,'mip length');q+=4;need(q+n<=len(b),'mip extent');out.append((q,n,ww,hh));q+=n
 need(q==len(b),'native trailing extent');return out
def decode(b,w,h):
 need(len(b)==((w+3)//4)*((h+3)//4)*16,'BC3 extent');a=np.zeros((h,w,4),dtype=np.uint8)
 def rgb(c):
  r=(c>>11)&31;g=(c>>5)&63;b=c&31;return (r*8+r//4,g*4+g//16,b*8+b//4)
 for by in range((h+3)//4):
  for bx in range((w+3)//4):
   q=(by*((w+3)//4)+bx)*16;bl=b[q:q+16];a0,a1=bl[:2];ats=[a0,a1]
   if a0>a1:ats += [((7-k)*a0+k*a1)//7 for k in range(1,7)]
   else:ats += [((5-k)*a0+k*a1)//5 for k in range(1,5)]+[0,255]
   ai=int.from_bytes(bl[2:8],'little');c0,c1,ci=struct.unpack_from('<HHI',bl,8);x,y=rgb(c0),rgb(c1);cs=[x,y,tuple((2*x[i]+y[i])//3 for i in range(3)),tuple((x[i]+2*y[i])//3 for i in range(3))]
   for k in range(16):
    xx=bx*4+k%4;yy=by*4+k//4
    if xx<w and yy<h:a[yy,xx]=(*cs[(ci>>(2*k))&3],ats[(ai>>(3*k))&7])
 return a
# Independent semantic vectors: BC3 always four color entries even c0<=c1; both alpha modes.
for aa in [(240,10),(10,240),(77,77)]:
 inds=sum((k%8)<<(3*k) for k in range(16));bl=bytes(aa)+inds.to_bytes(6,'little')+struct.pack('<HHI',0,65535,0xEEEEEEEE);ours=decode(bl,4,4);pil=np.array(Image.frombytes('RGBA',(4,4),bl,'bcn',(3,'DXT5')));need(np.array_equal(ours,pil),'BC3 semantic vector')
font=ImageFont.truetype(fp['path'],8);tt=TTFont(fp['path']);cmap=tt.getBestCmap();need(cmap[0xCD9C]=='uniCD9C' and cmap[0xAD6C]=='uniAD6C','font cmap');word='\ucd9c\uad6c';box=font.getbbox(word);im=Image.new('1',(64,128));ImageDraw.Draw(im).text((24-box[0],29-box[1]),word,font=font,fill=1);ink=np.array(im).astype(bool);need(int(ink.sum())==43,'glyph count');need(im.getbbox()==(24,29,39,36),'glyph bounds');im.save(O/'independent_glyph_mask.png')
A=iso_files(source);B=iso_files(current);assets=[];negative=[]
for name,filename in [('sci_exit','scifi.level'),('scics_exit','scifi_closing_scene.level')]:
 path=next(p for p in A if p.rsplit('/',1)[-1]==filename);need(A[path]==B[path],'current directory identity');v=A[path]
 with source.open('rb') as f:f.seek(v['offset']);src=f.read(v['size'])
 with current.open('rb') as f:f.seek(B[path]['offset']);cur=f.read(B[path]['size'])
 need(src==cur,'current source complete container identity');candidate=(C/filename).read_bytes();members=level(src);need(level(candidate)==members,'member metadata');member=filename[:-6]+'.txd';mo,mz,_=members[member];oldtx=src[mo:mz];newtx=candidate[mo:mz];need(newtx==(C/member).read_bytes(),'persisted txd');natives=txd(oldtx);need(txd(newtx)==natives,'native metadata');na,nz=natives[name];old=oldtx[na:nz];new=newtx[na:nz];need(new==(C/(name+'.native')).read_bytes(),'persisted native');mips=native(old);need(native(new)==mips,'mip metadata');need(old[:88]==new[:88],'native header exact');need(candidate==src[:mo+na]+new+src[mo+nz:],'only target native');need(len(candidate)==len(src),'no growth')
 for member2,(x,y,_) in members.items():
  if member2!=member:need(src[x:y]==candidate[x:y],'sibling member')
 for name2,(x,y) in natives.items():
  if name2!=name:need(oldtx[x:y]==newtx[x:y],'sibling native')
 allowed=set();stats=[]
 def pixelcheck(orig,now,mask,glyph=False):
  need(np.array_equal(orig[~mask],now[~mask]),'outside mask RGBA');need(np.array_equal(orig[:,:,3],now[:,:,3]),'original alpha')
  if glyph:
   rect=np.zeros(mask.shape,bool);rect[29:36,24:39]=True;need(np.array_equal((now[:,:,:3].mean(2)>=80)&rect,ink),'43 pixel topology')
 for i,(q,n,w,h) in enumerate(mips):
  prefix=f'{name}_mip{i}';ob=old[q:q+n];nb=new[q:q+n];need(old[q-4:q]==new[q-4:q],'mip length exact');oa=decode(ob,w,h);nbb=decode(nb,w,h);mask=np.array(Image.open(C/(prefix+'_edit_mask.png')))>0;target=np.array(Image.open(C/(prefix+'_proposed.png')).convert('RGBA'));ref=np.array(Image.open(C/(prefix+'_clean_reference_PROPOSED.png')).convert('RGBA'))
  for key,ar in [('original',oa),('decoded',nbb)]:need(np.array_equal(ar,np.array(Image.open(C/(prefix+'_'+key+'.png')).convert('RGBA'))),'persisted image '+key)
  need(np.array_equal(nbb,np.array(Image.frombytes('RGBA',(w,h),nb,'bcn',(3,'DXT5')))),'Pillow cross-decoder');pixelcheck(oa,nbb,mask,i==0)
  need(np.array_equal(mask,np.array(Image.open(R/'work/exit_sign_proposal_001'/(prefix+'_edit_mask.png')))>0),'original mask binding')
  if i==0:need(np.array_equal(np.all(target[:,:,:3]==[123,133,130],2)&mask,ink),'target glyph raster');need(np.all(mask[ink]),'ink inside original mask')
  changed=0;untouched=0
  for k in range(0,n,16):
   bx=(k//16)%((w+3)//4);by=(k//16)//((w+3)//4);editable=mask[by*4:min(h,by*4+4),bx*4:min(w,bx*4+4)].any()
   need(ob[k:k+8]==nb[k:k+8],'BC3 alpha bytes')
   if editable:allowed.add(mo+na+q+k)
   else:need(ob[k:k+16]==nb[k:k+16],'untouched block');untouched+=1
   changed+=ob[k:k+16]!=nb[k:k+16]
  err=int(np.abs(nbb[:,:,:3].astype(int)-target[:,:,:3].astype(int)).max());need(err<=[16,48,26,15,5,1,1][i],'mip error limit')
  Image.fromarray(nbb).save(O/(prefix+'_independent.png'))
  stats.append({'level':i,'width':w,'height':h,'size':n,'native_offset':q,'changed_blocks':changed,'untouched_blocks':untouched,'mask_pixels':int(mask.sum()),'clean_reference_outside_mask_differences':int((np.any(ref!=oa,axis=2)&~mask).sum()),'max_RGB_error':err,'rgba_sha256':H(nbb.tobytes()),'encoded_sha256':H(nb)})
  if i==0:
   sheet=Image.new('RGB',(896,576),(30,30,30));draw=ImageDraw.Draw(sheet)
   for j,(label,ar) in enumerate([('SOURCE',oa),('PROVISIONAL CLEAN',ref),('ACTUAL CANDIDATE',nbb)]):
    img=Image.fromarray(ar);x=j*296;draw.text((x+4,4),label,fill='white');sheet.paste(img,(x+4,24));sheet.paste(img.resize((192,384),Image.Resampling.NEAREST),(x+76,24));sheet.paste(img.crop((12,24,52,44)).resize((280,140),Image.Resampling.NEAREST),(x+4,424))
   sheet.save(O/(name+'_complete_door_review.png'))
   glyphorig, glyphnow,glyphmask=oa,nbb,mask
 def apply(base,plan):
  need(H(base)==plan['source_sha256'],'source hash');out=bytearray(base);used=set()
  for x in plan['writes']:
   o=x['offset'];a=bytes.fromhex(x['before']);b=bytes.fromhex(x['after']);need(o in allowed and len(a)==len(b)==16,'protected write');need(o not in used,'overlap');used.add(o);need(base[o:o+16]==a,'preimage');need(a[:8]==b[:8],'alpha write');out[o:o+16]=b
  return bytes(out)
 plan=J(C/(name+'_write_plan.json'));inverse=J(C/(name+'_inverse_plan.json'));need(apply(src,plan)==candidate,'source-first exact reconstruction');need(apply(candidate,inverse)==src,'inverse exact');need(apply(src,{'source_sha256':H(src),'writes':[]})==src,'no-op exact')
 for kind in ['noop','inverse']:
  need((C/(kind+'_'+filename)).read_bytes()==src,'persisted '+kind+' level');need((C/(kind+'_'+member)).read_bytes()==oldtx,'persisted '+kind+' txd')
 def reject(label,fn):
  try:fn()
  except (ValueError,AssertionError) as e:negative.append({'asset':name,'test':label,'rejection':str(e)})
  else:raise ValueError('negative accepted '+label)
 for label in ['source_hash','overlap','protected_header','preimage','alpha']:
  bad=copy.deepcopy(plan)
  if label=='source_hash':bad['source_sha256']='0'*64
  elif label=='overlap':bad['writes'].append(bad['writes'][0])
  elif label=='protected_header':bad['writes'][0]['offset']=mo+na
  elif label=='preimage':bad['writes'][0]['before']='00'*16
  elif label=='alpha':bad['writes'][0]['after']=('00' if bad['writes'][0]['after'][:2]!='00' else '01')+bad['writes'][0]['after'][2:]
  reject(label,lambda:apply(src,bad))
 bad=bytearray(new);bad[88]^=1;reject('mip_length',lambda:native(bad))
 bad=bytearray(candidate);bad[0]^=1;reject('container_header',lambda:level(bad))
 bad=bytearray(candidate);sib=next((x,y) for k,(x,y,_) in members.items() if k!=member and y>x);bad[sib[0]]^=1;reject('sibling_corruption',lambda:need(bytes(bad)==src[:mo+na]+new+src[mo+nz:],'sibling content changed'))
 bad=glyphnow.copy();bad[0,0,0]^=1;reject('outside_mask_corruption',lambda:pixelcheck(glyphorig,bad,glyphmask,True))
 bad=glyphnow.copy();yy,xx=np.argwhere(ink)[0];bad[yy,xx,3]^=1;reject('decoded_alpha',lambda:pixelcheck(glyphorig,bad,glyphmask,True))
 bad=glyphmask.copy();bad[yy,xx]=False;reject('mask_missing_ink',lambda:need(np.all(bad[ink]),'ink mask incomplete'))
 bad=glyphnow.copy();bad[yy,xx,:3]=0;reject('missing_stroke',lambda:pixelcheck(glyphorig,bad,glyphmask,True))
 reject('source_EXIT_substitution',lambda:pixelcheck(glyphorig,glyphorig,glyphmask,True))
 bad=bytearray(new);bad[0]^=1;reject('native_header',lambda:need(bytes(bad[:88])==old[:88],'native header changed'))
 bad=bytearray(new);bad[mips[-1][0]+8]^=1;reject('last_mip_corruption',lambda:need(bytes(bad[mips[-1][0]:])==new[mips[-1][0]:],'last mip changed'))
 bad=bytearray(new);bad[mips[0][0]+8]^=1;reject('untouched_block_corruption',lambda:need(bytes(bad[mips[0][0]:mips[0][0]+16])==old[mips[0][0]:mips[0][0]+16],'untouched block changed'))
 bad=glyphmask.copy();bad[0,0]=True;reject('expanded_mask',lambda:need(np.array_equal(bad,glyphmask),'mask expanded'))
 assets.append({'asset':name,'directory':v,'container_bytes':len(src),'member_count':len(members),'native_count':len(natives),'member_offset':mo,'member_bytes':mz-mo,'native_offset':na,'native_bytes':nz-na,'source_level_sha256':H(src),'candidate_level_sha256':H(candidate),'candidate_native_sha256':H(new),'current012_equals_source':True,'changed_bytes':sum(x!=y for x,y in zip(src,candidate)),'write_blocks':len(plan['writes']),'mips':stats})
 print(name,'PASS',len(members),len(natives),flush=True)
save('results.json',{'status':'STATIC_COMPONENT_CHECKS_PASS','human_approved':False,'runtime':'NOT_RUN','release_eligible':False,'assets':assets,'negative_controls':negative,'independent_BC3_semantic_vectors':3,'font_cmap':{str(k):cmap[k] for k in [0xCD9C,0xAD6C]},'glyph_pixels':int(ink.sum())});save('pins_after.json',pincheck());need(J(O/'pins_before.json')==J(O/'pins_after.json'),'pins changed during review');print('FINAL PASS',flush=True)

