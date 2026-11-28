import pathlib,sys,json,hashlib,struct,copy
import numpy as np
from PIL import Image,ImageDraw,ImageFont,__version__ as pillow_version
from fontTools.ttLib import TTFont
from functools import lru_cache
sys.dont_write_bytecode=True
R=pathlib.Path(__file__).resolve().parents[2];O=pathlib.Path(__file__).resolve().parent;S=R/'work/character_name_image_scope_001';C=R/'work/locked_label_native_codec_001'
sys.path.insert(0,str(C));from alpha_bc3 import encode_block as raw_encode,alpha_palette,AP,PAIRS
from bc3_reference import decode_bc3
H=lambda b:hashlib.sha256(b).hexdigest()
def jload(p):return json.loads(p.read_bytes())
def put(p,b):
 with p.open('xb') as f:f.write(b)
def js(p,v):put(p,(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
def png(p,im):
 with p.open('xb') as f:im.save(f,format='PNG')
def req(v,m):
 if not v:raise ValueError(m)
@lru_cache(None)
def enc(b):
 pix=np.frombuffer(b,np.uint8).reshape(16,4);raw=raw_encode(pix);ap=alpha_palette(raw[0],raw[1]);indices=int.from_bytes(raw[2:8],'little');values=pix[:,3].astype(np.int64)
 if any(value>0 and ap[(indices>>(3*k))&7]==0 for k,value in enumerate(values)):
  unique,counts=np.unique(values,return_counts=True);cost=np.zeros(65536,dtype=np.int64)
  for value,count in zip(unique,counts):
   errors=(AP.astype(np.int64)-int(value))**2
   if value>0:errors=np.where(AP>0,errors,10**12)
   errors=errors.min(axis=1)
   if value in (0,255):cost+=np.where(errors==0,0,10**12)
   cost+=errors*int(count)
  ix=int(cost.argmin());a,b=map(int,PAIRS[ix]);errors=(values[:,None]-AP[ix])**2;errors=np.where((values[:,None]>0)&(AP[ix]==0),10**12,errors);selectors=errors.argmin(axis=1)
  raw=bytes([a,b])+sum(int(x)<<(3*k) for k,x in enumerate(selectors)).to_bytes(6,'little')+raw[8:]
 return raw

def chunks(b,a,z):
 out=[]
 while a<z:
  typ,n,v=struct.unpack_from('<III',b,a);req(a+12+n<=z,'chunk overflow');out.append((typ,a+12,a+12+n,v));a+=12+n
 req(a==z,'chunk tail');return out

def parse_txd(b):
 root=chunks(b,0,len(b));req(len(root)==1 and root[0][0]==22,'TXD root');children=chunks(b,*root[0][1:3]);count=struct.unpack_from('<H',b,children[0][1])[0];out={}
 for typ,a,z,v in children[1:]:
  if typ!=21:continue
  sub=chunks(b,a,z);req(sub[0][0]==1,'native struct');a,z=sub[0][1:3];n=b[a+8:a+40].split(b'\0')[0].decode();req(n not in out,'duplicate native');out[n]=(a,z)
 req(len(out)==count==9,'native count');return out

def parse_jam(b):
 req(b[:4]==b'JAM1','JAM');start,length=struct.unpack_from('<II',b,4);count=struct.unpack_from('<I',b,544)[0];req(start+length==len(b),'JAM length');out=[]
 for i in range(count):
  at=556+28*i;v=struct.unpack_from('<7I',b,at);s=at+v[1];n=b[s:b.index(0,s)].decode();a=v[2]*2048;size=v[3];req(start<=a and a+size<=len(b),'member extent');out.append(dict(index=i,name=n,offset=a,size=size))
 req(count==1 and out[0]['name']=='dojo_deleted_scene_en.txd','member inventory');return out

def baseline():
 survey=jload(R/'work/analysis/text_population_survey_001.json');source=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso';current=R/'build/poc_integrated_1010_011/KungFuChaos_Integrated1010_HUD62_FallbackPNG_Dev_011.iso';proof={}
 for label,path,want in [('source',source,'3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'),('current011',current,'5f4bd2c681fd367d2873e75a21d3715efc520073cbf06e27cbeb9867f1b71d56')]:
  with path.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
  req(h==want,'ISO hash');proof[label]=dict(path=str(path.relative_to(R)),sha256=h,size=path.stat().st_size)
 siblings=[]
 with source.open('rb') as f,current.open('rb') as g:
  for c in survey['containers']:
   if c['container'] not in ['dojo_deleted_scene_en.group','dojo_deleted_scene_de.group','dojo_deleted_scene_fr.group','multipayoff_en.group','multipayoff_de.group','multipayoff_fr.group']:continue
   f.seek(c['iso_offset']);b=f.read(c['size']);g.seek(c['iso_offset']);bb=g.read(c['size']);req(b==bb,'current/source sibling drift');siblings.append(dict(name=c['container'],size=len(b),iso_offset=c['iso_offset'],sha256=H(b),source_equals_current011=True))
   if c['container']=='dojo_deleted_scene_en.group':jam=b
  plan=jload(R/'build/poc_integrated_1010_011/expected_writes.json');ap=next(a for a in plan['appends'] if a['writer']=='global_en.group');g.seek(ap['offset']);glob=g.read(ap['size']);strings=(R/'work/expanded_text_resources_006/strings.inf').read_bytes();req(strings in glob,'current strings exact');proof['strings']=dict(sha256=H(strings),current_global_sha256=H(glob),current_offset=ap['offset'])
 m=parse_jam(jam)[0];txd=jam[m['offset']:m['offset']+m['size']];req(H(txd)=='93bef353227ae7ce547a9a1d49085ad4085991f0cf5c4d27754accbc3e779286','source TXD identity');return txd,jam,m,proof,siblings

def apply(t,j,m,plan):
 req(plan['source_txd_sha256']==H(t) and plan['source_jam_sha256']==H(j),'plan baseline');ns=parse_txd(t);seen=set();out=bytearray(t)
 for w in plan['writes']:
  req(w['writer'] in ns,'writer');a,z=ns[w['writer']];i=w['block'];o=w['txd_offset'];req(256<=i<768 and o==a+92+16*i and w['jam_offset']==m['offset']+o,'protected range');before=bytes.fromhex(w['before_hex']);after=bytes.fromhex(w['after_hex']);req(len(before)==len(after)==16 and t[o:o+16]==before and before!=after,'write content');region=set(range(o,o+16));req(not region&seen,'overlap');seen|=region
 for w in plan['writes']:o=w['txd_offset'];out[o:o+16]=bytes.fromhex(w['after_hex'])
 out=bytes(out);jam=j[:m['offset']]+out+j[m['offset']+len(t):];verify(t,j,m,plan,out,jam);return out,jam

def verify(t,j,m,plan,out,jam):
 req(len(t)==len(out) and len(j)==len(jam),'size');expect=bytearray(t)
 for w in plan['writes']:o=w['txd_offset'];expect[o:o+16]=bytes.fromhex(w['after_hex'])
 req(bytes(expect)==out,'exact diff');req(jam==j[:m['offset']]+out+j[m['offset']+len(t):],'JAM sibling/padding');req(parse_txd(out)==parse_txd(t) and parse_jam(jam)==parse_jam(j),'inventory')
 for n,(a,z) in parse_txd(t).items():
  req(out[a:a+4188]==t[a:a+4188] and out[a+12380:z]==t[a+12380:z],'protected native')

def build(dest):
 req(not dest.exists(),'create-only output');dest.mkdir();t,j,m,proof,siblings=baseline();ns=parse_txd(t);inv=jload(S/'native_inventory.json')[:9];auth=jload(S/'selected_name_authority.json');fpath=pathlib.Path('G:/Downloads/Korean Traslate Project/Font/Galmuri11-Bold.ttf');fh=H(fpath.read_bytes());req(fh=='5265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af','font');tt=TTFont(fpath);cm=tt.getBestCmap();font=ImageFont.truetype(str(fpath),24);names={'cap':('PLAYER_CAPTAIN','캡틴 원톤'),'spa':('PLAYER_SPANKY','캔디 롤'),'nin':('PLAYER_NINJA','닌자 푸 히야'),'lam':('PLAYER_LAM','마스터 쇼-유'),'cho':('PLAYER_CHOP','촙 & 스틱스'),'chi':('PLAYER_CHIKI','손오공'),'xui':('PLAYER_XUITAN','쉬탄 사우어'),'sha':('PLAYER_ANG_WU','샤오 팅'),'luc':('PLAYER_LUCY','루시 캐논')};writes=[];records=[];images={};no=bytearray(t)
 for r in inv:
  n=r['identity']['name'];a,z=ns[n];raw=t[a:z];req(H(raw)==r['source_sha256'],'native source');req(struct.unpack_from('<IHHHHBBBBI',raw,72)==(1280,1,0,256,64,32,1,4,15,16384),'native fields');retained=raw[:92]+b''.join(raw[k:k+16] for k in range(92,len(raw),16));req(retained==raw,'retained-block no-op');no[a:z]=retained
  key,text=names[n[-3:]];authority=next(x for x in auth if x['source_key']==key);req(authority['draft_text']==text and authority['draft_text_utf8_sha256']==H(text.encode()),'wording authority');req(all(ord(c) in cm for c in text),'cmap')
  im=Image.new('RGBA',(256,64));d=ImageDraw.Draw(im);box=d.textbbox((0,0),text,font=font,stroke_width=1);w=box[2]-box[0];h=box[3]-box[1];req(w<=256 and h<=32,'font does not fit: '+n+str((w,h)));xy=((256-w)//2-box[0],16+(32-h)//2-box[1]);d.text(xy,text,font=font,fill=(245,245,245,255),stroke_width=1,stroke_fill=(0,0,0,255));art=np.array(im);req(not art[:16,:,3].any() and not art[48:,:,3].any(),'art spills');old=np.frombuffer(decode_bc3(raw[92:],256,64),np.uint8).reshape(64,256,4);clean=old.copy();clean[16:48]=0;prep=clean.copy();prep[16:48]=art[16:48];payload=bytearray(raw[92:])
  for i in range(256,768):
   x=i%64*4;y=i//64*4;b=prep[y:y+4,x:x+4];prior=raw[92+i*16:108+i*16];new=prior if np.array_equal(b,old[y:y+4,x:x+4]) else enc(b.tobytes())
   if new!=prior:writes.append(dict(writer=n,block=i,txd_offset=a+92+i*16,jam_offset=m['offset']+a+92+i*16,before_hex=prior.hex(),after_hex=new.hex(),size=16))
   payload[i*16:i*16+16]=new
  new=np.frombuffer(decode_bc3(bytes(payload),256,64),np.uint8).reshape(64,256,4);pillow=np.array(Image.frombytes('RGBA',(256,64),bytes(payload),'bcn',(3,'DXT5')));delta=int(np.abs(new.astype(int)-pillow.astype(int)).max());req(delta<=1,'two decoders');mask=np.zeros((64,256),bool);mask[16:48]=True;req(np.array_equal(old[~mask],new[~mask]),'protected hidden RGBA');req(np.array_equal(prep[:,:,3]>0,new[:,:,3]>0),'alpha support');req(np.all(new[:,:,3][prep[:,:,3]==255]==255),'opaque');ae=np.abs(prep[:,:,3].astype(int)-new[:,:,3].astype(int));req(ae.max()<=24,'alpha error')
  for label,arr in [('art',art),('clean_reference',clean),('prepared',prep),('decoded',new),('source',old)]:png(dest/(n+'_'+label+'.png'),Image.fromarray(arr))
  png(dest/(n+'_mask.png'),Image.fromarray(mask.astype(np.uint8)*255));put(dest/(n+'.native'),raw[:92]+bytes(payload));images[n]=[Image.fromarray(v) for v in [old,prep,new]]
  records.append(dict(name=n,text=text,authority=authority,source_native_sha256=H(raw),output_native_sha256=H(raw[:92]+bytes(payload)),header_sha256=H(raw[:92]),rectangle=[0,16,256,48],bbox=list(im.getchannel('A').getbbox()),measured_size=[w,h],position=list(xy),clean_reference_rgba_sha256=H(clean.tobytes()),prepared_rgba_sha256=H(prep.tobytes()),decoded_rgba_sha256=H(new.tobytes()),pillow_max_delta=delta,alpha_max_error=int(ae.max()),alpha_support_exact=True,protected_RGBA_including_hidden_exact=True))
 req(bytes(no)==t and j[:m['offset']]+bytes(no)+j[m['offset']+len(t):]==j,'full no-op');plan=dict(source_txd_sha256=H(t),source_jam_sha256=H(j),writes=writes);out,jam=apply(t,j,m,plan);back=bytearray(out)
 for wr in writes:o=wr['txd_offset'];back[o:o+16]=bytes.fromhex(wr['before_hex'])
 req(bytes(back)==t and jam[:m['offset']]+bytes(back)+jam[m['offset']+len(t):]==j,'inverse');put(dest/'dojo_deleted_scene_en.txd',out);put(dest/'dojo_deleted_scene_en.group',jam);put(dest/'noop.txd',t);put(dest/'noop.group',j);js(dest/'expected_writes.json',plan)
 negatives=[]
 def reject(label,fn):
  try:fn()
  except (ValueError,AssertionError,KeyError):negatives.append(label)
  else:raise ValueError('negative accepted '+label)
 for label,mut in [('overlap',lambda q:q['writes'].append(q['writes'][0])),('baseline',lambda q:q.update(source_txd_sha256='0'*64)),('protected',lambda q:q['writes'][0].update(block=0)),('unknown_writer',lambda q:q['writes'][0].update(writer='captain_sign')),('stale',lambda q:q['writes'][0].update(before_hex='00'*16))]:
  q=copy.deepcopy(plan);mut(q);reject(label,lambda:apply(t,j,m,q))
 def flip(b,i):return b[:i]+bytes([b[i]^1])+b[i+1:]
 for n,(a,z) in ns.items():
  for label,k in [('header',a),('protected',a+92)]:reject(n+'_'+label,lambda k=k:verify(t,j,m,plan,flip(out,k),jam))
 reject('JAM_padding',lambda:verify(t,j,m,plan,out,flip(jam,len(jam)-1)));reject('missing_writes',lambda:verify(t,j,m,plan,t,j))
 for bg,label in [(24,'dark'),(112,'gray'),(235,'light')]:
  sheet=Image.new('RGB',(800,9*90+30),(bg,bg,bg));d=ImageDraw.Draw(sheet);d.text((4,4),'SOURCE / PREPARED / DECODED BC3 - native size, static development',fill='white' if bg<128 else 'black')
  for idx,(n,ims) in enumerate(images.items()):
   y=30+idx*90;d.text((4,y),n,fill='white' if bg<128 else 'black')
   for k,im in enumerate(ims):tile=Image.new('RGBA',im.size,(bg,bg,bg,255));tile.alpha_composite(im);sheet.paste(tile.convert('RGB'),(k*268,y+18))
  png(dest/('review_'+label+'.png'),sheet)
 provenance=dict(font_path=str(fpath),font_sha256=fh,font_size=24,face_RGBA=[245,245,245,255],outline_RGBA=[0,0,0,255],stroke_width=1,pillow=pillow_version,freetype=ImageFont.core.freetype2_version,cmap={c:cm[ord(c)] for c in sorted(set(''.join(v[1] for v in names.values())))},license=[n.toUnicode() for n in tt['name'].names if n.nameID in [0,13,14] and n.platformID==3],no_shrink=True,no_word_changes=True)
 report=dict(status='DEVELOPMENT_ONLY',distribution_eligible=False,human_art_approval=False,runtime='NOT_RUN',baseline=proof,siblings=siblings,members=parse_jam(jam),native_inventory=[dict(name=n,start=a,end=z,source_sha256=H(t[a:z]),output_sha256=H(out[a:z])) for n,(a,z) in ns.items()],records=records,rendering=provenance,no_op_exact=True,inverse_exact=True,negative_controls=negatives,changed_blocks=len(writes),txd_sha256=H(out),jam_sha256=H(jam),size_growth=0,write_scope='Only nine bio_name natives; all other JAM bytes exact. No ISO/XBE/signature/UI writes.',source_pins={str(p.relative_to(R)):H(p.read_bytes()) for p in [S/'selected_name_authority.json',S/'native_inventory.json',S/'proposed_native_plan.json',C/'alpha_bc3.py',C/'bc3_reference.py',C/'color_fit.py',pathlib.Path(__file__)]})
 js(dest/'verification.json',report);print(json.dumps({k:report[k] for k in ['changed_blocks','txd_sha256','jam_sha256']},indent=2))
if __name__=='__main__':build(O/sys.argv[1])

