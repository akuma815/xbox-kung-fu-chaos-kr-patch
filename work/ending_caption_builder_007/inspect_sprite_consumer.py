"""Actual017 sprite-only consumer evidence. Read-only source; writes only007 evidence JSON."""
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
ranges=[('queue_drain',0x3a420,0x3a471),('sprite_draw',0x38a70,0x390d6),('sprite_shader_2d',0x390e0,0x39110),('sprite_shader_3d_excluded',0x39110,0x39150),('sprite_texture_stage',0x391f0,0x393c6),('sprite_rotation_excluded',0x39150,0x391b8),('sprite_submit',0x391c0,0x391e9),('native_vertex_copy_submit',0x2bc850,0x2bc9ee),('large_vertex_copy_helper',0x2bc7c0,0x2bc850),('draw_zero_shader_argument',0x117d0,0x11818),('texture_addref',0x2bac90,0x2bacc7),('texture_release',0x2bacd0,0x2bad1d),('texture_final_destroy',0x2baba0,0x2bac2f),('original_glyph_position',0x136400,0x13646a),('sprite_constructor',0x387c0,0x3890a),('sprite_geometry_constructor',0x37bd0,0x37c93),('original_text_queue_order',0x137030,0x137103)]
out={'scope':'Bounded sprite-only consumer and pointer-flow analysis, no native execution or image writes. Not full-program CFG or graphics-driver verification.','actual017_xbe_sha256':H(c),'original_xbe_sha256':H(b),'selected_image':sel['artifact'],'xbe_image_offset':91541504,'fresh_filesystem_traversal':False,'full_image_hash_recomputed':False,'decoder':{'name':'capstone','version':capstone.__version__,'profile':'x86 IA-32, skipdata disabled'},'ranges':[]}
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
vt=struct.unpack_from('<19I',c,off(0x3098d0));assert (vt[2],vt[14],vt[16],vt[18])==(0x38a70,0x390e0,0x391f0,0x391c0)
shadow=c[off(0x30aa3c):off(0x30aa3c)+4];assert shadow==bytes.fromhex('0000c03f')
out['data']={'sprite_vtable':{'va':'0x3098D0','sha256':H(c[off(0x3098d0):off(0x3098d0)+76]),'entries':[hex(x) for x in vt]},'shadow_offset':{'va':'0x30AA3C','raw_hex':shadow.hex(),'float':struct.unpack('<f',shadow)[0]}}
out['narrow_path']={'preconditions':['Ten private full0x78 sprite records and ten private0x68 geometry records, initialized before publication','Sprite flags exactly0x147; sprite+0x18 zero; sprite+0x54 zero; primary retained texture; secondary zero','Existing sprite vtable0x3098D0; native queue drain calls each sprite with three zero arguments','Same existing index1 phase and valid game renderer/shader/device globals; no independent GPU phase'],'connected_chain':['Direct append of sprite pointers; no text submission call','3A420 -> sprite vtable+8 ->38A70','38A70 flags0x147 selects 2D path and vtable+38 ->390E0','38A70 vtable+40 ->391F0, stage0','38A70 vtable+48 ->391C0','391C0 bit0x10 clear ->2BC850(8,4,geometry+0x18,0x14)'],'excluded_text_calls':['136150 glyph constructor','136240 glyph setter','136330 ABC search','136AF0 text constructor','137030 text submission','1375E0 layout entry','1376F0 layout body','194A60 ABC lookup'],'excluded_branch_reasons':['bit0x100 set: 3D matrix path and shader+3C excluded','bit0x20 clear: automatic point conversion excluded','bit0x10 clear: four vertices, not point geometry','bit0x200 clear: rotation vtable+44 excluded','sprite+0x54 zero: optional vectors at+58/+68 not read','sprite+0x18 zero: optional nonzero shader state skipped','flags bit8 clear: auxiliary alpha-test state branch skipped'],'remaining_boundary':'Native graphics/device functions and shader/device/global lifetimes; no claim of full-transitive driver absence of unrelated callbacks.'}
out['payload_design']={'recommended_bytes':2304,'owner_bytes':64,'pair_stride':224,'sprite_bytes':120,'geometry_bytes':104,'pair_count':10,'layout':'owner[0:64]; for each queued shadow/foreground sprite j, sprite at64+224*j and geometry at184+224*j','runtime_ABC_records':0,'runtime_text_glyph_nodes':0,'runtime_font_lookup':False,'source_metrics_use':'Compile-time pinned records only, used for fixed authored positions, dimensions and UVs; not native layout equivalence','conservative_fields':{'sprite+00':'0x3098D0','sprite+04':'0x147','sprite+18':0,'sprite+1C':'0x8006','sprite+20':'0x302','sprite+24':'0x303','sprite+28':'0x7F','sprite+2C':'0x204','sprite+30':3,'sprite+34':2,'sprite+38':2,'sprite+3C':2,'sprite+40':'retained primary texture pointer','sprite+44':0,'sprite+48':1.0,'sprite+4C':1.0,'sprite+50':'own geometry pointer','sprite+54':0,'all_other_bytes':'zero'},'smaller_not_selected':'The constrained path appears to need only a0x58 sprite extent (1984 total), but retain full native0x78 layout rather than rely on truncation and permanent optional-branch exclusion.'}
out['remaining_gates']=['Texture lookup/acquisition and last-reference destruction require stable live ownership and device/GPU lifetime proof','Queue phase, sole-producer exclusion, bounded append and original drain exactly once; source-level ordering is not a thread-safety proof','Native patch placement, loader acceptance, wrapper register/flags/stack preservation and exact expected writes','Native sprite shader globals and viewport/UI context valid at selected closing-scene phase','Actual visible position, Hangul pixels, timing, stop/replacement, reentry and resource behavior']
out['prior_pins']={p:H((R/p).read_bytes()) for p in ['work/ending_caption_builder_004/asset_bindings.json','work/ending_caption_builder_006/native_continuation_evidence.json','work/ending_caption_consumer_003/phase_evidence.json','docs/development_selection_017.json']}
# Artifact verification of parent-produced fixed payload against this consumer contract.
template=json.loads((W/'fixed_sprite_template.json').read_text(encoding='utf-8'))
payload_bytes=bytes.fromhex(template['template_hex']);assert len(payload_bytes)==2304
assert H(payload_bytes)==template['template_sha256']
assert len(template['sprites'])==10 and len(template['relocations'])==21
for j,sprite in enumerate(template['sprites']):
 so=64+224*j;go=so+120
 assert (sprite['sprite_offset'],sprite['geometry_offset'])==(so,go)
 for offset,expected in [(0,0x3098d0),(4,0x147),(0x18,0),(0x40,0),(0x44,0),(0x50,0)]:
  assert struct.unpack_from('<I',payload_bytes,so+offset)[0]==expected
 assert payload_bytes[so+0x54:so+0x78]==bytes(0x24)
 assert sprite['layer']==('shadow' if j%2==0 else 'foreground')
 assert any(r['offset']==so+0x50 and r['kind']=='owned_geometry' and r['target_offset']==go for r in template['relocations'])
 assert any(r['offset']==so+0x40 and r['kind']=='primary_texture' for r in template['relocations'])
out['fixed_payload_review']={'template_file_sha256':H((W/'fixed_sprite_template.json').read_bytes()),'template_bytes_sha256':H(payload_bytes),'builder_file_sha256':H((W/'fixed_sprites.py').read_bytes()),'scope':'Artifact verification of exact consumer-critical fields, zero relocated pointer sites and shadow/foreground order. Not a native execution test.','anchor':template['anchor'],'sprite_denominator':10,'relocation_denominator':21,'consumer_critical_fields':'PASS','borrowed_ABC_pointer_required':False}
p=W/'sprite_consumer_evidence.json';payload=json.dumps(out,indent=2)+'\n'
if '--check' in sys.argv:assert p.read_text(encoding='utf-8')==payload
else:
 with p.open('x',encoding='utf-8') as f:f.write(payload)
print('PASS',len(ranges),'bounded ranges; sprite-only application-layer closure; evidence SHA256',H(p.read_bytes()))
