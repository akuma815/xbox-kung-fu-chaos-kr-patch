"""Independent read-only candidate checks; no producer/container writes. Run with -B."""
import sys,struct,hashlib,json,argparse,random
from pathlib import Path
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'work/loading_logo_independent_verify_001'))
from bc3_reference import decode_bc3
sys.path.insert(0,str(R/'work/locked_label_native_codec_001'))
import alpha_bc3 as c
import numpy as np
from PIL import Image
H=lambda b:hashlib.sha256(b).hexdigest()
DS='14ed8c9c515d9e63c990d1ea88ec9266b444908838779143b3326aed46986602'
GS='b943db648f3e8a22a138d6b8b2c427b1320eb0db63addd0a3f9516270cbda430'
PS='294cc4ad60b8fbf56cfd1021f069306da5d107a50901a27d439a7a68108da340'
EDIT={y*32+x for y in range(1,7) for x in range(3,29)}
def req(v,m):
 if not v:raise ValueError(m)
def chunks(b,a,z):
 while a<z:
  req(a+12<=z,'short chunk');t,n,v=struct.unpack_from('<III',b,a);req(a+12+n<=z,'chunk overflow')
  yield t,a+12,a+12+n
  a+=12+n
 req(a==z,'chunk tail')
def native(b):
 roots=list(chunks(b,0,len(b)));req(len(roots)==1 and roots[0][0]==22,'root')
 cs=list(chunks(b,*roots[0][1:]));req(cs[0][0]==1 and cs[0][2]-cs[0][1]==4,'dictionary header')
 count=struct.unpack_from('<H',b,cs[0][1])[0];items=[];found=[]
 for t,a,z in cs[1:]:
  if t!=21:continue
  ns=list(chunks(b,a,z));req(ns[0][0]==1,'native struct');s,e=ns[0][1:];req(e-s>=92,'native size');items.append((s,e))
  if b[s+8:s+40].split(b'\0')[0]==b'fe_locked':found.append((s,e))
 req(len(items)==count and len(found)==1,'count/name');s,e=found[0]
 req(e-s==4188 and struct.unpack_from('<I',b,s)[0]==5 and struct.unpack_from('<IHHHHBBBBI',b,s+72)==(1280,1,0,128,32,32,1,4,15,4096),'native metadata')
 return s+92,e

def member(b):
 req(b[:4]==b'JAM1' and len(b)>=556,'JAM header');start,size=struct.unpack_from('<II',b,4)
 req(start%2048==0 and start>=556 and start+size==len(b),'JAM extent');count=struct.unpack_from('<I',b,544)[0];end=556+28*count;req(end<=start,'JAM table');found=[];ranges=[];names=set()
 for i in range(count):
  o=556+28*i;v=struct.unpack_from('<7I',b,o);ns=o+v[1];req(end<=ns<start,'JAM name');ne=b.find(b'\0',ns,start);req(ne>=0,'name terminator');name=b[ns:ne];req(name not in names,'duplicate name');names.add(name)
  a=v[2]*2048;z=a+v[3];req(start<=a<=z<=len(b),'member bounds');ranges.append((a,z))
  if name==b'global_en.txd':found.append((a,z))
 ranges.sort();req(all(ranges[i][1]<=ranges[i+1][0] for i in range(len(ranges)-1)),'overlap');req(len(found)==1,'unique dictionary');return found[0]

