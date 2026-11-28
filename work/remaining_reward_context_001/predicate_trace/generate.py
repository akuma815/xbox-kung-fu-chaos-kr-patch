"""Read-only by default. --write creates new evidence only; --check compares exact bytes.
Bounded instruction interpreter, not console/runtime execution. All memory is synthetic.
"""
from pathlib import Path
import struct,hashlib,json,argparse,itertools
import capstone
from capstone.x86 import X86_OP_REG,X86_OP_MEM,X86_OP_IMM
ROOT=Path(__file__).resolve().parents[3]; OUT=Path(__file__).parent/'predicate_evidence.json'
PIN='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
B=(ROOT/'extracted/disc/default.xbe').read_bytes();assert hashlib.sha256(B).hexdigest()==PIN
u=lambda o:struct.unpack_from('<I',B,o)[0]
SS=[struct.unpack_from('<9I',B,u(0x120)-u(0x104)+56*i) for i in range(u(0x11c))]
def off(v,n=1):
 s=[s for s in SS if s[1]<=v and v+n<=s[1]+s[4]];assert len(s)==1,(hex(v),n)
 return s[0][3]+v-s[0][1]
def raw(v,n):return B[off(v,n):off(v,n)+n]
def dw(v):return struct.unpack('<I',raw(v,4))[0]
def cs(v):
 if not v:return None
 o=off(v);return B[o:B.index(0,o)].decode('ascii')
