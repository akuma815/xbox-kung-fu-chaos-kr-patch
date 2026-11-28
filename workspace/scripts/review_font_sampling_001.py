"""Read-only inputs; only owns work/analysis/font_sampling_review_001.json.
No build, emulator, UI, input, or candidate mutations. Python 3 + capstone.
"""
from pathlib import Path
import sys, struct, json, hashlib
from fractions import Fraction
import analyze_font_asset_loading as x
ROOT=Path(__file__).resolve().parents[2]
sha=lambda b:hashlib.sha256(b).hexdigest()
f32=lambda v:struct.unpack('<f',struct.pack('<f',v))[0]
EXPECTED='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
assert sha(x.b)==EXPECTED
# Independently recorded NV2A microcode bit fields. Source: xemu vsh-prog.c.
FIELDS={'ILU':(1,25,3),'MAC':(1,21,4),'CONST':(1,13,8),'V':(1,9,4),
 'A_NEG':(1,8,1),'A_R':(2,28,4),'A_MUX':(2,26,2),
 'B_NEG':(2,25,1),'B_R':(2,13,4),'B_MUX':(2,11,2),
 'C_NEG':(2,10,1),'C_R_HIGH':(2,0,2),'C_R_LOW':(3,30,2),'C_MUX':(3,28,2),
 'OUT_MAC_MASK':(3,24,4),'OUT_R':(3,20,4),'OUT_ILU_MASK':(3,16,4),
 'OUT_O_MASK':(3,12,4),'OUT_ORB':(3,11,1),'OUT_ADDRESS':(3,3,8),
 'OUT_MUX':(3,2,1),'A0X':(3,1,1),'FINAL':(3,0,1)}
for p,w,start in [('A',1,6),('B',2,23),('C',2,8)]:
 for i,c in enumerate('XYZW'):FIELDS[p+'_SWZ_'+c]=(w,start-2*i,2)
shader=[]
sv=0x36e938
assert struct.unpack_from('<HH',x.b,x.off(sv))==(0x2078,17)
for i in range(17):
 raw=x.b[x.off(sv)+4+i*16:x.off(sv)+20+i*16];t=struct.unpack('<4I',raw)
 d={n:(t[w]>>bit)&((1<<sz)-1) for n,(w,bit,sz) in FIELDS.items()}
 shader.append(dict(index=i,va=hex(sv+4+i*16),bytes_hex=raw.hex(),fields=d))
assert shader[-1]['fields']['FINAL']==1
ranges=[('sprite_defaults',0x38750,0x387bc),('font_sprite_descriptor',0x136bed,0x136c1a),
 ('sprite_constructor',0x387c0,0x3890a),('uv_writer',0x14e50,0x14f1a),
 ('sprite_render',0x38a70,0x390d6),('sprite_shader_choice',0x390e0,0x39110),
 ('sprite_vertex_submission',0x391c0,0x391e9),('sprite_texture_states',0x391f0,0x393c6),
 ('shader_creation',0x382a0,0x38319),('shader_constant_upload',0x2bbe80,0x2bbedf)]
evidence=[]
for name,a,z in ranges:
 raw=x.b[x.off(a):x.off(a)+z-a];ins=list(x.md.disasm(raw,a))
 assert sum(i.size for i in ins)==len(raw),name
 evidence.append(dict(id=name,va=hex(a),file_offset=x.off(a),bytes_hex=raw.hex(),instructions=[dict(va=hex(i.address),mnemonic=i.mnemonic,operands=i.op_str,bytes_hex=i.bytes.hex()) for i in ins]))
