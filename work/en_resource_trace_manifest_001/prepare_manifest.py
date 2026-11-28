from pathlib import Path
import json, hashlib
R=Path(__file__).resolve().parents[2]; W=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def load(p): return json.loads((R/p).read_text(encoding='utf-8-sig'))
plan=load('work/ending_diagnostic_plan_001/address_schema.json')
idpath='work/guest_xbe_identity_manifest_001/identity_manifest.json'
identity=load(idpath)
assert H((R/idpath).read_bytes())=='71a64c1a80eab150cc63dc8b4961d330db04f59a39baca2eb8477cf27698693e'
b=identity['baseline']
with (R/b['iso_path']).open('rb') as f:
 f.seek(b['xbe_iso_offset']); xbe=f.read(b['xbe_bytes'])
assert H(xbe)==b['xbe_sha256']
def at(a,n):
 matches=[s for s in identity['disk_mapping']['sections'] if int(s['virtual_address'],16)<=a and a+n<=int(s['file_backed_virtual_end_exclusive'],16)]
 assert len(matches)==1
 s=matches[0]; o=int(s['raw_offset'],16)+a-int(s['virtual_address'],16)
 return xbe[o:o+n]
sources=['work/ending_diagnostic_plan_001/'+n for n in ['address_schema.json','event_log_schema.json','PROTOCOL_DRAFT.md']]+[idpath]
evidence=[]
for pkg,filename in [('007','sprite_consumer_evidence.json'),('008','texture_lifetime_evidence.json'),('009','prepublication_evidence.json')]:
 path=f'work/ending_caption_builder_{pkg}/{filename}'; sources.append(path); doc=load(path)
 for r in doc['ranges']:
  if r['name'] not in ['completion_dispatch','group_dictionary_load','dictionary_reader','native_reader','wrapper_create','raster_create','native_texture_allocate','compressed_raster_allocate','raster_extension_registration','frame_owner_loop','raster_destructor']: continue
  raw=at(int(r['start'],16),int(r['end'],16)-int(r['start'],16))
  assert H(raw)==r['sha256'], r['name']
  evidence.append({'source':path,'range':r['name'],'start':r['start'],'end':r['end'],'sha256':H(raw),'actual017_slice_reverified':True,'listing':r['listing']})
for point in plan['points']:
 assert at(int(point['va'],16),len(bytes.fromhex(point['expected_instruction_hex']))).hex()==point['expected_instruction_hex']
