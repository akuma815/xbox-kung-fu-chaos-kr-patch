import pathlib,sys,struct,json,hashlib
O=pathlib.Path(__file__).resolve().parent;P=O.parents[1]
sys.path.insert(0,str(O));sys.argv=['x','none'];import inspect_context as x
m=x.m;sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(m.b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
ranges=[]
for label,a,z in [('projector_constructor',0x12b770,0x12c013),('common_update',0x12c110,0x12ca3b),('speech_state_consumer',0x12d5c0,0x12da20),('scene_setup_context',0x15dee0,0x15e177),('common_update_call',0x15ea41,0x15ea5a),('intro_selector',0xb5fe0,0xb6067),('scene_record_lookup',0x727a0,0x7280c),('scene_constructor_dispatch',0x72110,0x72770),('game_context_constructor',0x1494b0,0x1494f9),('context_restore_own',0x162420,0x16243c),('context_restore_parent',0x162350,0x16241e),('scene_record_selection',0x162722,0x162747)]:
 raw=m.b[m.off(a):m.off(z)];ranges.append(dict(label=label,va=hex(a),end_va=hex(z),file_offset=m.off(a),sha256=sha(raw),hex=raw.hex(),disassembly=m.dis(a,z)))
data=[]
for label,a,z in [('intro_rows',0x364910,0x364c10),('scene_names',0x35db38,0x35db80),('adventure_scene_name',0x2e87ac,0x2e87c4),('intro_state_jump_table',0x12da20,0x12da3c),('projector_hum_name',0x2efc90,0x2efca8)]:
 raw=m.b[m.off(a):m.off(z)];data.append(dict(label=label,va=hex(a),file_offset=m.off(a),hex=raw.hex(),sha256=sha(raw)))
refs=[]
for a,s,f,z in m.secs:
 # Every overlapping DWORD in section raw bytes: candidate inventory, not decoded references.
 for off in range(f,f+z-3):
  value=struct.unpack_from('<I',m.b,off)[0]
  if 0x364910<=value<0x364c10:refs.append(dict(va=hex(a+off-f),file_offset=off,value=hex(value),surrounding_hex=m.b[max(f,off-5):off+8].hex()))
branches=[]
for target in [0x12b770,0x12c110,0x12d5c0,0xb5fe0]:
 hits=[]
 for a,s,f,z in m.secs:
  for off in range(f,f+z-5):
   if m.b[off] in (0xe8,0xe9) and a+off-f+5+struct.unpack_from('<i',m.b,off+1)[0]==target:hits.append(dict(va=hex(a+off-f),opcode=hex(m.b[off])))
 branches.append(dict(target=hex(target),candidates=hits))
old=P/'work/adventure_intro_speech_review_001';pins=json.loads((old/'artifact_hashes.json').read_text())
for name,digest in pins.items():assert sha((old/name).read_bytes())==digest,name
prior={str(old/name):digest for name,digest in pins.items()};prior[str(old/'artifact_hashes.json')]=sha((old/'artifact_hashes.json').read_bytes())
for name in ['REPORT.md','ADDENDUM_002.md','ADDENDUM_003.md','bridge_evidence_002.json']:
 p=P/'work/closing_speech_path_001'/name;prior[str(p)]=sha(p.read_bytes())
e=dict(scope='Original XBE bounded static state/scene/counter trace; not runtime, product comparison, ASR or translation.',source_xbe=str(P/'extracted/disc/default.xbe'),source_sha256=sha(m.b),ranges=ranges,data=data,raw_dword_reference_scan=refs,relative_E8_E9_scan=branches,scan_limit='Raw overlapping candidates may be opcode bytes or data. Absence excludes only literal references in these section bytes, not computed, copied, bulk-reset or indirect access.',row_section=next(dict(va=hex(a),virtual_size=s,file_offset=f,raw_size=z) for a,s,f,z in m.secs if a<=0x364930<a+s))
(O/'evidence.json').write_text(json.dumps(e,indent=2));(O/'technical_input_pins.json').write_text(json.dumps(prior,indent=2))
print('literal row candidates',refs);print('branches',branches)
