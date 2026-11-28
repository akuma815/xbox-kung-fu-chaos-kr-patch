"""Independent reimplementation, not the original inline verifier.
Only --check is supported; it reads fixed authorized inputs and existing reports.
"""
from pathlib import Path
import argparse, collections, hashlib, json, struct, zipfile
parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true',required=True);parser.parse_args()
base=Path(__file__).resolve().parent.parent
assert base.name=='attached_hdd_validation_001'
out=base/'independent_review'
b=(base/'supplied_original/xbox_hdd.qcow2').read_bytes()
zbytes=(base/'incoming/xbox_hdd.qcow2.zip').read_bytes()
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(b)=='eb35d069715dfc0d37cfac086a0b73a89a02e8f12519cd8eda82ad479d1a4eed'
assert sha(zbytes)=='d9f5a4c1224ff24cf9066067bda70cc8b9c874ea22b9c542eb2edbfc4621bb39'
with zipfile.ZipFile(base/'incoming/xbox_hdd.qcow2.zip') as z:
 inf=z.infolist();assert len(inf)==1
 i=inf[0];assert i.filename=='xbox_hdd.qcow2' and not i.is_dir() and not i.flag_bits&1
 assert i.external_attr>>16 & 0o170000==0o100000
 assert z.read(i)==b
 archive=[dict(name=i.filename,size=i.file_size,compressed=i.compress_size,external_attr=i.external_attr)]
unpack=lambda o,f:struct.unpack_from('>'+f,b,o)
magic,ver,back,backs,bits,size,crypt,l1n,l1off,refoff,refn,ns,snoff=unpack(0,'IIQIIQIIQQIIQ')
inc,compat,auto,order,hlen=unpack(72,'QQQII')
assert (magic,ver,back,backs,crypt,ns,snoff,inc,compat,auto,order,hlen)==(0x514649fb,3,0,0,0,0,0,0,0,0,4,104)
cs=1<<bits;assert cs==65536 and size==8589934592 and len(b)%cs==0
ext=[];pos=hlen
while True:
 typ,n=unpack(pos,'II');pos+=8
 if typ==0:assert n==0;break
 assert typ==0x6803f857 and n==144
 ext.append([typ,n,b[pos:pos+n].hex()]);pos+=(n+7)&~7
 assert pos<cs
