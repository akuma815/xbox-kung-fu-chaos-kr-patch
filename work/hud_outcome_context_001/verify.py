"""Read original source only; create/verify evidence solely beside this script."""
import json, struct, hashlib, sys
from pathlib import Path
import capstone
O=Path(__file__).resolve().parent; R=O.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
inputs={}
def read(p):
 b=(R/p).read_bytes(); inputs[p]={'size':len(b),'sha256':sha(b)};return b
b=read('extracted/disc/default.xbe');assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
 raise ValueError(hex(v))
def va(p):
 for s in ss:
  if s[3]<=p<s[3]+s[4]:return s[1]+p-s[3]
def dw(v):return u(off(v))
def reg(a,n):
 p=off(a);r=b[p:p+n];return {'va':hex(a),'file_offset':p,'size':n,'raw_hex':r.hex(),'sha256':sha(r)}
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def dis(a,z):
 raw=b[off(a):off(z)];ii=list(md.disasm(raw,a));assert sum(i.size for i in ii)==len(raw),(hex(a),hex(z))
 return dict(**reg(a,z-a),instructions=[{'va':hex(i.address),'bytes':i.bytes.hex(),'mnemonic':i.mnemonic,'operands':i.op_str} for i in ii])
old=json.loads(read('work/hud_graphics_consumer_context_001/context.json'))
for p in ['work/hud_graphics_consumer_context_001/REPORT.md','work/hud_graphics_consumer_context_addendum_001/REPORT.md','work/hud_graphics_consumer_context_addendum_002/REPORT.md']:read(p)
txd=read('extracted/jam/global_en/global_en.txd')
selected=[]
for row in old['banner27']:
 if row['enum'] not in list(range(5,15))+[20,21]:continue
 v=int(row['evidence']['va'],16);assert reg(v,16)==row['evidence']
 asset=next(x for x in old['assets'] if x['review']['name']==row['texture'])
 t=asset['texture'];assert sha(txd[t['struct_offset']:t['struct_offset']+t['struct_size']])==t['struct_sha256']
 selected.append(dict(row,animation_pointer=hex(dw(v+12)),source_visual_review=asset['review'],source_texture=t))
ranges=[('dispatch_bounded_region',0x16b699,0x16bcc2),('banner_create',0x16cb70,0x16cbfe),('boss_prompt_function',0xa5fe0,0xa61fb),('boss_record_accessor',0xa5fc0,0xa5fdb),('rated_constructor',0x198290,0x1982ad),('life_decrement_function',0x198500,0x198846),('rated_update_function',0x198bf0,0x198eb8),('set_outcome',0x195b60,0x195d49),('outcome_elapsed',0x1961e0,0x196269),('terminal_predicate',0x1616c0,0x1616e0),('end_predicate',0x1616e0,0x1616e4),('boss_required_flag',0x1956f0,0x1956f4),('lives_flag',0x195700,0x195704),('boss_wins_flag',0x195710,0x195714),('door_predicate',0x199180,0x1991a7),('true_predicate',0x41730,0x41733),('false_predicate',0x446c0,0x446c3),('sudden_type',0x71360,0x71366),('sudden_constructor_region',0x161da6,0x161dd1)]
evidence={n:dis(a,z) for n,a,z in ranges}
call_candidates=[]
for s in ss:
 if not s[0]&4:continue
 for p in range(s[3],s[3]+s[4]-5):
  if b[p]==232 and va(p)+5+struct.unpack_from('<i',b,p+1)[0]==0x16cb70:call_candidates.append(reg(va(p),5))
slots=[0xa4,0xb4,0xdc,0xec,0xf0,0xf4,0xf8,0xfc,0x108,0x10c]
vt=[dict(evidence=reg(v,0x118),slots={hex(t):hex(dw(v+t)) for t in slots}) for v in [0x2dbd60,0x2e68a0]]
data=dict(schema=1,scope='Source-only outcome context. No runtime, actor identity or named-level inference.',inputs=inputs,selected_banners=selected,evidence=evidence,vtables=vt,switch_bytes=reg(0x16bcc4,44),state_dispatch={str(n):hex(dw(0x16bcc4+b[off(0x16bcd0)+n-4]*4)) for n in range(4,33)},constants=[dict(evidence=reg(v,4),float_value=struct.unpack_from('<f',b,off(v))[0]) for v in [0x30ab04,0x30a9c0]],raw_relative_call_candidates=call_candidates)
encoded=(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
if '--verify' in sys.argv:assert (O/'evidence.json').read_bytes()==encoded;print('PASS: exact original bytes, source hashes, 12 banner events, texture identities and bounded disassembly reproduced')
else:
 with (O/'evidence.json').open('xb') as f:f.write(encoded)
 print('Created evidence.json',sha(encoded))

