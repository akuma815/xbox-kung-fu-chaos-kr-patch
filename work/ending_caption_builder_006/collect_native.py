"""Read-only actual017 analysis; creates/checks only006 JSON evidence. Run python -B collect_native.py [--check]."""
from inspect_native import *
sel=json.loads((R/'docs/development_selection_017.json').read_bytes())
with (R/sel['artifact']).open('rb') as f:f.seek(91541504);c=f.read(len(b))
assert H(c)=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce'
old=json.loads((R/'work/ending_caption_builder_005/native_resource_evidence.json').read_bytes())
ranges=[(q['name'],int(q['start'],16),int(q['end'],16)) for q in old['ranges']]
ranges += [('layout_caller_full',0x140210,0x14027b),('layout_caller_setup',0x13e852,0x13e8a5),('layout_caller_setup2',0x140ba8,0x140beb),('layout_caller_setup3',0x1521dd,0x152217),('named_group_unload',0x1946a0,0x19479c),('release_dispatch_code',0x194930,0x1949f7),('glyph_setter',0x136240,0x136326),('glyph_search',0x136330,0x13638b),('glyph_rescale',0x136390,0x1363fa),('glyph_alpha',0x136470,0x1364ec),('sprite_color',0x14e00,0x14e2b),('float_to_int',0x17a630,0x17a63d),('round_exception_dispatch',0x20c22d,0x20c2cd),('sprite_draw',0x38a70,0x390d6),('sprite_shader1',0x390e0,0x39110),('sprite_shader2',0x39110,0x39150),('sprite_submit',0x391c0,0x391e9),('sprite_texture_stage',0x391f0,0x393c6)]
out={'scope':'Bounded actual017 static analysis; no native execution, product changes or full-program reference completeness','actual017_xbe_sha256':H(c),'source_xbe_sha256':H(b),'selected_image':sel['artifact'],'extent_offset':91541504,'fresh_disc_traversal':False,'full_iso_hash_recomputed':False,'decoder':capstone.__version__,'ranges':[]}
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
assert H(g)==a['group_sha256']
found=[]
for i in range(struct.unpack_from('<I',g,544)[0]):
 o=556+28*i;np=o+struct.unpack_from('<I',g,o+4)[0];name=g[np:g.index(0,np)].decode()
 if name=='fe_font_simple.abc':
  sector,size=struct.unpack_from('<II',g,o+8);abc=g[sector*2048:sector*2048+size];assert H(abc)==a['abc_sha256'];found.append((o,abc))
assert len(found)==1
o,abc=found[0];fallback=abc[28:52];records=[{'original_index':0,'compact_index':0,'role':'original fallback, not part of selected text','codepoint':struct.unpack_from('<H',fallback,22)[0],'raw_hex':fallback.hex(),'sha256':H(fallback)}]
for j,r in enumerate(sorted(a['records'],key=lambda r:r['codepoint']),1):
 raw=abc[r['offset']:r['offset']+24];assert raw.hex()==r['raw_hex'];records.append({'original_index':r['index'],'compact_index':j,'role':'selected diagnostic','codepoint':r['codepoint'],'raw_hex':raw.hex(),'sha256':H(raw)})
