# Independent bounded interpreter of the independently decoded integer instructions.
# Not CPU emulation: implements only exact instruction subset used in these paths.
exec((__import__('pathlib').Path(__file__).parent/'review.py').read_text())
import copy
from capstone.x86 import X86_OP_REG,X86_OP_IMM,X86_OP_MEM
class CPU:
 def __init__(self,seed):
  rng=random.Random(seed);self.r={r:rng.getrandbits(32) for r in ['eax','ebx','ecx','edx','esi','edi','ebp','esp']};self.r.update(esp=0x800000,esi=0x600000,edi=0x610000);self.mem={};self.z=False;self.readflag=0;self.writes=[]
 def rd(self,a,n=4):
  if a==0x620064:self.readflag+=1
  return sum(self.mem.get(a+j,0)<<(j*8) for j in range(n))
 def wr(self,a,v,n=4):
  self.writes.append((a,n))
  for j in range(n):self.mem[a+j]=(v>>(j*8))&255
 def reg(self,n):return self.r['eax']&255 if n=='al' else self.r[n]
 def setreg(self,n,v):
  if n=='al':self.r['eax']=(self.r['eax']&0xffffff00)|(v&255)
  else:self.r[n]=v&0xffffffff
 def addr(self,i,o):return (self.reg(i.reg_name(o.mem.base)) if o.mem.base else 0)+(self.reg(i.reg_name(o.mem.index))*o.mem.scale if o.mem.index else 0)+o.mem.disp
 def val(self,i,o):return self.reg(i.reg_name(o.reg)) if o.type==X86_OP_REG else o.imm if o.type==X86_OP_IMM else self.rd(self.addr(i,o),o.size)
 def put(self,i,o,v):
  if o.type==X86_OP_REG:self.setreg(i.reg_name(o.reg),v)
  else:self.wr(self.addr(i,o),v,o.size)
 def push(self,v):self.r['esp']-=4;self.wr(self.r['esp'],v)
 def pop(self):v=self.rd(self.r['esp']);self.r['esp']+=4;return v
 def run(self,pc,over,stops):
  for step in range(1000):
   if pc in stops:return pc
   raw=over.get(pc)
   if raw is None:raw=b[off(pc):off(pc)+15]
   i=next(md.disasm(raw,pc));o=i.operands;m=i.mnemonic;npc=pc+i.size
   if m=='mov':self.put(i,o[0],self.val(i,o[1]))
   elif m=='lea':self.put(i,o[0],self.addr(i,o[1]))
   elif m=='push':self.push(self.val(i,o[0]))
   elif m=='pop':self.put(i,o[0],self.pop())
   elif m=='pushal':
    old=dict(self.r)
    for n in ['eax','ecx','edx','ebx','esp','ebp','esi','edi']:self.push(old[n])
   elif m=='popal':
    for n in ['edi','esi','ebp','skip','ebx','edx','ecx','eax']:
     v=self.pop()
     if n!='skip':self.r[n]=v
   elif m in ['add','sub','xor','shl']:
    a,c=self.val(i,o[0]),self.val(i,o[1]);v={'add':lambda:a+c,'sub':lambda:a-c,'xor':lambda:a^c,'shl':lambda:a<<c}[m]();self.put(i,o[0],v);self.z=(v&0xffffffff)==0
   elif m in ['test','cmp']:
    a,c=self.val(i,o[0]),self.val(i,o[1]);self.z=((a&c) if m=='test' else (a-c)&0xffffffff)==0
   elif m in ['je','jne','jmp']:
    if m=='jmp' or (self.z if m=='je' else not self.z):npc=self.val(i,o[0])
   elif m=='call':self.push(npc);npc=self.val(i,o[0])
   elif m=='ret':npc=self.pop();self.r['esp']+=o[0].imm if o else 0
   else:raise AssertionError((hex(pc),m))
   pc=npc
  raise AssertionError('instruction bound exceeded')
over={}
for v in assembled.values():
 raw=bytes.fromhex(v['hex']);a=int(v['start'],16)
 for i in md.disasm(raw,a):over[i.address]=bytes(i.bytes)
N=0
for active in [0,1,255]:
 for old in [0,1,2,3,4,5,6,0xffffffff]:
  for flag in range(256):
   c=CPU(N);c.wr(0x38d9e4,0x620000);c.wr(0x620064,flag,1);c.wr(0x600000,active,1);c.wr(0x60000c,old);c.wr(0x600010,0x630000);c.wr(0x630050,0x640000);c.wr(0x630000,0x650000);c.wr(0x650010,0x14e30);c.wr(0x650014,0x14e40);c.wr(0x600020,0x11111111);c.wr(0x60003c,0x22222222);c.wr(0x2d8348,128);c.wr(0x2d834c,32)
   # Static source reads need source-backed table cells, rather than zero-filled RAM.
   for a in [0x2d8348,0x2d834c]:c.wr(a,int.from_bytes(b[off(a):off(a)+4],'little'))
   for a in range(0,0x70,4):c.wr(0x640000+a,random.Random(N+a).getrandbits(32))
   src=copy.deepcopy(c);dst=copy.deepcopy(c)
   p=src.run(0x198b03,{},[0x198b69,0x198ba1]);q=dst.run(0x198b03,over,[0x198b69,0x198ba1]);assert p==q and src.r==dst.r and src.z==dst.z and src.readflag==dst.readflag==1
   for a in range(0x600000,0x600044):assert src.rd(a,1)==dst.rd(a,1)
   vv=[0,0x3f000000,0x3f000000,0] if flag==0 else [0x3f000000,0x3f800000,0x3f800000,0x3f000000]
   for a in range(0,0x70,4):assert dst.rd(0x640000+a)==(vv[[0x28,0x3c,0x50,0x64].index(a)] if a in [0x28,0x3c,0x50,0x64] else src.rd(0x640000+a))
   N+=1
M=0
for enum in [0,1,2,3,4,5,6,0xffffffff]:
 for seed in range(128):
  c=CPU(seed);c.r['ecx']=0x640000;c.wr(0x60000c,enum);c.wr(0x38da10,0x660000)
  for a in range(0,0x70,4):c.wr(0x640000+a,random.Random(seed+a).getrandbits(32))
  src=copy.deepcopy(c);dst=copy.deepcopy(c);src.run(0x131325,{},[0x13132a]);dst.run(0x131325,over,[0x13132a]);assert src.r==dst.r and dst.readflag==0
  for a in range(0,0x70,4):assert dst.rd(0x640000+a)==(([0,0x3f800000,0x3f800000,0][[0x28,0x3c,0x50,0x64].index(a)]) if enum!=3 and a in [0x28,0x3c,0x50,0x64] else src.rd(0x640000+a))
  M+=1
result=dict(producer_cases=N,draw_cases=M,producer_all_gprs_equal=True,producer_ZF_equal=True,one_rule_read=True,draw_gprs_equal=True,U_and_other_geometry_fields_preserved=True,scope='Bounded independent decoded-integer interpreter; not hardware/CPU emulation; only ZF modeled, other arithmetic flags defined by same final TEST or dead continuation. Dynamic virtual setters bound to concrete source functions.')
(W/'host_checks.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
