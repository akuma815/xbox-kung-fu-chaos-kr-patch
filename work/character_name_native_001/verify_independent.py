"""Independent persisted-byte verification. Does not import the producer or its decoder."""
import pathlib,json,struct,hashlib
import numpy as np
from PIL import Image
O=pathlib.Path(__file__).resolve().parent;R=O.parents[1];D=O/'candidate_002';H=lambda b:hashlib.sha256(b).hexdigest();load=lambda p:json.loads(p.read_bytes())
def check(x,m):
 if not x:raise ValueError(m)
def children(b,a,z):
 out=[]
 while a<z:
  typ,n,v=struct.unpack_from('<III',b,a);check(a+12+n<=z,'chunk bounds');out.append((typ,a+12,a+12+n));a+=12+n
 check(a==z,'chunk tail');return out
def natives(b):
 r=children(b,0,len(b));check(len(r)==1 and r[0][0]==22,'TXD');cc=children(b,*r[0][1:]);num=struct.unpack_from('<H',b,cc[0][1])[0];out={}
 for typ,a,z in cc[1:]:
  if typ==21:
   sub=children(b,a,z);check(sub[0][0]==1,'struct');a,z=sub[0][1:];n=b[a+8:a+40].split(b'\0')[0].decode();check(n not in out,'unique');out[n]=(a,z)
 check(len(out)==num==9,'nine');return out
def decode(raw,w,h):
 arr=np.empty((h,w,4),np.uint8)
 for i in range(w*h//16):
  b=raw[16*i:16*i+16];a0,a1=b[:2];ap=[a0,a1]+([((7-k)*a0+k*a1)//7 for k in range(1,7)] if a0>a1 else [((5-k)*a0+k*a1)//5 for k in range(1,5)]+[0,255]);ai=int.from_bytes(b[2:8],'little');c0,c1,ci=struct.unpack_from('<HHI',b,8)
  def rgb(c):
   r=(c>>11)&31;g=(c>>5)&63;v=c&31;return np.array([(r<<3)|(r>>2),(g<<2)|(g>>4),(v<<3)|(v>>2)],np.int32)
  c0=rgb(c0);c1=rgb(c1);cp=[c0,c1,(2*c0+c1)//3,(c0+2*c1)//3];x=i%(w//4)*4;y=i//(w//4)*4
  for k in range(16):arr[y+k//4,x+k%4]=[*cp[(ci>>(2*k))&3],ap[(ai>>(3*k))&7]]
 return arr
report=load(D/'verification.json');plan=load(D/'expected_writes.json');survey=load(R/'work/analysis/text_population_survey_001.json');c=next(c for c in survey['containers'] if c['container']=='dojo_deleted_scene_en.group')
with (R/report['baseline']['source']['path']).open('rb') as f:f.seek(c['iso_offset']);source=f.read(c['size'])
count=struct.unpack_from('<I',source,544)[0];check(count==1,'member count');v=struct.unpack_from('<7I',source,556);off=v[2]*2048;size=v[3];check(source[556+v[1]:source.index(0,556+v[1])]==b'dojo_deleted_scene_en.txd','member name');t=source[off:off+size];out=(D/'dojo_deleted_scene_en.txd').read_bytes();jam=(D/'dojo_deleted_scene_en.group').read_bytes();check(len(t)==len(out) and len(jam)==len(source),'sizes');check(jam==source[:off]+out+source[off+size:],'all other member/header/padding bytes');ns=natives(t);check(natives(out)==ns,'native inventory');check((D/'noop.txd').read_bytes()==t and (D/'noop.group').read_bytes()==source,'no-op');expected=bytearray(t);back=bytearray(out);allowed=set()
for w in plan['writes']:
 a,z=ns[w['writer']];o=w['txd_offset'];check(256<=w['block']<768 and o==a+92+w['block']*16 and w['jam_offset']==off+o,'allowed envelope');check(not allowed.intersection(range(o,o+16)),'overlap');allowed.update(range(o,o+16));before=bytes.fromhex(w['before_hex']);after=bytes.fromhex(w['after_hex']);check(t[o:o+16]==before and out[o:o+16]==after,'record');expected[o:o+16]=after;back[o:o+16]=before
check(bytes(expected)==out and bytes(back)==t,'full final diff and inverse');metrics={}
for n,(a,z) in ns.items():
 raw=out[a:z];check(raw[:92]==t[a:a+92] and raw[:4188]==t[a:a+4188] and raw[12380:]==t[a+12380:z],'headers/protected blocks');check((D/(n+'.native')).read_bytes()==raw,'persisted native');old=decode(t[a+92:z],256,64);new=decode(raw[92:],256,64);pil=np.array(Image.frombytes('RGBA',(256,64),raw[92:],'bcn',(3,'DXT5')));check(np.abs(new.astype(int)-pil.astype(int)).max()<=1,'Pillow independent decode');mask=np.array(Image.open(D/(n+'_mask.png')))>0;ideal=np.zeros((64,256),bool);ideal[16:48]=True;check(np.array_equal(mask,ideal),'mask');check(np.array_equal(old[~mask],new[~mask]),'protected hidden RGBA');prep=np.array(Image.open(D/(n+'_prepared.png')));check(np.array_equal(prep[:,:,3]>0,new[:,:,3]>0),'support');check(np.all(new[:,:,3][prep[:,:,3]==255]==255),'opaque');clean=np.array(Image.open(D/(n+'_clean_reference.png')));check(not clean[mask].any() and np.array_equal(clean[~mask],old[~mask]),'clean reference');persist=np.array(Image.open(D/(n+'_decoded.png')));check(np.abs(new.astype(int)-persist.astype(int)).max()<=1,'persisted decoded PNG');metrics[n]=dict(native_sha256=H(raw),protected_RGBA_exact=True,alpha_support_exact=True,pillow_max_delta=int(np.abs(new.astype(int)-pil.astype(int)).max()),alpha_max_error=int(np.abs(new[:,:,3].astype(int)-prep[:,:,3].astype(int)).max()))
repeat=O/'repeat_001';checks={}
for p in D.iterdir():
 if p.is_file():q=repeat/p.name;check(q.exists() and p.read_bytes()==q.read_bytes(),'clean repeat '+p.name);checks[p.name]=H(p.read_bytes())
for p,h in report['source_pins'].items():check(H((R/p).read_bytes())==h,'pin stable')
result=dict(status='PASS',runtime='NOT_RUN',txd_sha256=H(out),jam_sha256=H(jam),native_count=9,member_count=1,inverse_and_noop_exact=True,protected_RGBA_including_hidden_exact=True,full_final_diff_exact=True,repeat_all_files_exact=checks,metrics=metrics)
with (O/'independent_persisted_verification.json').open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
print('PASS',len(checks),'repeat files',H(jam))
