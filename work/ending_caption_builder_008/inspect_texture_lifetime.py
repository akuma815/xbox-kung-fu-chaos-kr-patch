"""Bounded actual017 texture ownership evidence. No native calls; only008 output."""
from pathlib import Path
import sys,struct,json,hashlib,capstone
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2];W=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
b=(R/'extracted/disc/default.xbe').read_bytes();base=struct.unpack_from('<I',b,0x104)[0];n,t=struct.unpack_from('<II',b,0x11c);ss=[struct.unpack_from('<5I',b,t-base+i*56)[1:] for i in range(n)]
def off(v):return next(f+v-a for a,s,f,z in ss if a<=v<a+min(s,z))
sel=json.loads((R/'docs/development_selection_017.json').read_bytes())
with (R/sel['artifact']).open('rb') as f:f.seek(91541504);c=f.read(len(b))
assert H(c)=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce'
d=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);d.detail=True
ranges=[('group_dictionary_load',0x1947bc,0x194824),('raster_create',0x1f2b10,0x1f2b9a),('lookup_callback',0x19e7f0,0x19e818),('lookup_native_outputs',0x19e820,0x19e87e),('find_named_wrapper',0x1f00a0,0x1f00de),('dictionary_iterator',0x1efe60,0x1efea6),('loaded_dictionary_iterator',0x1efeb0,0x1efef2),('wrapper_constructor',0x1eff00,0x1eff51),('wrapper_release',0x1eff60,0x1eff7e),('wrapper_destroy',0x1efcb0,0x1efd12),('raster_destroy',0x1f2a40,0x1f2a78),('dictionary_destroy',0x1f0940,0x1f09a5),('plugin_destroy_callbacks',0x1f7070,0x1f709d),('platform_raster_destroy',0x1f2880,0x1f2910),('raster_unbind_game_cache',0x1fc6a0,0x1fc6e0),('raster_extension_registration',0x1f1470,0x1f148b),('platform_callback_table_builder',0x200470,0x2006a1),('platform_callback_dispatch_block',0x2008a8,0x2008c4),('callback_init_request',0x1f12c9,0x1f1300),('native_stream_reader',0x207220,0x20749a),('dictionary_stream_reader',0x1f54b0,0x1f5679),('compressed_raster_allocate',0x1f2540,0x1f2589),('native_texture_allocate',0x2baa10,0x2baac3),('native_addref',0x2bac90,0x2bacc7),('native_release',0x2bacd0,0x2bad1d),('device_bind_texture',0x2b9fa0,0x2ba154),('native_final_destroy',0x2baba0,0x2bac2f),('native_private_data_cleanup',0x2bab50,0x2bab96),('resource_completion_wait_dispatch',0x2bd810,0x2bd89c),('completion_wait',0x2bd430,0x2bd556),('group_unload',0x1946a0,0x19479c),('group_resource_release_dispatch',0x194930,0x1949f7),('sprite_texture_bind',0x391f0,0x393c6)]
out={'scope':'Bounded static ownership and backing allocation analysis. No native execution, complete-driver verification or image writes.','actual017_xbe_sha256':H(c),'original_xbe_sha256':H(b),'selected_image':sel['artifact'],'xbe_image_offset':91541504,'fresh_disc_traversal':False,'full_iso_hash_recomputed':False,'decoder':capstone.__version__,'ranges':[]}
for name,a,z in ranges:
 raw=c[off(a):off(a)+z-a];assert raw==b[off(a):off(a)+len(raw)]
 ins=list(d.disasm(raw,a));assert sum(i.size for i in ins)==len(raw),name
 starts={i.address for i in ins};edges=[]
 for i in ins:
  if i.group(capstone.CS_GRP_CALL) or i.group(capstone.CS_GRP_JUMP):
   target=i.operands[0].imm if i.operands and i.operands[0].type==capstone.x86.X86_OP_IMM else None
   if target is not None and a<=target<z:assert target in starts
   edges.append({'site':hex(i.address),'operation':i.mnemonic,'target':hex(target) if target is not None else 'INDIRECT'})
 out['ranges'].append({'name':name,'start':hex(a),'end':hex(z),'file_offset':off(a),'sha256':H(raw),'actual017_equal_original':True,'edges':edges,'listing':[f'{i.address:08x} {i.bytes.hex():24} {i.mnemonic} {i.op_str}' for i in ins]})
a=json.loads((R/'work/ending_caption_builder_004/asset_bindings.json').read_bytes());e=a['group_extent']
with (R/sel['artifact']).open('rb') as f:f.seek(e['offset']);g=f.read(e['size'])
assert H(g)==a['group_sha256'];members=[]
for i in range(struct.unpack_from('<I',g,544)[0]):
 o=556+28*i;np=o+struct.unpack_from('<I',g,o+4)[0];name=g[np:g.index(0,np)].decode()
 if name=='global_en.txd':
  sector,size=struct.unpack_from('<II',g,o+8);txd=g[sector*2048:sector*2048+size];members.append((o,txd))
