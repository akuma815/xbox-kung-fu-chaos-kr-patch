"""Independent dashboard removal verifier. --check is strictly read-only.
Default writes evidence exclusively, never mutates images or existing evidence.
"""
from pathlib import Path
import argparse,collections,hashlib,json,struct
ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
out=Path(__file__).resolve().parent;pkg=out.parent;work=pkg.parent
src=work/'attached_hdd_validation_001/supplied_original/xbox_hdd.qcow2'
zip_path=work/'attached_hdd_validation_001/incoming/xbox_hdd.qcow2.zip'
dst=pkg/'xbox_hdd_no_dashboard.qcow2'
a=src.read_bytes();b=dst.read_bytes();sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(a)=='eb35d069715dfc0d37cfac086a0b73a89a02e8f12519cd8eda82ad479d1a4eed'
assert sha(zip_path.read_bytes())=='d9f5a4c1224ff24cf9066067bda70cc8b9c874ea22b9c542eb2edbfc4621bb39'
assert sha(b)=='032f72e600775f4e85f77624f72e268c6bd409766b373fe1811421ba15f0032d' and len(a)==len(b)==4521984
cs=65536;mask=(1<<56)-512
u=lambda o,f:struct.unpack_from('>'+f,b,o)
assert u(0,'IIQIIQIIQQIIQ')==(0x514649fb,3,0,0,16,8589934592,0,16,196608,65536,1,0,0)
assert u(72,'QQQII')==(0,0,0,4,104)
assert u(104,'II')==(0x6803f857,144) and u(256,'II')==(0,0)
assert not any(b[264:65536]) and not any(b[196608+128:262144])
roles=collections.defaultdict(list)
def claim(off,n,label):
 assert off%cs==0 and 0<=off and off+n<=len(b)
 for k in range(off//cs,(off+n+cs-1)//cs):roles[k].append(label)
claim(0,cs,'header');claim(65536,cs,'refcount_table');claim(196608,128,'L1')
maps={}
for i,e in enumerate(u(196608,'Q'*16)):
 if not e:continue
 assert e&~(mask|(1<<63))==0
 p=e&mask;claim(p,cs,'L2')
 for j,v in enumerate(u(p,'Q'*8192)):
  if not v:continue
  assert v&~(mask|(1<<63)|1)==0
  physical=v&mask;zero=bool(v&1);g=(i*8192+j)*cs
  assert g<8589934592 and (physical or zero)
  if physical:claim(physical,cs,'guest')
  maps[g]=(physical,zero)
refs={}
for i,p in enumerate(u(65536,'Q'*8192)):
 if not p:continue
 claim(p,cs,'refcount_block')
 for j,v in enumerate(u(p,'H'*32768)):
  if v:refs[i*32768+j]=v
assert all(len(x)==1 for x in roles.values())
assert refs=={k:len(v) for k,v in roles.items()} and set(roles)==set(range(len(b)//cs))
for k,role in roles.items():
 if role!=['guest']:assert a[k*cs:(k+1)*cs]==b[k*cs:(k+1)*cs]
def rd(blob,o,n):
 assert 0<=o and o+n<=8589934592
 r=bytearray()
 while n:
  g=o//cs*cs;w=o-g;t=min(n,cs-w);p,z=maps.get(g,(0,True))
  r.extend(blob[p+w:p+w+t] if p and not z else bytes(t));o+=t;n-=t
 return bytes(r)
# Independently derive the removal ranges from original C geometry and entry.
c=0x8ca80000;cl=struct.unpack_from('<I',rd(a,c,16),8)[0]*512
count=0x1f400000//cl;fatlen=((count+1)*2+4095)//4096*4096;data=c+4096+fatlen
assert cl==16384 and data==0x8ca91000
entry=rd(a,data,64);assert entry[0]==12 and entry[2:14]==b'xboxdash.xbe'
start,size=struct.unpack_from('<II',entry,44);assert (start,size)==(2,172032)
fat=struct.unpack('<'+'H'*(fatlen//2),rd(a,c+4096,fatlen));chain=[];v=start
while True:
 assert v not in chain;chain.append(v);nxt=fat[v]
 if nxt>=0xfff8:break
 v=nxt
assert chain==list(range(2,13))
targets=[(data,64,255),(c+4096+start*2,len(chain)*2,0),(data+(start-1)*cl,len(chain)*cl,0)]
assert targets==[(0x8ca91000,64,255),(0x8ca81004,22,0),(0x8ca95000,180224,0)]
expected=bytearray(a);covered=bytearray(len(a))
for off,n,value in targets:
 assert rd(b,off,n)==bytes([value])*n
 while n:
  g=off//cs*cs;w=off-g;t=min(n,cs-w);p,z=maps[g];assert p and not z
  expected[p+w:p+w+t]=bytes([value])*t;covered[p+w:p+w+t]=b'\1'*t
  off+=t;n-=t
assert bytes(expected)==b
changed=sum(x!=y for x,y in zip(a,b));assert changed==118710
restore=bytearray(b)
for k,v in enumerate(covered):
 if v:restore[k]=a[k]
assert bytes(restore)==a
# Full directory/chain checks, including every unused directory slot.
allow=[(1536,1540)];parts=[]
for nm,o,s in [('X',0x80000,0x2ee00000),('Y',0x2ee80000,0x2ee00000),('Z',0x5dc80000,0x2ee00000),('C',0x8ca80000,0x1f400000),('E',0xabe80000,0x131f00000)]:
 h=struct.unpack('<4sIII',rd(b,o,16));assert h[0]==b'FATX' and h[2:]==(32,1)
 count=s//cl;w=2 if count<65525 else 4;fl=((count+1)*w+4095)//4096*4096;d=o+4096+fl
 allow.append((o,d));fat=struct.unpack('<'+('H' if w==2 else 'I')*(fl//w),rd(b,o+4096,fl));used=set();entries=[];special=[]
 def walk(st,path):
  own=st;clusters=[]
  while True:
   assert 1<=st<len(fat) and st not in used
   used.add(st);clusters.append(st);allow.append((d+(st-1)*cl,d+st*cl));n=fat[st]
   if n>=(65528 if w==2 else 4294967288):break
   st=n
  raw=b''.join(rd(b,d+(k-1)*cl,cl) for k in clusters)
  for pos in range(0,len(raw),64):
   e=raw[pos:pos+64];nl=e[0]
   if nl in (0,255):
    if e!=bytes([nl])*64:
     assert path in ('E:/TDATA','E:/UDATA') and pos in (0,64) and nl==255
     exp=bytearray(b'\xff'*64);exp[1]=16;struct.pack_into('<I',exp,44,own if pos==0 else 0);assert e==exp
     special.append([path,pos])
    continue
   assert 1<=nl<=42
   name=e[2:2+nl].decode('ascii');st,sz=struct.unpack_from('<II',e,44)
   assert nm=='E' and name in ('TDATA','UDATA') and e[1]==16 and sz==0
   entries.append(path+'/'+name);walk(st,path+'/'+name)
 walk(1,nm+':')
 assert used=={i for i,v in enumerate(fat) if i and v}
 assert (used=={1,2,3} and entries==['E:/TDATA','E:/UDATA']) if nm=='E' else (used=={1} and not entries)
 parts.append(dict(partition=nm,entries=entries,allocated_clusters=sorted(used),exact_inert_slots=special))
for g in maps:
 cover=bytearray(cs)
 for lo,hi in allow:
  low=max(g,lo);high=min(g+cs,hi)
  if low<high:cover[low-g:high-g]=b'\1'*(high-low)
 assert all(not v or cover[i] for i,v in enumerate(rd(b,g,cs)))
assert src.read_bytes()==a and dst.read_bytes()==b
result=dict(source_sha256=sha(a),derivative_sha256=sha(b),physical_size=len(b),physical_clusters=len(roles),mapped_guest_clusters=len(maps),changed_bytes=changed,target_bytes=sum(t[1] for t in targets),targets=[dict(guest_offset=hex(o),length=n,fill=v) for o,n,v in targets],exact_expected_derivative=True,reverse_restoration_sha256=sha(restore),qcow_metadata_unchanged=True,no_orphans_or_aliases=True,source_and_zip_hashes_verified=True,all_nonzero_guest_bytes_accounted_for=True,partitions=parts,limitations='Static inspection only. Boot, executable trust and official origin are unverified. No unrelated on-disk files were read or changed; unchanged unrelated image content follows from exact whole-file comparison.')
evidence=out/'verification.json'
if args.check:assert json.loads(evidence.read_text())==result
else:
 with evidence.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
print(json.dumps(result,indent=2))