from pathlib import Path
import hashlib,struct,json,sys,capstone
R=Path(__file__).resolve().parents[2];W=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
b=(R/'extracted/disc/default.xbe').read_bytes();base=struct.unpack_from('<I',b,0x104)[0];n,t=struct.unpack_from('<II',b,0x11c)
ss=[struct.unpack_from('<9I',b,t-base+i*56) for i in range(n)]
def off(v):return next(q[3]+v-q[1] for q in ss if q[1]<=v<q[1]+min(q[2],q[4]))
sel=json.loads((R/'docs/development_selection_017.json').read_bytes())
with (R/sel['artifact']).open('rb') as f:f.seek(91541504);c=f.read(len(b))
with next((R/'original').glob('*.iso')).open('rb') as f:f.seek(91541504);o=f.read(len(b))
assert o==b
prior=json.loads((R/'work/ending_caption_consumer_002/PACKAGE_FREEZE.json').read_text(encoding='utf-8-sig'))
for p,h in prior.items():assert H((R/'work/ending_caption_consumer_002'/p).read_bytes())==h
ranges=[('text_factory',0x138060,0x1380d3),('text_constructor',0x136af0,0x136de7),('glyph_constructor',0x136150,0x1361c8),('glyph_setter',0x136240,0x136326),('sprite_constructor',0x387c0,0x3890a),('sprite_geometry',0x37bd0,0x37c93),('sprite_textures',0x38950,0x38a66),('stable_state_loop',0x1a1620,0x1a1675),('frame_submit_and_dispatch',0x1a1cd0,0x1a1da4),('scene_scheduler',0x15ea80,0x15ece5),('scene_hud_submit',0x15ecf0,0x15ed7f),('closing_constructor',0x44e50,0x451ce),('closing_noop_draw',0x44750,0x44751),('closing_dispatch_branch',0x7241e,0x72456),('scheduler_dispatch',0x183310,0x183426),('queue_drain',0x3a420,0x3a471),('text_queue_submit',0x137030,0x137103),('frame_update',0x1a1c10,0x1a1cc7)]
d=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);d.detail=True
out={'scope':'source-only phase and feasibility contract; no adopted hook','source_xbe_sha256':H(b),'iso017_xbe_sha256':H(c),'image_comparison':'same prior inventory extent, full image hash and fresh filesystem traversal not recomputed','ranges':[],'tables':[]}
for name,a,z in ranges:
 raw=b[off(a):off(a)+z-a];ins=list(d.disasm(raw,a));assert sum(i.size for i in ins)==len(raw),(name,'decode gap')
 starts={i.address for i in ins};edges=[]
 for i in ins:
  if i.group(capstone.CS_GRP_JUMP) or i.group(capstone.CS_GRP_CALL):
   target=i.operands[0].imm if i.operands and i.operands[0].type==capstone.x86.X86_OP_IMM else None
   if target is not None and a<=target<z:assert target in starts,(name,'interior target',hex(target))
   edges.append(dict(site=hex(i.address),op=i.mnemonic,target=hex(target) if target is not None else 'INDIRECT'))
 assert raw==c[off(a):off(a)+len(raw)]
 out['ranges'].append(dict(name=name,start=hex(a),end=hex(z),file_offset=off(a),sha256=H(raw),iso017_equal=True,hex=raw.hex(),edges=edges,disassembly='\n'.join(f'{i.address:08x} {i.bytes.hex():24} {i.mnemonic} {i.op_str}' for i in ins)))
for name,a,size in [('scheduler_buckets',0x34fed0,24*16),('closing_vtable',0x3083a8,12*4),('dispatch_jump_table',0x183428,12*4)]:
 raw=b[off(a):off(a)+size];assert raw==c[off(a):off(a)+size]
 out['tables'].append(dict(name=name,va=hex(a),size=size,file_offset=off(a),hex=raw.hex(),sha256=H(raw),iso017_equal=True,words=list(struct.unpack('<'+'I'*(size//4),raw))))
assert struct.unpack_from('<4I',b,off(0x34ffe0))==(0,1,0,0)
assert struct.unpack_from('<II',b,off(0x3083a8)+0x14)==(0x44750,0x44750)
assert struct.unpack_from('<I',b,off(0x183428)+10*4)[0]==0x1833ea
out['exact_chain']=['1A1620 stable-state iteration -> 1A1CD0 once','1A1CD0 resets all 24 scheduler bucket counts','owner+0C & 66 -> 15ECF0 -> closing vtable+14 noop -> nonnull HUD call 16C270','same owner+0C & 66 -> 15EA80 -> closing vtable+18 noop','bucket17 current<capacity1 -> type10 insertion','15ECE0 tail jump 183310 -> type10 jump table target1833EA -> push1,queue; call3A420','3A420 snapshots queue+14 once; invokes queued sprites; resets count']
out['sections']=[dict(name=b[q[5]-base:b.index(0,q[5]-base)].decode(),flags=hex(q[0]),va=hex(q[1]),virtual_size=q[2],file_offset=q[3],raw_size=q[4]) for q in ss]
out['prior_pins']={p:H((R/p).read_bytes()) for p in ['work/ending_caption_consumer_002/PACKAGE_FREEZE.json','work/video_subtitle_offline_harness_001/REPORT.md','work/video_subtitle_offline_harness_001/HEADER_REPORT.md','work/video_subtitle_offline_harness_001/RESIDENCY_REPORT.md']}
p=W/'phase_evidence.json';s=json.dumps(out,indent=2)+'\n'
if '--check' in sys.argv:assert p.read_text()==s
else:
 with p.open('w') as f:f.write(s)
print('PASS 18 code ranges + 3 tables original/ISO017; previous002 freeze unchanged')

