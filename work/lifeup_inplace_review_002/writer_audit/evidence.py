exec((__import__('pathlib').Path(__file__).parent/'audit.py').read_text().split("x=json.loads")[0])
# Reproducible fresh bytes; no product writes.
H=lambda a:hashlib.sha256(a).hexdigest()
assert H(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
e=next(x for x in json.loads((R/'work/remaining_text_population_001/disc_scope.json').read_text()) if x['path']=='default.xbe')
p=R/'build/poc_integrated_1010_011/KungFuChaos_Integrated1010_HUD62_FallbackPNG_Dev_011.iso'
with p.open('rb') as f:f.seek(e['offset']);cur=f.read(e['size'])
ranges=[('unrelated_effect_parser',0xaa54d,0xaa601),('effect_parser_call',0xaaa10,0xaaa56),('owner_allocate',0xb02ad,0xb02e3),('owner_release',0xb0587,0xb05a0),('age',0xb1164,0xb1186),('draw_call',0xb26de,0xb26ec),('constructor_release',0x131000,0x131164),('selector_draw',0x131170,0x131344),('sprite_constructor',0x387c0,0x3890a),('sprite_renderer',0x38a70,0x390d6),('render_helpers',0x390e0,0x393c6),('queue_consumer',0x3a420,0x3a471),('gpu_vertex_copy',0x2bc850,0x2bc9ee),('alpha_setter',0x14e00,0x14e2b),('pointer_uv_getter',0x14e30,0x14f9c),('sprite_named_binding',0x38950,0x38a66)]
code=[]
for name,a,z in ranges:
 raw=b[off(a):off(z)];assert raw==cur[off(a):off(z)]
 ii=list(md.disasm(raw,a));assert sum(i.size for i in ii)==len(raw),name
 code.append(dict(name=name,va=hex(a),end=hex(z),offset=off(a),hex=raw.hex(),instructions=[dict(va=hex(i.address),hex=i.bytes.hex(),text=i.mnemonic+' '+i.op_str) for i in ii]))
v=0x3098d0;n=76;raw=b[off(v):off(v)+n];assert raw==cur[off(v):off(v)+n]
res=dict(source_sha256=H(b),current011_xbe_sha256=H(cur),code=code,vtable=dict(va=hex(v),hex=raw.hex(),slots={hex(i*4):hex(struct.unpack_from('<I',raw,i*4)[0]) for i in range(n//4)}),status='Finite constructor/owner/selector/queue renderer chain classified; no actual unclassified sprite writer or escape found. Arbitrary whole-program derived-address completeness not claimed')
(W/'evidence.json').write_text(json.dumps(res,indent=2))
(W/'disassembly.txt').write_text('\n\n'.join(x['name']+'\n'+'\n'.join(i['va']+' '+i['hex']+' '+i['text'] for i in x['instructions']) for x in code))
print('PASS',len(code),'source/current011 bounded slices',H(cur))

