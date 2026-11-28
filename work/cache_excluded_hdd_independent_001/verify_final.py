import pathlib,struct,hashlib,json,sys,collections
R=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=R/'work/cache_excluded_hdd_independent_001'
SOURCE=pathlib.Path(r'H:\xemu-win-release\xbox_hdd.qcow2')
EXPECTED='e618ea7b68f67959365c0087c62bddd051311f6c6014c4b8b6ca7736cb89e8cd'
TARGETS={'global_en.group','loader_en.group','front_end_en.group'}
KEEP={'build.id','language.id','global_common.group','front_end_common.group'}
def require(ok,label):
 if not ok:raise ValueError(label)
def sha(b):return hashlib.sha256(b).hexdigest()
def identity(p):
 st=p.stat();h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8<<20),b''):h.update(b)
 en=p.stat();require((st.st_size,st.st_mtime_ns)==(en.st_size,en.st_mtime_ns),'unstable identity')
 return dict(bytes=st.st_size,mtime_ns=st.st_mtime_ns,sha256=h.hexdigest())
class Disk:
 def __init__(self,path):
  self.f=path.open('rb');self.size=path.stat().st_size;self.h=self.raw(0,104);u=lambda fmt,o:struct.unpack_from('>'+fmt,self.h,o)[0]
  require(self.h[:4]==b'QFI\xfb' and u('I',4)==3,'QCOW version')
  require(u('Q',8)==0 and u('I',16)==0 and u('I',32)==0,'backing/encryption')
  require(u('I',20)==16 and u('Q',24)==8<<30,'geometry');self.C=65536
  require(u('I',60)==0 and u('Q',64)==0,'snapshots')
  require(u('Q',72)==0 and u('I',96)==4 and u('I',100)==104,'features/refcount order/header')
  self.l1o=u('Q',40);self.l1n=u('I',36);self.rto=u('Q',48);self.rtn=u('I',56)
  require(self.l1n==16 and self.l1o%self.C==0 and self.rto%self.C==0 and self.rtn>0,'table bounds')
  self.l1=struct.unpack('>'+str(self.l1n)+'Q',self.raw(self.l1o,self.l1n*8));self.tables={};self.meta={0,self.l1o//self.C};self.counts=collections.Counter()
  self.meta.update(range(self.rto//self.C,self.rto//self.C+self.rtn))
  rt=struct.unpack('>'+str(self.rtn*self.C//8)+'Q',self.raw(self.rto,self.rtn*self.C));self.rt=rt
  for x in rt:
   if x:require(x%self.C==0 and x+self.C<=self.size,'refcount block');self.meta.add(x//self.C)
  for e in self.l1:
   p=e&((1<<56)-512)
   require(e&~((1<<63)|((1<<56)-512))==0,'L1 reserved bits')
   if p:
    require(p%self.C==0,'L2 align');self.meta.add(p//self.C);t=struct.unpack('>8192Q',self.raw(p,self.C));self.tables[p]=t
    for v in t:
     require(not(v&(1<<62)),'compressed mapping');pp=v&((1<<56)-512)
     if pp:require(pp%self.C==0 and pp+self.C<=self.size,'data mapping bounds');self.counts[pp//self.C]+=1
 def raw(self,p,n):
  require(0<=p<=p+n<=self.size,'physical bounds');self.f.seek(p);b=self.f.read(n);require(len(b)==n,'short read');return b
 def mapping(self,v,strict=False):
  require(0<=v<8<<30,'virtual bounds');a=v//self.C;e=self.l1[a//8192];p=e&((1<<56)-512)
  z=self.tables[p][a%8192] if p else 0;d=z&((1<<56)-512)
  if strict:
   require(d and not(z&1) and not(z&(1<<62)),'target allocated ordinary mapping')
   c=d//self.C;require(c not in self.meta and self.counts[c]==1,'target alias/metadata')
   rb=self.rt[c//32768];require(rb!=0,'refcount missing');rc=struct.unpack('>H',self.raw(rb+2*(c%32768),2))[0];require(rc==1,'target refcount')
  return None if not d or z&1 else d+v%self.C
 def read(self,v,n):
  out=bytearray()
  while n:
   k=min(n,self.C-v%self.C);p=self.mapping(v);out.extend(bytes(k) if p is None else self.raw(p,k));v+=k;n-=k
  return bytes(out)
class Cache:
 def __init__(self,d):
  self.d=d;self.start=0x2ee80000;self.length=0x2ee00000;self.header=d.read(self.start,4096)
  require(self.header[:4]==b'FATX','FATX');_,spc,root=struct.unpack_from('<III',self.header,4);require(spc==32 and root==1,'FATX geometry')
  self.cs=16384;fs=((self.length//self.cs+1)*2+4095)&~4095;self.fato=self.start+4096;self.data=self.fato+fs;self.maxc=(self.length-4096-fs)//self.cs
  self.fat=struct.unpack('<'+str(fs//2)+'H',d.read(self.fato,fs));self.rootchain=self.chain(root);require(len(self.rootchain)==1,'root chain bound')
  self.root=d.read(self.data,self.cs);self.entries={};self.named={};self.end=None
  used=set(self.rootchain)
  for i in range(0,len(self.root),64):
   b=self.root[i:i+64];n=b[0]
   if n in (0,255):self.end=i;break
   if n==229:continue
   require(1<=n<=42,'name length');name=b[2:2+n].decode('ascii').lower();require(name not in self.named,'duplicate name')
   require(not(b[1]&16),'unexpected directory prevents bounded ownership check')
   first,size=struct.unpack_from('<II',b,44);ch=self.chain(first) if first else [];require(len(ch)==(size+self.cs-1)//self.cs,'chain capacity')
   require(not used.intersection(ch),'crosslink');used.update(ch)
   e=dict(offset=self.data+i,raw=b,chain=ch,size=size);self.entries[i]=e;self.named[name]=e
  require(self.end is not None,'directory end');self.owned=used
 def chain(self,c):
  out=[];seen=set()
  while True:
   require(1<=c<=self.maxc and c not in seen,'chain bounds/cycle');out.append(c);seen.add(c);v=self.fat[c]
   if v==65535:return out
   require(v!=0,'free chain');c=v
 def payload(self,e):
  n=e['size'];b=bytearray()
  for c in e['chain']:
   z=min(n,self.cs);b.extend(self.d.read(self.data+(c-1)*self.cs,z));n-=z
  require(n==0,'payload capacity');return bytes(b)
def plan_for(d,c):
 require(TARGETS|KEEP<=c.named.keys(),'required game cache names')
 plan=[];ev={};tc=set()
 for name in sorted(TARGETS):
  e=c.named[name];b=c.payload(e);original=(R/'extracted/disc'/name).read_bytes();require(b==original,'source original identity '+name)
  ev[name]=dict(bytes=len(b),sha256=sha(b),entry_virtual=e['offset'],chain=e['chain'])
  tc.update(e['chain']);v=e['offset'];plan.append((d.mapping(v,True),e['raw'][:1],b'\xe5',v,'delete '+name))
  for cl in e['chain']:
   v=c.fato+cl*2;plan.append((d.mapping(v,True),d.read(v,2),b'\0\0',v,'free '+name))
 # No unowned or retained FAT edge may point into a freed chain.
 for i in range(1,c.maxc+1):
  if i not in tc:require(c.fat[i] not in tc,'outside incoming FAT edge')
 validate_plan(d,plan)
 return sorted(plan),ev,tc
def validate_plan(d,plan):
 seen=set()
 for p,old,new,v,reason in plan:
  require(len(old)==len(new) and len(old)>0,'write width');require(p==d.mapping(v,True),'coordinate mismatch');require(d.raw(p,len(old))==old,'stale source bytes')
  s=set(range(p,p+len(old)));require(not seen&s,'overlap');seen|=s
 c=Cache(d);expected=[]
 for name in sorted(TARGETS):
  e=c.named[name];v=e['offset'];expected.append((d.mapping(v,True),e['raw'][:1],b'\xe5',v,'delete '+name))
  for cl in e['chain']:
   v=c.fato+cl*2;expected.append((d.mapping(v,True),d.read(v,2),b'\0\0',v,'free '+name))
 require(sorted(plan)==sorted(expected),'plan differs from exact independently derived target set/mask')

def main():
 before=identity(SOURCE);require(before['sha256']==EXPECTED and before['bytes']==1542979584,'source identity')
 d=Disk(SOURCE);c=Cache(d);plan,ev,tc=plan_for(d,c)
 protected={name:dict(bytes=c.named[name]['size'],sha256=sha(c.payload(c.named[name]))) for name in sorted(KEEP)}
 out=dict(source=before,target_evidence=ev,protected=protected,plan=[dict(physical=p,old=old.hex(),new=new.hex(),virtual=v,purpose=r) for p,old,new,v,r in plan],allocated_targets=len(tc),source_active_entries=len(c.entries),source_orphan_count=sum(c.fat[i]!=0 and i not in c.owned for i in range(1,c.maxc+1)))
 if len(sys.argv)>1:
  candidate=pathlib.Path(sys.argv[1]);require(candidate.resolve()!=SOURCE.resolve(),'candidate is source');cb=identity(candidate)
  require(cb['bytes']==before['bytes'],'candidate length');require(len(sys.argv)<3 or cb['sha256']==sys.argv[2],'candidate claimed identity')
  nd=Disk(candidate);nc=Cache(nd);require(not(TARGETS&nc.named.keys()),'targets remain active');require(len(nc.entries)==len(c.entries)-3,'active count')
  require(nc.end==c.end and nc.rootchain==c.rootchain,'directory end/root chain')
  expected_fat=list(c.fat)
  for i in tc:expected_fat[i]=0
  require(tuple(expected_fat)==nc.fat,'FAT changes')
  require(nc.owned==c.owned-tc,'ownership delta')
  for i,e in c.entries.items():
   if e['offset'] in {c.named[n]['offset'] for n in TARGETS}:continue
   require(i in nc.entries and nc.entries[i]==e,'protected entry changed')
  for name,x in protected.items():require(sha(nc.payload(nc.named[name]))==x['sha256'],'protected payload changed')
  # Entire physical complement exact; inverse reconstruction exists only in memory.
  h=hashlib.sha256();changed=0;idx=0;chunk=8<<20
  for pos in range(0,d.size,chunk):
   n=min(chunk,d.size-pos);a=d.raw(pos,n);b=nd.raw(pos,n);expected=bytearray(a);inverse=bytearray(b)
   while idx<len(plan) and plan[idx][0]<pos+n:
    p,old,new,v,r=plan[idx];require(p>=pos and p+len(new)<=pos+n,'chunk split');off=p-pos;require(a[off:off+len(old)]==old,'source drift');expected[off:off+len(new)]=new;inverse[off:off+len(old)]=old;changed+=sum(x!=y for x,y in zip(old,new));idx+=1
   require(b==expected,'unexplained physical difference at block '+str(pos));require(inverse==a,'inverse mismatch');h.update(inverse)
  require(idx==len(plan) and h.hexdigest()==EXPECTED,'complete plan/inverse hash')
  out.update(candidate=dict(path=str(candidate),**cb),changed_bytes=changed,inverse_sha256=h.hexdigest(),status='PASS',candidate_after=identity(candidate))
  require(out['candidate_after']==cb,'candidate changed during validation');nd.f.close()
 d.f.close();out['source_after']=identity(SOURCE);require(out['source_after']==before,'source changed during verification')
 suffix='final.json' if len(sys.argv)>1 else 'prepared.json'
 with (O/suffix).open('x',encoding='utf8') as f:json.dump(out,f,indent=2)
 print(json.dumps({k:v for k,v in out.items() if k not in ('plan','target_evidence')},indent=2))
if __name__=='__main__':main()
