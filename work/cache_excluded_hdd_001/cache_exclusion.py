"""Offline bounded QCOW2/FATX cache exclusion. Python 3.12 stdlib; no mounts.
Modes: plan, build, verify. All generated files are exclusive-create. Source always rb.
Supported FATX profile: 16KiB clusters, FAT16, root1, flat root, EOC FFFF,
free 0000, deleted directory entry name-length E5, 64-byte entries.
QCOW2 v3 ordinary clusters only, no backing/encryption/snapshots/features.
"""
import pathlib,struct,hashlib,json,sys,os,copy
R=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos')
O=pathlib.Path(__file__).resolve().parent
S=pathlib.Path(r'H:\xemu-win-release\xbox_hdd.qcow2');T=O/'xbox_hdd_cache_excluded.qcow2'
ISO=R/'build/poc_integrated_1010_008/KungFuChaos_Integrated1010_Loading_Locked_HUD11_Dev_008.iso'
PIN='e618ea7b68f67959365c0087c62bddd051311f6c6014c4b8b6ca7736cb89e8cd'
IPIN='91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56'
START=0x2ee80000;LENGTH=0x2ee00000
NAMES=('global_en.group','loader_en.group','front_end_en.group')
MASK=0x00fffffffffffe00

def ck(x,m):
 if not x:raise ValueError(m)
def H(b):return hashlib.sha256(b).hexdigest()
def identity(p):
 s=p.stat();h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(8<<20):h.update(b)
 e=p.stat();ck((s.st_size,s.st_mtime_ns)==(e.st_size,e.st_mtime_ns),'unstable input')
 return dict(size=s.st_size,mtime_ns=s.st_mtime_ns,sha256=h.hexdigest())
def dump(name,obj):
 with (O/name).open('x',encoding='utf8') as f:json.dump(obj,f,indent=2)
