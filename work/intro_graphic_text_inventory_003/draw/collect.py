from pathlib import Path
import sys,json,struct,hashlib
D=Path(__file__).parent;R=D.parents[2]
sys.path.insert(0,str(R/'work/video_subtitle_path_001'))
import trace as t
H=lambda b:hashlib.sha256(b).hexdigest()
assert H(t.b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
md=t.capstone.Cs(t.capstone.CS_ARCH_X86,t.capstone.CS_MODE_32)
ranges=[('video_rect_and_clip_init',0x139eb3,0x139fc3),('video_draw_clip_bracket',0x13a0d0,0x13a13a),('movie_constructor',0x1d00d0,0x1d013c),('movie_source_destination_init',0x1d0549,0x1d0588),('movie_draw_rect_uv',0x1d0704,0x1d07af),('movie_draw_dispatch',0x1d07d1,0x1d08bf),('quad_constructor',0x387c0,0x3890a),('quad_vertex_initialization',0x37bd0,0x37c93),('quad_uv_setter',0x14e50,0x14f1a),('quad_shader_constants',0x38bc4,0x38d1d),('quad_shader_selector',0x390e0,0x39110),('quad_draw_primitive',0x391c0,0x391e9),('shader_registration',0x382a0,0x38304),('clip_rectangle_command',0x2ba300,0x2ba480),('float_trunc',0x17a630,0x17a63d),('render_size_global_init',0xc65fd,0xc6624)]
rr=[]
for name,a,z in ranges:
 raw=t.b[t.off(a):t.off(a)+z-a];ins=list(md.disasm(raw,a));assert sum(i.size for i in ins)==len(raw),(name,hex(ins[-1].address))
 rr.append({'name':name,'va':hex(a),'end_va':hex(z),'file_offset':t.off(a),'sha256':H(raw),'raw_hex':raw.hex(),'instructions':[{'va':hex(i.address),'bytes':i.bytes.hex(),'mnemonic':i.mnemonic,'operands':i.op_str} for i in ins]})
data=[]
for name,a,n in [('quad_vtable',0x3098d0,0x4c),('movie_quad_shader_raw_uninterpreted',0x36e938,0x114),('movie_quad_vertex_declaration',0x37ad48,20)]:
 raw=t.b[t.off(a):t.off(a)+n];data.append({'name':name,'va':hex(a),'size':n,'file_offset':t.off(a),'sha256':H(raw),'raw_hex':raw.hex()})
const=[]
for a in [0x30aa9c,0x30aaa0,0x30a988,0x30aa24,0x30aa28,0x30ae18,0x30ae1c]:
 raw=t.b[t.off(a):t.off(a)+4];const.append({'va':hex(a),'file_offset':t.off(a),'raw_hex':raw.hex(),'float':struct.unpack('<f',raw)[0]})
out={'original_xbe_sha256':H(t.b),'ranges':rr,'data':data,'constants':const,'scope':'Source-byte verified static draw investigation; parent owns actual017 equivalence. No shader microcode execution or runtime display observation.'}
(D/'evidence.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print('ranges',len(rr),'hash',H((D/'evidence.json').read_bytes()))


selected_path=R/'work/inf_count_xbe_candidate_001/default.development.xbe';selected=selected_path.read_bytes();assert H(selected)=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce'
for r in rr:
 o=r['file_offset'];raw=bytes.fromhex(r['raw_hex']);r['same_in_selected017_input']=selected[o:o+len(raw)]==raw;assert r['same_in_selected017_input']
for r in data+const:
 o=r['file_offset'];raw=bytes.fromhex(r['raw_hex']);r['same_in_selected017_input']=selected[o:o+len(raw)]==raw;assert r['same_in_selected017_input']
out['selected017_input']={'path':str(selected_path.relative_to(R)),'sha256':H(selected),'ranges_equal':len(rr),'data_constants_equal':len(data)+len(const),'lineage_owner':'Parent003 verifies selection017 -> freeze -> write graph.'}
(D/'evidence.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
assert H((R/'extracted/disc/default.xbe').read_bytes())==H(t.b)
print('All source and017 ranges/data/constants identical')