assert len(members)==1
o,txd=members[0];tex=a['texture'];native=txd[tex['start']:tex['end']];assert H(native)==tex['native_sha256'];fields=native[24:112]
assert len(fields)==88 and fields[8:40].split(b'\0')[0]==b'fe_font_simple'
assert struct.unpack_from('<I',fields)[0]==5 and struct.unpack_from('<HH',fields,80)==(512,2048) and fields[84:88]==bytes([32,1,4,15])
assert struct.unpack_from('<H',g,o+20)[0]==4
release_table=struct.unpack_from('<7I',c,off(0x1949f8));assert release_table[3]==0x194945
out['actual_asset_binding']={'group_sha256':H(g),'dictionary_sha256':H(txd),'directory_record_offset':o,'directory_record_hex':g[o:o+28].hex(),'resource_type':4,'release_target':'0x194945','native_texture_sha256':H(native),'native_header88_hex':fields.hex(),'width':512,'height':2048,'bits_per_pixel':32,'mips':1,'raster_type':4,'compressed_format':15,'pixel_payload_bytes':tex['payload_bytes'],'reader_branch':'compressed format nonzero -> raster create then1F2540 ->2BAA10 independent native header and physical backing allocation; streamed bytes copied into locked native storage'}
assert struct.unpack_from('<I',c,off(0x2008f0)+11*4)[0]==0x2008a8
out['tables']=[{'name':name,'va':hex(va),'bytes':size,'hex':c[off(va):off(va)+size].hex(),'sha256':H(c[off(va):off(va)+size])} for name,va,size in [('platform_dispatch_targets',0x2008f0,80),('group_release_targets',0x1949f8,28),('raster_destroy_targets',0x1f2910,24),('platform_descriptor',0x344e40,8),('native_allocate_import',0x2d2ca8,4),('native_free_import',0x2d2cb4,4)]]
out['ownership_layers']=[{'layer':'JAM dictionary descriptor','field':'WORD+0x16','meaning':'group accounting; not a native GPU resource reference'},{'layer':'named texture wrapper','field':'DWORD+0x54','meaning':'wrapper reference count; wrapper+0 points to raster, wrapper+4 dictionary'},{'layer':'raster','field':'raster+[0x393670]','meaning':'extension starts with native primary and optional secondary GPU-resource pointers'},{'layer':'native GPU resource','field':'DWORD+0 low16','meaning':'application ownership count; header initialized0x01040001 for this allocation path'},{'layer':'device binding','field':'same packed DWORD bits0x780000','meaning':'native device binding/internal holds; binding increments0x80000 and unbind drops/stamps it'}]
out['retained_native_contract']={'acquire':'Stable lookup-to-acquire, unique expected dictionary/raster/native identity, supported regular texture header, count1..65534;2BAC90 adds one application ref','survives_dictionary_unload':'The ordinary raster destructor balances its native ref with2BACD0; independently allocated header/backing are retained by remaining application/native device refs. No group-blob backing pointer retained on selected compressed reader path.','release':'Call2BACD0 exactly once for owned ref, including when it is last low16 reference. Device holds defer destruction; final destructor waits against native completion bookkeeping before freeing. No manual count decrement or guessed external fence.','limits':['Expected callback table/platform initialization must be confirmed live; no assumptions about device reset/loss or app exit ordering','Lookup itself borrows wrapper/raster; valid topology and no concurrent unload required until native AddRef completes','Renderer and GPU infrastructure must remain operational through balanced release; native wait may invoke device callbacks','No stale wrapper/raster/dictionary pointer may be retained or dereferenced after acquisition']}
out['observation_request']={'first_goal':'Fixed diagnostic renderer visibility, separate from per-voice synchronization','capture':['At established main-thread/resource-stable point: named wrapper, dictionary identity, raster, extension offset, primary/secondary native pointers','Actual dispatch slots3936DC=1F2880 and393730=207220, regular texture header/type, native format/size and app/device count fields','At index1 drain: current scene, renderer/shader/device pointers and queue count/capacity, same native texture identity','At controlled retirement: native Release call/return, counts/device holds, no further CPU publication; do not require or force GPU idle manually'],'not_yet_permitted':'This file requests no automated runtime/UI/image action; source-only plan.'}
out['prior_pins']={p:H((R/p).read_bytes()) for p in ['work/ending_caption_builder_007/sprite_consumer_evidence.json','work/ending_caption_builder_004/asset_bindings.json','docs/development_selection_017.json']}
p=W/'texture_lifetime_evidence.json';payload=json.dumps(out,indent=2)+'\n'
if '--check' in sys.argv:assert p.read_text(encoding='utf-8')==payload
else:
 with p.open('x',encoding='utf-8') as f:f.write(payload)
print('PASS',len(ranges),'ranges and actual texture backing chain; SHA256',H(p.read_bytes()))