def dat(v,n):return dict(va=hex(v),offset=off(v,n),raw_hex=raw(v,n).hex())
MD=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);MD.detail=True
RANGES=[('NC_dispatch',0x15fbe0,0x1602d9),('series_completion',0x160340,0x16042b),('grant',0x15f260,0x15f288),('result_caller',0x165ac0,0x165c0e),('progress_rating_setter',0x161490,0x161635),('training_result_dispatch',0x15f8f0,0x15fb99),('training_result_caller',0x167470,0x1674c1),('episode_lock_getter',0x15f600,0x15f7cb),('miniseries_result',0x1663d0,0x166494),('episode_completion_setter',0x161010,0x161272),('actor_three_complete',0x1612a0,0x161461),('queue_consume',0x1452f0,0x14534a)]
INS={};EV=[]
for name,a,z in RANGES:
 ins=list(MD.disasm(raw(a,z-a),a));assert sum(i.size for i in ins)==z-a,name
 INS.update({i.address:i for i in ins});EV.append(dict(name=name,**dat(a,z-a),instructions=[dict(va=hex(i.address),raw_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
MAN=0x10000000;PROG=0x10001000
class Model:
 def __init__(self):
  self.r={x:0 for x in ['eax','ebx','ecx','edx','esi','edi','ebp','esp']};self.r['esp']=0x20001000;self.r['edi']=MAN
  self.mem={};self.events=[];self.path=[];self.z=False;self.lt=False;self.ult=False
  self.write(0x38d724,MAN,4);self.write(0x38d720,PROG,4)
  for k in range(126):self.write(MAN+0x28+k,1,1)
 def write(self,a,v,n):
  for j in range(n):self.mem[a+j]=(v>>(j*8))&255
 def read(self,a,n):
  if all(a+j in self.mem for j in range(n)):return sum(self.mem[a+j]<<(8*j) for j in range(n))
  if MAN<=a<MAN+0x1000 or PROG<=a<PROG+0x1000 or 0x20000000<=a<0x20002000:return sum(self.mem.get(a+j,0)<<(8*j) for j in range(n))
  return int.from_bytes(raw(a,n),'little')
 def rn(self,n):return 'e'+n[0]+'x' if n in ['al','bl','cl','dl'] else n
 def reg(self,n):return self.r[self.rn(n)]& (255 if n in ['al','bl','cl','dl'] else 0xffffffff)
 def addr(self,o):return (self.reg(MD.reg_name(o.mem.base)) if o.mem.base else 0)+(self.reg(MD.reg_name(o.mem.index))*o.mem.scale if o.mem.index else 0)+o.mem.disp
 def get(self,o):
  if o.type==X86_OP_REG:return self.reg(MD.reg_name(o.reg))
  if o.type==X86_OP_IMM:return o.imm&0xffffffff
  return self.read(self.addr(o),o.size)
 def put(self,o,v,pc):
  v&=(1<<(o.size*8))-1
  if o.type==X86_OP_REG:
   n=MD.reg_name(o.reg);nn=self.rn(n);self.r[nn]=(self.r[nn]&~255)|v if nn!=n else v
  else:
   a=self.addr(o);self.write(a,v,o.size)
   if MAN+0x28<=a<MAN+0xa6:self.events.append(dict(type='direct_flag_write',reward=a-MAN-0x28,value=v,pc=hex(pc)))
 def flags(self,a,b):self.z=a==b;self.lt=(a if a<0x80000000 else a-0x100000000)<(b if b<0x80000000 else b-0x100000000);self.ult=a<b
 def run(self,pc,limit=1000):
  for _ in range(limit):
   i=INS[pc];self.path.append(hex(pc));op=i.operands;m=i.mnemonic;nxt=pc+i.size
   if m=='mov':self.put(op[0],self.get(op[1]),pc)
   elif m=='lea':self.put(op[0],self.addr(op[1]),pc)
   elif m in ['xor','sub','add','or']:
    a=self.get(op[0]);b=self.get(op[1]);v={'xor':lambda:a^b,'sub':lambda:a-b,'add':lambda:a+b,'or':lambda:a|b}[m]();self.put(op[0],v,pc);self.flags(v&0xffffffff,0)
   elif m=='dec':v=(self.get(op[0])-1)&0xffffffff;self.put(op[0],v,pc);self.flags(v,0)
   elif m=='cmp':self.flags(self.get(op[0]),self.get(op[1]))
   elif m=='test':self.flags(self.get(op[0])&self.get(op[1]),0)
   elif m=='push':self.r['esp']-=4;self.write(self.r['esp'],self.get(op[0]),4)
   elif m=='pop':self.put(op[0],self.read(self.r['esp'],4),pc);self.r['esp']+=4
   elif m=='jmp':nxt=self.get(op[0])
   elif m.startswith('j'):
    yes={'je':self.z,'jne':not self.z,'ja':not self.ult and not self.z,'jae':not self.ult,'jl':self.lt,'jle':self.lt or self.z,'jbe':self.ult or self.z}.get(m)
    assert yes is not None,m
    if yes:nxt=self.get(op[0])
   elif m=='call':
    target=self.get(op[0]);assert target in [0x15f260,0x15f190,0x15f1f0,0x19ebe0],hex(target)
    if target==0x15f260:
     k=self.r['esi'];self.events.append(dict(type='grant_candidate',reward=k,pc=hex(pc)))
     self.r['eax']=(self.r['eax']&~255)|int(bool(self.read(MAN+0x28+k,1)))
    elif target==0x15f1f0:self.events.append(dict(type='enqueue',reward=self.read(self.r['esp'],4),pc=hex(pc)));self.r['esp']+=4
    elif target in [0x15f190,0x19ebe0]:self.r['esp']+=4
   elif m=='ret':return self.events
   else:raise AssertionError((hex(pc),m))
   pc=nxt
  raise AssertionError('step limit')
def nc(l,s,r,a,progress=None,warehouse=0):
 m=Model();m.r.update(edx=l,eax=s,ecx=a);m.write(m.r['esp']+4,r,4)
 if progress:
  for j,v in enumerate(progress):m.write(PROG+0x28+j*4,v,4)
 m.write(PROG+0x7c,warehouse,4)
 if r>=3:m.run(0x15fbe0)
 return m
ACTORS=['LAM','NINJA','CHOP','SPANKY','LUCY','CHIKI','CAPTAIN','XUITAN','ANG_WU']
def build():
 rewards=[]
 for k in range(126):
  d=struct.unpack('<5I',raw(0x35e228+k*20,20));rewards.append(dict(index=k,kind=d[0],texture=cs(d[1]),title=cs(d[2]),audio=cs(d[3]),subtitle=cs(d[4]),record=dat(0x35e228+k*20,20)))
 cases=[];mapping={k:[] for k in range(126)}
 for l,s,r,a in itertools.product(range(13),range(3),range(6),range(9)):
  m=nc(l,s,r,a);ev=m.events
  cases.append(dict(level=l,scene=s,rating=r,actor=a,events=ev))
  for e in ev:
   if e['type'] in ['grant_candidate','enqueue'] or e.get('value')==0:mapping[e['reward']].append(dict(level=l,scene=s,rating=r,actor=a,mechanism=e['type'],pc=e['pc']))
 # Compact grouped mappings retain every tested coordinate without implying lower ratings.
 groups=[]
 for k,cc in mapping.items():
  if not cc:continue
  dd={}
  for c in cc:
   key=(c['level'],c['scene'],c['mechanism'],c['pc']);dd.setdefault(key,{}).setdefault(c['rating'],[]).append(c['actor'])
  groups.append(dict(reward=k,key=rewards[k]['subtitle'],conditions=[dict(level=l,scene=s,mechanism=me,pc=pc,ratings_to_actors=ra) for (l,s,me,pc),ra in dd.items()]))
 # All series gate exhaustive lock-status truth table for actors 0..8.
 bio=[]
 for a in range(9):
  for bits in itertools.product([0,1],repeat=8):
   m=Model();m.write(m.r['esp']+4,a,4)
   for j,v in enumerate(bits):m.write(MAN+0x46+j,v,1)
   m.run(0x160340);wu=any(e.get('reward')==81 for e in m.events)
   assert wu==all(v==0 or j==a for j,v in enumerate(bits))
   bio.append(dict(actor=a,other_bio_lock_flags=list(bits),wu_whole_series=wu,events=m.events))
 # Aggregate 4-star gate has 21 slots; prove every slot can independently veto.
 aggregate=[]
 for value in range(6):
  for slot in range(21):
   pp=[5]*21;pp[slot]=value;m=nc(7,0,3,0,pp)
   got=any(e['type']=='enqueue' and e['reward']==8 for e in m.events);assert got==(value>=4)
   aggregate.append(dict(slot=slot,value=value,warehouse_granted=got))
 assert not any(e.get('reward')==8 for e in nc(7,0,3,0,[5]*21,1).events)
 # Registration records: adjacent lea ecx,[ebp+status] / push key / record+4 stores.
 registrations=[]
 for sec in SS:
  bb=B[sec[3]:sec[3]+sec[4]]
  for j in range(len(bb)-20):
   if bb[j:j+2]==b'\x8d\x4d':disp=struct.unpack('b',bb[j+2:j+3])[0];n=3
   elif bb[j:j+2]==b'\x8d\x8d':disp=struct.unpack('<i',bb[j+2:j+6])[0];n=6
   else:continue
   if bb[j+n]!=0x68:continue
   try:key=cs(struct.unpack_from('<I',bb,j+n+1)[0])
   except (AssertionError,ValueError,UnicodeError):continue
   if not key or not key.startswith('LOCK_'):continue
   v=sec[1]+j;registrations.append(dict(key=key,status_offset=disp,reward_index=disp-0x28,evidence=dat(v,min(32,len(bb)-j))))
 assert len(registrations)>=100,len(registrations)
 levels=[dict(level=l,scene=s,instruction_key=cs(dw(0x35fd90+4*(3*l+s)))) for l in range(7) for s in range(3)]
 return dict(schema=1,source='extracted/disc/default.xbe',sha256=PIN,runtime_verified=False,method='Bounded source instruction interpreter with grant/queue/save calls stubbed. Synthetic state only. Call-site candidates are not proof of successful queue consumption.',sections=[dict(va=hex(s[1]),virtual_size=s[2],raw_offset=s[3],raw_size=s[4]) for s in SS],evidence=EV,reward_records=rewards,registrations=registrations,actors=ACTORS,level_scene_keys=levels,nc_condition_mapping=groups,nc_cases=cases,series_completion_cases=bio,aggregate_four_star_cases=aggregate,limits=['Training reward caller mode+0x254 and virtual success predicate not fully identified; affected level grants 2,3,5,22 blocked for prose adoption.','Alternative writers, cheats, failures, queue lifetime and runtime presentation not exhaustively verified.','All 27 episode state grants covered, but six companion episode success-message records 67,68,76,77,82,83 are not individually queued on inspected normal routes.'])
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true');ap.add_argument('--check',action='store_true');args=ap.parse_args();result=build();bb=(json.dumps(result,indent=2)+'\n').encode()
 if args.write:
  with OUT.open('xb') as f:f.write(bb)
 if args.check:assert OUT.read_bytes()==bb
 print(json.dumps(dict(status='PASS',sha256=hashlib.sha256(bb).hexdigest(),nc_cases=len(result['nc_cases']),series_cases=len(result['series_completion_cases']),registrations=len(result['registrations']))))
if __name__=='__main__':main()
