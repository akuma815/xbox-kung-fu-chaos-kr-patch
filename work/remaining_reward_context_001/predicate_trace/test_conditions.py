"""Independent hand-derived expectations and compact condition map. Default/check read-only."""
import argparse,json,hashlib
from pathlib import Path
import generate as g
OUT=Path(__file__).parent/'condition_summary.json'
def build():
 evpath=Path(__file__).parent/'predicate_evidence.json';bb=evpath.read_bytes();assert hashlib.sha256(bb).hexdigest()=='1f9eb4ecb1343a1b9e0553e768742bad09658dc38e6e541ce4f4cbb4ff0f82b6';ev=json.loads(bb)
 nc=lambda l,s,r,a:g.nc(l,s,r,a).events
 has=lambda events,k:any(e['reward']==k and (e['type'] in ['grant_candidate','enqueue'] or e.get('value')==0) for e in events)
 episode_routes={57:(0,0),58:(3,2),59:(0,2),60:(1,1),61:(5,1),62:(0,1),63:(5,0),64:(3,0),65:(4,2),66:(6,2),67:(6,2),68:(6,2),69:(2,0),70:(3,1),71:(5,2),72:(2,2),73:(1,0),74:(1,2),75:(6,2),76:(6,2),77:(6,2),78:(4,0),79:(2,1),80:(4,1)}
 records=ev['reward_records'];regs={r['reward_index']:r for r in ev['registrations']};episodes=[];test_count=0
 for k,(l,s) in episode_routes.items():
  for a in range(9):
   for r in range(6):assert has(nc(l,s,r,a),k)==(r==5);test_count+=1
  e=next(e for e in nc(l,s,5,0) if e['reward']==k)
  episodes.append(dict(reward=k,key=records[k]['subtitle'],lock_key=regs[k]['key'],actor=g.ACTORS[(k-57)//3],episode=(k-57)%3+1,trigger=dict(mode='Ninja Challenge',level=l,scene=s,rating=5,actor='any'),mechanism=e['type'],code_va=e['pc']))
 for k in range(81,84):episodes.append(dict(reward=k,key=records[k]['subtitle'],lock_key=regs[k]['key'],actor='ANG_WU',episode=k-80,trigger=dict(mode='miniseries completion',predicate='newly complete third episode of current actor; all BIO locks for actors 0..7 except current actor already clear'),mechanism='grant_candidate' if k==81 else 'direct_flag_write',code_va=hex({81:0x160420,82:0x160413,83:0x160416}[k])))
 outfits=[]
 for k,l,a in [(84,2,0),(85,1,1),(86,3,2),(88,5,4),(89,4,5),(91,0,7)]:
  for aa in range(9):
   for r in range(6):assert has(nc(l,0,r,aa),k)==(r>=3 and aa==a);test_count+=1
  outfits.append(dict(reward=k,key=records[k]['subtitle'],actor=g.ACTORS[a],trigger=dict(mode='Ninja Challenge',level=l,scene=0,rating_min=3,actor=a)))
 for k,a in [(87,3),(90,6)]:outfits.append(dict(reward=k,key=records[k]['subtitle'],actor=g.ACTORS[a],trigger=dict(mode='miniseries completion',actor=a,predicate='newly completed episode makes all three actor completion flags nonzero')))
 options=[]
 for k,l in [(24,0),(25,1),(26,2),(27,3),(28,5),(29,4)]:
  for a in range(9):
   for r in range(6):assert has(nc(l,0,r,a),k)==(r>=4);test_count+=1
  options.append(dict(reward=k,key=records[k]['subtitle'],trigger=dict(mode='Ninja Challenge',level=l,scene=0,rating_min=4,actor='any')))
 assert len(episodes)==27 and len(outfits)==8
 # Source-path tests: an episode grant does not require aggregate ratings to be five.
 assert has(nc(0,0,5,8),57) and not has(nc(0,0,5,8),8)
 # Primary whole-series queue is singular per actor; companions are direct writes.
 for a in range(9):
  events=nc(6,2,5,a)
  assert all(any(e['reward']==k and e['type']=='direct_flag_write' for e in events) for k in [67,68,76,77])
  assert not any(e['reward'] in [67,68,76,77] and e['type']=='grant_candidate' for e in events)
 return dict(source_xbe_sha256=g.PIN,evidence_sha256=hashlib.sha256(bb).hexdigest(),independent_boundary_assertions=test_count,episodes=episodes,outfits=outfits,combat_and_options=options,category_flags=[dict(reward=k,lock_key=regs[k]['key'],status_offset=regs[k]['status_offset']) for k in [1,*range(48,57),104,105]],blocked_units=[dict(rewards=[2,3,5,22],reason='Training-result mode+0x254 and success virtual-call identity unresolved. Exact numeric dispatcher routes recorded, but do not adopt a user-facing prerequisite yet.'),dict(rewards=[67,68,76,77,82,83],reason='State unlock proven; individual success-message normal-route presentation not proven and not queued by inspected grant routes.')],scope='Ordinary inspected reward paths. Not all alternative writers, cheats or live runtime behavior.')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args();r=build();bb=(json.dumps(r,indent=2)+'\n').encode()
 if a.write:
  with OUT.open('xb') as f:f.write(bb)
 if a.check:assert OUT.read_bytes()==bb
 print(json.dumps(dict(status='PASS',sha256=hashlib.sha256(bb).hexdigest(),independent_boundary_assertions=r['independent_boundary_assertions'],episodes=len(r['episodes']),outfits=len(r['outfits']))))
if __name__=='__main__':main()
