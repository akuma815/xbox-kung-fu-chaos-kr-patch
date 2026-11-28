import sys,json,hashlib,struct
from pathlib import Path
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'workspace/scripts'));import analyze_font_asset_loading as x
H=lambda b:hashlib.sha256(b).hexdigest()
assert H(x.b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
ranges=[('loader_request_and_wait',0x1a1120,0x1a11ae),('loader_sprites',0x1a11ae,0x1a13ad),('load_wait_and_destroy',0x1a14a0,0x1a154d),('loading_draw',0x1a1550,0x1a1619),('sprite_constructor',0x387c0,0x3890a),('texture_resolution',0x38950,0x38a5e),('resident_dictionary_lookup',0x19e7f0,0x19e87e),('group_list_request',0x1944b0,0x1944ec),('localized_group_formatting',0x1944f0,0x1945a5),('sprite_draw_entry',0x38a70,0x38b57)]
out={'source_xbe_sha256':H(x.b),'runtime_verified':False,'ranges':[]}
for name,a,z in ranges:
 raw=x.b[x.off(a):x.off(z)];ins=list(x.md.disasm(raw,a));assert sum(i.size for i in ins)==len(raw)
 out['ranges'].append({'name':name,'start_va':hex(a),'end_va_exclusive':hex(z),'file_offset':x.off(a),'sha256':H(raw),'bytes_hex':raw.hex(),'instructions':[f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in ins]})
out['strings']={hex(v):x.string(v) for v in [0x2dbcfc,0x2dbcf0,0x2dbce4,0x2dbcd8,0x2dcadc,0x2dcad0]}
out['group_format_table']={'va':'0x34f924','strings':[x.string(q) for q in struct.unpack_from('<3I',x.b,x.off(0x34f924))]}
out['sprite_vtable']={'va':'0x3098d0','first_three_entries':[hex(q) for q in struct.unpack_from('<3I',x.b,x.off(0x3098d0))]}
out['conclusions']=[
'Initialization at 0x1a1120 supplies a terminated list containing loader to 0x1944b0. Generic list handling invokes 0x1944f0 then starts the load through 0x174fb0.',
'The localized format table includes %s_common.group, %s.level and %s_%s.group; the selected-language pointer at 0x382240 supplies the suffix. Actual successful path and active locale remain runtime-conditional.',
'After waiting on loader state, load_back goes through sprite construction 0x387c0 and texture resolution 0x38950 -> resident dictionary lookup 0x19e820 -> named lookup callback. Sprite has vtable 0x3098d0 and is stored in loading object +0x34.',
'Loading loop 0x1a14a0 invokes 0x1a1550 while waiting. That draw path loads object+0x34 and calls vtable+8 at 0x1a1576; vtable resolves to sprite draw 0x38a70. This improves static load-to-draw linkage without asserting GPU/runtime success.',
'load_bar is separate sprite at object+0x38 and is drawn after load_back; load_error at +0x3c is constructed separately. Preserve their native textures and the frame already baked into load_back.',
'Wait completion destroys +0x34, +0x38 and +0x3c and calls group removal 0x194600 with loader. Lifetime is therefore bounded to the shown request/wait/draw/unload path, not a permanent menu title.'
]
out['limits']=['Texture deserialization/GPU allocation and full draw submission internals are not exhaustively traced.','All loading-state callers, overrides and duplicate-name precedence are not proven; no whole-game reuse completeness.','Language selection and actual resident EN dictionary remain runtime-unobserved.','No native code writes, GUI, emulator, process inspection or runtime operations.']
(O/'consumer_links.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print('Recorded',len(ranges),'exact static ranges and loader draw/lifetime chain.')

