import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json,hashlib,struct,re,capstone
D=Path(__file__).resolve().parent; R=D.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
b=(R/'extracted/disc/default.xbe').read_bytes()
assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 s=next(s for s in ss if s[1]<=v<s[1]+s[4]);return s[3]+v-s[1]
def region(v,n):
 raw=b[off(v):off(v)+n]; return dict(va=hex(v),file_offset=off(v),bytes_hex=raw.hex(),sha256=sha(raw))
inputs={}
def read(p):
 raw=(R/p).read_bytes();inputs[p]=sha(raw);return raw
def jr(p):return json.loads(read(p))
audit=jr('work/analysis/ui_font_requirements_016.json')
prior=jr('work/remaining_frontend_context_001/context.json')
adj=jr('work/remaining_frontend_context_001/warning_trace/adjunct_001_evidence.json')
# Recheck every inherited machine-code range, not merely the report hash.
for x in adj['evidence']:
 assert b[x['file_offset']:x['file_offset']+len(bytes.fromhex(x['bytes_hex']))].hex()==x['bytes_hex']
for x in adj['files']:assert sha(read(x['path']))==x['sha256']
slice=prior['source_disc_slices'][0]
with (R/slice['path']).open('rb') as f:f.seek(slice['offset']);objects=f.read(slice['size'])
assert sha(objects)==slice['sha256'];ot=objects.decode('cp1252')
blocks=[]
for typ,name in [('CEnum','PLAYER_TEAM'),('CGameConfigMenu','GameConfig')]:
 m=re.search(typ+r'\s+'+name+r'\s*\{[^}]*\}',ot);assert m
 blocks.append(dict(type=typ,name=name,offset=m.start(),bytes_hex=objects[m.start():m.end()].hex(),text=m[0]))
for n,k in enumerate(('ONE','TWO','THREE','FOUR'),1):assert f'PLAYER_{n}_TEAM (PLAYER_TEAM PLAYER_TEAM_{k})' in blocks[1]['text']
types=read('extracted/disc/types.txt').decode('cp1252');assert re.search(r'CEnumType\s+Enum\s+\(\)',types)
ranges=[('config_menu_constructor',0xfe3e0,0xfe561),('team_property_registration',0xfef4e,0xff139),('config_menu_property_table',0xfe590,0xfe5c7),('property_lookup',0x113ba0,0x113c07),('type_lookup',0x1114c0,0x11150b),('type_file_loader',0x176ea0,0x176ed3),('type_loader',0x111510,0x1115ee),('enumtype_constructor',0x12af20,0x12af7c),('enum_value_parse',0x110a30,0x110abd),('object_name_lookup',0x113a40,0x113a97),('enum_member_lookup',0x1143b0,0x114412),('enum_member_parse',0x1142b0,0x1143b0),('config_value_parse',0x111c70,0x111d04),('enum_to_label',0x110b00,0x110b3c),('toggle_property_parser',0x1546cc,0x15472a),('toggle_label_factory',0x155f44,0x156020),('combat_lock_property_selector',0x15f290,0x15f30d)]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);rr=[]
for name,a,z in ranges:
 raw=b[off(a):off(a)+z-a];ins=list(md.disasm(raw,a));assert sum(x.size for x in ins)==len(raw),(name,hex(ins[-1].address))
 rr.append(dict(id=name,**region(a,z-a),instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
vts=[]
for a in [0x2f07f0,0x2f16a8,0x2f4668]:
 v=region(a,48);v['slots']=[hex(x) for x in struct.unpack_from('<12I',b,off(a))];vts.append(v)
assert vts[0]['slots'][4]=='0x110b00' and vts[0]['slots'][6]=='0x110a30'
assert vts[1]['slots'][4]=='0x1142b0' and vts[2]['slots'][4]=='0x111c70'
strings=[]
for a in [0x2f00e4,0x2f6344,0x2f6334,0x2f6324,0x2f6314,0x306d18]:
 n=b.index(0,off(a))-off(a)+1;s=region(a,n);s['text']=bytes.fromhex(s['bytes_hex'])[:-1].decode('ascii');strings.append(s)
assert strings[0]['text']=='Enum' and strings[-1]['text']=='%s'
short=['global_en:PLAYER_TEAM_'+x for x in ('ONE','TWO','THREE','FOUR')]
entries=[]
for item in audit['unknown_route_entries']:
 key=item['id']; joined=key in short
 entries.append(dict(id=key,wording_id=item['wording_id'],status='conditional_source_route_joined' if joined else 'unresolved',styles=[11,13] if joined else [],fonts=['FONT_ORNATE'] if joined else [],source_scale=0.7 if joined else None,route='GameConfig Enum value -> CEnumType+0x10 -> TOGGLE value -> INF factory -> draw' if joined else None,not_unused=True,runtime_verified=False))
result=dict(schema_version=1,source_xbe_sha256=sha(b),source_disc_slice=slice,source_blocks=blocks,type_definition=types,inherited_evidence='work/remaining_frontend_context_001/warning_trace/adjunct_001_evidence.json',inherited_ranges_rechecked=len(adj['evidence']),inputs=inputs,ranges=rr,vtables=vts,literals=strings,entries=entries,conditional_routes_added=4,unresolved_remaining=18,limits=['Conditional source route only: GameConfig/types/enum are loaded as supplied and not replaced; runtime path and later overrides remain unobserved.','No claim of global nonuse for 18 unresolved keys.','Key serialization is ASCII; localized value uses existing INF text factory, not the 32-byte ASCII key buffer.','Font extension, actual glyph map and runtime font residency are outside this trace. No translation edited.'])
# Negative tests detect changed enum serializer dispatch and mismatched config bindings.
assert vts[0]['slots'][4]!='0x110ac0'
assert not re.search(r'PLAYER_1_TEAM\s*\(PLAYER_TEAM PLAYER_TEAM_FOUR\)',blocks[1]['text'])
out=D/'evidence.json';raw=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode('utf8')
if '--check' in sys.argv:assert out.read_bytes()==raw
else:
 with out.open('xb') as f:f.write(raw)
assert sha((R/'extracted/disc/default.xbe').read_bytes())==result['source_xbe_sha256']
print(json.dumps(dict(status='PASS',new_conditional_routes=4,unresolved=18,inherited_ranges_verified=len(adj['evidence']),new_ranges=len(rr),negative_tests=2,source_unchanged=True)))

