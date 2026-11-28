"""Static source evidence only. Default verify is read-only; --write initializes new report."""
import json,struct,hashlib,sys
from pathlib import Path
import capstone
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
b=(R/'extracted/disc/default.xbe').read_bytes()
assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
 raise ValueError(hex(v))
def va(p):
 for s in ss:
  if s[3]<=p<s[3]+s[4]:return s[1]+p-s[3]
def region(a,z):
 raw=b[off(a):off(a)+z-a]
 return dict(start=hex(a),end_exclusive=hex(z),file_offset=off(a),length=len(raw),sha256=sha(raw),hex=raw.hex())
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def dis(n,a,z):
 r=region(a,z); ii=list(md.disasm(bytes.fromhex(r['hex']),a));assert sum(i.size for i in ii)==z-a,(n,hex(a),hex(z))
 r['name']=n;r['instructions']=[dict(va=hex(i.address),bytes=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ii];return r
prior_paths=['work/hud_graphics_consumer_context_001/context.json','work/hud_graphics_consumer_context_addendum_001/evidence.json','work/hud_graphics_consumer_context_addendum_002/evidence.json','work/ko_kill_semantics_context_001/evidence.json','workspace/text/reports/graphics_wording_worklist_007.json']
prior={p:sha((R/p).read_bytes()) for p in prior_paths}
c=json.loads((R/prior_paths[0]).read_text(encoding='utf8'))
names=['hud_good','hud_you_cool','hud_amazing','hud_so_boring','hud_donkey']
trans=['GOOD KILL!','YOU COOL!!','AMAZING KILL!!!','SO BORING!','DONKEY!']
txd=(R/'extracted/jam/global_en/global_en.txd').read_bytes(); assets=[]
for name,actual in zip(names,trans):
 a=next(x for x in c['assets'] if x['review']['name']==name); t=a['texture']; pn='work/graphics_text_population_002/'+t['png']; raw=txd[t['struct_offset']:t['struct_offset']+t['struct_size']];assert sha(raw)==t['struct_sha256']
 xn=a['xbe_name']; nraw=b[xn['file_offset']:xn['file_offset']+xn['size']]; assert sha(nraw)==xn['sha256']
 assets.append(dict(name=name,actual_pixels_transcription=actual,inherited_transcription=a['review']['transcription'],visual_review='Original decoded PNG viewed directly 2026-11-08; no GUI/emulator or image modifications.',png=pn,png_sha256=sha((R/pn).read_bytes()),texture=t,xbe_name=xn))
ranges=[('controller_base_constructor',0x195750,0x1957a6),('controller_derived_constructor',0x198290,0x1982ad),('designated_actor_setter',0x196180,0x19618a),('setup_first_actor_bounded',0x1658b0,0x16590a),('alternate_setup_first_actor_bounded',0x165a38,0x165a78),('selected_actor_reassignment_bounded',0x164b77,0x164bd7),('life_call_adapter',0xb0970,0xb0993),('life_handler_complete',0x198500,0x198846),('feedback_selector',0x131170,0x1311f7),('feedback_draw',0x131200,0x131344)]
# Direct-branch scan is byte-based and labeled a candidate inventory, not disassembly proof.
branches=[]
for s in ss:
 if not s[0]&4:continue
 for p in range(s[3],s[3]+s[4]-5):
  if b[p] in (0xe8,0xe9):
   a=va(p);target=a+5+struct.unpack_from('<i',b,p+1)[0]
   if 0x131170<=target<0x1311f7: branches.append(dict(va=hex(a),target=hex(target),bytes=b[p:p+5].hex(),kind='raw_E8_E9_candidate'))
data=dict(schema=1,source='extracted/disc/default.xbe',source_sha256=sha(b),runtime='NOT_RUN',translation_modified=False,prior_inputs_sha256=prior,txd_sha256=sha(txd),assets=assets,feedback_table=region(0x2d8320,0x2d8374),controller_vtable=region(0x2dbd60,0x2dbe78),code=[dis(*r) for r in ranges],direct_selector_candidates=branches,claims=dict(donkey_recipient='Controller-designated actor at +18; setter 196180 is slot AC of 2DBD60. Explicit setup chooses first list actor, and selected-actor reassignment exists. Universal equality with life-loss argument is NOT established.',donkey_trigger='Known life-handler branch: shared life count unsigned >=1 after applicable decrement, actor+158A false and controller+108 guard false. Enum5 duration1.0. Configured no-decrement path exists.',other_four_producers='UNRESOLVED. Existing producer search retained, no new trigger or gameplay threshold inferred.',speaker='On-screen HUD feedback only. No character or spoken-voice speaker established.',composition='Single shared feedback sprite with replaceable handles; not popup alphabet word assembly. Enum0/1/2 priority suppression is not a threshold scale.',punctuation_correction='hud_you_cool actual pixels have two exclamation marks; prior transcription has one. No prior catalog changed.'))
encoded=(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode('utf8'); path=O/'evidence.json'
if '--write' in sys.argv:
 assert not path.exists();path.write_bytes(encoded);(O/'evidence.sha256').write_text(sha(encoded)+'\n',encoding='ascii')
else:
 assert path.read_bytes()==encoded
 assert (O/'evidence.sha256').read_text().strip()==sha(encoded)
print('PASS',sha(encoded),'10 gap-free code ranges; five immutable texture identities; runtime NOT_RUN')