assets=[]
for family in ['system','simple','ornate']:
 p=ROOT/f'extracted/jam/global_en/fe_font_{family}.abc';b=p.read_bytes();H=struct.unpack_from('<I',b,12)[0];N=2*H
 count=struct.unpack_from('<I',b,24)[0];assert count==225
 cp=ROOT/(f'work/font_menu_candidates_001/{family}/fe_font_{family}.abc' if family!='system' else 'work/font_ui_candidate_001/fe_font_system.abc')
 cb=cp.read_bytes(); rows=[]
 for i in range(count):
  r=b[28+24*i:52+24*i];cr=cb[28+24*i:52+24*i];code=struct.unpack_from('<H',r,22)[0]
  for off in (4,12):
   v=struct.unpack_from('<f',r,off)[0];end=f32(v*(H-1)/(N-1));half=f32(v/2)
   assert struct.unpack_from('<f',cr,off)[0]==end
   q=Fraction.from_float(v);exact=q*Fraction(H-1,N-1);err=Fraction.from_float(end)-exact
   delta=end-half;assert H*v==N*half
   rows.append(dict(record=i,codepoint=code,field='v0' if off==4 else 'v1',source=v,source_float32_hex=struct.pack('<f',v).hex(),endpoint=end,endpoint_float32_hex=struct.pack('<f',end).hex(),half=half,half_float32_hex=struct.pack('<f',half).hex(),endpoint_minus_half=delta,endpoint_texel_shift=N*end-H*v,half_texel_shift=N*half-H*v,endpoint_rounding_error_exact=str(err),endpoint_rounding_error=float(err),crop_source=round(v*(H-1)),crop_endpoint=round(end*(N-1)),crop_half=round(half*(N-1))))
 assets.append(dict(family=family,source_path=str(p.relative_to(ROOT)),source_sha256=sha(b),candidate_path=str(cp.relative_to(ROOT)),candidate_sha256=sha(cb),old_height=H,new_height=N,record_count=count,endpoint_count=len(rows),changed_endpoints=sum(t['endpoint']!=t['half'] for t in rows),max_abs_normalized_difference=max(abs(t['endpoint_minus_half']) for t in rows),max_abs_texel_shift=max(abs(t['endpoint_texel_shift']) for t in rows),max_abs_endpoint_rounding_error=max(abs(t['endpoint_rounding_error']) for t in rows),half_exact_sampler_position_count=sum(t['half_texel_shift']==0 for t in rows),endpoint_crop_equal_count=sum(t['crop_source']==t['crop_endpoint'] for t in rows),half_crop_equal_count=sum(t['crop_source']==t['crop_half'] for t in rows),maximum_shift_example=max(rows,key=lambda t:abs(t['endpoint_texel_shift'])),rows=rows))
result=dict(audit_id='font_sampling_review_001',runtime_verified=False,source_xbe_sha256=EXPECTED,conclusion='Existing endpoint-ratio UV transform changes old-glyph normalized texture sampling; half-scaling is supported by target sprite shader pass-through and normalized-sampler math. No artifact changed.',evidence=evidence,shader=dict(va=hex(sv),header_hex=x.b[x.off(sv):x.off(sv)+4].hex(),declaration_va='0x37ad48',declaration_hex=x.b[x.off(0x37ad48):x.off(0x37ad48)+20].hex(),instructions=shader),assets=assets,limits=['Static normal font sprite path, not whole-program proof against overrides or shader failure.','Xbox shader/state interpretation uses public emulator reverse-engineering definitions, not a proprietary SDK.','GPU interpolation, filtering precision, runtime language/residency and visible impact remain unobserved.','New glyph sample rectangles and atlas boundary/addressing effects need separate review.','Existing UI63 ISO explicitly unrun and unmodified.'])
result['math']={'sampler_texel_center_coordinate':'H*V-0.5','preserving_transform':'float32(V/2)','existing_transform':'float32(binary64(V)*(H-1)/(2*H-1))','exact_ratio_minus_half':'-V/(2*(2*H-1))','exact_ratio_texel_shift':'-H*V/(2*H-1)','half_float32_exact_all':True,'crop_equality_is_sampler_equivalence':False}
result['static_renderer']={'font_flags':'0x147','shader_microcode':'0x36e938','shader_handle_slot':'[0x38d9cc]+0x0c','shader_output_for_normal_flags':'oT0.xy=v2.xy; oT1.xy=v2.xy','c104_x':0,'minfilter':2,'magfilter':2,'mipfilter':2,'address_u':3,'address_v':3,'interpretation':'MIN/MAG/MIP linear; U/V clamp, using public Xbox definitions; runtime driver flush not observed'}
result['external_sources']=[{'url':'https://developer.download.nvidia.com/assets/gamedev/docs/Texture_Addressing.pdf','role':'Primary vendor normalized texel-center convention'}, {'url':'https://learn.microsoft.com/en-us/windows/win32/direct3d9/nearest-point-sampling','role':'Corroborating D3D9 mathematics; not Xbox target proof'}, {'url':'https://raw.githubusercontent.com/xemu-project/xemu/0103939ba4fcd76d3bc5c052d4e27cddc69ac232/hw/xbox/nv2a/pgraph/glsl/vsh-prog.c','sha256':'a244f0b6dca280afd29d924058b12ff13e7714dc0a394d4ab5db81fc07c406b7','role':'Public reverse-engineered NV2A microcode field definitions'}, {'url':'https://raw.githubusercontent.com/Cxbx-Reloaded/Cxbx-Reloaded/d6d63da6eadbfeba382f41389595a975569da244/src/core/hle/D3D8/XbD3D8Types.h','sha256':'9f28c68b49fb0fffd136bf4efd6372095200e7395d08168debff9a4e0b2745e7','role':'Public reverse-engineered Xbox state and format definitions'}]
out=ROOT/'work/analysis/font_sampling_review_001.json';out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
assert json.loads(out.read_text())==result
assert sha((ROOT/'extracted/disc/default.xbe').read_bytes())==EXPECTED
for a in assets:
 for key in ['source','candidate']:assert sha((ROOT/a[key+'_path']).read_bytes())==a[key+'_sha256']
print(json.dumps([{k:v for k,v in a.items() if k!='rows'} for a in assets],indent=2))
