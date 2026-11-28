import sys,pathlib,json,hashlib,struct,importlib.util,math
import numpy as np
from PIL import Image,ImageDraw
sys.dont_write_bytecode=True
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1]
def load(p,n):
 s=importlib.util.spec_from_file_location(n,R/p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
v=load('work/integrated_image_independent_verify_012/verify.py','v012')
ck,H,fh,jam,parse,apply=v.ck,v.H,v.fh,v.jam,v.parse,v.apply
S=v.S;B=v.F
J=lambda p:json.loads((R/p).read_bytes())
def put(n,x):(W/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
GATES={'exit_door_native_001/frozen_manifest.json':'d55bc5484c40f746b8d68964b3351f3a67ba4228487612b80e394d3e90d2980b','exit_door_independent_verify_001/manifest.json':'71b477efff59436de1bbc4a372dfa473b435a746d249facb02618eda6229b1f5','lifeup_term_revision_review_002/PACKAGE_FREEZE.json':'f1c837073440e1f558250cf00c3ccdd961cfbe4ded78059b40e42b485afe68fa','lifeup_added_glyph_001/PACKAGE_FREEZE.json':'edb71e94f232db5c1c18d11541a39464d0597cf865a16467f501b1525792cc0b'}
def pins():
 out={}
 for p,h in GATES.items():
  f=R/'work'/p;ck(fh(f)==h,'gate '+p);out[str(f)]=h
  for n,x in json.loads(f.read_bytes()).get('files',{}).items():
   fp=f.parent/n;hh=x['sha256'] if isinstance(x,dict) else x;ck(fh(fp)==hh,'component '+str(fp));out[str(fp)]=hh
 for p in (R/'work/integrated_image_independent_verify_012').glob('*'):
  if p.is_file():out[str(p)]=fh(p)
 return out

def delta(a,b,off,writer):
 ck(len(a)==len(b),'fixed container size');idx=np.flatnonzero(np.frombuffer(a,dtype=np.uint8)!=np.frombuffer(b,dtype=np.uint8));out=[]
 if not len(idx):return out
 cuts=np.flatnonzero(np.diff(idx)>1);starts=np.r_[0,cuts+1];ends=np.r_[cuts,len(idx)-1]
 for l,r in zip(starts,ends):
  x,y=int(idx[l]),int(idx[r])+1;out.append(dict(offset=off+x,before_hex=a[x:y].hex(),after_hex=b[x:y].hex(),writer=writer))
 return out

def prepare():
 put('pins_before.json',pins());fs,_=v.q.v.filesystem(S);fb,_=v.q.v.filesystem(B);results=[];ws=[]
 # Source-derived baseline graph already independently verified012. Reconstruct changed groups from exact012 boundaries.
 for g,n in [('scifi.level','sci_exit'),('scifi_closing_scene.level','scics_exit')]:
  old=v.q.v.asset(B,fb[g]);ck(old==v.q.v.asset(S,fs[g]),'EXIT original boundary');m=jam(old);t=g.replace('.level','.txd');a,z,_=m[t];ns=parse(old[a:z]);s,e,*_=ns[n];nat=(R/'work/exit_door_native_001/candidate'/(n+'.native')).read_bytes();pre=old[a+s:a+e];ck(len(nat)==len(pre) and nat[:92]==pre[:92],'EXIT native header');pos=92;rr=[]
  for mip in range(7):
   w,h=max(1,64>>mip),max(1,128>>mip);size=((w+3)//4)*((h+3)//4)*16
   if mip:ck(nat[pos:pos+4]==pre[pos:pos+4] and int.from_bytes(nat[pos:pos+4],'little')==size,'mip size');pos+=4
   # PIL independent BC3 decoder with full physical block then crop for tiny mips.
   im=Image.frombytes('RGBA',(max(4,w),max(4,h)),nat[pos:pos+size],'bcn',3).crop((0,0,w,h));oi=Image.frombytes('RGBA',(max(4,w),max(4,h)),pre[pos:pos+size],'bcn',3).crop((0,0,w,h));x=np.asarray(im);y=np.asarray(oi);mask=np.asarray(Image.open(R/'work/exit_door_native_001/candidate'/(n+f'_mip{mip}_edit_mask.png')).convert('L'))>0
   ck(np.array_equal(x[~mask],y[~mask]),'EXIT exact mask RGBA');ck(np.array_equal(x[:,:,3],y[:,:,3]),'EXIT alpha');im.save(W/(n+f'_mip{mip}_actual.png'));rr.append(dict(mip=mip,rgba=H(x.tobytes()),changed_pixels=int(np.count_nonzero(np.any(x!=y,axis=2)))));pos+=size
  ck(pos==len(nat),'all mips exhausted');out=bytearray(old);out[a+s:a+e]=nat;out=bytes(out);ck(jam(out)==m and parse(out[a:z])==ns,'EXIT structure unchanged');ck(sum(x!=y for x,y in zip(pre,nat))==334,'EXIT bytes');(W/(g+'.expected')).write_bytes(out);ws+=delta(old,out,fb[g]['sector']*2048,g);results.append(dict(group=g,native=n,mips=rr))
 g='global_en.group';old=v.q.v.asset(B,fb[g]);out=bytearray(old);m=jam(old);a,z,_=m['global_en.txd'];ns=parse(old[a:z]);fonts=[]
 for fam,count,slot in [('simple',997,775),('ornate',611,387)]:
  name='fe_font_'+fam;d=R/'work/lifeup_added_glyph_001/assets'/fam;abc=(d/(name+'.abc')).read_bytes();aa,az,header=m[name+'.abc'];prev=old[aa:az];ck(len(abc)==len(prev)+24 and int.from_bytes(prev[24:28],'little')==count and int.from_bytes(abc[24:28],'little')==count+1,'ABC growth');ck(abc[:24]==prev[:24],'ABC fixed header');pr=[prev[i:i+24] for i in range(28,len(prev),24)];rs=[abc[i:i+24] for i in range(28,len(abc),24)];pm={int.from_bytes(r[22:],'little'):r for r in pr[1:]};rm={int.from_bytes(r[22:],'little'):r for r in rs[1:]};ck(pr[0]==rs[0] and set(rm)-set(pm)=={0xc99d} and all(rm[k]==r for k,r in pm.items()),'glyph record preservation');ck(list(rm)==sorted(rm),'lookup order')
  for cp in range(65536):
   if cp!=0xc99d:ck(pm.get(cp,pr[0])==rm.get(cp,rs[0]),'all lookup meanings')
  nxt=min([b for b,e,_ in m.values() if b>aa]+[len(old)]);ck(az+24<=nxt and not any(old[az:az+24]),'ABC growth zero allocation');out[aa:az+24]=abc;idx=next(i for i in range(len(m)) if old[556+28*i:584+28*i]==header);struct.pack_into('<I',out,556+28*idx+12,len(abc))
  s,e,whole,end=ns[name];native=(d/(name+'.native_texture.bin')).read_bytes();before=old[a+whole:a+end];ck(len(native)==len(before)==1048704 and native[:116]==before[:116] and native[-12:]==before[-12:],'font native header bounds');out[a+whole:a+end]=native
  x=np.asarray(Image.frombytes('RGBA',(512,2048),native[116:-12],'bcn',3));y=np.asarray(Image.frombytes('RGBA',(512,2048),before[116:-12],'bcn',3));prof=J('work/lifeup_added_glyph_001/profiles.json')[fam];cx=slot%prof['cols']*prof['cw'];cy=prof['oldh']+slot//prof['cols']*prof['ch'];mask=np.zeros((2048,512),bool);mask[cy:cy+prof['ch'],cx:cx+prof['cw']]=True;ck(np.array_equal(x[~mask],y[~mask]),'font exact cell ownership')
  for r in pr:
   u,vv,U,V=struct.unpack_from('<4f',r);l=max(0,math.floor(u*512-.5));t=max(0,math.floor(vv*2048-.5));right=min(512,math.floor(U*512-.5)+2);bottom=min(2048,math.floor(V*2048-.5)+2);ck(np.array_equal(x[t:bottom,l:right],y[t:bottom,l:right]),'all inherited sample RGBA')
  Image.fromarray(x[cy:cy+prof['ch'],cx:cx+prof['cw']]).resize((prof['cw']*8,prof['ch']*8)).save(W/(fam+'_new_glyph.png'));fonts.append(dict(family=fam,records_before=count,records_after=count+1,slot=slot,all_lookup_meanings=True,inherited_samples=True))
 ia,iz,_=m['strings.inf'];inf=(R/'work/lifeup_term_revision_review_002/strings.inf').read_bytes();pre=old[ia:iz];ck(len(inf)==len(pre)==120332,'INF size');expect=bytearray(pre)
 for off in [50918,62268]:ck(pre[off:off+10].decode('utf-16le')=='라이프 업','INF preimage');expect[off:off+10]='생명 증가'.encode('utf-16le')
 ck(bytes(expect)==inf,'only two individually authored INF entries');out[ia:iz]=inf;out=bytes(out);nm=jam(out);ck(set(nm)==set(m) and len(out)==len(old),'JAM population');ck(parse(out[a:z])==ns,'all TXD headers/offsets');
 for n,(b,e,hd) in m.items():
  nb,ne,nh=nm[n];ck(nb==b,'all member offsets');
  if n not in ['strings.inf','global_en.txd','fe_font_simple.abc','fe_font_ornate.abc']:ck(nm[n]==m[n] and old[b:e]==out[b:e],'all other members')
 (W/(g+'.expected')).write_bytes(out);ws+=delta(old,out,fb[g]['sector']*2048,g);v.disjoint(ws);put('delta.json',ws);put('preparation.json',dict(status='PREPARED',exits=results,fonts=fonts,changed_bytes=sum(len(bytes.fromhex(w['after_hex'])) for w in ws),runtime='NOT_RUN'));print('PREPARED',len(ws),flush=True)
if __name__=='__main__':prepare()
