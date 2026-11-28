from pathlib import Path
import json,re,hashlib,struct,sys
from explore import b,ss,off,md
W=Path(__file__).resolve().parent; R=W.parents[1]
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda p:json.loads((R/p).read_text('utf8'))
inv=J('work/remaining_text_population_001/disc_scope.json'); source=J('workspace/config/paths.local.json')['source_image']; current='build/poc_integrated_1010_010/KungFuChaos_Integrated1010_Loading_Locked_HUD57_Dev_010.iso'
blobs={};pins=[]
for p in ['objects.txt','global_common.group','default.xbe']:
 e=next(e for e in inv if e['path']==p); pair=[]
 for image in [source,current]:
  with (R/image).open('rb') as f:f.seek(e['offset']);raw=f.read(e['size'])
  assert len(raw)==e['size'];pair.append(raw)
  pins.append(dict(image=image,path=p,offset=e['offset'],size=e['size'],sha256=H(raw)))
 blobs[p]=pair
 if p!='default.xbe':assert pair[0]==pair[1]
assert blobs['default.xbe'][0]==b
assert H(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
assert H(blobs['default.xbe'][1])=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce'
group=blobs['global_common.group'][0];members=[]
assert group[:4]==b'JAM1'
for i in range(struct.unpack_from('<I',group,0x220)[0]):
 q=0x22c+28*i;v=struct.unpack_from('<7I',group,q);start=q+v[1];payload=struct.unpack_from('<I',group,4)[0];assert q+28<=start<payload;assert payload<=v[2]*2048<=len(group) and v[2]*2048+v[3]<=len(group);name=group[start:group.index(0,start,payload)].decode();raw=group[v[2]*2048:v[2]*2048+v[3]]
 members.append(dict(name=name,offset=v[2]*2048,size=v[3],sha256=H(raw)))
 if name in ['variety.txt','types.txt']:
  assert raw==(R/'extracted/jam/global_common'/name).read_bytes();blobs[name]=[raw,raw]
objects=blobs['objects.txt'][0];variety=blobs['variety.txt'][0]
objblocks={m[1].decode():m for m in re.finditer(rb'\w+\s+(\w+)\s*\{[^{}]*\}',objects)}
scripts={m[1].decode():m for m in re.finditer(rb'CVarietyScript\s+(\w+)\s*\{[^{}]*\}',variety)}
occ=[]
for name,m in scripts.items():
 for line in m[0].splitlines():
  if b'UseLongEnergyBar' in line:occ.append(dict(script=name,active=b'UseLongEnergyBar' in line.split(b'//')[0],line=line.decode(),block_offset=m.start(),block_sha256=H(m[0])))
prior=J('work/analysis/miniseries_context_001.json');routes=[]
for g in prior['functional_groups']:
 for k in ['character','level']:
  name=g['config_refs'][k]; old=next(x for x in prior['configuration_blocks'] if x['name']==name);assert objects[old['byte_offset']:old['byte_offset']+old['byte_size']]==bytes.fromhex(old['raw_hex'])
 a=int(g['menu_record']['va'],16);assert b[off(a):off(a)+60]==bytes.fromhex(g['menu_record']['raw_hex']);assert blobs['default.xbe'][1][off(a):off(a)+60]==b[off(a):off(a)+60]
 script=g['config_refs']['script'];active=[x for x in occ if x['script']==script and x['active']]
 routes.append(dict(id=g['group_id'],title=g['english']['title']['raw_value'],config=g['config_refs'],fields=g['config_fields'],menu_va=hex(a),has_explicit_true=bool(active),instruction=g['english']['instruction']['raw_value']))
assert len(routes)==27 and sum(x['has_explicit_true'] for x in routes)==3
ranges=[('rules_constructor',0xfbde0,0xfbe8c),('rules_property_bool',0xfc71a,0xfc79f),('script_name_property',0xf723b,0xf729b),('miniseries_constructor',0x149550,0x149591),('miniseries_selection',0x165ec0,0x166010),('script_load_guard',0x15dee0,0x15e006),('script_parser',0x114090,0x11415d),('script_assignment',0x114920,0x11498b),('bool_class',0x12b470,0x12b4cc),('bool_setter',0x10f140,0x10f1d2),('script_class',0x114d30,0x114d63)]
code=[]
for label,a,z in ranges:
 raw=b[off(a):off(z)];ins=list(md.disasm(raw,a));assert sum(i.size for i in ins)==len(raw),(label,hex(ins[-1].address));assert raw==blobs['default.xbe'][1][off(a):off(z)]
 code.append(dict(label=label,va=hex(a),end=hex(z),offset=off(a),raw_hex=raw.hex(),sha256=H(raw),same_current010=True,instructions=[f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in ins]))
data=[]
for a,n in [(0x2eb948,12),(0x2f33e8,24),(0x2f03f8,32),(0x2fe38c,5),(0x2f682c,17)]:
 raw=b[off(a):off(a)+n];assert raw==blobs['default.xbe'][1][off(a):off(a)+n];data.append(dict(va=hex(a),raw_hex=raw.hex(),sha256=H(raw)))
def spans(raw,pattern):
 return [dict(offset=m.start(),size=len(m[0]),sha256=H(m[0]),text=m[0].decode('cp1252')) for m in re.finditer(pattern,raw)]
result=dict(status='POSITIVE_STATIC_RETAIL_ROUTE_NONZERO; runtime NOT_RUN',pins=pins,sections=ss,prior_context_sha256=H((R/'work/analysis/miniseries_context_001.json').read_bytes()),global_common_members=members,scope=dict(configuration_files=2,configuration_file_names=['objects.txt','global_common.group:variety.txt'],script_blocks=len(scripts),miniseries_routes=len(routes),explicit_true_routes=3,complete_disc_or_all_mode_write_audit=False),flag_occurrences=occ,routes=routes,selected_object_blocks=[dict(name=n,offset=m.start(),sha256=H(m[0]),text=m[0].decode()) for n,m in objblocks.items() if n in {g[k] for x in routes if x['has_explicit_true'] for g in [x['config']] for k in ['character','level']} or b'UseLongEnergyBar' in m[0]],selected_scripts=[dict(name=n,offset=m.start(),sha256=H(m[0]),text=m[0].decode()) for n,m in scripts.items() if any(o['script']==n for o in occ)],code=code,data=data,types_bool=spans(blobs['types.txt'][0],rb'CBoolType[^\r\n]+'),limitations=['No runtime, no live cache read, no complete alias/write or event acquisition proof. Positive ordinary selected script applications disprove a zero-only assumption, not a whole-game exhaustive context list.','No complete proof of fourth WarehouseScriptNewOne reachability or disabled Titanic statement activation; no exclusion based merely on names/comments.','Current010 direct extents and bounded XBE ranges freshly verified. Whole current ISO hash inherited from integration, not recomputed.'])
out=json.dumps(result,ensure_ascii=False,indent=2)+'\n';dest=W/'evidence.json'
if '--verify' in sys.argv:assert dest.read_text('utf8')==out;print('Verified exact evidence')
else:dest.write_text(out,encoding='utf8');(W/'disassembly.txt').write_text('\n\n'.join(x['label']+'\n'+'\n'.join(x['instructions']) for x in code),encoding='utf8');print('Written',len(code),'code ranges; routes',len(routes),'nonzero',sum(x['has_explicit_true'] for x in routes))



