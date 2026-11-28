"""Byte-level HOST builder for the exact diagnostic. No native code or game memory writes.
Native layout, native resource acquire/release and event ABI are NOT implemented here.
"""
from pathlib import Path
import json,struct,hashlib,math
R=Path(__file__).resolve().parents[2];W=Path(__file__).resolve().parent
TEXT='자막 확인'; SIZE=2960
ABC_SHA='f0f78229cbc5262efae1459246716aeddc8a0aae69f929318bb597d4eb6a8941'
TEX_SHA='44058be04bc38c6a9f4bc067bea4182a7eabc47567363d7371e4f84e62d2ce30'
F32=lambda x:struct.unpack('<f',struct.pack('<f',x))[0]
U=lambda b,o:struct.unpack_from('<I',b,o)[0]
F=lambda b,o:struct.unpack_from('<f',b,o)[0]
class Reject(ValueError):pass

def require(v,s):
 if not v:raise Reject(s)

def slots():
 p=json.loads((R/'work/ending_caption_consumer_003/allocation_plan.json').read_bytes())['proposed_private_arena'];require(p['bytes']==SIZE,'arena contract');return {s['role']:s['offset'] for s in p['slots']}

class Resource:
 def __init__(self,identity,address,count=1,kind='texture',asset_sha=None,secondary=0,stable=True,descriptor_address=None):
  self.identity=identity;self.address=address;self.descriptor_address=descriptor_address if kind=='ABC' else address;self.count=count;self.kind=kind;self.asset_sha=asset_sha;self.secondary=secondary;self.stable=stable
 def acquire(self):
  require(self.stable and 1<=self.count<0xffff,'unstable/overflow/zero reference');self.count+=1
 def release(self):
  require(self.count>1,'owned resource lifetime violated');self.count-=1

