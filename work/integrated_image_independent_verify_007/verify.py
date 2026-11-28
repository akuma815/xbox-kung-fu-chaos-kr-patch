import pathlib,struct,hashlib,json,re,io,copy
R=pathlib.Path(__file__).resolve().parents[2]; W=pathlib.Path(__file__).resolve().parent
S=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'; T=R/'build/poc_integrated_1010_005/KungFuChaos_Integrated1010_Spacing2_Dev_005.iso'
H=lambda b:hashlib.sha256(b).hexdigest()
def ck(v,m):
 if not v:raise ValueError(m)
def rd(p):return (R/p).read_bytes()
def js(p):return json.loads(rd(p))
def u(b,p):return struct.unpack_from('<I',b,p)[0]
def put(n,o):
 with (W/n).open('x',encoding='utf8')as f:json.dump(o,f,ensure_ascii=False,indent=2);f.write('\n')
def disjoint(r):
 r=sorted(r);ck(all(a[1]<=b[0] for a,b in zip(r,r[1:])),'sector or interval ownership collision')
def filesystem(path):
 entries={};allocated=[(32,33,'volume')];visited=set()
 with path.open('rb')as f:
  f.seek(65536);v=f.read(2048);ck(v[:20]==v[-20:]==b'MICROSOFT*XBOX*MEDIA','volume signature')
  def directory(prefix,sector,size):
   ck((sector,size)not in visited,'directory reuse');visited.add((sector,size));ck(size and sector*2048+size<=path.stat().st_size,'directory bounds')
   allocated.append((sector,sector+(size+2047)//2048,prefix+'/'));f.seek(sector*2048);data=f.read(size);nodes=set();intervals=[]
   def node(p):
    ck(p not in nodes and p+14<=size,'directory node');nodes.add(p)
    left,right,start,n,attr,nlen=struct.unpack_from('<HHIIBB',data,p);ck(nlen and p+14+nlen<=size,'name bounds')
    name=data[p+14:p+14+nlen].decode('ascii');ck(not any(c in name for c in '/\\\0:')and name not in ('.','..'),'name')
    key=prefix+'/'+name if prefix else name;ck(key.casefold()not in entries,'duplicate');ck(start*2048+n<=path.stat().st_size,'file bounds')
    entries[key.casefold()]={'path':key,'sector':start,'size':n,'attr':attr,'entry':sector*2048+p,'left':left,'right':right}
    intervals.append((p,p+14+nlen,key))
    if attr&16:
     if n:directory(key,start,n)
    elif n:allocated.append((start,start+(n+2047)//2048,key))
    if left:node(left*4)
    if right:node(right*4)
   node(0);disjoint(intervals)
  directory('',u(v,20),u(v,24))
 disjoint(allocated);return entries,allocated

req=ck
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

"""Pure Python BC3 decoder: little-endian RGB565; always four color entries.
Alpha uses independent endpoint comparison. Integer interpolation rounds down;
comparison with Pillow permits one unit RGB/alpha rounding, never layout changes.
"""
import struct

def decode_bc3(data,width=256,height=256):
 if width%4 or height%4 or len(data)!=width*height:raise ValueError('BC3 dimensions/length')
 out=bytearray(width*height*4)
 for n in range(len(data)//16):
  b=data[n*16:n*16+16];a0,a1=b[:2];ai=int.from_bytes(b[2:8],'little');c0,c1,ci=struct.unpack_from('<HHI',b,8)
  def rgb(c):
   r=c>>11;g=(c>>5)&63;v=c&31
   return ((r<<3)|(r>>2),(g<<2)|(g>>4),(v<<3)|(v>>2))
  p,q=rgb(c0),rgb(c1)
  colors=[p,q,tuple((2*x+y)//3 for x,y in zip(p,q)),tuple((x+2*y)//3 for x,y in zip(p,q))]
  alphas=[a0,a1]+([( (7-i)*a0+i*a1)//7 for i in range(1,7)] if a0>a1 else [((5-i)*a0+i*a1)//5 for i in range(1,5)]+[0,255])
  bx=(n%(width//4))*4;by=(n//(width//4))*4
  for k in range(16):
   i=((by+k//4)*width+bx+k%4)*4;out[i:i+4]=bytes((*colors[(ci>>(k*2))&3],alphas[(ai>>(k*3))&7]))
 return bytes(out)

def endpoint_patterns(data,indices):
 counts={'blocks':0,'less':0,'equal':0,'greater':0,'less_using_interpolated':0,'equal_using_index3':0};examples=[]
 for n in indices:
  c0,c1,i=struct.unpack_from('<HHI',data,n*16+8);counts['blocks']+=1;kind='less' if c0<c1 else 'equal' if c0==c1 else 'greater';counts[kind]+=1
  used={(i>>(k*2))&3 for k in range(16)}
  bad=(c0<c1 and bool(used&{2,3})) or (c0==c1 and 3 in used and c0!=0)
  counts['less_using_interpolated']+=c0<c1 and bool(used&{2,3});counts['equal_using_index3']+=c0==c1 and 3 in used
  if bad:examples.append(n)
 counts['second_decoder_nonconforming_pattern_indices']=examples
 return counts

from PIL import Image
B=R/'build/poc_integrated_1010_006/KungFuChaos_Integrated1010_Spacing2_Loading_Dev_006.iso'
F=R/'build/poc_integrated_1010_007/KungFuChaos_Integrated1010_Spacing2_Loading_Locked_Dev_007.iso'
C=R/'work/locked_label_native_codec_001/font_candidate_001'
EDIT={y*32+x for y in range(1,7) for x in range(3,29)}
def filehash(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  while b:=f.read(8388608):h.update(b)
 return h.hexdigest()
def asset(p,e):
 with p.open('rb')as f:f.seek(e['sector']*2048);return f.read(e['size'])
def delta(old,new):
 ck(len(old)==len(new),'archive length');a,z=member(old);aa,zz=member(new);ck((a,z)==(aa,zz),'member metadata')
 tx=old[a:z];nt=new[a:z];p,q=native(tx);ck(native(nt)==(p,q),'native metadata')
 start=a+p;end=a+q;ck(old[:start]==new[:start] and old[end:]==new[end:],'non-label bytes')
 blocks=[i for i in range(256) if old[start+i*16:start+(i+1)*16]!=new[start+i*16:start+(i+1)*16]]
 ck(set(blocks)<=EDIT,'protected block');return start,end,blocks

def overlay(raw,pos,old,new,off):
 out=bytearray(raw);lo=max(pos,off);hi=min(pos+len(raw),off+len(old))
 if lo<hi:
  ck(raw[lo-pos:hi-pos]==old[lo-off:hi-off],'stale expected source')
  out[lo-pos:hi-pos]=new[lo-off:hi-off]
 return bytes(out)
def exact(a,b):ck(a==b,'unexplained or missing bytes')
def geometry(n):ck(n==3482644480,'final size')
def main():
 pins=js('build/poc_integrated_1010_007/frozen_pins.json');checked={}
 for name,h in pins.items():
  actual=filehash(R/name);ck(actual==h,'frozen source hash '+name);checked[name]=actual
 print('ALL_FROZEN_PINS_PASS',len(checked),flush=True)
 fs,sa=filesystem(S);fb,ba=filesystem(B);ff,fa=filesystem(F)
 ck(ff==fb and fa==ba,'all filesystem metadata');ck(fs.keys()==fb.keys() and len(fs)==423,'tree membership');geometry(F.stat().st_size)
 old=asset(B,fb['global_en.group']);new=asset(F,ff['global_en.group']);exact(new,(C/'global_en.group').read_bytes())
 p,q,blocks=delta(old,new);ck(set(blocks)==EDIT and sum(x!=y for x,y in zip(old,new))==2048,'delta population')
 a,z=member(new);tx=new[a:z];payload=new[p:q];exact(tx,(C/'global_en.txd').read_bytes());exact(payload,(C/'fe_locked.bc3').read_bytes())
 rgba=decode_bc3(payload,128,32);original=decode_bc3(old[p:q],128,32)
 with Image.open(C/'fe_locked_native.png')as im:ck(im.size==(128,32) and im.convert('RGBA').tobytes()==rgba,'selected preview binding')
 exact(Image.frombytes('RGBA',(128,32),payload,'bcn',(3,'DXT5')).tobytes(),rgba)
 for y in range(32):
  for x in range(128):
   if y//4*32+x//4 not in EDIT:
    i=(y*128+x)*4;exact(original[i:i+4],rgba[i:i+4])
 for label,bg in [('black',0),('dark',24),('white',255)]:
  comp=Image.alpha_composite(Image.new('RGBA',(128,32),(bg,bg,bg,255)),Image.frombytes('RGBA',(128,32),rgba)).convert('RGB')
  with Image.open(C/('fe_locked_native_'+label+'.png'))as im:exact(im.convert('RGB').tobytes(),comp.tobytes())
 negatives={}
 def reject(label,fn):
  try:fn()
  except (ValueError,struct.error,UnicodeError)as e:negatives[label]=str(e)
  else:raise ValueError('negative accepted '+label)
 for label,k in [('JAM header',20),('TXD header',a+20),('native header',p-8),('protected block',p),('sibling texture',q+32),('tail padding',len(new)-1)]:
  bad=bytearray(new);bad[k]^=1;reject(label,lambda b=bytes(bad):delta(old,b))
 reject('truncated final',lambda:geometry(F.stat().st_size-1));reject('extra final tail',lambda:geometry(F.stat().st_size+1))
 reject('overlap',lambda:disjoint([(1,4,'a'),(3,6,'b')]))
 reject('stale source',lambda:overlay(b'xyz',0,b'abc',b'def',0))
 exact(overlay(b'012345',0,b'23',b'AB',2),b'01AB45')
 reject('nonlabel image delta',lambda:exact(b'X1AB45',overlay(b'012345',0,b'23',b'AB',2)))
 reject('missing selected write',lambda:exact(old,new))
 bad=bytearray(new);bad[p+16*35]^=1;reject('wrong permitted candidate bytes',lambda:exact(bytes(bad),new))
 files=[]
 for key,e in sorted(fs.items()):
  if e['attr']&16:continue
  # streaming whole-member hashing, including very large movies
  hs=[]
  for path,entry in [(S,e),(B,fb[key]),(F,ff[key])]:
   h=hashlib.sha256();remain=entry['size']
   with path.open('rb')as f:
    f.seek(entry['sector']*2048)
    while remain:
     b=f.read(min(remain,8388608));ck(b,'truncated file');remain-=len(b);h.update(b)
   hs.append(h.hexdigest())
  ck(key=='global_en.group' or hs[1]==hs[2],'non-global file changed')
  files.append(dict(path=key,original=hs[0],baseline=hs[1],final=hs[2]))
 changed=[x['path']for x in files if x['original']!=x['final']]
 ck(len(files)==400 and set(changed)=={'default.xbe','front_end_en.group','global_en.group','loader_en.group'},'original file population')
 print('PARSE_PREVIEW_NEGATIVES_AND_ALL_400_FILES_PASS',flush=True)
 hashes={k:hashlib.sha256()for k in ['original','baseline','final','inverse']};pos=0;diff=0;off=ff['global_en.group']['sector']*2048
 with S.open('rb')as s,B.open('rb')as b,F.open('rb')as f:
  while br:=b.read(8388608):
   fr=f.read(len(br));exact(fr,overlay(br,pos,old,new,off));inv=overlay(fr,pos,new,old,off);exact(inv,br)
   for k,v in [('baseline',br),('final',fr),('inverse',inv),('original',s.read(len(br)))]:hashes[k].update(v)
   if br!=fr:diff+=sum(x!=y for x,y in zip(br,fr))
   pos+=len(br)
  ck(not f.read(1) and not s.read(1),'unexpected tail')
 hh={k:v.hexdigest()for k,v in hashes.items()}
 ck(hh['original']=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2','original identity')
 ck(hh['baseline']==hh['inverse']=='a96bf80dd34d2c08b871c88513af5590d78145bdf605a903af7f4711375dc13b','baseline inverse identity')
 ck(hh['final']=='3b2942477e26db1e823bb66c27ae03c5323de7ab7bce6eaf38c1ec3b341d547f' and diff==2048,'final identity and exact delta')
 # Rehash all frozen inputs after checks as a whole-file preservation gate.
 for name,h in checked.items():ck(filehash(R/name)==h,'postcheck frozen source '+name)
 report=dict(status='PASS_INDEPENDENT_FINAL_STATIC',runtime='NOT_RUN',hashes=hh,final_bytes=pos,changed_bytes_vs006=diff,changed_blocks=blocks,protected_blocks=100,files=400,directories=23,changed_files_vs_original=changed,unchanged_files_vs_original=396,unchanged_files_vs006=399,all_filesystem_metadata_equal006=True,all_final_bytes_checked=True,inverse_baseline_byte_exact=True,payload_absolute_offset=off+p,group_sha256=H(new),txd_sha256=H(tx),payload_sha256=H(payload),decoded_rgba_sha256=H(rgba),selected_preview_png_sha256=filehash(C/'fe_locked_native.png'),preview_pixels_exact=True,pillow_pixels_exact=True,protected_pixels_exact=True,negative_controls=negatives,frozen_whole_files_checked_before_and_after=len(checked),frozen_pins_sha256=filehash(R/'build/poc_integrated_1010_007/frozen_pins.json'),file_details=files,limits=['No runtime, consumer reachability, blending or user visual-quality approval.','Prior 006 changes retained by exact full-image comparison; prior meaning/quality claims not independently re-reviewed.','Frozen pin list is producer-declared coverage; whole bytes are independently hashed, not inferred from producer pass assertions.'])
 put('verification.json',report);put('frozen_hashes_verified.json',checked)
 print(json.dumps({k:v for k,v in report.items()if k not in ['file_details','changed_blocks']}),flush=True)
if __name__=='__main__':main()