def verify(db,gb,cd,cg,writes):
 req(len(db)==3607720 and H(db)==DS,'dictionary baseline');req(len(gb)==3934208 and H(gb)==GS,'group baseline')
 a,z=native(db);m,n=member(gb);req(gb[m:n]==db and H(db[a:z])==PS,'baseline member/payload')
 req(len(cd)==len(db) and native(cd)==(a,z),'candidate dictionary structure')
 req(len(cg)==len(gb) and member(cg)==(m,n) and cg[m:n]==cd,'candidate member structure')
 exp=bytearray(db);seen=set()
 for w in writes:
  k=w['block'];req(type(k) is int and k in EDIT and k not in seen and w['offset']==k*16,'write index');seen.add(k)
  before=bytes.fromhex(w['before_hex']);after=bytes.fromhex(w['after_hex']);p=a+k*16
  req(len(before)==len(after)==16 and before==db[p:p+16] and before!=after,'write evidence');exp[p:p+16]=after
 req(cd==bytes(exp),'unexplained dictionary bytes');req(cg==gb[:m]+cd+gb[n:],'unexplained group bytes')
 old=decode_bc3(db[a:z],128,32);new=decode_bc3(cd[a:z],128,32)
 for y in range(32):
  for x in range(128):
   if y//4*32+x//4 not in EDIT:
    p=4*(y*128+x);req(old[p:p+4]==new[p:p+4],'protected decoded pixel')
 return {'dictionary_sha256':H(cd),'group_sha256':H(cg),'payload_sha256':H(cd[a:z]),'changed_blocks':len(writes),'protected_blocks':100,'parsed_payload_offset':a,'parsed_member_offset':m}

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--txd');ap.add_argument('--group');ap.add_argument('--writes');args=ap.parse_args()
 db=(R/'work/expanded_font_dictionary_007_three_font/assets/global_en.txd').read_bytes();gb=(R/'work/expanded_text_resources_006/global_en.group').read_bytes()
 result={'baseline_noop':verify(db,gb,db,gb,[])};a,z=native(db);m,n=member(gb)
 # Independent exhaustive scalar endpoint oracle, separate search implementation.
 rng=random.Random(8172);alpha_cases=[[0]*16,[255]*16,[0,255]*8,[1,254]*8,list(range(0,256,17)),[rng.randrange(256) for _ in range(16)]]
 records=[]
 for values in alpha_cases:
  encoded=c.encode_alpha(np.array(values,dtype=np.int64));q=list(decode_bc3(encoded+struct.pack('<HHI',65535,0,0),4,4)[3::4]);cost=sum((v-w)**2 for v,w in zip(values,q));best=None
  for x in range(256):
   for y in range(256):
    pal=[x,y]+([(x*(7-j)+y*j)//7 for j in range(1,7)] if x>y else [(x*(5-j)+y*j)//5 for j in range(1,5)]+[0,255])
    if (0 in values and 0 not in pal) or (255 in values and 255 not in pal):continue
    err=sum(min((v-p)**2 for p in pal) for v in values)
    item=(err,x,y)
    if best is None or item<best:best=item
  req((cost,*encoded[:2])==best,'global alpha optimum/tie');records.append({'values':values,'cost':cost,'endpoints':list(encoded[:2])})
 result['independent_exhaustive_alpha']=records
 # Random RGBA extremes, hidden color invariance and strict output subset.
 for j in range(24):
  p=np.array([[rng.randrange(256) for _ in range(4)] for _ in range(16)],dtype=np.int64);p[0,3]=0;p[1,3]=255
  encoded=c.encode_block(p);q=np.frombuffer(decode_bc3(encoded,4,4),np.uint8).reshape(16,4)
  req(q[0,3]==0 and q[1,3]==255,'alpha extrema');req(struct.unpack_from('<H',encoded,8)[0]>struct.unpack_from('<H',encoded,10)[0],'RGB order')
  p[0,:3]=[255,0,131];req(c.encode_block(p)==encoded,'hidden color influence')
 result['random_edge_cases']=24
 im=c.source_pixels(db[a:z]);im.paste((255,255,255,255),(12,4,16,8));payload,w=c.prepare_payload(im,db[a:z]);cd=db[:a]+payload+db[z:];cg=gb[:m]+cd+gb[n:];result['in_memory_fixture']=verify(db,gb,cd,cg,w)
 rejects=[]
 def reject(label,d,g,ws):
  try:verify(db,gb,d,g,ws)
  except (ValueError,KeyError,TypeError):rejects.append(label)
  else:raise AssertionError('accepted '+label)
 def flip(b,p):return b[:p]+bytes([b[p]^1])+b[p+1:]
 reject('protected block',flip(cd,a),cg,w);reject('dictionary header',flip(cd,20),cg,w);reject('group padding',cd,flip(cg,len(cg)-1),w);reject('missing writes',cd,cg,[]);reject('duplicate writer',cd,cg,w+w)
 bad=[dict(w[0])];bad[0]['before_hex']='00'*16;reject('stale before',cd,cg,bad)
 bad=[dict(w[0])];bad[0]['offset']+=16;reject('wrong offset',cd,cg,bad)
 reject('original dictionary regression',(R/'extracted/jam/global_en/global_en.txd').read_bytes(),cg,w)
 result['negative_controls']=rejects
 result['implementation_sha256']={str(p.relative_to(R)):H(p.read_bytes()) for p in [Path(__file__),R/'work/locked_label_native_codec_001/alpha_bc3.py',R/'work/locked_label_native_codec_001/color_fit.py',R/'work/loading_logo_independent_verify_001/bc3_reference.py']}
 if any([args.txd,args.group,args.writes]):
  req(all([args.txd,args.group,args.writes]),'all candidate arguments required');ws=json.loads(Path(args.writes).read_text('utf8'));result['candidate']=verify(db,gb,Path(args.txd).read_bytes(),Path(args.group).read_bytes(),ws)
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
