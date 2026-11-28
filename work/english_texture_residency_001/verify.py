import sys
sys.dont_write_bytecode=True
from probe import *
sys.path.insert(0,str(R/'work/integrated_image_independent_verify_007'))
import verify as v
pin=json.loads((R/'work/movie_grade_native_plan_001/current008_and_consumer.json').read_text('utf8'))['current_ISO']
iso=R/pin['path'];files,_=v.filesystem(iso)
def extent(name):
 e=files[name]
 with iso.open('rb') as f:f.seek(e['sector']*2048);return f.read(e['size'])
x=extent('default.xbe');jam=extent('global_en.group')
assert H(x)==pin['xbe_sha256'] and H(jam)==pin['group_sha256']
assert H((R/'work/integrated_image_independent_verify_008/FINAL_REPORT.md').read_bytes())==pin['independent_report_sha256']
ranges=[('locale_selection',0x174ac0,0x174b88),('global_queue',0x14880f,0x148834),('global_release',0x148840,0x14887a),('group_expand',0x1944f0,0x1945f9),('thread_launch',0x174fb0,0x175015),('completion_pump',0x175020,0x1750e6),('convert_ready_records',0x1750f0,0x17525c),('archive_worker',0x175260,0x1759d0),('open_source_cache',0x1759d0,0x175a63),('read_copy_loop',0x175a70,0x175c59),('select_source_cache',0x175c60,0x175d8c),('convert_types',0x1947a0,0x194913),('release_expand',0x194600,0x194694),('release_group',0x1946a0,0x19479c),('release_types',0x194930,0x1949f7),('txd_read',0x1f54b0,0x1f5679),('dict_create',0x1efdd0,0x1efe55),('dict_foreach_texture',0x1efe60,0x1efea6),('dict_foreach',0x1efeb0,0x1efef2),('texture_insert',0x1f0060,0x1f009a),('texture_name_find',0x1f00a0,0x1f00de),('name_compare',0x1efd20,0x1efd69),('current_dict_set',0x1f00e0,0x1f00f1),('dict_destroy',0x1f0940,0x1f09a5),('shared_lookup',0x19e7f0,0x19e87e),('dict_size',0x19e880,0x19e8b5),('hud_inline_lookup',0x16c700,0x16c7ec),('stream_open',0x1f4b80,0x1f4bd2)]
evs=[]
for label,a,z in ranges:
 q=off(a);raw=b[q:q+z-a];assert raw==x[q:q+len(raw)],label
 ins=list(md.disasm(raw,a));assert sum(i.size for i in ins)==len(raw),label
 evs.append(dict(label=label,va=hex(a),end=hex(z),file_offset=q,size=len(raw),sha256=H(raw),raw_hex=raw.hex(),same_current008=True,instructions=[dict(va=hex(i.address),bytes=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
data=[]
for label,a,n in [('formats',0x2dcac4,112),('format_table',0x34f924,24),('locale_strings',0x2e4808,64),('locale_jump_table',0x174db8,16),('convert_jump_table',0x194914,28),('release_jump_table',0x1949f8,28),('global_string',0x2ebe70,7),('banner_table',0x2d8030,27*16)]:
 q=off(a);raw=b[q:q+n];assert raw==x[q:q+n]
 data.append(dict(label=label,va=hex(a),file_offset=q,size=n,sha256=H(raw),raw_hex=raw.hex(),same_current008=True))
def member_records(j):
 count=struct.unpack_from('<I',j,544)[0];rows=[]
 for k in range(count):
  p=556+28*k;row=struct.unpack_from('<7I',j,p);a=p+row[1];name=j[a:j.index(0,a)].decode('ascii')
  rows.append(dict(index=k,name=name,header_offset=p,raw_hex=j[p:p+28].hex(),sector=row[2],offset=row[2]*2048,size=row[3],type=struct.unpack_from('<h',j,p+20)[0],refcount=struct.unpack_from('<h',j,p+22)[0]))
 return rows
source=(R/'extracted/disc/global_en.group').read_bytes();members=member_records(jam);m=next(t for t in members if t['name']=='global_en.txd');sm=next(t for t in member_records(source) if t['name']=='global_en.txd')
assert m['type']==sm['type']==4
payload=jam[m['offset']:m['offset']+m['size']];assert H(payload)==pin['txd_sha256']
out=dict(schema=1,profile='Xbox IA-32 little-endian; bounded Capstone x86/32 disassembly, not complete CFG/reference proof',capstone=capstone.__version__,original_xbe=dict(path='extracted/disc/default.xbe',sha256=H(b),bytes=len(b),sections=ss),current008=dict(inherited_iso_sha256=pin['sha256_inherited_independent'],whole_iso_rehashed=False,iso_path=pin['path'],xbe_entry=files['default.xbe'],xbe_sha256=H(x),group_entry=files['global_en.group'],group_sha256=H(jam),member=m,txd_sha256=H(payload)),source_group=dict(sha256=H(source),member=sm),code=evs,data=data,limits=['Indirect native decoder slot 0x393730 target/initialization unresolved.','OS/file/caching calls and runtime success/order not proven.','Raw ranges are bounded evidence; no all-caller or complete lifetime proof.'])
p=O/'evidence.json'
if p.exists():assert json.loads(p.read_text('utf8'))==json.loads(json.dumps(out))
else:
 with p.open('x',encoding='utf8') as f:json.dump(out,f,indent=2)
print(json.dumps(dict(code_slices=len(evs),data_slices=len(data),member=m,verified_current_xbe=H(x),evidence_sha256=H(p.read_bytes())),indent=2))

