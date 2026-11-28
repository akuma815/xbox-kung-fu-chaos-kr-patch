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

require=ck
u32=u
def parse(archive):
 require(archive[:4]==b'JAM1','JAM magic')
 start,length=struct.unpack_from('<II',archive,4);count=u32(archive,544)
 require(start%2048==0 and start+length==len(archive) and count==1,'JAM extent/count')
 o=556;v=struct.unpack_from('<7I',archive,o);ns=o+v[1]
 require(o+28<=ns<start,'JAM name bound');end=archive.find(b'\0',ns,start);require(end>=ns,'name terminator')
 require(archive[ns:end]==b'loader_en.txd','member name')
 ms=v[2]*2048;mz=v[3];require(ms==start and ms+((mz+2047)//2048)*2048==len(archive),'sequential JAM bound')
 txd=archive[ms:ms+mz]
 def chunks(a,z):
  out=[]
  while a<z:
   require(a+12<=z,'chunk header bound');t,n,ver=struct.unpack_from('<III',txd,a)
   require(a+12+n<=z,'chunk payload bound');out.append((t,a+12,a+12+n,ver));a+=12+n
  require(a==z,'chunk exact end');return out
 roots=chunks(0,len(txd));require(len(roots)==1 and roots[0][0]==22,'TXD root')
 cs=chunks(roots[0][1],roots[0][2]);require(cs[0][0]==1 and cs[0][2]-cs[0][1]==4,'TXD dictionary struct')
 count=struct.unpack_from('<H',txd,cs[0][1])[0];textures=[];target=[]
 for t,a,z,ver in cs[1:]:
  if t!=21:continue
  inner=chunks(a,z);require(inner[0][0]==1,'native struct')
  _,s,e,_=inner[0];name=txd[s+8:s+40].split(b'\0')[0].decode('ascii');textures.append(name)
  if name=='load_back':target.append((s,e))
 require(len(textures)==count==3 and len(target)==1,'texture population')
 s,e=target[0];w,h=struct.unpack_from('<HH',txd,s+80)
 require(u32(txd,s)==5 and (w,h)==(256,256),'platform/dimensions')
 require(txd[s+84:s+88]==bytes([32,1,4,15]),'depth/mips/type/BC3')
 size=u32(txd,s+88);require(size==w*h and e-s==92+size,'payload length')
 return txd,ms,s+92,size,dict(textures=textures,struct_start=s,struct_end=e,width=w,height=h,format='Xbox BC3',mips=1)
def allowed(n):
 x=n%64*4;y=n//64*4
 return y<144 and not(224<=x<244 and 80<=y<92)

import argparse
BASE_HASH='671a899a746aeb7471eec8987fd948b640193ee0d66e64049c2568989786779f'
SOURCE_HASH='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
CAND_HASH='5aab5eae35c6bb34c8521b8ca6dafacd83bcd69d43623e4077161e0aaa6fed7f'
C=R/'work/loading_logo_native_001/candidate_002_codec002/loader_en.group'
def overlay(raw,pos,old,new,start):
 out=bytearray(raw);lo=max(pos,start);hi=min(pos+len(raw),start+len(old))
 if lo<hi:
  ck(raw[lo-pos:hi-pos]==old[lo-start:hi-start],'overlay source mismatch')
  out[lo-pos:hi-pos]=new[lo-start:hi-start]
 return bytes(out)
def equality(actual,want):ck(actual==want,'unexplained or missing final write')
def geometry(n):ck(n==3482644480,'wrong final length/tail')
def native(old,new):
 ck(len(old)==len(new)==204800,'native length')
 tx,ms,ps,n,info=parse(old);nt,nms,nps,nn,ni=parse(new)
 ck((ms,ps,n,info)==(nms,nps,nn,ni),'native structure')
 start=ms+ps;stop=start+n
 ck(old[:start]==new[:start] and old[stop:]==new[stop:],'container or other texture mutation')
 blocks=[i for i in range(4096) if old[start+16*i:start+16*i+16]!=new[start+16*i:start+16*i+16]]
 ck(blocks and all(allowed(i)for i in blocks),'protected native block')
 return {'payload_offset':start,'payload_length':n,'changed_blocks':blocks,'changed_bytes':sum(a!=b for a,b in zip(old,new))}
def controls(old,new):
 out={}
 def reject(name,fn):
  try:fn()
  except (ValueError,struct.error,UnicodeError)as e:out[name]=str(e);return
  raise ValueError('negative accepted '+name)
 equality(overlay(b'0123456789',0,b'34',b'AB',3),b'012AB56789')
 reject('unexplained_prefix',lambda:equality(b'X12AB56789',overlay(b'0123456789',0,b'34',b'AB',3)))
 reject('missing_write',lambda:equality(b'0123456789',overlay(b'0123456789',0,b'34',b'AB',3)))
 reject('source_mismatch',lambda:overlay(b'012X456789',0,b'34',b'AB',3))
 reject('wrong_length',lambda:geometry(3482644479));reject('extra_tail',lambda:geometry(3482644481))
 base=native(old,new)['payload_offset']
 for name,p in [('JAM_header',20),('native_header',base-8),('protected_lower_block',base+2304*16),('protected_TM_block',base+(20*64+56)*16),('padding_tail',len(new)-1)]:
  bad=bytearray(new);bad[p]^=1;reject(name,lambda b=bytes(bad):native(old,b))
 reject('native_truncate',lambda:native(old,new[:-1]));reject('native_append',lambda:native(old,new+b'0'))
 # Ensure allowed bytes still require exact selected candidate, rather than arbitrary edits.
 bad=bytearray(new);bad[base+8]^=1;reject('wrong_selected_native_bytes',lambda:equality(bytes(bad),new))
 return out

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--final',type=pathlib.Path);args=ap.parse_args()
 baseline=T; final=args.final
 paths=[S,baseline,C]+([final]if final else[]);before={str(p):(p.stat().st_size,p.stat().st_mtime_ns)for p in paths}
 fs,so=filesystem(S);fb,bo=filesystem(baseline)
 ck(len(fs)==len(fb)==423 and fs.keys()==fb.keys(),'tree population')
 ck(sum(not e['attr']&16 for e in fs.values())==400,'file population')
 le=fb['loader_en.group'];ck(le==fs['loader_en.group'],'unchanged loader extent')
 off=le['sector']*2048
 with baseline.open('rb')as f:f.seek(off);old=f.read(le['size'])
 new=C.read_bytes();ck(H(new)==CAND_HASH,'selected candidate hash');detail=native(old,new);negative=controls(old,new)
 report={'status':'READY_FINAL_ISO_PENDING','runtime':'NOT_RUN','candidate_sha256':H(new),'loader_entry':le,'native':detail,'negative_controls':negative,'parser_provenance':'Copied standalone prior independent XDVDFS and native structure parsers; no producer imports or validation calls.'}
 if final is None:
  put('readiness.json',report);print(json.dumps({'status':report['status'],'negative_controls':len(negative),'loader_offset':off}),flush=True);return
 geometry(final.stat().st_size);ff,fo=filesystem(final);ck(ff==fb and fo==bo,'all filesystem metadata/allocation must equal ISO005')
 files=[]
 with S.open('rb')as s,baseline.open('rb')as b,final.open('rb')as f:
  for key,e in sorted(fs.items()):
   if e['attr']&16:continue
   be=fb[key];fe=ff[key];s.seek(e['sector']*2048);b.seek(be['sector']*2048);f.seek(fe['sector']*2048)
   hs=hashlib.sha256();hb=hashlib.sha256();hf=hashlib.sha256();remain=be['size'];changed=False
   if key=='loader_en.group':
    raw=f.read(fe['size']);equality(raw,new);equality(s.read(e['size']),old);equality(b.read(be['size']),old);hs.update(old);hb.update(old);hf.update(raw)
   else:
    sr=s.read(e['size']) if e['size']!=be['size'] else None
    if sr is not None:hs.update(sr)
    while remain:
     br=b.read(min(8388608,remain));fr=f.read(len(br));ck(br and br==fr,'005 member changed '+key);hb.update(br);hf.update(fr)
     if sr is None:hs.update(s.read(len(br)))
     remain-=len(br)
   files.append({'path':key,'source_sha256':hs.hexdigest(),'baseline_sha256':hb.hexdigest(),'final_sha256':hf.hexdigest()})
 changed=[x['path']for x in files if x['source_sha256']!=x['final_sha256']]
 ck(set(changed)=={'global_en.group','front_end_en.group','default.xbe','loader_en.group'},'four changed/396 unchanged files')
 print('FILESYSTEM_AND_ALL_400_FILES_PASS',flush=True)
 # Full-image exact expected-write comparison, plus inverse equality and hashing. Includes all original padding, metadata, slack and appended data.
 hashes={n:hashlib.sha256()for n in ['source','baseline','final','inverse']};pos=0;prior_diff=delta=0
 with S.open('rb')as s,baseline.open('rb')as b,final.open('rb')as f:
  while br:=b.read(8388608):
   fr=f.read(len(br));equality(fr,overlay(br,pos,old,new,off));inverse=overlay(fr,pos,new,old,off);equality(inverse,br)
   hashes['baseline'].update(br);hashes['final'].update(fr);hashes['inverse'].update(inverse)
   sr=s.read(len(br));hashes['source'].update(sr)
   if sr!=br[:len(sr)]:prior_diff+=sum(x!=y for x,y in zip(sr,br))
   if br!=fr:delta+=sum(x!=y for x,y in zip(br,fr))
   pos+=len(br)
  ck(not f.read(1) and not s.read(1),'unexpected tail')
 values={n:h.hexdigest()for n,h in hashes.items()};ck(values['source']==SOURCE_HASH and values['baseline']==values['inverse']==BASE_HASH,'full original/baseline/inverse identities')
 ck(prior_diff==62 and baseline.stat().st_size-S.stat().st_size==4321280,'unchanged prior prefix/tail changes')
 ck(delta==detail['changed_bytes'],'exact native delta population')
 after={str(p):(p.stat().st_size,p.stat().st_mtime_ns)for p in paths};ck(before==after,'input/final changed during read-only verification')
 report.update(status='PASS_INDEPENDENT_FINAL_STATIC',sha256=values,final_path=str(final),final_bytes=pos,files=400,directories=23,changed_files=changed,unchanged_files=396,baseline_preserved_files=399,all_final_bytes_checked=True,inverse_final_to_005_full_byte_equality=True,prior_original_to_005_prefix_changed_bytes=prior_diff,prior_append_bytes=4321280,new_changed_bytes=delta,file_details=files,input_metadata_unchanged=True,limits=['Static development artifact only; no runtime, visual-quality, release approval or distribution claim.','ISO005 prior development limitations continue unchanged.'])
 put('verification.json',report);print(json.dumps({k:report[k]for k in ['status','sha256','final_bytes','changed_files','new_changed_bytes']}),flush=True)
if __name__=='__main__':main()
