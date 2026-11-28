"""Additive training and category supplement. Default/check read-only; write create-only."""
import argparse,json,hashlib,itertools
from pathlib import Path
import generate as g
OUT=Path(__file__).parent/'training_supplement.json'
RANGES=[('symbolic_mode_parser',0x1636f9,0x1638bf),('TRAINING_FROM_CHALLENGE_and_STORY_TRY_AGAIN',0x14af87,0x14b038),('copy_challenge_training_flag',0x162290,0x162349),('copy_retry_training_flag',0x162350,0x16241e),('training_rule_selector',0x166730,0x166895),('training_rule_factory_thunk',0x1668e0,0x1668e5),('rule_factory',0x161c80,0x162050),('combo_rule_ctor',0x161ae0,0x161afa),('fast_counter_ctor',0x1617d0,0x161800),('taunt_ctor',0x1619b0,0x1619f0),('combo_success',0x161930,0x161942),('fast_counter_success',0x1617b0,0x1617c2),('taunt_success',0x1619f0,0x1619f4),('base_rule_sets_active_global',0x195750,0x1957a6),('training_result_caller',0x167470,0x167648),('training_intro_result_getters',0x167650,0x167692)]
def build():
 ev=[]
 for name,a,z in RANGES:
  ins=list(g.MD.disasm(g.raw(a,z-a),a));assert sum(i.size for i in ins)==z-a,(name,hex(ins[-1].address+ins[-1].size))
  ev.append(dict(name=name,**g.dat(a,z-a),instructions=[dict(va=hex(i.address),raw_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
 assert g.cs(0x2ebac4)=='TRAINING_FROM_CHALLENGE';assert g.cs(0x2ebab4)=='STORY_TRY_AGAIN'
 assert g.raw(0x162341,7).hex()=='c6805402000001' and g.raw(0x162416,7).hex()=='c6805402000001'
 assert g.raw(0x16748a,6).hex()=='ff92cc000000'
 modes=[(1,'WOODEN_COMBO1',0x163733,10,0x161ae0,0x2e5b28,0x161930,2,0x84),(2,'TAUNT',0x16385c,20,0x1619b0,0x2e69b8,0x1619f0,3,0x87),(7,'FAST_COUNTER',0x1637ab,14,0x1617d0,0x2e5498,0x1617b0,22,0x86),(10,'WOODEN_COMBO2',0x163751,10,0x161ae0,0x2e5b28,0x161930,5,0x85)]
 rows=[];tests=[]
 for mode,name,anchor,rule,ctor,vt,success,reward,status in modes:
  assert g.raw(anchor,7)==bytes.fromhex('c74500')+mode.to_bytes(4,'little')
  label=('TRAINING_MODE_'+name).encode()+b'\0';assert label in g.B
  branch=g.dw(0x166898+4*mode);assert g.raw(branch,7)==bytes.fromhex('c74624')+rule.to_bytes(4,'little')
  assert g.dw(vt+0xcc)==success
  assert g.raw(ctor,5)[0]==0x56
  rows.append(dict(mode=mode,label=label[:-1].decode(),parser_store=g.dat(anchor,7),setup_branch=g.dat(branch,23),rule_index=rule,rule_factory_branch=hex(g.dw(0x162050+4*rule)),constructor=hex(ctor),vtable_slot=g.dat(vt+0xcc,4),success_function=hex(success),success_predicate={1:'signed rules+0x38 >= rules+0x34',10:'signed rules+0x38 >= rules+0x34',7:'signed rules+0x40 >= rules+0x3c',2:'rules byte+0x48 !=0'}[mode],reward=reward,required_training_unlocked_status=hex(status),condition='Training from Ninja Challenge (state+0x254 nonzero), success virtual predicate OR state+0x255 bypass, and relevant training lock already clear. Target reward queued only if still locked.'))
  for challenge,ready,virtual_success,bypass,target_locked in itertools.product([0,1],repeat=5):
   m=g.Model();m.write(0x38d6dc,0,4);m.r.update(eax=g.MAN,ecx=mode,edx=challenge);m.write(g.MAN+status,0 if ready else 1,1);m.write(g.MAN+0x28+reward,target_locked,1)
   if virtual_success or bypass:m.run(0x15f8f0)
   candidate=any(e['type']=='grant_candidate' and e['reward']==reward for e in m.events)
   assert candidate==bool(challenge and ready and (virtual_success or bypass))
   tests.append(dict(mode=mode,challenge=challenge,training_already_unlocked=ready,virtual_success=virtual_success,bypass=bypass,target_locked=target_locked,grant_call=candidate,queue_eligible=bool(candidate and target_locked)))
 # Index1 has direct clears at episode branches, including before final whole-series grants.
 finals=g.nc(6,2,5,0).events
 assert next(i for i,e in enumerate(finals) if e['reward']==1)<next(i for i,e in enumerate(finals) if e['reward']==66)
 assert not any(e['reward']==1 and e['type']=='grant_candidate' for l,s,r,a in itertools.product(range(13),range(3),range(6),range(9)) for e in g.nc(l,s,r,a).events)
 return dict(schema=1,source_xbe_sha256=g.PIN,evidence=ev,training_mappings=rows,truth_cases=tests,strings=[dict(value=g.cs(v),**g.dat(v,len(g.cs(v))+1)) for v in [0x2ebac4,0x2ebab4,0x2e6c98,0x2e6b40,0x2ec214,0x2ec1fc]],tables=[dict(name='training_mode_setup',**g.dat(0x166898,60)),dict(name='rule_factory',**g.dat(0x162050,100))],category_notification_gap=dict(reward=1,key='LOCK_GAME_VARIETY_S',ordinary_path='Direct clear manager+0x29 alongside any episode grant; final NC also clears before Candi/Captain whole series.',presentation='No individual grant call in enumerated NC dispatcher routes; bounded presentation gap, not global proof of unreachability.'),qualification='Supersedes earlier unknown +0x254 and unknown virtual-success-function identity. Numeric exact conditions now established. Counter/flag writers and state+0x255 bypass provenance not exhaustively traced, so do not expand into invented action counts or star requirements. Literal Go Play notification meaning is not blocked by these remaining gameplay-detail limits.',runtime_verified=False)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args();r=build();bb=(json.dumps(r,indent=2)+'\n').encode()
 if a.write:
  with OUT.open('xb') as f:f.write(bb)
 if a.check:assert OUT.read_bytes()==bb
 print(json.dumps(dict(status='PASS',sha256=hashlib.sha256(bb).hexdigest(),training_cases=len(r['truth_cases']))))
if __name__=='__main__':main()

