from pathlib import Path
import sys,json,hashlib,struct
P=Path(__file__).resolve().parents[3]; O=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'workspace/scripts')); import analyze_font_asset_loading as x
H=lambda b:hashlib.sha256(b).hexdigest()
assert H(x.b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
ranges=[('loader_initialization',0x1a1120,0x1a13ad),('wait_error_png_dispatch',0x1a14a0,0x1a154d),('normal_loader_draw',0x1a1550,0x1a1619),('fallback_wrapper',0x177e20,0x177e5e),('fallback_consumer',0x177e60,0x17800f),('surface_description',0x2bed90,0x2bee38),('float_truncation',0x17a630,0x17a63d),('file_to_surface_wrapper',0x232bd4,0x232c24),('file_reader',0x2374af,0x237574),('memory_to_surface',0x232b1e,0x232bd4),('sprite_defaults',0x38750,0x387bc),('sprite_constructor',0x387c0,0x3890a),('sprite_size_position_to_shader',0x38bc4,0x38c66),('sprite_quad_constructor',0x37bd0,0x37c93)]
e=[]
for name,a,z in ranges:
 raw=x.b[x.off(a):x.off(a)+z-a]; ins=list(x.md.disasm(raw,a))
 if sum(i.size for i in ins)!=len(raw):
  z=ins[-1].address+ins[-1].size;raw=raw[:z-a]
 e.append(dict(name=name,start_va=hex(a),end_exclusive=hex(z),file_offset=x.off(a),sha256=H(raw),raw_hex=raw.hex(),instructions=[dict(va=hex(i.address),bytes=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
d={'source_xbe_sha256':H(x.b),'runtime_verified':False,'ranges':e,'constants':{hex(v):{'raw_hex':x.b[x.off(v):x.off(v)+4].hex(),'float32':struct.unpack_from('<f',x.b,x.off(v))[0]} for v in [0x30aa28,0x30aa64,0x30a9c0,0x30b0fc]},'strings':{hex(v):x.string(v) for v in [0x2dbce4,0x2e46d0,0x2fed74]},'runtime_unknown_prefix':{'va':'0x386498','status':'BSS; not read from file-backed source'},'results':{'native':{'constructed':True,'object_field':'0x3c','logical_dimensions':[512,256],'logical_position':[310,240,0],'draw_confirmed':False,'ordinary_draw_fields':['0x34','0x38'],'flags':'0x507'},'fallback':{'dispatch':'loader wait status 2 -> 0x177e60','width':512,'height_formula':'truncate_float32(float32(surface_height * float32(1/480)) * 256)','left_formula':'(surface_width - 512) unsigned_shift_right 1','top_formula':'(surface_height - dest_height) unsigned_shift_right 1','example_640x480_rect':[64,112,576,368],'example_640x576_rect':[64,134,576,441],'source_rectangle':'null selects whole decoded image','uv':'No normalized sprite UV: file/image to surface rectangle path','actual_surface_dimensions_observed':False}}}
(O/'evidence.json').write_text(json.dumps(d,indent=2),encoding='utf8')
print('Recorded exact static evidence; no source writes; XBE SHA',H(x.b))

