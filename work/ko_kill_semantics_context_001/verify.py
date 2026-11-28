import sys,json,hashlib,struct
from pathlib import Path
import capstone
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent; R=D.parent.parent
X=R/'extracted/disc/default.xbe'
SHA='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
RANGES={
'action_producer_complete':(0x1af750,0x1af9a6),
'indirect_credit_event_state_dispatch_complete':(0x1aa850,0x1aa9d4),
'action_aggregator_complete':(0x19d240,0x19d2cb),
'action_event_adapters_complete':(0x19d600,0x19d717),
'score_object_constructor_complete':(0x19c4b0,0x19c513),
'pending_event_timer_consumer_complete':(0x19c880,0x19c9d0),
'action_score_complete':(0x19c9d0,0x19ce9e),
'defeat_score_complete':(0x19ced0,0x19d234),
'defeat_aggregator_complete':(0x19d2d0,0x19d354),
'defeat_credit_complete':(0x19d360,0x19d4d6),
'feedback_branch_correction_complete':(0x198850,0x198acf),
}
PRIORS={
'hud_graphics_consumer_context_001/context.json':'60cab62dd25de77e8d2f27e7bda6cb1125560c6d2ae778f45a169a8681b8bbe4',
'hud_graphics_consumer_context_addendum_001/evidence.json':'8f3dc89ce476d01b201c568b03e746e5b4026af761ea550243dbb7d1f7e0737d',
'hud_graphics_consumer_context_addendum_002/evidence.json':'978feb243cf43d1a77f2e9465f75b7067da6589bd948135997f04e19eb9786fb'}
def make():
 b=X.read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
 u=lambda p:struct.unpack_from('<I',b,p)[0]
 ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
 def off(v):
  for s in ss:
   if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
  raise ValueError(hex(v))
 md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
 out={'source':str(X.relative_to(R)),'sha256':SHA,'prior_evidence':PRIORS,'code':[],'data':[]}
 for p,h in PRIORS.items():assert hashlib.sha256((R/'work'/p).read_bytes()).hexdigest()==h
 for n,(a,z) in RANGES.items():
  raw=b[off(a):off(z)]; ins=list(md.disasm(raw,a));assert sum(i.size for i in ins)==len(raw),n
  out['code'].append({'name':n,'start':hex(a),'end_exclusive':hex(z),'file_offset':off(a),'bytes':raw.hex(),'instructions':[{'va':hex(i.address),'bytes':i.bytes.hex(),'mnemonic':i.mnemonic,'operands':i.op_str} for i in ins]})
 for a,z,n in [(0x2dc2d8,0x2dc368,'score_vtable_through_update'),(0x1aa9d4,0x1aaa04,'event_type_state_dispatch'),(0x30a988,0x30a98c,'action_window'),(0x30aa88,0x30aa8c,'defeat_window')]:
  raw=b[off(a):off(z)];out['data'].append({'name':n,'va':hex(a),'file_offset':off(a),'bytes':raw.hex()})
 for a in [0x2dc4a4,0x2dc4b0,0x2dc4b8,0x2dc4c0,0x2dc4c8,0x2dc49c]:
  p=off(a);raw=b[p:b.index(0,p)+1];out['data'].append({'va':hex(a),'file_offset':p,'bytes':raw.hex(),'text':raw[:-1].decode('ascii')})
 return (json.dumps(out,ensure_ascii=False,indent=2)+'\n').encode()
if __name__=='__main__':
 raw=make();f=D/'evidence.json'
 if '--freeze' in sys.argv:
  assert not f.exists();f.write_bytes(raw);print(hashlib.sha256(raw).hexdigest())
 else:
  assert f.read_bytes()==raw
  assert hashlib.sha256(raw).hexdigest()==(D/'evidence.sha256').read_text().strip()
  print('PASS: original XBE, three prior evidence identities, 11 gap-free code units, data and exact frozen regeneration. Read-only verification.')
