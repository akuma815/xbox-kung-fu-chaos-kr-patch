"""Independent parser/BC3 decoder of persisted outputs. Does not import build.py or fitter."""
import json,struct,hashlib,copy
from pathlib import Path
import numpy as np
from PIL import Image,ImageFont,ImageDraw
O=Path(__file__).resolve().parent;R=O.parents[1];D=O/'candidate';H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes())
def check(v,m):
 if not v:raise ValueError(m)
def decode(data,width,height):
 out=np.empty((height,width,4),np.uint8);bw=(width+3)//4;bh=(height+3)//4;check(len(data)==bw*bh*16,'BC3 size')
 for idx in range(bw*bh):
  b=data[idx*16:idx*16+16];p,q=b[:2];alpha=[p,q]+([((7-i)*p+i*q)//7 for i in range(1,7)] if p>q else [((5-i)*p+i*q)//5 for i in range(1,5)]+[0,255]);abits=int.from_bytes(b[2:8],'little');u,v,c=struct.unpack_from('<HHI',b,8)
  def rgb(n):
   r=n>>11;g=(n>>5)&63;k=n&31;return np.array([(r<<3)|(r>>2),(g<<2)|(g>>4),(k<<3)|(k>>2)],np.int32)
  x,y=rgb(u),rgb(v);colors=[x,y,(2*x+y)//3,(x+2*y)//3]
  for k in range(16):
   xx=idx%bw*4+k%4;yy=idx//bw*4+k//4
   if xx<width and yy<height:out[yy,xx]=[*colors[(c>>(2*k))&3],alpha[(abits>>(3*k))&7]]
 return out
def tree(buf,start,end):
 nodes=[];pos=start
 while pos<end:
  check(pos+12<=end,'RW header');typ,length,version=struct.unpack_from('<III',buf,pos);stop=pos+12+length;check(stop<=end,'RW boundary');nodes.append((typ,pos+12,stop));pos=stop
 check(pos==end,'RW tail');return nodes
def native_inventory(buf):
 root=tree(buf,0,len(buf));check(len(root)==1 and root[0][0]==22,'RW dictionary');parts=tree(buf,*root[0][1:]);check(parts[0][0]==1 and parts[0][2]-parts[0][1]==4,'RW count');count=int.from_bytes(buf[parts[0][1]:parts[0][1]+2],'little');out={}
 for typ,st,end in parts[1:]:
  if typ==21:
   n=tree(buf,st,end)[0];check(n[0]==1,'RW native');a,z=n[1:];name=buf[a+8:a+40].split(b'\0')[0].decode();check(name not in out,'duplicate');out[name]=(a,z)
 check(len(out)==count,'RW count match');return out
def members(buf):
 check(buf[:4]==b'JAM1','magic');start=int.from_bytes(buf[4:8],'little');size=int.from_bytes(buf[8:12],'little');check(start+size==len(buf),'JAM complete extent');num=int.from_bytes(buf[544:548],'little');out=[]
 for i in range(num):
  at=556+28*i;word=struct.unpack_from('<7I',buf,at);s=at+word[1];check(at+28<=s<start,'JAM name');name=buf[s:buf.index(0,s,start)].decode();o=word[2]*2048;n=word[3];check(start<=o<=o+n<=len(buf),'JAM member');out.append((name,o,n))
 check(len({m[0] for m in out})==num,'unique members');return out
r=J(D/'verification.json');plans=J(R/'work/exit_sign_proposal_001/per_mip_plan.json');evidence=J(R/'work/exit_sign_palette_feasibility_001/evidence.json');report={'status':'PASS','runtime':'NOT_RUN','human_approved':False,'assets':[],'negative_controls':[]}
fontpin=r['font'];check(H(Path(fontpin['path']).read_bytes())==fontpin['sha256'],'font');im=Image.new('1',(32,16));ImageDraw.Draw(im).text((0,0),'\ucd9c\uad6c',font=ImageFont.truetype(fontpin['path'],8),fill=1);g=np.array(im.crop(im.getbbox()));check(g.shape==(7,15) and g.sum()==43,'fresh glyph topology')
def verify_native(src,new,name,met,record=True):
 check(len(src)==len(new)==11060,'native size');check(src[:88]==new[:88],'native metadata');check(new[8:40].split(b'\0')[0].decode()==name,'native name');offset=88;metrics=[]
 for lev in range(7):
  length=struct.unpack_from('<I',new,offset)[0];check(new[offset:offset+4]==src[offset:offset+4],'mip length protected');offset+=4;w=max(1,64>>lev);h=max(1,128>>lev);check(length==((w+3)//4)*((h+3)//4)*16,'mip dimension/length');b=new[offset:offset+length];original=src[offset:offset+length];ev=next(x for x in evidence if x['asset']==name and x['mip']==lev and x['variant']=='exact');fr=next(x for x in plans if x['asset']==name and x['level']==lev);check(H(b)==ev['simulation_encoded_sha256_NOT_SAVED'],'adopted encoded identity');mask=np.array(Image.open(D/fr['outputs']['edit_mask']['file']))>0;old=decode(original,w,h);out=decode(b,w,h);check(np.array_equal(out[~mask],old[~mask]),'outside mask RGBA');check(np.array_equal(out[:,:,3],old[:,:,3]),'decoded alpha');check(all(b[k:k+8]==original[k:k+8] for k in range(0,length,16)),'encoded alpha')
  for k in range(0,length,16):
   x=(k//16)%((w+3)//4)*4;y=(k//16)//((w+3)//4)*4
   if not mask[y:y+4,x:x+4].any():check(b[k:k+16]==original[k:k+16],'untouched BC3')
  pil=np.array(Image.frombytes('RGBA',(w,h),b,'bcn',(3,'DXT5')));check(np.array_equal(out,pil),'independent decoder exact');check(np.array_equal(out,np.array(Image.open(D/f'{name}_mip{lev}_decoded.png'))),'persisted PNG')
  if lev==0:
   glyph=np.zeros((h,w),bool);glyph[29:36,24:39]=g;rect=np.zeros((h,w),bool);rect[29:36,24:39]=True;check(np.array_equal((out[:,:,:3].mean(2)>=80)&rect,glyph),'complete 43-pixel glyph');frame=np.zeros((h,w),bool);frame[27,16:50]=True;frame[39,16:50]=True;frame[27:40,16]=True;frame[27:40,49]=True;check(np.array_equal(old[frame],out[frame]),'frame RGBA')
  if record:
   path=O/'independent_extraction'/f'{name}_mip{lev}.png'
   with path.open('xb') as f:Image.fromarray(out).save(f,format='PNG')
  metrics.append(dict(mip=lev,encoded_sha256=H(b),decoded_rgba_sha256=H(out.tobytes()),pillow_delta=0,protected_RGBA_exact=True,untouched_blocks_exact=True));offset+=length
 check(offset==len(new),'complete mip coverage');return metrics
(O/'independent_extraction').mkdir()
with (R/r['isos']['source']['path']).open('rb') as f:
 for a in r['assets']:
  name=a['name'];f.seek(a['iso_offset']);src=f.read(a['container_size']);new=(D/a['container']).read_bytes();check(H(src)==a['source_sha256'] and H(new)==a['output_sha256'],'container hashes');m=members(src);check(members(new)==m,'member coordinates');mn,mo,sz=next(x for x in m if x[0]==a['member']);t=src[mo:mo+sz];u=new[mo:mo+sz];check(u==(D/a['member']).read_bytes(),'persisted TXD extraction');ni=native_inventory(t);check(native_inventory(u)==ni,'native coordinates');start,end=ni[name];sn=t[start:end];nn=u[start:end];check(nn==(D/(name+'.native')).read_bytes(),'persisted native extraction');check(new==src[:mo+start]+nn+src[mo+end:],'all other bytes exact including metadata padding');check(len(new)==len(src),'no growth');metrics=verify_native(sn,nn,name,a)
  for n,(x,z) in ni.items():
   if n!=name:check(t[x:z]==u[x:z],'all other native bodies exact')
  plan=J(D/(name+'_write_plan.json'));inv=J(D/(name+'_inverse_plan.json'));out=bytearray(src);back=bytearray(new);covered=set()
  for w,v in zip(plan['writes'],inv['writes']):
   o=w['offset'];check(o==mo+start+w['native_offset'] and o==mo+w['txd_offset'],'coordinate chain');check(not covered&set(range(o,o+16)),'write overlap');covered.update(range(o,o+16));pre=bytes.fromhex(w['before']);post=bytes.fromhex(w['after']);check(src[o:o+16]==pre and new[o:o+16]==post,'persisted pre/post');check(v['before']==w['after'] and v['after']==w['before'] and v['offset']==o,'inverse plan');out[o:o+16]=post;back[o:o+16]=pre
  check(bytes(out)==new and bytes(back)==src,'full diff and inverse');check((D/('noop_'+a['container'])).read_bytes()==src and (D/('inverse_'+a['container'])).read_bytes()==src,'persisted level noop/inverse');check((D/('noop_'+a['member'])).read_bytes()==t and (D/('inverse_'+a['member'])).read_bytes()==t,'persisted TXD noop/inverse')
  # Tests must be rejected by the persisted-byte verifier, not just generic byte inequality.
  mutations=[('growth',nn+b'\0'),('native_header',bytes([nn[0]^1])+nn[1:]),('mip_length',nn[:88]+bytes([nn[88]^1])+nn[89:]),('untouched_block',nn[:100]+bytes([nn[100]^1])+nn[101:]),('alpha_byte',nn[:92]+bytes([nn[92]^1])+nn[93:]),('source_instead_of_Hangul',sn),('last_mip',nn[:-1]+bytes([nn[-1]^1]))]
  for label,bad in mutations:
   try:verify_native(sn,bad,name,a,False)
   except ValueError as e:report['negative_controls'].append(dict(asset=name,test=label,rejected=str(e)))
   else:raise ValueError('negative passed '+label)
  report['assets'].append(dict(name=name,native_sha256=H(nn),txd_sha256=H(u),level_sha256=H(new),native_count=len(ni),member_count=len(m),mips=metrics,exact_inverse=True,all_unowned_bytes_exact=True))
repeat=O/'repeat_001';check({p.name for p in D.iterdir()}=={p.name for p in repeat.iterdir()},'repeat membership');repro={}
for p in sorted(D.iterdir()):check(p.read_bytes()==(repeat/p.name).read_bytes(),'clean repeat '+p.name);repro[p.name]=H(p.read_bytes())
report['reproduction_all_files']=repro
for p,h in r['pins'].items():check(H((R/p).read_bytes())==h,'input stability')
with (O/'independent_persisted_verification.json').open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
print('PASS',len(repro),'reproduced files; all 14 mips independent exact decode; negative controls',len(report['negative_controls']))