class Disk:
 def __init__(self,p):
  self.p=p;self.f=p.open('rb');self.size=p.stat().st_size;h=self.readp(0,104)
  magic,ver,back,bl,bits,vs,crypt,n,off=struct.unpack_from('>IIQIIQIIQ',h)
  rt,rc,sn,so=struct.unpack_from('>QIIQ',h,48)
  inc,com,auto,order,hlen=struct.unpack_from('>QQQII',h,72)
  ck(magic==0x514649fb and ver==3 and bits==16 and vs==8<<30,'unsupported disk profile')
  ck(not(back or bl or crypt or sn or so or inc or com or auto) and order==4 and hlen==104,'unsupported features/snapshots/refcount order')
  self.C=1<<bits;self.vsize=vs;self.map={};self.metadata={0};self.metadata.update(range(off//self.C,(off+n*8+self.C-1)//self.C));self.metadata.update(range(rt//self.C,rt//self.C+rc))
  ck(off%self.C==0 and rt%self.C==0,'table alignment');self.refs={}
  refs=self.readp(rt,rc*self.C)
  for k in range(0,len(refs),8):
   ro=struct.unpack_from('>Q',refs,k)[0]
   if not ro:continue
   ck(ro%self.C==0,'refblock alignment');self.metadata.add(ro//self.C)
   self.refs[k//8]=self.readp(ro,self.C)
  seen=set()
  for i in range(n):
   e=struct.unpack('>Q',self.readp(off+i*8,8))[0]
   ck(not(e&~(MASK|(1<<63))),'L1 reserved flags');lo=e&MASK
   if not lo:continue
   ck(lo%self.C==0,'L2 alignment');self.metadata.add(lo//self.C);l2=self.readp(lo,self.C)
   for j in range(self.C//8):
    x=struct.unpack_from('>Q',l2,j*8)[0];v=i*(self.C//8)+j
    ck(not(x&~(MASK|(1<<63)|1)),'compressed/reserved L2 mapping')
    po=x&MASK
    if po:
     ck(po%self.C==0 and po+self.C<=self.size,'data cluster bounds')
     ck(po not in seen,'physical guest cluster alias');seen.add(po)
     self.map[v]=(po,x)
    elif x:ck(x==1,'unsupported empty L2 flags')
  ck(not({p//self.C for p,x in self.map.values()}&self.metadata),'metadata/data alias')
 def readp(self,o,n):
  ck(0<=o<=o+n<=self.size,'physical bounds');self.f.seek(o);b=self.f.read(n);ck(len(b)==n,'short read');return b
 def read(self,o,n):
  ck(0<=o<=o+n<=self.vsize,'guest bounds');b=bytearray()
  while n:
   k=min(n,self.C-o%self.C);p,x=self.map.get(o//self.C,(0,0));b+=self.readp(p+o%self.C,k) if p and not x&1 else bytes(k);o+=k;n-=k
  return bytes(b)
 def ref(self,p):
  c=p//self.C;block=self.refs.get(c//(self.C//2));return struct.unpack_from('>H',block,(c%(self.C//2))*2)[0] if block else 0
 def physical(self,v,n):
  ck(v//self.C==(v+n-1)//self.C,'cross-cluster write');p,x=self.map.get(v//self.C,(0,0))
  ck(p and not x&1 and x&(1<<63),'unallocated/zero/not-exclusive mapping')
  ck(self.ref(p)==1,'shared or invalid cluster refcount');return p+v%self.C
class FS:
 def __init__(self,d):
  self.d=d;h=d.read(START,16);ck(h[:4]==b'FATX','wrong partition');serial,spc,root=struct.unpack_from('<III',h,4);ck(spc==32 and root==1,'FATX profile')
  self.C=16384;self.fatsize=((LENGTH//self.C+1)*2+4095)//4096*4096;self.data=START+4096+self.fatsize;self.maxc=(LENGTH-4096-self.fatsize)//self.C
  self.fat=d.read(START+4096,self.fatsize);self.rows=[];used=set();rootchain=self.chain(1);used.update(rootchain);end=False
  for c in rootchain:
   b=d.read(self.offset(c),self.C)
   for p in range(0,len(b),64):
    e=b[p:p+64];n=e[0]
    if n in (0,255):end=True;break
    if n==229:continue
    ck(1<=n<=42 and e[1]==0,'unsupported root record/directory attributes')
    first,size=struct.unpack_from('<II',e,44);chain=self.chain(first) if size else []
    ck((size==0 and first==0) or len(chain)==(size+self.C-1)//self.C,'file allocation length')
    ck(not used.intersection(chain),'chain crosslink');used.update(chain)
    # No unrelated names/content retained or interpreted.
    name=next((s for s in NAMES if e[2:2+n]==s.encode()),None)
    self.rows.append(dict(name=name,entry=self.offset(c)+p,raw=e.hex(),size=size,first=first,chain=chain))
   if end:break
  ck(end,'directory terminator absent');allocated={c for c in range(1,self.maxc+1) if self.next(c)!=0}
  ck(allocated==used,'unaccounted allocation/leak');self.allocated=len(allocated);self.rootchain=rootchain
  names=[r['name'] for r in self.rows if r['name']];ck(len(names)==len(set(names)),'duplicate target')
 def next(self,c):return struct.unpack_from('<H',self.fat,c*2)[0]
 def chain(self,c):
  out=[];seen=set()
  while True:
   ck(1<=c<=self.maxc and c not in seen,'chain bounds/cycle');seen.add(c);out.append(c);c=self.next(c)
   if c==65535:return out
 def offset(self,c):return self.data+(c-1)*self.C
 def bytes(self,r):return b''.join(self.d.read(self.offset(c),min(self.C,r['size']-i*self.C)) for i,c in enumerate(r['chain']))
def iso_files():
 out={}
 with ISO.open('rb') as f:
  f.seek(65536);v=f.read(2048);ck(v[:20]==v[-20:]==b'MICROSOFT*XBOX*MEDIA','XDVDFS header');s,n=struct.unpack_from('<II',v,20);ck(0<n<=1<<20,'root size');f.seek(s*2048);b=f.read(n);seen=set()
  def node(p):
   ck(p not in seen and p+14<=len(b),'XDVDFS bounds/cycle');seen.add(p);l,r,start,size,attr,nl=struct.unpack_from('<HHIIBB',b,p);ck(nl and p+14+nl<=len(b),'name bounds');name=b[p+14:p+14+nl].decode('ascii').lower()
   if name in NAMES:
    ck(name not in out and not attr&16 and start*2048+size<=ISO.stat().st_size,'ISO file extent');f.seek(start*2048);out[name]=f.read(size);ck(len(out[name])==size,'ISO short read')
   if l:node(l*4)
   if r:node(r*4)
  node(0)
 ck(set(out)==set(NAMES),'ISO target names');return out

def plan():
 before=identity(S);ck(before['size']==1542979584 and before['sha256']==PIN,'stale source');ipin=identity(ISO);ck(ipin['sha256']==IPIN,'wrong008 ISO')
 d=Disk(S);fs=FS(d);actual=iso_files();writes=[];comparisons=[];targets=[]
 for name in NAMES:
  row=next(r for r in fs.rows if r['name']==name);cached=fs.bytes(row);origpath=R/'extracted/disc'/name;orig=origpath.read_bytes();cur=actual[name]
  comparisons.append(dict(name=name,cache_sha256=H(cached),original_sha256=H(orig),iso008_sha256=H(cur),cache_equals_original=cached==orig,cache_equals008=cached==cur,original_path=str(origpath),original_size=len(orig)))
  ck(cached==orig,'cache differs original anchor')
  if name=='front_end_en.group' and cached==cur:continue
  ck(cached!=cur,'required target not stale');targets.append(row)
  specs=[(row['entry'],bytes.fromhex(row['raw'])[:1],b'\xe5','mark target deleted')]+[(START+4096+c*2,fs.fat[c*2:c*2+2],b'\0\0','free target FAT cluster') for c in row['chain']]
  for v,old,new,why in specs:writes.append(dict(guest_offset=v,physical_offset=d.physical(v,len(old)),old=old.hex(),new=new.hex(),target=name,purpose=why))
 writes.sort(key=lambda w:w['physical_offset']);p=dict(source=str(S),source_identity=before,iso008=str(ISO),iso008_identity=ipin,partition_offset=START,partition_length=LENGTH,targets=targets,comparisons=comparisons,writes=writes,allocated_before=fs.allocated,active_before=len(fs.rows),root_chain=fs.rootchain,format='bounded QCOW2v3/FATX16',touched_clusters=sorted({w['physical_offset']//d.C for w in writes}))
 validate(p,d);d.f.close();ck(identity(S)==before,'source changed during plan');return p

def validate(p,d):
 ck(p['source_identity']['sha256']==PIN and p['source_identity']['size']==1542979584,'stale source pin');ck(p['partition_offset']==START and p['partition_length']==LENGTH,'wrong partition')
 fs=FS(d);expected={};targetnames=[]
 for r in p['targets']:
  ck(r['name'] in NAMES and r['name'] not in targetnames,'wrong/duplicate target');targetnames.append(r['name']);actual=next((a for a in fs.rows if a['name']==r['name']),None);ck(actual==r,'target directory/chain changed')
  expected[r['entry']]=(bytes.fromhex(r['raw'])[:1],b'\xe5',r['name'])
  for c in r['chain']:expected[START+4096+c*2]=(fs.fat[c*2:c*2+2],b'\0\0',r['name'])
 ck('global_en.group' in targetnames and 'loader_en.group' in targetnames,'missing mandatory targets');ck(len(expected)==len(p['writes']),'write coverage count');seen=set();end=-1
 for w in p['writes']:
  v=w['guest_offset'];o=w['physical_offset'];old=bytes.fromhex(w['old']);new=bytes.fromhex(w['new']);ck(v not in seen,'overlap guest');seen.add(v)
  ck(v in expected and (old,new,w['target'])==expected[v],'protected/wrong expected write')
  ck(o>=end,'physical overlap/order');end=o+len(old);ck(len(old)==len(new) and o==d.physical(v,len(old)),'mapping/length mismatch');ck(d.readp(o,len(old))==old,'stale expected bytes')
 ck(seen==set(expected),'incomplete writes')

def negatives(p):
 d=Disk(S);tests=[]
 def rejects(label,change):
  x=copy.deepcopy(p);change(x)
  try:validate(x,d)
  except (ValueError,StopIteration):tests.append(label);return
  raise ValueError('negative accepted: '+label)
 rejects('stale source',lambda x:x['source_identity'].update(sha256='0'*64))
 rejects('wrong partition',lambda x:x.update(partition_offset=0x80000))
 rejects('wrong target',lambda x:x['targets'][0].update(name='unapproved.group'))
 rejects('overlap',lambda x:x['writes'].append(x['writes'][0]))
 rejects('protected guest write',lambda x:x['writes'][0].update(guest_offset=0))
 rejects('stale expected source bytes',lambda x:x['writes'][0].update(old='aabb'))
 w=p['writes'][0];v=w['guest_offset'];key=v//d.C;save=d.map[key]
 for label,replacement in [('unallocated mapping',(0,0)),('zero cluster',(save[0],save[1]|1)),('nonexclusive mapping',(save[0],save[1]&~(1<<63)))]:
  d.map[key]=replacement
  try:d.physical(v,2)
  except ValueError:tests.append(label)
  else:raise ValueError('mapping negative accepted')
 d.map[key]=save;oldref=d.ref;d.ref=lambda p:2
 try:d.physical(v,2)
 except ValueError:tests.append('shared refcount')
 else:raise ValueError('refcount negative accepted')
 d.ref=oldref;d.f.close();return tests

def compare_all(p):
 # Complete physical complement + inverse + deterministic replay, chunked in memory.
 before=identity(S);ck(before==p['source_identity'],'source changed');a=hashlib.sha256();b=hashlib.sha256();inv=hashlib.sha256();changed=0;idx=0;ws=p['writes'];pos=0
 with S.open('rb') as f,T.open('rb') as g:
  while raw:=f.read(8<<20):
   got=g.read(len(raw));ck(len(got)==len(raw),'target truncated');wanted=bytearray(raw);inverse=bytearray(got)
   while idx<len(ws) and ws[idx]['physical_offset']<pos+len(raw):
    w=ws[idx];k=w['physical_offset']-pos;o=bytes.fromhex(w['old']);n=bytes.fromhex(w['new']);ck(0<=k<=k+len(o)<=len(raw),'chunk write bounds');ck(raw[k:k+len(o)]==o,'source old bytes');wanted[k:k+len(o)]=n;ck(got[k:k+len(n)]==n,'target final bytes');inverse[k:k+len(o)]=o;changed+=sum(x!=y for x,y in zip(o,n));idx+=1
   ck(got==wanted,'unexplained final differences');ck(inverse==raw,'inverse byte mismatch');a.update(raw);b.update(got);inv.update(inverse);pos+=len(raw)
  ck(not g.read(1) and idx==len(ws),'extra tail/unapplied writes')
 ck(a.hexdigest()==inv.hexdigest()==PIN,'inverse/source hash');ck(identity(S)==before,'source unstable in verify')
 return dict(size=pos,sha256=b.hexdigest(),inverse_sha256=inv.hexdigest(),changed_bytes=changed,complete_complement_exact=True,complete_inverse_byte_exact=True,deterministic_replay_byte_exact=True)

def verify(p):
 src=Disk(S);validate(p,src);beforefs=FS(src);dst=Disk(T);afterfs=FS(dst);ck(src.map==dst.map and src.metadata==dst.metadata and src.refs==dst.refs,'QCOW metadata changed')
 targets={r['name'] for r in p['targets']};ck(not targets.intersection(r['name'] for r in afterfs.rows),'active target remains');retained=[r for r in beforefs.rows if r['name'] not in targets];ck(retained==afterfs.rows,'retained directory/chain metadata differs')
 ck(afterfs.allocated==beforefs.allocated-sum(len(r['chain']) for r in p['targets']),'allocation mismatch');ck(beforefs.rootchain==afterfs.rootchain,'root chain changed')
 # Named game markers/common files need no content parsing: full physical complement
 # proves every retained byte, every guest mapping and every protected partition.
 for r in p['targets']:
  ck(dst.read(r['entry'],1)==b'\xe5','deletion marker')
  for c in r['chain']:ck(afterfs.next(c)==0,'target cluster not free')
 src.f.close();dst.f.close();out=compare_all(p);out.update(active_before=len(beforefs.rows),active_after=len(afterfs.rows),allocated_before=beforefs.allocated,allocated_after=afterfs.allocated,retained_entries_exact=True,no_crosslinks_or_leaks=True,all_protected_guest_ranges_exact=True,original_after=identity(S),iso008_after=identity(ISO));ck(out['iso008_after']==p['iso008_identity'],'ISO changed');return out

def main():
 mode=sys.argv[1]
 if mode=='plan':
  p=plan();dump('write_plan.json',p);dump('negative_controls.json',negatives(p));print(json.dumps({k:p[k] for k in ('comparisons','allocated_before','active_before','touched_clusters')},indent=2));print('PLAN READY; no clone created')
 elif mode=='build':
  p=json.loads((O/'write_plan.json').read_text());ck(not T.exists(),'output exists');ck(identity(S)==p['source_identity'],'source changed');d=Disk(S);validate(p,d);d.f.close()
  with S.open('rb') as f,T.open('xb') as g:
   while b:=f.read(8<<20):g.write(b)
   g.flush();os.fsync(g.fileno())
  copied=identity(T);ck(copied['sha256']==PIN and copied['size']==p['source_identity']['size'],'copy mismatch');ck(identity(S)==p['source_identity'],'source changed copying');dump('initial_copy_identity.json',copied)
  with T.open('r+b') as f:
   for w in p['writes']:
    f.seek(w['physical_offset']);ck(f.read(len(bytes.fromhex(w['old'])))==bytes.fromhex(w['old']),'clone source mismatch')
   for w in p['writes']:f.seek(w['physical_offset']);f.write(bytes.fromhex(w['new']))
   f.flush();os.fsync(f.fileno())
  out=verify(p);dump('verification.json',out);print(json.dumps(out,indent=2))
 elif mode=='verify':print(json.dumps(verify(json.loads((O/'write_plan.json').read_text())),indent=2))
 else:raise ValueError('mode')
if __name__=='__main__':main()