raw=b''.join(bytes.fromhex(r['raw_hex']) for r in records)
assert len(raw)==144 and records[1]['codepoint']==32
plan={'status':'DESIGN_ONLY_NOT_IMPLEMENTED','source_abc_sha256':H(abc),'source_group_sha256':H(g),'baseline_arena_bytes':2960,'compact_table_offset':2960,'compact_table_bytes':144,'proposed_arena_bytes':3104,'alignment':16,'records':records,'compact_table_sha256':H(raw),'private_ABC_header_required':False,'field_changes':{'each glyph+0x108':'arena+2960+24*compact_index for that exact codepoint','each glyph+0x100':'arena+2960, never original ABC payload','each glyph+0xF8':'6, not original998','each glyph+0xF4':a['abc_header'][1],'each glyph+0xFC':'Keep copied scalar from original header, not a pointer; no supported consumer in declared path','owner+0x14':'Zero, remove borrowed descriptor pointer and ABC Resource ownership entirely'},'allowed_entry_points':['Initial object-specific layout1375E0, private unpublished object, second stack argument0','Queued draw137030 with exact float1.0, followed immediately by original index1 drain','Private retire/reclaim, never native object destructors'],'rejected_operations':['Text/glyph changes and native glyph setter136240 or search136330 as public interfaces','Control parser mode or native control glyph136570, which needs larger than0x118 glyph storage','Native manager registration, text factory, constructors and destructors','Arbitrary alpha/scale calls, unsupported native methods or unknown codepoints'],'fallback_semantics':'Original record0 preserved separately; binary search checks selected sorted indices1..5 and falls back to original0. This preserves lookup results for only the five selected codepoints and native missing-glyph fallback, not original full repertoire. Unknown text rejected before any setter.','proof_limit':'No native byte execution, allocation implementation, complete program reference inventory, publication path or runtime resource ownership proof.'}
release_table=struct.unpack_from('<7I',c,off(0x1949f8));resource_type=struct.unpack_from('<H',g,o+20)[0]
assert resource_type==7 and release_table[6]==0x19499d
out['group_binding']={'directory_record_offset':o,'record_hex':g[o:o+28].hex(),'group_type':struct.unpack_from('<I',g,540)[0],'resource_type':resource_type,'release_dispatch_table':[hex(x) for x in release_table],'actual_ABC_release_target':'0x19499D','semantic':'type7 payload is passed to208331, descriptor count decremented, payload zeroed; no count guard in named group unload or release dispatch'}
out['prior_pins']={p:H((R/p).read_bytes()) for p in ['work/ending_caption_builder_005/native_resource_report.md','work/ending_caption_builder_005/native_resource_evidence.json','work/ending_caption_builder_004/asset_bindings.json','docs/development_selection_017.json']}
# Bounded ESP accounting; known RET-immediate callees, not an ISA emulator.
delta=0; accesses=[]
for i in d.disasm(c[off(0x1376f0):off(0x137ace)],0x1376f0):
 for op in i.operands:
  if op.type==capstone.x86.X86_OP_MEM and op.mem.base==capstone.x86.X86_REG_ESP and delta+op.mem.disp>=4:
   accesses.append({'site':hex(i.address),'instruction':i.mnemonic+' '+i.op_str,'entry_esp_offset':delta+op.mem.disp})
 if i.mnemonic=='push':delta-=4
 if i.mnemonic=='pop':delta+=4
 if i.mnemonic in ('sub','add') and i.operands[0].type==capstone.x86.X86_OP_REG and i.operands[0].reg==capstone.x86.X86_REG_ESP:
  delta+=(1 if i.mnemonic=='add' else -1)*i.operands[1].imm
 if i.mnemonic=='call':delta+={0x137330:24,0x136400:12,0x136470:4}.get(i.operands[0].imm,0)
assert delta==0 and all(q['entry_esp_offset']==8 for q in accesses)
out['layout_stack_input_audit']={'scope':'Bounded static ESP offsets using known callee RET sizes. Not native execution. Branch paths keep the same stack depth at joins.','input_at_entry_esp_plus4_read':False,'final_delta':delta,'caller_parameter2':'Forwarded into first layout-body stack slot; incoming value unused. Observed callers pass0.','accesses':accesses}
for name,value in [('native_continuation_evidence.json',out),('owned_metrics_plan.json',plan)]:
 payload=json.dumps(value,indent=2)+'\n';p=W/name
 if '--check' in sys.argv:assert p.read_text(encoding='utf-8')==payload
 else:
  with p.open('x',encoding='utf-8') as f:f.write(payload)
 print(name,H(p.read_bytes()))
print(len(ranges),'bounded ranges; actual017 ABC type7 unload and fallback confirmed')