assert pos==264 and not any(b[pos:cs])
roles=collections.defaultdict(list)
def claim(o,n,r):
 assert o%cs==0 and 0<=o and o+n<=len(b)
 for k in range(o//cs,(o+n+cs-1)//cs):roles[k].append(r)
claim(0,cs,'header');claim(l1off,l1n*8,'L1');claim(refoff,refn*cs,'refcount table')
assert not any(b[l1off+l1n*8:l1off+cs])
mask=(1<<56)-512;maps={}
for a,e in enumerate(unpack(l1off,'Q'*l1n)):
 if not e:continue
 assert e&~(mask|(1<<63))==0
 o=e&mask;claim(o,cs,'L2')
 for j,v in enumerate(unpack(o,'Q'*(cs//8))):
  if not v:continue
  assert v&~(mask|(1<<63)|1)==0
  p=v&mask;zero=bool(v&1);g=(a*(cs//8)+j)*cs
  assert g<size and (p or zero)
  if p:claim(p,cs,'guest')
  maps[g]=(p,zero)
refs={}
for i,o in enumerate(unpack(refoff,'Q'*(refn*cs//8))):
 if not o:continue
 claim(o,cs,'refcount block')
 for j,v in enumerate(unpack(o,'H'*(cs//2))):
  if v:refs[i*(cs//2)+j]=v
assert all(len(v)==1 for v in roles.values())
assert refs=={k:len(v) for k,v in roles.items()} and set(roles)==set(range(len(b)//cs))
def rd(o,n):
 assert o>=0 and o+n<=size
 r=bytearray()
 while n:
  g=o//cs*cs;w=o-g;t=min(n,cs-w);p,z=maps.get(g,(0,True));r.extend(b[p+w:p+w+t] if p and not z else bytes(t));o+=t;n-=t
 return bytes(r)
nonzero=[]
for g in sorted(maps):
 raw=rd(g,cs)
 if not any(raw):continue
 runs=[];start=None
 for k,v in enumerate(raw):
  if v and start is None:start=k
  if not v and start is not None:runs.append([start,k]);start=None
 if start is not None:runs.append([start,cs])
 nonzero.append(dict(guest=hex(g),nonzero_count=sum(v!=0 for v in raw),runs=runs[:40],prefix=raw[:64].hex()))
phase=json.loads((out/'phase1.json').read_text())
assert phase['sha256']==sha(b) and phase['archive']==archive
assert phase['header']==dict(virtual_size=size,cluster_size=cs,l1_count=l1n,extensions=ext)
assert phase['physical_clusters']==len(b)//cs and phase['allocated_guest_clusters']==len(maps)
assert phase['nonzero_guest_clusters']==nonzero
reports=[];allow=[(1536,1540)]
for nm,o,s in [('X',0x80000,0x2ee00000),('Y',0x2ee80000,0x2ee00000),('Z',0x5dc80000,0x2ee00000),('C',0x8ca80000,0x1f400000),('E',0xabe80000,0x131f00000)]:
 h=struct.unpack('<4sIII',rd(o,16));assert h[0]==b'FATX' and h[2:]==(32,1)
 cl=16384;count=s//cl;w=2 if count<65525 else 4;fl=((count+1)*w+4095)//4096*4096;d=o+4096+fl;allow.append((o,d))
 fat=struct.unpack('<'+('H' if w==2 else 'I')*(fl//w),rd(o+4096,fl));used=set();entries=[];unused=[];deleted=[]
 def chain(st):
  arr=[]
  while True:
   assert 1<=st<len(fat) and st not in used
   used.add(st);arr.append(st);allow.append((d+(st-1)*cl,d+st*cl));v=fat[st]
   if v>=(65528 if w==2 else 4294967288):return arr
   st=v
 def walk(st,path):
  self_cluster=st
  raw=b''.join(rd(d+(k-1)*cl,cl) for k in chain(st))
  for pos in range(0,len(raw),64):
   e=raw[pos:pos+64];nl=e[0]
   if nl in (0,255):
    if e!=bytes([nl])*64:
     # Only these four exact inactive records are tolerated. All other
     # unused slots, including the full directory tail, must be uniform.
     assert path in ('E:/TDATA','E:/UDATA') and pos in (0,64) and nl==255
     expected=bytearray(b'\xff'*64);expected[1]=16
     struct.pack_into('<I',expected,44,self_cluster if pos==0 else 0)
     assert e==bytes(expected)
     unused.append(dict(path=path,offset=pos,hex=e.hex()))
    continue
   if nl==229:deleted.append([path,pos]);continue
   assert 1<=nl<=42
   name=e[2:2+nl].decode('ascii');st,sz=struct.unpack_from('<II',e,44)
   ent=dict(path=path+'/'+name,attr=e[1],start=st,size=sz);entries.append(ent)
   if e[1]&16:walk(st,ent['path'])
   elif sz:
    ch=chain(st);assert len(ch)==(sz+cl-1)//cl
    f=b''.join(rd(d+(k-1)*cl,cl) for k in ch);assert not any(f[sz:])
    ent.update(sha256=sha(f[:sz]),magic=f[:4].decode('ascii','replace'))
 walk(1,nm+':');assert used=={i for i,v in enumerate(fat) if i and v};assert not deleted
 reports.append(dict(partition=nm,offset=hex(o),size=s,data_offset=hex(d),allocated_clusters=sorted(used),entries=entries,unused_nonuniform_records=unused,deleted=deleted))
assert sum(len(r['unused_nonuniform_records']) for r in reports)==4
for g in maps:
 cover=bytearray(cs)
 for a,z in allow:
  lo=max(a,g);hi=min(z,g+cs)
  if lo<hi:cover[lo-g:hi-g]=b'\1'*(hi-lo)
 assert all(not v or cover[j] for j,v in enumerate(rd(g,cs)))
fatx=json.loads((out/'fatx_review.json').read_text())
assert fatx['partitions']==reports
assert fatx['all_guest_nonzero_bytes_within_reviewed_structures'] is True
assert fatx['no_deleted_entries'] is True and fatx['no_orphan_fat_clusters'] is True
assert fatx['disk_signature']==rd(1536,4).hex()=='42524652'
con=json.loads((out/'conclusion.json').read_text())
assert con['final_input_sha256']==sha(b)
assert con['header_padding_zero'] is True and con['l1_padding_zero'] is True
print('PASS: independently reimplemented verifier reproduces report facts. All directory-tail slots checked; four nonuniform unused records match exact inert patterns. No files written by --check. Boot, executable trust and official provenance remain unverified.')