class OwnedCaption:
 def __init__(self,base=0x10000000):
  require(0<base<=0xffffffff-SIZE and base%16==0,'arena address');self.base=base;self.mem=bytearray(SIZE);self.s=slots();self.owned=[];self.state='EMPTY';self.token=None;self.queued=False;self.trace=[];self.native_layout_verified=False;self.write_count=0;self.fail_write_at=None
 def ptr(self,name):return self.base+self.s[name]
 def before_write(self):
  if self.fail_write_at==self.write_count:raise Reject('injected field-write failure')
  self.write_count+=1
 def word(self,o,v):self.before_write();struct.pack_into('<I',self.mem,o,v&0xffffffff)
 def flt(self,o,v):self.before_write();struct.pack_into('<f',self.mem,o,F32(v))
 def byte(self,o,v):self.before_write();self.mem[o]=v
 def raw(self,o,value):self.before_write();self.mem[o:o+len(value)]=value
 def record(self,stage,fail):
  self.trace.append(stage)
  if stage==fail:raise Reject('injected failure '+stage)
 def validate(self,bindings,abc,texture,rect,text=TEXT):
  require(text==TEXT,'exact neutral text only')
  expected=json.loads((W/'asset_bindings.json').read_text(encoding='utf-8'))
  require(bindings==expected,'exact frozen font and page metadata')
  require(bindings['abc_sha256']==ABC_SHA and abc.asset_sha==ABC_SHA,'ABC binding')
  require(bindings['texture']['native_sha256']==TEX_SHA and texture.asset_sha==TEX_SHA,'single atlas binding')
  require(bindings['texture']['name']=='fe_font_simple' and (bindings['texture']['width'],bindings['texture']['height'])==(512,2048),'atlas shape')
  require(texture.secondary==0,'secondary texture unsupported; must not assume same page')
  require(abc.kind=='ABC' and texture.kind=='texture' and abc.address!=texture.address,'resource types/alias')
  require(isinstance(abc.descriptor_address,int) and 0<abc.descriptor_address<=0xffffffff-0x1c and abc.descriptor_address%4==0 and abc.descriptor_address not in (abc.address,texture.address),'ABC descriptor distinct')
  require(abc.stable and texture.stable,'resources not owner-stable')
  require(1<=abc.count<0xffff and 1<=texture.count<0xffff,'reference preflight')
  require(0<abc.address<=0xffffffff-28-24*998 and abc.address%4==0 and 0<texture.address<=0xffffffff-0x20 and texture.address%4==0,'resource pointer range')
  require(not(self.base<=abc.address<self.base+SIZE) and not(self.base<=texture.address<self.base+SIZE),'resource/arena alias')
  ranges=[('arena',self.base,SIZE),('ABC',abc.address,28+24*998),('descriptor',abc.descriptor_address,0x1c),('texture',texture.address,0x20)]
  for i,(name,start,size) in enumerate(ranges):
   for other,begin,length in ranges[i+1:]:require(start+size<=begin or begin+length<=start,'overlapping '+name+'/'+other)
  require(abc.identity!=texture.identity,'resource identity alias')
  rr=bindings['records'];require(len(rr)==5 and {r['codepoint'] for r in rr}==set(map(ord,TEXT)),'glyph population')
  rec={r['codepoint']:r for r in rr}
  for r in rr:
   require(struct.pack('<4f3hH',*r['values']).hex()==r['raw_hex'],'record bytes');require(all(math.isfinite(x) and 0<=x<=1 for x in r['values'][:4]),'UV/page')
   require(0<r['index']<998 and r['offset']==28+24*r['index'],'record offset')
  require(len(rect)==4 and all(math.isfinite(x) for x in rect),'rectangle')
  x0,y0,x1,y1=rect;require(0<=x0<x1<=640 and 0<=y0<y1<=480,'rectangle bounds')
  width=F32(sum(rec[ord(c)]['values'][4]+rec[ord(c)]['values'][6] for c in TEXT)*F32(.9));height=F32(23*F32(.9))
  require(width<x1-x0 and height<y1-y0,'diagnostic does not fit')
  return rec,width,height
 def sprite(self,o,geo,texture,color,uv,width,height):
  # Source 387C0 default-template path with exact text flags147; no native acquisition.
  for k,v in {0:0x3098d0,4:0x147,0x18:0,0x1c:0x8006,0x20:0x302,0x24:0x303,0x28:0x7f,0x2c:0x204,0x30:3,0x34:2,0x38:2,0x3c:2,0x40:texture.address,0x44:0,0x50:self.base+geo}.items():self.word(o+k,v)
  self.flt(o+0x48,1);self.flt(o+0x4c,1)
  # 37BD0 then 388E9..388FE: exact flags147 non-rotated geometry corners.
  for k in [0x18,0x1c,0x2c,0x58]:self.flt(geo+k,0)
  for k in [0x30,0x40,0x44,0x54]:self.flt(geo+k,1)
  self.flt(geo+0x10,width);self.flt(geo+0x14,height)
  # 14E00 writes whole and four per-vertex colors; 14E50 UVs for no0800 scaling.
  for k in [0xc,0x20,0x34,0x48,0x5c]:self.word(geo+k,color)
  u,v,u1,v1=uv
  for k,value in [(0x24,u),(0x28,v),(0x38,u),(0x3c,v1),(0x4c,u1),(0x50,v1),(0x60,u1),(0x64,v)]:self.flt(geo+k,value)
 def prepare(self,bindings,abc,texture,token,rect=(40.,390.,600.,450.),fail=None,fail_write_at=None):
  require(self.state=='EMPTY' and not self.queued,'arena is still owned/in flight')
  self.trace=[];self.mem[:]=bytes(SIZE);self.write_count=0;self.fail_write_at=fail_write_at
  try:
   rec,width,height=self.validate(bindings,abc,texture,rect);self.record('validated',fail)
   require(len(token)==4 and all(isinstance(v,int) and 0<=v<=0xffffffff for v in token),'token')
   abc.acquire();self.owned.append(abc);self.record('ABC acquired',fail)
   texture.acquire();self.owned.append(texture);self.record('texture acquired',fail)
   t=self.s['text object'];literal=self.s['literal UTF16 with NUL'];self.raw(literal,(TEXT+'\0').encode('utf-16le'))
   for i,v in enumerate(token):self.word(i*4,v)
   self.word(0x10,self.base+t);self.word(0x14,abc.descriptor_address);self.word(0x18,texture.address)
   nodes=[self.s[f'glyph{i}:private list-node'] for i in range(5)];sent=self.base+t+4
   for k,v in {0:0x2ef3f8,4:self.base+nodes[0],8:self.base+nodes[-1],0xc:5,0x14:self.base+literal,0x18:2,0x1c:4,0x20:1,0x30:0xffc8c8c8,0x34:0xaa222222,0x68:4}.items():self.word(t+k,v)
   self.flt(t+0x28,1);self.flt(t+0x2c,0);self.flt(t+0x5c,.9);self.flt(t+0x60,.9)
   self.byte(t+0x24,0) # Explicit object-only override: no Wonk/global RNG consumption.
   self.byte(t+0x38,0);self.byte(t+0x39,0);self.byte(t+0x3a,1);self.byte(t+0x64,0)
   for k in (0x3c,0x4c):
    for i,v in enumerate(rect):self.flt(t+k+i*4,v)
   own=self.s['texture-owner record (native sprite-layout fields; not drawn)'];self.word(own,0x3098d0);self.word(own+4,0x147);self.word(own+0x40,texture.address)
   self.record('text initialized',fail)
   header=bindings['abc_header'];packed=struct.pack('<I',header[5])
   for i,ch in enumerate(TEXT):
    g=self.s[f'glyph{i}'];n=nodes[i];r=rec[ord(ch)];vals=r['values']
    self.word(n,self.base+nodes[i+1] if i<4 else sent);self.word(n+4,self.base+nodes[i-1] if i else sent);self.word(n+8,self.base+g)
    self.word(g,0x2ef3e8);self.word(g+0xf4,header[1]);self.word(g+0xf8,header[6]);self.raw(g+0xfc,packed)
    self.word(g+0x100,abc.address+28);self.raw(g+0x104,struct.pack('<H',ord(ch)));self.word(g+0x108,abc.address+r['offset']);self.flt(g+0x114,.9)
    for layer,so,color in [('foreground',4,0xffc8c8c8),('shadow',0x7c,0xaa222222)]:
     geo=self.s[f'glyph{i}:{layer} geometry'];self.sprite(g+so,geo,texture,color,vals[:4],F32(vals[5]*F32(.9)),height)
    self.record(f'glyph{i} initialized',fail)
   self.token=tuple(token);self.state='LAYOUT_PENDING';self.metrics=(width,height);self.record('ready for native layout',fail)
   self.fail_write_at=None
   return self
  except Exception:
   for r in reversed(self.owned):r.release()
   self.owned=[];self.mem[:]=bytes(SIZE);self.state='EMPTY';self.token=None;self.fail_write_at=None;self.metrics=None
   raise
 def verify_graph(self):
  t=self.s['text object'];sent=self.base+t+4;p=U(self.mem,t+4);seen=[]
  while p!=sent:
   n=p-self.base;require(0<=n<=SIZE-16 and n not in seen,'bad/cyclic node');seen.append(n);i=len(seen)-1
   require(n==self.s[f'glyph{i}:private list-node'],'node sequence');g=U(self.mem,n+8)-self.base;require(g==self.s[f'glyph{i}'],'glyph link')
   require(U(self.mem,n+4)==(sent if i==0 else self.base+seen[-2]),'previous link');p=U(self.mem,n)
  require(len(seen)==5 and U(self.mem,t+8)==self.base+seen[-1],'node denominator')
  return True
 def accept_layout_fixture(self,success=True):
  # Test boundary only. A real native implementation must call1375E0 and validate outputs.
  require(self.state=='LAYOUT_PENDING','layout state')
  if not success:self.retire();self.reclaim();return False
  self.byte(self.s['text object']+0x38,1);self.state='READY';return True
 def submit(self,used,index=1):
  require(isinstance(used,int) and used>=0,'queue count')
  if index!=1 or self.state!='READY' or self.queued or used>256 or 10>256-used:return []
  self.verify_graph();self.queued=True
  return [self.ptr(f'glyph{i}')+o for i in range(5) for o in (0x7c,4)]
 def retire(self,token=None):
  if token is not None and tuple(token)!=self.token:return False
  if self.state=='EMPTY':return False
  self.byte(self.s['text object']+0x38,0);self.state='RETIRED';return True
 def drain_done_fixture(self):self.queued=False # Host notification, not proved native callback.
 def reclaim(self):
  require(not self.queued,'in-flight queue references')
  require(self.state in ('RETIRED','EMPTY'),'must retire before reclaim')
  for r in reversed(self.owned):r.release()
  self.owned=[];self.mem[:]=bytes(SIZE);self.state='EMPTY';self.token=None;self.metrics=None


