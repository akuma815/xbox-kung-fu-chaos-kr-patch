from trace import *
import re
RANGES={
'feedback_constructor':(0x131000,0x1310ea),'feedback_selector':(0x131170,0x1311f7),
'credit_reset_and_source_store':(0x4ea40,0x4ea81),
'electrocution_enter':(0x1b29f0,0x1b2ad9),'spin_dead_enter':(0x1b2f30,0x1b303a),'falling_enter':(0x1b3060,0x1b314c),'effect_enter_3610':(0x1b3610,0x1b3755),'implode_enter':(0x1b37c0,0x1b38a5),'effect_enter_3a60':(0x1b3a60,0x1b3ae4),
'credited_death_event_select':(0x19d360,0x19d4d6),'event_aggregation':(0x19d2d0,0x19d354),
'electrocution_state_registration':(0x22ca20,0x22ca90),'electrocution_entry_adapter':(0x1bc420,0x1bc430),
}
def make():
 out={'source_sha256':hashlib.sha256(b).hexdigest(),'disassembly':[]}
 for n,(a,z) in RANGES.items():
  raw=b[off(a):off(z)];ii=list(md.disasm(raw,a));assert sum(i.size for i in ii)==len(raw),n
  out['disassembly'].append(dict(name=n,start=hex(a),end_exclusive=hex(z),offset=off(a),raw_hex=raw.hex(),instructions=[dict(va=hex(i.address),bytes=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ii]))
 out['reference_scans']={hex(v):[hex(x) if x else None for x in refs(v)] for v in [0xc08,0x7f1,0x131170,0x131195,0x1311c3,0x1311dd]}
 out['relative_edges_to_selector']=[]
 for p in range(len(b)-5):
  if b[p] in [0xe8,0xe9] and va(p) and va(p)+5+struct.unpack_from('<i',b,p+1)[0] in range(0x131170,0x1311f7):
   out['relative_edges_to_selector'].append(dict(va=hex(va(p)),opcode=hex(b[p]),target=hex(va(p)+5+struct.unpack_from('<i',b,p+1)[0]),bytes=b[p:p+5].hex()))
 out['direct_enum_pattern_candidates']=[]
 for m in re.finditer(rb'\xc7[\x40-\x47]\x0c[\x00\x01\x02\x04]\x00\x00\x00',b):
  p=m.start();v=va(p)
  if v and v<0x2b0000:out['direct_enum_pattern_candidates'].append(dict(va=hex(v),offset=p,bytes=m[0].hex()))
 out['animation_strings']=[dict(va=hex(a),text=cs(a),bytes=(cs(a).encode()+b'\0').hex()) for a in [0x2e2bc4,0x2e3f94,0x2e3f84,0x2e2764]]
 inf=R/'extracted/jam/global_en/strings.inf';ib=inf.read_bytes();out['inf_sha256']=hashlib.sha256(ib).hexdigest()
 keys=['IDS_INSTRUCT_COMBAT_WOODEN_FREE','IDS_INSTRUCT_COMBAT_WOODEN_TEAM','IDS_INSTRUCT_NC_FOREST_MF','IDS_INSTRUCT_NC_WAREHOUSE_MF','IDS_ACTION_SPECIAL','STAT_SIGNITURE_POINTS']
 out['supporting_source_rows']=[]
 for line in ib.decode('utf-16').splitlines():
  if any(line.startswith(k+' =') for k in keys):
   raw=line.encode('utf-16-le');out['supporting_source_rows'].append(dict(text=line,offset=ib.index(raw),bytes=raw.hex()))
 out['prior_packages']={}
 for folder,want in [('hud_graphics_consumer_context_001','60cab62dd25de77e8d2f27e7bda6cb1125560c6d2ae778f45a169a8681b8bbe4'),('hud_graphics_consumer_context_addendum_001','8f3dc89ce476d01b201c568b03e746e5b4026af761ea550243dbb7d1f7e0737d')]:
  name='context.json' if folder.endswith('context_001') else 'evidence.json';h=hashlib.sha256((R/'work'/folder/name).read_bytes()).hexdigest();assert h==want;out['prior_packages'][folder+'/'+name]=h
 return (json.dumps(out,ensure_ascii=False,indent=2)+'\n').encode()
if __name__=='__main__':
 raw=make()
 if '--verify' in sys.argv:assert (O/'evidence.json').read_bytes()==raw;print('PASS: exact regeneration and prior package integrity.')
 else:assert not (O/'evidence.json').exists();(O/'evidence.json').write_bytes(raw);print(hashlib.sha256(raw).hexdigest())
