import sys, pathlib, struct, json, hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'full_team_label_route_001'))
from probe import R,b,off,u,md
D=pathlib.Path(__file__).resolve().parent
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
inputs={}
def read(p):
 raw=(R/p).read_bytes();inputs[p]=sha(raw);return raw
prior=json.loads(read('work/full_team_label_route_001/evidence.json'))
read('work/full_team_label_route_001/report.md');read('work/full_team_label_route_001/analyze.py');read('work/full_team_label_route_001/probe.py')
iv=json.loads(read('work/analysis/disc_inventory.json'));ent=next(x for x in iv['entries'] if x['path']=='front_end_en.streams')
p=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
assert p.stat().st_size==3478323200
with p.open('rb') as f:f.seek(ent['offset']);sb=f.read(ent['size'])
assert sb[:4]==b'JAM1';start,length=struct.unpack_from('<II',sb,4);assert start+length==len(sb)
n=struct.unpack_from('<I',sb,0x220)[0];assert n==163
pref=[x['text'] for t in prior['tables'] if t['name']=='group_status_paths' for x in t['items']]
for a in [0x2ec7ec,0x2ec7c4]:
 o=off(a);pref.append(b[o:b.index(0,o)].decode())
def h(s):
 v=0
 for c in s.encode('ascii'):v=(129*v+c)&0xffffffff
 return v
records=[]
for i in range(n):
 o=0x22c+28*i;v=struct.unpack_from('<7I',sb,o);ns=o+v[1];assert ns<start
 name=sb[ns:sb.index(0,ns,start)].decode();records.append((o,v,name))
groups=[];o=0x22c+28*n;gc=struct.unpack_from('<I',sb,o)[0];assert gc==37;o+=4
for j in range(gc):
 hv,unknown,num=struct.unpack_from('<3I',sb,o);end=o+12+num*4;assert end<=start
 ids=list(struct.unpack_from('<'+str(num)+'I',sb,o+12));matches=[s for s in pref if h(s)==hv]
 if matches:
  assert len(matches)==1;prefix=matches[0];members=[]
  assert ids==[i for i,(_,_,name) in enumerate(records) if name.startswith(prefix+'\\')]
  for i in ids:
   ro,v,name=records[i];pos=v[2]*2048;size=v[3];w=sb[pos:pos+size];assert len(w)==size and w[:4]==b'RIFF' and w[8:12]==b'WAVE' and struct.unpack_from('<I',w,4)[0]+8==size
   q=12;chunks=[]
   while q<size:
    tag=w[q:q+4].decode('ascii');ln=struct.unpack_from('<I',w,q+4)[0];payload=w[q+8:q+8+ln];assert len(payload)==ln
    ch=dict(tag=tag,member_offset=q,payload_size=ln,sha256=sha(payload))
    if tag!='data':ch['bytes_hex']=payload.hex()
    if tag=='spch':assert ln==4+4*struct.unpack_from('<I',payload)[0];ch['record_count']=struct.unpack_from('<I',payload)[0];ch['record_semantics']='unresolved four-byte records; not asserted text or phonemes'
    chunks.append(ch);q+=8+ln+(ln&1)
   assert q==size and [c['tag'] for c in chunks]==['fmt ','data','spch']
   assert struct.unpack_from('<HHI',w,20)==(0x69,1,22050)
   basename=name[len(prefix)+1:-4];assert basename and name.endswith('.wav')
   members.append(dict(index=i,name=name,record_offset=ro,record_bytes_hex=sb[ro:ro+28].hex(),name_offset=ro+v[1],stream_offset=pos,disc_offset=ent['offset']+pos,size=size,sha256=sha(w),selected_basename=basename,chunks=chunks))
  groups.append(dict(prefix=prefix,hash=hex(hv),record_offset=o,record_bytes_hex=sb[o:end].hex(),members=members))
 o=end
assert len(groups)==6 and sum(len(g['members']) for g in groups)==19
rr=[]
for name,a,z in [('path_hash',0x194a20,0x194a52),('loaded_group_lookup',0x194d20,0x194da3),('random_member_basename',0x1a2250,0x1a2305),('director_play_wrapper',0xb4c70,0xb4da2),('sound_instance_create',0x1a6b50,0x1a6d21),('loaded_sound_lookup',0x1a7ca0,0x1a7cde),('stream_constructor',0x1a9420,0x1a9484),('stream_configure',0x1a2a30,0x1a2af8),('handle_constructor',0x1a3a20,0x1a3a8d),('duration_getter',0x1a3e10,0x1a3e17),('wave_file_reader',0x1a2310,0x1a2476)]:
 raw=b[off(a):off(a)+z-a];ii=list(md.disasm(raw,a));assert sum(i.size for i in ii)==len(raw),name
 rr.append(dict(name=name,va=hex(a),end=hex(z),file_offset=off(a),bytes_hex=raw.hex(),sha256=sha(raw),instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ii]))
vt=b[off(0x2db78c):off(0x2db78c)+56];assert struct.unpack('<14I',vt)[12]==0x1a3e10
res=dict(schema_version=1,source_xbe_sha256=sha(b),inputs=inputs,source_slice=dict(path=str(p.relative_to(R)),offset=ent['offset'],size=ent['size'],sha256=sha(sb),inventory_source_sha256=iv['source_sha256'],whole_iso_rehashed=False),groups=groups,ranges=rr,vtable=dict(va='0x2db78c',file_offset=off(0x2db78c),bytes_hex=vt.hex()),promotions=0,full_name_status='four remain unresolved',limits=['Six exact English director prefixes only; not all audio or localization consumers.','RIFF spch record payloads retained without guessing their semantics; their consumer/registration is not yet joined.','Loaded audio list registration and shared callbacks outside captured calls are not exhaustively traced.','No runtime playback, subtitle observation or assertion of global nonuse.'])
raw=(json.dumps(res,ensure_ascii=False,indent=2)+'\n').encode();dest=D/'evidence.json'
if '--write' in sys.argv:
 with dest.open('xb') as f:f.write(raw)
else:assert dest.read_bytes()==raw
# A wrong group prefix cannot pass the same hash/name ownership test.
assert h(pref[0]+'_FULL')!=h(pref[0])
print('PASS: six exact hash groups, 19 bounded RIFF/WAVE members, 11 complete instruction ranges; zero promotions')
