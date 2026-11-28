"""Source-only reproducible predicate evidence. Default and --check are read-only."""
from pathlib import Path
import argparse,struct,json,hashlib,itertools
import capstone
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).parent/'consumer_evidence_v002.json'
XBE='extracted/disc/default.xbe'
PIN='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
RANGES=[('actor_exact_parser',0x138d70,0x138e8f),('actor_state_to_named_template',0x165ec0,0x165f85),('star_result_call',0x165ac0,0x165c0e),('star_count',0x1957c0,0x195843),('story_grant_dispatch',0x15fbe0,0x1602d9),('miniseries_result',0x1663d0,0x166494),('miniseries_failure_predicate',0x1664a0,0x166537),('episode_flag_setter',0x161010,0x161272),('three_episodes_predicate',0x1612a0,0x161461),('bio_grant_dispatch',0x160340,0x16042b),('grant_locked_check',0x15f260,0x15f288),('screen_enqueue',0x15f190,0x15f1e7),('reward_enqueue',0x15f1f0,0x15f253),('reward_consume_clear_save',0x1452f0,0x14534a),('lock_option_snapshot',0x149c2f,0x149cc9),('save_restore_fields',0x19eb06,0x19eb50),('save_serialize_write',0x19ebe0,0x19ec8f),('write_count_checks',0x19ef60,0x19f010)]
ACTORS=['LAM','NINJA','CHOP','SPANKY','LUCY','CHIKI','CAPTAIN','XUITAN','ANG_WU']
def sha(b):return hashlib.sha256(b).hexdigest()
def build():
 b=(ROOT/XBE).read_bytes();assert sha(b)==PIN
 u=lambda o:struct.unpack_from('<I',b,o)[0]
 ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+n*56) for n in range(u(0x11c))]
 def off(v,n=1):
  s=[s for s in ss if s[1]<=v and v+n<=s[1]+s[4]];assert len(s)==1
  return s[0][3]+v-s[0][1]
 def raw(v,n):return b[off(v,n):off(v,n)+n]
 def dw(v):return struct.unpack('<I',raw(v,4))[0]
 def cs(v):
  o=off(v);z=b.index(0,o);return b[o:z].decode('ascii')
 def data(v,n):return dict(va=hex(v),file_offset=off(v,n),raw_hex=raw(v,n).hex())
 anchors={0x1405c4:'8b148dbc003600',0x145fc6:'8b048538e23500',0x165bde:'83fb03',0x160159:'83fd05',0x160162:'be62000000',0x16020c:'be61000000',0x160084:'be60000000',0x145340:'c644012800',0x15f268:'8a4c3028',0x161263:'c60601'}
 for v,h in anchors.items():assert raw(v,len(bytes.fromhex(h))).hex()==h,(hex(v),h)
 md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
 evidence=[]
 for name,a,z in RANGES:
  ins=list(md.disasm(raw(a,z-a),a));assert sum(i.size for i in ins)==z-a,(name,hex(ins[-1].address+ins[-1].size),hex(z))
  evidence.append(dict(name=name,**data(a,z-a),instructions=[dict(va=hex(i.address),raw_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
 tables=[]
 for label,v,n in [('grant_level_dispatch',0x1602dc,13),('payoff_actor_dispatch',0x160310,9),('bio_actor_dispatch',0x16042c,9),('miniseries_actor_template',0x166010,9)]:
  tables.append(dict(name=label,**data(v,n*4),targets=[hex(dw(v+4*j)) for j in range(n)]))
 assert dw(0x1602dc+5*4)==0x16006c and dw(0x1602dc+6*4)==0x160147
 actor=[]
 for i,name in enumerate(ACTORS):
  a=dw(0x166010+4*i);template=cs(dw(a+3));outro=cs(dw(0x3600bc+4*i))
  bio=cs(dw(0x35e238+20*(30+i)));payoff=cs(dw(0x35e238+20*(39+i)))
  assert bio.startswith('LOCK_BIO_') and payoff.startswith('LOCK_PAYOFF_')
  actor.append(dict(index=i,actor=name,template=template,template_branch=data(a,7),outro=outro,bio_success=bio,payoff_success=payoff))
 levels=[]
 for level in [5,6]:
  for scene in range(3):
   v=0x35fd90+4*(3*level+scene);levels.append(dict(level=level,scene=scene,instruction_key=cs(dw(v)),pointer=data(v,4)))
 assert levels[2]['instruction_key']=='IDS_INSTRUCT_LEVEL_SCIFI_DS'
 assert levels[3]['instruction_key']=='IDS_INSTRUCT_LEVEL_WAREHOUSE_MF'
 assert levels[5]['instruction_key']=='IDS_INSTRUCT_LEVEL_WAREHOUSE_DS'
 # Bounded predicate model of the inspected branches, not executing the game.
 def relevant_rewards(level,scene,stars,actor):
  if stars<3:return []
  if level==5 and scene==2:return [96]
  if level==6 and scene==0:return [97] if stars>=4 else []
  if level==6 and scene==2 and stars==5:return [98,39+actor]
  return []
 cases=[]
 for level,scene in [(5,2),(6,0),(6,2)]:
  for stars in range(6):
   for a in range(9):
    r=relevant_rewards(level,scene,stars,a)
    cases.append(dict(level=level,scene=scene,stars=stars,actor=a,reward_indices=r))
 assert len(cases)==162
 assert all(relevant_rewards(6,2,4,a)==[] and relevant_rewards(6,2,5,a)==[98,39+a] for a in range(9))
 assert relevant_rewards(6,0,3,0)==[] and relevant_rewards(6,0,4,0)==[97]
 assert relevant_rewards(5,2,2,0)==[] and relevant_rewards(5,2,3,0)==[96]
 bio_cases=[]
 for actor_index in range(9):
  for flags in itertools.product([0,1],repeat=3):
   for episode in range(3):
    changed=flags[episode]==0;after=list(flags);after[episode]=1
    grant=(changed and all(after));bio_cases.append(dict(actor=actor_index,before=flags,episode=episode,after=after,bio_candidate=30+actor_index if grant else None))
 assert len(bio_cases)==216 and sum(r['bio_candidate'] is not None for r in bio_cases)==27
 for i in range(9):
  assert dw(0x2eb948+0x20)==0x1664a0
 inputs={XBE:PIN,'work/epilogue_reward_context_001/consumer_trace/consumer_evidence.json':'d60711556e396530fb6174f8ba0473775f90774bbd90bb6263e5c3da644b4864'}
 for p,h in inputs.items():assert sha((ROOT/p).read_bytes())==h
 return dict(schema_version=2,source_hashes=inputs,runtime_verified=False,evidence=evidence,byte_anchors={hex(v):h for v,h in anchors.items()},tables=tables,actor_mapping=actor,level_scene_mapping=levels,grant_truth_cases=cases,miniseries_flag_truth_cases=bio_cases,save_target=cs(0x2dbd48),save_limit='T: GameOptions serialization and restore proven. User save-slot/device commit, successful IO and restart persistence not established.',vtable=data(0x2eb948,40))
def encoded(x):return (json.dumps(x,indent=2)+'\n').encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args();r=encoded(build())
 if a.write:
  with OUT.open('xb') as f:f.write(r)
 if a.check:assert OUT.read_bytes()==r
 print(json.dumps(dict(status='PASS',code_ranges=len(RANGES),reward_cases=162,bio_cases=216,sha256=sha(r))))
if __name__=='__main__':main()
