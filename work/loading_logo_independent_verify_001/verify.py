"""Independent read-only verifier. No imports of project parsers/producer validators.
Writes nothing; stdout is evidence. Only accepts EN fixed-size native candidate.
"""
import argparse, hashlib, json, struct
from pathlib import Path
from PIL import Image
from bc3_reference import decode_bc3, endpoint_patterns
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
def require(ok,msg):
 if not ok: raise ValueError(msg)
def u32(b,o):return struct.unpack_from('<I',b,o)[0]
def source():
 cfg=json.loads((R/'workspace/config/paths.local.json').read_text('utf8'))
 prof=json.loads((R/'workspace/config/source_profile.json').read_text('utf8'))
 p=Path(cfg['source_image']);p=p if p.is_absolute() else R/p
 before=p.stat()
 require(before.st_size==prof['source']['size_bytes'],'ISO size')
 with p.open('rb') as f:
  digest=hashlib.file_digest(f,'sha256').hexdigest()
  require(digest==prof['source']['sha256'],'ISO full hash')
  f.seek(65536);vol=f.read(2048)
  require(vol[:20]==vol[-20:]==b'MICROSOFT*XBOX*MEDIA','XDVDFS magic')
  sec,n=struct.unpack_from('<II',vol,20);f.seek(sec*2048);directory=f.read(n)
  require(len(directory)==n,'directory length')
  seen=set();entries={}
  def node(o):
   require(o not in seen and 0<=o<=n-14,'directory node boundary/cycle');seen.add(o)
   l,r,s,z,attr,k=struct.unpack_from('<HHIIBB',directory,o)
   require(k>0 and o+14+k<=n,'name bound')
   name=directory[o+14:o+14+k].decode('ascii')
   require(name not in entries,'duplicate name');entries[name]=(s*2048,z,attr)
   if l:node(l*4)
   if r:node(r*4)
  node(0)
  off,size,attr=entries['loader_en.group'];require(not attr&16 and off+size<=before.st_size,'EN extent')
  f.seek(off);archive=f.read(size)
 after=p.stat();require((before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns),'source metadata changed')
 require(H(archive)=='64f9b0297bd53f3aaf6403e4eb9c2d7fe0fefc1775284e413fc6c1c0d574c1ca','source archive identity')
 return archive,dict(path=str(p),sha256=digest,full_iso_hash_recomputed=True,directory_sha256=H(directory),archive_iso_offset=off,archive_bytes=size)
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
def decode(b):return Image.frombytes('RGBA',(256,256),b,'bcn',(3,'DXT5')).tobytes()
def check(src,cand,require_change=False):
 require(len(cand)==len(src),'archive length changed')
 tx,ms,ps,size,info=parse(src);ct,cms,cps,cs,ci=parse(cand)
 require((ms,ps,size,info)==(cms,cps,cs,ci),'container fields changed')
 a=ms+ps;z=a+size;old=src[a:z];new=cand[a:z]
 require(src[:a]==cand[:a] and src[z:]==cand[z:],'non-target bytes changed')
 changed=[i for i in range(4096) if old[i*16:i*16+16]!=new[i*16:i*16+16]]
 require(all(allowed(i) for i in changed),'protected block changed')
 require(not require_change or changed,'no modified blocks')
 before=decode(old);after=decode(new)
 reference_before=decode_bc3(old);reference_after=decode_bc3(new)
 max_delta=max(abs(a-b) for a,b in zip(after,reference_after))
 require(max_delta<=1,"Pillow/reference BC3 disagreement")
 require(set(reference_after[3::4])=={255},"Reference alpha not opaque")
 require(set(after[3::4])=={255},'alpha not opaque')
 protected_pixels=0
 for y in range(256):
  for x in range(256):
   if y>=144 or (224<=x<244 and 80<=y<92):
    k=(y*256+x)*4;require(before[k:k+4]==after[k:k+4],'protected decoded pixel changed');require(reference_before[k:k+4]==reference_after[k:k+4],'protected reference-decoded pixel changed');protected_pixels+=1
 actual=[i for i,(v,w) in enumerate(zip(src,cand)) if v!=w]
 explain={a+n*16+j for n in changed for j in range(16)}
 require(set(actual)<=explain,'unexplained archive diff')
 return dict(status='PASS',independent_reference_rgba_sha256=H(reference_after),pillow_reference_max_channel_delta=max_delta,protected_original_endpoint_patterns=endpoint_patterns(old,[n for n in range(4096) if not allowed(n)]),candidate_endpoint_patterns=endpoint_patterns(new,range(4096)),archive_sha256=H(cand),txd_sha256=H(ct),payload_sha256=H(new),decoded_rgba_sha256=H(after),changed_block_indices=changed,changed_block_count=len(changed),changed_byte_count=len(actual),protected_block_count=1807,protected_pixel_count=protected_pixels,dimensions=[256,256],all_alpha_255=True,headers_and_other_textures_exact=True,full_jam_and_txd_diff_checked=True)
