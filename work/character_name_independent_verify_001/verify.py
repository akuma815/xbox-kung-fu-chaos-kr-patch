import pathlib, hashlib, json, struct, re, copy
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
R=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=R/'work/character_name_independent_verify_001'; P=R/'work/character_name_native_001'; C=P/'candidate_002'
H=lambda b:hashlib.sha256(b).hexdigest()
def fh(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def js(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def load(p):return json.loads(p.read_bytes())
def ck(x,s):
 if not x:raise ValueError(s)
pins={P/'frozen_manifest.json':'682aed7ef19f98cdf4d880f510644070b2ec4ffb0b5ffb2df92975802ea3e547',P/'REPORT.md':'1780f46b2980fa429422005f7d22d94232913b0b06c8ef63595994ac8958665b',C/'dojo_deleted_scene_en.txd':'93692ec8c7b43c32fb1ceb71ddcaf75c1e6c96784343f7228e937d7fec4f62bd',C/'dojo_deleted_scene_en.group':'7a3af0cbf85b1cf2d00cab3c8366e010b526f434acb87c6265a9fe8ed4a9e5a2',R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso':'3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2',R/'build/poc_integrated_1010_011/KungFuChaos_Integrated1010_HUD62_FallbackPNG_Dev_011.iso':'5f4bd2c681fd367d2873e75a21d3715efc520073cbf06e27cbeb9867f1b71d56'}
def checks():
 out={}
 for p,h in pins.items():v=fh(p);ck(v==h,'pin '+str(p));out[str(p.relative_to(R))]=v
 for rel,v in load(P/'frozen_manifest.json').items():
  if rel.startswith('candidate_001/'):continue
  p=P/rel;ck(p.stat().st_size==v['size'] and fh(p)==v['sha256'],'producer freeze '+rel)
 return out
before=checks();js(O/'hashes_before.json',before)
def jam(b):
 ck(b[:4]==b'JAM1','magic');base,span=struct.unpack_from('<II',b,4);ck(base+span==len(b),'JAM span');n=struct.unpack_from('<I',b,544)[0];out=[]
 for i in range(n):
  loc=556+28*i;v=struct.unpack_from('<7I',b,loc);s=loc+v[1];name=b[s:b.index(0,s)].decode('ascii');a=v[2]*2048;z=a+v[3];ck(base<=a<=z<=len(b),'JAM range');out.append((name,a,z))
 ck(len({x[0] for x in out})==n,'JAM duplicate');return out

def tree(b,a,z):
 out=[]
 while a<z:
  ck(a+12<=z,'RW header');t,n,v=struct.unpack_from('<III',b,a);end=a+12+n;ck(end<=z,'RW span');out.append((t,a+12,end,v));a=end
 ck(a==z,'RW end');return out

def natives(b):
 root=tree(b,0,len(b));ck(len(root)==1 and root[0][0]==22,'TXD');r=root[0];ch=tree(b,r[1],r[2]);out={}
 for t,a,z,v in ch:
  if t==21:
   subs=tree(b,a,z);ck(subs[0][0]==1,'native struct');_,a,z,_=subs[0];name=b[a+8:a+40].split(b'\0')[0].decode();ck(name not in out,'native duplicate');out[name]=(a,z)
 ck(len(out)==struct.unpack_from('<H',b,ch[0][1])[0]==9,'native population');return out

def decode(b):
 arr=np.empty((64,256,4),dtype=np.uint8)
 for k in range(1024):
  q=b[k*16:k*16+16];a,beta=q[:2];av=[a,beta]+([( (7-i)*a+i*beta)//7 for i in range(1,7)] if a>beta else [((5-i)*a+i*beta)//5 for i in range(1,5)]+[0,255]);aa=int.from_bytes(q[2:8],'little');c0,c1,cs=struct.unpack('<HHI',q[8:]);rgb=[]
  for c in [c0,c1]:
   r=(c>>11)&31;g=(c>>5)&63;b0=c&31;rgb.append(((r<<3)|(r>>2),(g<<2)|(g>>4),(b0<<3)|(b0>>2)))
  rgb += [tuple((2*rgb[0][i]+rgb[1][i])//3 for i in range(3)),tuple((rgb[0][i]+2*rgb[1][i])//3 for i in range(3))]
  x=(k%64)*4;y=(k//64)*4
  for p in range(16):arr[y+p//4,x+p%4]=(*rgb[(cs>>(2*p))&3],av[(aa>>(3*p))&7])
 return arr
iso=list(pins)[-2:];survey=load(R/'work/analysis/text_population_survey_001.json');siblings=[]
for c in survey['containers']:
 if c['container'] not in ['dojo_deleted_scene_'+s+'.group' for s in ['en','de','fr']]+['multipayoff_'+s+'.group' for s in ['en','de','fr']]:continue
 blobs=[]
 for p in iso:
  with p.open('rb') as f:f.seek(c['iso_offset']);blobs.append(f.read(c['size']))
 ck(blobs[0]==blobs[1],'source/current sibling');siblings.append({'name':c['container'],'offset':c['iso_offset'],'size':c['size'],'sha256':H(blobs[0])})
 if c['container']=='dojo_deleted_scene_en.group':source=blobs[0]
sm=jam(source);ck(len(sm)==1,'one member');_,ta,tz=sm[0];st=source[ta:tz];out=C.joinpath('dojo_deleted_scene_en.txd').read_bytes();oj=C.joinpath('dojo_deleted_scene_en.group').read_bytes();ns=natives(st);ck(natives(out)==ns and jam(oj)==sm,'structure');ck(oj==source[:ta]+out+source[tz:],'JAM complement')
strings=(R/'work/expanded_text_resources_006/strings.inf').read_bytes();ap=next(x for x in load(R/'build/poc_integrated_1010_011/expected_writes.json')['appends'] if x['writer']=='global_en.group')
with iso[1].open('rb') as f:f.seek(ap['offset']);gb=f.read(ap['size'])
ck(strings in gb,'selected strings in current011')
try:txt=strings.decode('utf-16')
except UnicodeError:txt=strings.decode('utf8-sig')
fontpath=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Font\Galmuri11-Bold.ttf');ck(fh(fontpath)=='5265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af','font pin');font=ImageFont.truetype(str(fontpath),24);cmap=TTFont(fontpath).getBestCmap();auth=load(R/'work/character_name_image_scope_001/selected_name_authority.json')
names={'cap':('PLAYER_CAPTAIN','캡틴 원톤'),'spa':('PLAYER_SPANKY','캔디 롤'),'nin':('PLAYER_NINJA','닌자 푸 히야'),'lam':('PLAYER_LAM','마스터 쇼-유'),'cho':('PLAYER_CHOP','촙 & 스틱스'),'chi':('PLAYER_CHIKI','손오공'),'xui':('PLAYER_XUITAN','쉬탄 사우어'),'sha':('PLAYER_ANG_WU','샤오 팅'),'luc':('PLAYER_LUCY','루시 캐논')}
plan=load(C/'expected_writes.json');ck(H(st)==plan['source_txd_sha256'] and H(source)==plan['source_jam_sha256'],'plan source');records=[];protected=np.ones((64,256),bool);protected[16:48]=False
for name,(a,z) in ns.items():
 raw=st[a:z];new=out[a:z];ck(len(raw)==len(new)==16476,'native length');ck(struct.unpack_from('<IHHHHBBBBI',raw,72)==(1280,1,0,256,64,32,1,4,15,16384),'native dimensions');ck(new[:4188]==raw[:4188] and new[12380:]==raw[12380:],'protected bytes');ck(new==C.joinpath(name+'.native').read_bytes(),'persisted native')
 key,text=names[name[-3:]];authority=next(x for x in auth if x['source_key']==key);ck(text==authority['draft_text'] and H(text.encode())==authority['draft_text_utf8_sha256'],'wording');line=next(x for x in txt.splitlines() if re.match(r'^'+key+r'\s*=',x));ck(line.split('=',1)[1].strip().strip('"')==text,'selected strings name');ck(all(ord(c) in cmap and cmap[ord(c)]!='.notdef' for c in text),'glyph')
 im=Image.new('RGBA',(256,64));d=ImageDraw.Draw(im);b=d.textbbox((0,0),text,font=font,stroke_width=1);w,h=b[2]-b[0],b[3]-b[1];xy=((256-w)//2-b[0],16+(32-h)//2-b[1]);ck(w<=256 and h<=32,'bounds');d.text(xy,text,font=font,fill=(245,245,245,255),stroke_width=1,stroke_fill=(0,0,0,255));art=np.array(im);old=decode(raw[92:]);dec=decode(new[92:]);clean=old.copy();clean[16:48]=0;prep=clean.copy();prep[16:48]=art[16:48];ck(not art[protected].any(),'art band');ck(np.array_equal(old[protected],dec[protected]),'hidden RGBA');ck(np.array_equal(prep[:,:,3],dec[:,:,3]),'alpha exact');pillow=np.array(Image.frombytes('RGBA',(256,64),new[92:],'bcn',(3,'DXT5')));delta=int(np.abs(dec.astype(int)-pillow.astype(int)).max());ck(delta<=1,'decoder crosscheck')
 for tag,arr in [('art',art),('source',old),('prepared',prep),('clean_reference',clean),('decoded',dec)]:ck(np.array_equal(arr,np.array(Image.open(C/(name+'_'+tag+'.png')))),tag+' persisted')
 Image.fromarray(dec).save(O/(name+'_decoded.png'));records.append({'name':name,'text':text,'bbox':im.getbbox(),'source_sha256':H(raw),'candidate_sha256':H(new),'decoder_max_delta':delta,'alpha_exact':True,'protected_hidden_RGBA_exact':True})
 for bg in [24,112,235]:
  canvas=Image.new('RGBA',(256*3,64),(bg,bg,bg,255))
  for i,img in enumerate([old,prep,dec]):canvas.alpha_composite(Image.fromarray(img),(i*256,0))
  canvas.convert('RGB').save(O/(name+'_bg'+str(bg)+'.png'))

def verify(plan,target,jtarget):
 ck(plan['source_txd_sha256']==H(st) and plan['source_jam_sha256']==H(source),'baseline');b=bytearray(st);seen=set()
 for wr in plan['writes']:
  ck(wr['writer'] in ns,'writer');a,z=ns[wr['writer']];i=wr['block'];o=wr['txd_offset'];ck(256<=i<768 and o==a+92+16*i and wr['jam_offset']==o+ta,'write boundary');ck(o not in seen,'overlap');seen.add(o);pre=bytes.fromhex(wr['before_hex']);post=bytes.fromhex(wr['after_hex']);ck(len(pre)==len(post)==16 and pre==st[o:o+16] and pre!=post,'stale');b[o:o+16]=post
 ck(bytes(b)==target,'exact writes');ck(jtarget==source[:ta]+target+source[tz:],'JAM padding');return b
verify(plan,out,oj);inverse=bytearray(out)
for wr in plan['writes']:o=wr['txd_offset'];inverse[o:o+16]=bytes.fromhex(wr['before_hex'])
ck(bytes(inverse)==st and oj[:ta]+inverse+oj[tz:]==source,'full inverse');ck(C.joinpath('noop.txd').read_bytes()==st and C.joinpath('noop.group').read_bytes()==source,'no-op')
negative=[]
def reject(label,p,t,j):
 try:verify(p,t,j)
 except ValueError as e:negative.append({'case':label,'rejected_by':str(e)})
 else:raise ValueError('accepted negative '+label)
for label,fn in [('duplicate',lambda p:p['writes'].append(p['writes'][0])),('missing',lambda p:p['writes'].pop()),('stale',lambda p:p['writes'][0].update(before_hex='00'*16)),('out_of_band',lambda p:p['writes'][0].update(block=0)),('unknown_writer',lambda p:p['writes'][0].update(writer='captain_sign')),('wrong_source',lambda p:p.update(source_txd_sha256='0'*64))]:
 p=copy.deepcopy(plan);fn(p);reject(label,p,out,oj)
def flip(b,i):return b[:i]+bytes([b[i]^1])+b[i+1:]
for n,(a,z) in ns.items():
 for label,o in [('header',a),('protected_payload',a+92)]:reject(n+'_'+label,plan,flip(out,o),oj)
reject('JAM_tail',plan,out,flip(oj,len(oj)-1))
js(O/'evidence.json',{'status':'PASS_STATIC_COMPONENT_ONLY','runtime':'NOT_RUN','human_artwork_approval':False,'records':records,'siblings_source_current_exact':siblings,'members':sm,'changed_blocks':len(plan['writes']),'no_op_exact':True,'full_inverse_exact':True,'negatives':negative,'strings_sha256':H(strings),'current_global_sha256':H(gb),'source_txd_sha256':H(st),'source_jam_sha256':H(source)})
js(O/'hashes_after.json',checks());print('PASS independent checks: nine natives, '+str(len(negative))+' negative witnesses')
