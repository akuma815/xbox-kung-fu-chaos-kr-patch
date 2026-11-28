from trace import *
import re
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
paths=['extracted/jam/front_end_en/storydemo.fes','extracted/jam/global_en/fontstyle.txt','work/non_title_subtitle_plan_001/REPORT.md','work/nc_intro_subtitles_001/quality_review_002/REPORT.md','build/poc_integrated_1010_009/expected_writes.json','build/poc_integrated_1010_009/manifest.json']
inputs=[dict(path=p,sha256=sha((R/p).read_bytes())) for p in paths]
iso=R/'build/poc_integrated_1010_009/KungFuChaos_Integrated1010_Loading_Locked_HUD11_MovieGrades5_Dev_009.iso'
with iso.open('rb') as f:f.seek(91541504);patched=f.read(len(b))
rebuilt=bytearray(b);writes=json.loads((R/paths[-2]).read_text(encoding='utf-8'))['writes'];applied=[]
for w in writes:
 if 91541504<=w['offset']<91541504+len(b):
  o=w['offset']-91541504;before=bytes.fromhex(w['before_hex']);after=bytes.fromhex(w['after_hex']);assert bytes(rebuilt[o:o+len(before)])==before;rebuilt[o:o+len(after)]=after;applied.append(w)
assert bytes(rebuilt)==patched
ranges=[('video_tag_dispatch',0x14d42d,0x14d462),('video_constructor',0x139cb0,0x139d2f),('video_destructor',0x139d50,0x139dd1),('video_init',0x139de0,0x13a0bc),('video_draw',0x13a0d0,0x13a13a),('video_attributes',0x13a140,0x13a209),('video_transition_update',0x13a2b0,0x13a389),('countdown_attributes',0x139bf0,0x139ca9),('video_completion_predicate',0x139aa0,0x139aaf),('screen_completion_transition',0x14c940,0x14ca44),('movie_init',0x1d0140,0x1d0588),('movie_teardown',0x1d0590,0x1d06d4),('movie_draw_clock',0x1d06e0,0x1d08bf),('movie_upload_start_clock',0x1d08c0,0x1d0947),('movie_decoder_step',0x1d0950,0x1d0ae9),('time_wrapper',0x24f663,0x24f67f),('time_kernel_call',0x24e8c7,0x24e8d6),('subtitle_tag',0x14e0cf,0x14e102),('subtitle_draw',0x140a00,0x140a2b),('subtitle_set',0x140b50,0x140c20),('subtitle_screen_selection',0x14f6f0,0x14f834),('hud_subtitle_key_request',0x16ffe0,0x17003a),('hud_subtitle_update',0x170040,0x170224),('style_loader',0x137b20,0x137d0f),('style_indices',0x1383b6,0x1383f0),('inf_factory',0x137fd0,0x138055)]
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);rr=[]
for n,a,z in ranges:
 raw=b[off(a):off(a)+z-a];ins=list(md.disasm(raw,a));assert sum(i.size for i in ins)==len(raw),(n,hex(ins[-1].address))
 rr.append(dict(name=n,va=hex(a),end_va=hex(z),file_offset=off(a),sha256=sha(raw),raw_hex=raw.hex(),same_in_009=raw==patched[off(a):off(a)+len(raw)],instructions=[dict(va=hex(i.address),bytes=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
styles=(R/paths[1]).read_bytes();blocks=[]
for name in ['STYLE_SUBTITLE','STYLE_HUD_SUBTITLE']:
 m=re.search(rb'CFontStyleTemplate '+name.encode()+rb'\s*\{[^}]+}',styles);assert m
 blocks.append(dict(name=name,file_offset=m.start(),raw_hex=m[0].hex(),text=m[0].decode('ascii')))
vtables=[]
for v in [0x2eeba8,0x2ec384]:vtables.append(dict(va=hex(v),file_offset=off(v),slots=[hex(x) for x in struct.unpack_from('<11I',b,off(v))]))
result=dict(scope='Source-only bounded VIDEO lifecycle and two subtitle text consumers. No patch/runtime/media writes.',inputs=inputs,original_xbe_sha256=sha(b),iso009_xbe=dict(path=str(iso.relative_to(R)),offset=91541504,size=len(patched),sha256=sha(patched),expected_writes_rebuild_equal=True,applied=applied),ranges=rr,style_blocks=blocks,vtables=vtables,kernel_time_import=dict(va='0x2d2d0c',file_offset=off(0x2d2d0c),value=hex(u(off(0x2d2d0c))),ordinal=128),storydemo=dict(text=(R/paths[0]).read_text(encoding='utf-8'),sha256=sha((R/paths[0]).read_bytes())),limits=['Static calls and possible control flow, not runtime observations.','No complete input-to-skip dispatch or font residency proof.','The wrapper ignores its audio-object argument before the kernel time call. Do not call this an audio sample playhead.','No PTS-to-clock calibration, transcript approval, Korean glyph allocation or code cave/ABI implementation.'])
raw=(json.dumps(result,indent=2,ensure_ascii=False)+'\n').encode()
if '--check' in sys.argv:assert (D/'evidence.json').read_bytes()==raw
else:
 with (D/'evidence.json').open('xb') as f:f.write(raw)
assert sha((R/'extracted/disc/default.xbe').read_bytes())==sha(b)
print(json.dumps(dict(status='PASS',ranges=len(rr),unchanged_in_009=sum(r['same_in_009'] for r in rr),original=sha(b),xbe009=sha(patched))))