def selftest(src):
 tx,ms,ps,size,info=parse(src);a=ms+ps;result=check(src,src);require(result['changed_block_count']==0,'no-op')
 cases={}
 def mutate(off,val=1):
  b=bytearray(src);b[off]^=val;return bytes(b)
 cases['protected_lower_block']=mutate(a+2304*16)
 cases['protected_TM_block']=mutate(a+(20*64+56)*16)
 cases['other_texture']=mutate(ms+200)
 cases['native_header']=mutate(ms+ps-8)
 cases['jam_header']=mutate(20)
 cases['archive_padding']=mutate(len(src)-1)
 cases['truncate']=src[:-1];cases['append']=src+b'\0'
 b=bytearray(src);b[a:a+8]=b'\0'*8;cases['allowed_block_nonopaque']=bytes(b)
 outcomes={}
 for name,candidate in cases.items():
  try:check(src,candidate)
  except (ValueError,struct.error,UnicodeError) as e:outcomes[name]='rejected: '+str(e)
  else:raise ValueError('negative control accepted: '+name)
 b=bytearray(src);b[a+8]^=1;positive=check(src,bytes(b),True)
 return dict(noop=result,negative_controls=outcomes,allowed_opaque_mutation_accepted=positive['changed_block_indices']==[0],noop_scope='All 4096 original BC3 blocks, whole TXD/JAM byte identity and decoded identity; not PNG re-encoding.')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--jam',type=Path);ap.add_argument('--txd',type=Path);ap.add_argument('--payload',type=Path);ap.add_argument('--require-change',action='store_true');args=ap.parse_args()
 src,identity=source();tx,ms,ps,size,info=parse(src)
 require(H(tx)=='ba72eb6b125b6218353e18a9a5d86639e91b235f4e78dd86fbbda1638a20d999','source TXD hash')
 raw=tx[ps:ps+size];require(H(raw)=='796a1c32f9af78d166a867fc7069a1faab9902076fb09fee069c48a2afa6b0c1','source payload hash')
 require(H(decode(raw))=='601cb2568fcc9f3a39b45233e42b66add836cb5a5272163d98923dd0419cd58e','source decoded hash')
 report=dict(source=identity,boundaries=dict(member_offset=ms,payload_txd_offset=ps,payload_bytes=size,**info),allowed_blocks=[n for n in range(4096) if allowed(n)],tests=selftest(src),scope='Read-only independent container/protection verification; no art selection, encoding-quality, whole-product ISO or runtime claim.')
 if args.jam:
  candidate=args.jam.read_bytes();report['candidate']=check(src,candidate,args.require_change)
  ctx,cms,cps,cs,ci=parse(candidate)
  if args.txd:require(args.txd.read_bytes()==ctx,'submitted TXD differs from candidate JAM')
  if args.payload:require(args.payload.read_bytes()==ctx[cps:cps+cs],'submitted payload differs from candidate JAM')
 elif args.txd or args.payload:raise ValueError('Final checking requires --jam; standalone payload cannot prove final container output')
 print(json.dumps(report,indent=2))
if __name__=='__main__':main()
