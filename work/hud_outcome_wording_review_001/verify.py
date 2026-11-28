"""Read-only source-bound integrity and reviewed-scope checker; never a semantic approval engine."""
from pathlib import Path
import json,hashlib,struct,subprocess,sys,copy
from PIL import Image
O=Path(__file__).resolve().parent;R=O.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
A='workspace/text/translation/hud_outcome_wording_authored_001.json'
E='work/hud_outcome_context_001/evidence.json'
a=json.loads((R/A).read_text('utf-8-sig')); e=json.loads((R/E).read_text())
assert sha((R/A).read_bytes())=='f3a280394252e79fb973a412149e7f7440996812edc83af80d8d094a40c34320'
assert sha((R/E).read_bytes())=='8963a339e840e036502f838dd1414a1a371217e2a8ded816f896bb11f65a644b'
for i in a['inputs']:assert sha((R/i['path']).read_bytes())==i['sha256']
for path,v in e['inputs'].items():assert sha((R/path).read_bytes())==v['sha256']
subprocess.run([sys.executable,'-B',str(R/'work/hud_outcome_context_001/verify.py'),'--verify'],check=True,cwd=R)
b=(R/'extracted/disc/default.xbe').read_bytes();t=(R/'extracted/jam/global_en/global_en.txd').read_bytes()
expected=json.loads((O/'reviewed_baseline.json').read_text('utf-8'))
def check(candidate):
 errors=[]
 if candidate!=expected:errors.append('reviewed baseline changed: independent review must be renewed')
 rows=candidate.get('entries',[])
 if len(rows)!=11 or len({x['id'] for x in rows})!=11:errors.append('unit identity/count')
 events=[s['enum'] for x in rows for s in x['selection_records']]
 if sorted(events)!=list(range(5,15))+[20,21]:errors.append('event identity/count including shared PASS')
 for x in rows:
  canonical=[s for s in e['selected_banners'] if s['texture']==x['texture_name']]
  if x['selection_records']!=canonical:errors.append('source selection record mismatch')
  if x['human_approval'] or x['selected_for_build'] or x['distribution_eligible']:errors.append('unsupported promotion')
 return errors
assert not check(a)
for x in a['entries']:
 z=x['texture'];native=t[z['struct_offset']:z['struct_offset']+z['struct_size']]
 assert sha(native)==z['struct_sha256'];assert sha(native[92:])==z['pixel_sha256'];assert len(native[92:])==z['pixel_size']
 assert sha((R/x['source_png']).read_bytes())==x['source_png_sha256']
 im=Image.open(R/x['source_png']).convert('RGBA');assert im.size==(z['width'],z['height']);assert sha(im.tobytes())==z['rgba_sha256']
 for s in x['selection_records']:
  q=s['evidence'];assert b[q['file_offset']:q['file_offset']+q['size']]==bytes.fromhex(q['raw_hex'])
  assert struct.unpack_from('<I',bytes.fromhex(q['raw_hex']),12)[0]==int(s['animation_pointer'],16)
# This model is a bounded transcription of verified dispatch, not execution/emulation.
def outcome(S,M,rated=True,door=False,lives=False,boss_required=False,boss_wins=False,grade=3,end=False):
 if S not in (4,16,8,32):return []
 if S in (4,16):
  if rated and M!=3:
   if M==2:return [11]
   return ([10] if door else [])+[6 if lives else 7 if boss_required else 8 if boss_wins else 9]
  if M==2:return [11]
  if M in (0,3):return [4]
  return [14 if end else 11 if M==4 else 3]
 if rated and M!=3:
  if M==2:return [13]
  return [12 if grade>=3 else 10 if door else 9]
 
 if M==2:return [13]
 raise ValueError('Non-rated success mode outside modeled domain')
boundaries=[('door plus lives',dict(S=4,M=1,door=True,lives=True),[10,6]),('reason priority',dict(S=16,M=1,lives=True,boss_required=True,boss_wins=True),[6]),('boss obligation priority',dict(S=4,M=1,boss_required=True,boss_wins=True),[7]),('boss wins',dict(S=4,M=1,boss_wins=True),[8]),('success rating failure',dict(S=8,M=1,grade=2),[9]),('success door failure',dict(S=32,M=1,grade=0,door=True),[10]),('grade boundary',dict(S=8,M=1,grade=3,door=True),[12]),('second PASS',dict(S=8,M=2),[13]),('neutral END failure route',dict(S=4,M=4,rated=False,end=True),[14]),('END predicate absent',dict(S=4,M=4,rated=False,end=False),[11]),('nonterminal',dict(S=7,M=1),[])]
for name,kwargs,want in boundaries:assert outcome(**kwargs)==want,name
# Predicate/latch boundary: boss defeat notice can coexist with a qualification failure.
def defeated_notice(flag,terminal,latch):return bool(flag and terminal and not latch)
assert defeated_notice(True,True,False) and outcome(8,1,grade=2)==[9]
assert not defeated_notice(True,True,True)
assert not defeated_notice(True,False,False)
# The frozen decoded code must retain the exact critical branch operations.
ii={i['va']:(i['mnemonic'],i['operands']) for i in e['evidence']['dispatch_bounded_region']['instructions']}
for va,expected_op in {'0x16b90a':('call','dword ptr [edx + 0xfc]'),'0x16b92b':('call','dword ptr [eax + 0xf4]'),'0x16b944':('call','dword ptr [edx + 0xf0]'),'0x16b962':('call','dword ptr [eax + 0xf8]'),'0x16bac7':('cmp','eax, 3'),'0x16baca':('jl','0x16bad3'),'0x16ba27':('mov','eax, 0xe')}.items():assert ii[va]==expected_op

mutations=[]
def mutate(name,index,field,value):
 c=copy.deepcopy(a);c['entries'][index][field]=value;errors=check(c);assert errors,name;mutations.append({'case':name,'detected':True,'reason':errors})
mutate('shared PASS event loss',7,'selection_records',a['entries'][7]['selection_records'][:1])
for name,index,value in [('failure polarity',6,'통과'),('boss winner reversal',3,'실패 - 플레이어 승리'),('requirement changed to completed notice',9,a['entries'][10]['draft_text']),('unmet notice loses failure',2,a['entries'][9]['draft_text']),('completed notice changed to requirement',10,a['entries'][9]['draft_text']),('invented level identity',9,'타이타닉 보스를 물리쳐야 통과!!'),('invented full-game victory',8,'게임 완전 클리어!'),('invented fixed star count',4,'실패 - 별 3개를 받아라'),('rating changed to pickup',4,'실패 - 별을 주워라'),('invented sudden death mechanic',0,'한 대 맞으면 죽는다')]:mutate(name,index,'draft_text',value)
mutate('unsupported approval promotion',0,'human_approval',True)
print(json.dumps({'result':'PASS','units':11,'events':12,'native_structs_and_pixel_payloads':11,'individual_png_hashes_and_rgba':11,'boundary_cases':len(boundaries),'mutation_cases':mutations,'semantic_approval':False,'runtime':'NOT_RUN','rendering':'NOT_TESTED'},ensure_ascii=False,indent=2))
