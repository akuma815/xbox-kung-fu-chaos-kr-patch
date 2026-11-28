from pathlib import Path
import hashlib,json,struct,sys
import capstone
ROOT=Path(__file__).resolve().parents[2]; W=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
b=(ROOT/'extracted/disc/default.xbe').read_bytes()
base=struct.unpack_from('<I',b,0x104)[0];n,t=struct.unpack_from('<II',b,0x11c)
secs=[struct.unpack_from('<5I',b,t-base+i*56)[1:] for i in range(n)]
def off(v):return next(f+v-a for a,s,f,z in secs if a<=v<a+min(s,z))
sel=json.loads((ROOT/'docs/development_selection_017.json').read_bytes())
with (ROOT/sel['artifact']).open('rb') as f:f.seek(91541504);current=f.read(len(b))
with next((ROOT/'original').glob('*.iso')).open('rb') as f:f.seek(91541504);original=f.read(len(b))
assert original==b
ranges=[('allocation_wrapper',0x208315,0x208323),('allocation_failure',0x208c9b,0x208cc7),('raw_factory',0x138060,0x1380d3),('raw_constructor',0x136af0,0x136de7),('destructor',0x136df0,0x136e4b),('immediate_draw',0x136f60,0x137023),('queued_draw',0x137030,0x137103),('layout_enable',0x1375e0,0x137653),('position_offset',0x137230,0x13732f),('queue_drain',0x3a420,0x3a471),('scene_queue_reset',0x15e1e8,0x15e226),('render_dispatch',0x183310,0x183426),('hud_draw_call',0x16c2c5,0x16c2d0),('start_return',0xb634b,0xb6354)]
d=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);d.detail=True
out={'scope':'source-only consumer feasibility; no hook adopted, no game patch, no full-program CFG claim','baseline_recorded_sha256':sel['sha256'],'baseline_full_hash_recomputed':False,'extent_note':'91541504 from prior inventory; extracted original XBE equality rechecked, baseline same extent read, not new filesystem verification','source_xbe_sha256':sha(b),'iso017_xbe_sha256':sha(current),'decoder':{'name':'capstone','version':capstone.__version__,'mode':'x86 32-bit; skipdata disabled'},'ranges':[]}
for name,a,z in ranges:
 raw=b[off(a):off(a)+z-a]; ins=list(d.disasm(raw,a));assert sum(i.size for i in ins)==len(raw),(name,'decode gap')
 starts={i.address for i in ins}; edges=[]
 for i in ins:
  if i.group(capstone.CS_GRP_JUMP) or i.group(capstone.CS_GRP_CALL):
   target=i.operands[0].imm if i.operands and i.operands[0].type==capstone.x86.X86_OP_IMM else None
   if target is not None and a<=target<z:assert target in starts,(name,'interior target',hex(target))
   edges.append({'site':hex(i.address),'kind':i.mnemonic,'target':hex(target) if target is not None else 'INDIRECT_UNRESOLVED'})
 out['ranges'].append(dict(name=name,start=hex(a),end=hex(z),file_offset=off(a),sha256=sha(raw),iso017_equal=raw==current[off(a):off(a)+len(raw)],hex=raw.hex(),fully_decoded=True,edges=edges,disassembly='\n'.join(f'{i.address:08x} {i.bytes.hex():24} {i.mnemonic} {i.op_str}' for i in ins)))
assert all(r['iso017_equal'] for r in out['ranges'])
fontpath='work/expanded_font_dictionary_007_three_font/assets/fe_font_simple.abc'
f=(ROOT/fontpath).read_bytes();h=struct.unpack_from('<7I',f);assert len(f)==28+24*h[6]
glyphs={struct.unpack_from('<4f3hH',f,28+24*i)[-1]:struct.unpack_from('<4f3hH',f,28+24*i) for i in range(h[6])}
text='자막 확인';missing=[c for c in text if ord(c) not in glyphs];assert not missing,missing
out['neutral_diagnostic']={'text':text,'role':'display diagnostic only; NOT translated dialogue','utf16le_nul_hex':(text+'\0').encode('utf-16le').hex(),'font_path':fontpath,'font_sha256':sha(f),'font_record_count':h[6],'missing':missing,'records':[{'character':c,'cp':ord(c),'record':glyphs[ord(c)]} for c in text],'scope':'offline repertoire on existing dictionary artifact; ISO017 font consumer reachability and runtime rendering not established by this check'}
prior=['work/conditional_outro_translation_002/drafts.json','work/conditional_dialogue_review_001/hypotheses.json','work/closing_speech_path_001/ADDENDUM_003.md','work/closing_speech_path_001/ownership_evidence_003.json','work/adventure_4star_speech_transcription_001/REPORT.md','work/global_ending_speech_inventory_001/REPORT.md','extracted/jam/global_en/fontstyle.txt']
out['prior_pins']={p:sha((ROOT/p).read_bytes()) for p in prior}
s=json.dumps(out,ensure_ascii=False,indent=2)+'\n';p=W/'consumer_evidence.json'
if '--check' in sys.argv:assert p.read_text(encoding='utf-8')==s
else:
 with p.open('w',encoding='utf-8') as f:f.write(s)
print('PASS: 14 complete instruction ranges, original/ISO017 equality, neutral Hangul repertoire; no hook adoption')