sources += ['work/ending_diagnostic_client_003/diagnostic_client.py','work/ending_diagnostic_client_003/README.md','work/ending_rsp_discovery_adapter_002/discovery_adapter.py','work/isolated_entry_trial_003/OUTCOME.json','work/isolated_entry_trial_003/runtime_4a5ed6d222a04067a8a4ee64f7961ed6.json']
for p in sources: assert (R/p).is_file(),p
manifest={
 'schema_version':1,'status':'FILE_ONLY_FIRST_CAPTURE_PREPARATION_NOT_RUNTIME_READY',
 'baseline':b,'source_pins':{p:H((R/p).read_bytes()) for p in sources},
 'prior_entry_evidence':{'result':'ENTRY_IDENTITY_REMOVAL_OBSERVED','scope':'Seven bounded code reads at entry; not an EN trace or whole-ISO/guest-thread proof. Pure identity result observed_unattested is distinct from enclosing runtime transport provenance. Raw stop text not retained; accepted natural T05 code path is evidence. All previous instances consumed; do not reuse.','full_iso_hash_recomputed':False},
 'protocol_foundation':{'existing_parser':'work/ending_diagnostic_client_003/diagnostic_client.py','existing_adapter':'work/ending_rsp_discovery_adapter_002/discovery_adapter.py','contract':'Reuse negotiated read_registers and received-stop parsing; select only listed scalar registers. Existing exact 50-register packet is 344 bytes, not 28; 28 is maximum persisted selected-register payload. Never issue ? or D; no command retransmission after uncertain control. This package provides no transport adapter or new live enable switch.'},
 'active_scope':{'mode':'register_only_first_reader_candidate','events':['reader_return','dictionary_return'],'one_structural_candidate_not_one_qualified_EN':True,'guest_memory_reads_enabled':False,'runtime_adapter_implemented':False,'live_connector_modified':False,'qualified_EN_possible':False,'qualified_frame_possible':False},
 'limits':dict(plan['bounds'], maximum_total_guest_read_bytes_including_rejections=32768, register_only_guest_read_bytes=0, maximum_selected_register_bytes_persisted_per_event=28, maximum_total_selected_register_bytes_persisted=1792, existing_negotiated_register_packet_bytes=344, maximum_total_register_packet_bytes=22016),
 'active_event_plans':[
 {'event':'reader_return','pc':'0x1F5592','instruction_hex':'83c40c','registers':['EIP','ESP','EAX','EBX','EBP','ESI','EDI'],'phase':'P=ESP before ADD ESP,12. EAX nonzero means reader success only. EBX/EBP are descriptor/job-cursor candidates; ESI dictionary candidate; EDI stream candidate. Do not dereference any of them.','max_guest_bytes':0},
 {'event':'dictionary_return','pc':'0x1947E9','instruction_hex':'8d542430','registers':['EIP','ESP','EAX','EBX','EBP'],'phase':'C=ESP; require C=P+0x30 with no wrap and equal EBX/EBP. EAX result before descriptor+0x10 write. Same stack is not guest-thread proof.','max_guest_bytes':0}],
 'guarded_sparse_stack_preparation':{'enabled':False,'reason':'No verified ordinary guest stack mapping / non-MMIO read adapter tied to this stopped context. Exact compiler offsets alone are not a memory-domain proof. Offline synthetic fixtures exercise decoding only.',
 'reader_order':[{'offset':44,'size':4,'equals':0x1947E9},{'offset':104,'size':4,'equals':0x17520A},{'offset':4,'size':4,'equals':'P+0x20'},{'offset':0,'size':4,'meaning':'stream argument, compare EDI'},{'offset':8,'size':4,'meaning':'chunk size scalar'},{'offset':32,'size':4,'only_if':'EAX!=0 and all earlier guards passed','meaning':'wrapper pointer value only, no dereference'}],
 'dictionary_order':[{'offset':56,'size':4,'equals':0x17520A}],
 'max_reader_bytes':24,'max_dictionary_bytes':4,'no_contiguous_stack_dump':True,'on_failure':'Stop reads immediately, aggregate reason only. Missing bytes remain unknown. A failed reader never permits reading its output slot.',
 'stale_offsets_rejected':'At replacement entry S=P-4 guards +0x30/+0x6C; at post-cleanup ESP=P+12 guards +0x20/+0x5C. Neither is accepted at 0x1F5592.'},
 'deferred_EN_qualification':plan['eligibility'],
 'deferred_read_order':[
 {'step':1,'read':'job count at 0x382478, 4 bytes','guard':'Actual stopped source phase, verified mapped image data range and checked arithmetic; no broad image-range whitelist.'},
 {'step':2,'read':'EBP-0x40 exact 16 bytes global_en.group plus NUL (15+1? verify name length in decoder)','guard':'Count, cursor alignment/stride and full target job extent within independently established static job-array capacity. Count alone is not allocation capacity. Persist match only.'},
 {'step':3,'read':'EBP 4 bytes group pointer, EBP+0xC signed 2 bytes descriptor index','guard':'Same proven live job extent. Pointer values confer no dereference permission.'},
 {'step':4,'read':'group+0x220 count 4, group+0x224 descriptor-array pointer 4','guard':'Proven live allocation extent and mapped ordinary RAM for this exact group; currently missing.'},
 {'step':5,'read':'descriptor+0 hash4,+8 sector4,+0xC length4,+0x14 signed type2','guard':'Proven live descriptor-array extent, signed index>=0<count, checked index*0x1C, EBX exact, hash0x5EF60DA1 sector2 length3607720 type4 before overwrite.'},
 {'step':6,'read':'wrapper+0 raster4,+4 dictionary4,+0x10 name15,+0x54 refcount4','guard':'Reader successful, output argument exact local slot, output nonnull, allocation extent/lifetime independently validated. Exact fe_font_simple NUL is 15 bytes. dictionary0, count1. Never on failed return.'},
 {'step':7,'read':'dispatch slots0x393730/0x3936DC 4 each; extension-offset0x393670 4; raster-extension primary/secondary4 each','guard':'Mapped pinned data slots plus independently proven live raster allocation extent, verified plugin-size0x18 and overflow-free extension offset. No generic RAM bounds.'},
 {'step':8,'read':'native+0 header4,+8 serial4,+0xC format4,+0x10 size4','guard':'Exact primary nonnull, secondary0, independently validated live 0x14-byte native header allocation. No native+4 texel pointer read. Decode type/count only; shape remains unresolved until verified native decoder.'},
 {'step':9,'read':'dictionary_return registers and guarded C+0x38 only','guard':'Same invocation candidate; on EAX0 retire all wrapper/raster/native dereference permissions immediately. Success alone is not exclusive ownership.'}],
 'pointer_domains':{
 'job':'Static cursor arithmetic observed 0x175118/0x175245, stride0x54. No audited hard allocation-capacity symbol; reject dynamic count as sole bound.',
 'group_descriptor':'Consumer proves offsets0x220/0x224 and stride0x1C, not mapping/allocation/lifetime of live values.',
 'wrapper':'0x1EFF00 invokes allocator callback at0x3937C0 using runtime size from [global+0x393688]; minimum accessed extent0x58, not an audited live allocation map.',
 'raster':'0x1F2B10 invokes same callback using runtime size [global+0x3936E0]; registration0x1F1470 requests0x18 plugin bytes and stores returned offset0x393670. No fixed whole-raster extent invented.',
 'native':'0x2BAA61 pushes0x14 then0x40 to0x1D8DAC; source initializes header fields through+0x10. Separate texel allocator import0x2D2CA8 and address mask do not define a generic readable native-pointer range.',
 'stack':'P/C are captured address scalars. No guessed FS offset, kernel traversal, mapping or memory read implicit in arithmetic.',
 'frame_queue':'Owner/queue consumers do not prove live allocation capacity. Deferred until mapped extent and lifetime are established.'},
 'deferred_continuation':plan['points'][2:],
 'continuation_status':'Not armed by active decoder. Requires qualified EN transaction and verified guest-thread mapping, mapped live owner/queue extents, complete reentry/gap coverage. Preserve one frame and one index1 drain, 64 total events/512 guest bytes each. Unknown stays unknown.',
 'release_policy':'Natural observation only; no forced destructor/unload/quit. Never dereference native after Release. No matching release in bounded window -> UNRESOLVED.',
 'claim_limits':['No EN identification from register values or stack guards alone.','No vCPU identifier is Xbox guest-thread identity.','No observed non-overlap proves universal concurrency safety.','No loader acceptance, Hangul visibility, full localization, natural AV timing or runtime readiness claim.']}
# Exact name size is derived rather than guessed.
manifest['deferred_read_order'][1]['read']=f"EBP-0x40 exact {len(b'global_en.group'+bytes([0]))} bytes global_en.group plus NUL"
for name,obj in [('manifest.json',manifest),('source_evidence.json',{'status':'STATIC_FILE_ONLY','ranges':evidence})]:
 (W/name).write_text(json.dumps(obj,indent=2)+'\n',encoding='utf-8')
print('Verified actual017 XBE slice and',len(evidence),'source ranges; no runtime operation. Manifest written.')
