"""Read-only placement study. Simulates an inert layout in RAM, never emits XBE/ISO.
The complete native diagnostic is NOT specified: initialization remains unresolved.
"""
from pathlib import Path
import struct,json,hashlib,sys,capstone
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2];W=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
U=lambda b,o:struct.unpack_from('<I',b,o)[0]
P=lambda b,o,v:struct.pack_into('<I',b,o,v)
B=0x10000;TABLE=0x36c;LO=0x6b4;HI=0xab6;SHIFT=0x38
source=(R/'extracted/disc/default.xbe').read_bytes()
assert H(source)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
selection=json.loads((R/'docs/development_selection_017.json').read_text())
with (R/selection['artifact']).open('rb') as f:f.seek(91541504);b=f.read(len(source))
assert H(b)=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce'
assert len(b)==0x37c000 and U(b,0x104)==B and U(b,0x108)==0x1000 and U(b,0x11c)==15 and U(b,0x120)==B+TABLE
ss=[struct.unpack_from('<9I',b,TABLE+56*i) for i in range(15)]
def off(v):return next(s[3]+v-s[1] for s in ss if s[1]<=v<s[1]+min(s[2],s[4]))
sections=[]
for i,s in enumerate(ss):
    nameoff=s[5]-B;name=b[nameoff:b.index(0,nameoff)].decode()
    old=struct.unpack_from('<9I',source,TABLE+56*i)
    assert old==s
    raw=b[s[3]:s[3]+s[4]]
    assert hashlib.sha1(struct.pack('<I',len(raw))+raw).digest()==b[TABLE+56*i+36:TABLE+56*i+56]
    sections.append(dict(index=i,name=name,descriptor_offset=TABLE+56*i,descriptor_sha256=H(b[TABLE+56*i:TABLE+56*i+56]),flags=hex(s[0]),va=hex(s[1]),virtual_size=hex(s[2]),virtual_end=hex(s[1]+s[2]),raw_offset=hex(s[3]),raw_size=hex(s[4]),raw_end=hex(s[3]+s[4]),virtual_gap_to_next=(ss[i+1][1]-s[1]-s[2] if i<14 else None),raw_sha256=H(raw),source_raw_equal=raw==source[s[3]:s[3]+s[4]]))
assert b[LO:0x1000]==source[LO:0x1000]

# All final-byte sources are prepared before the write set is applied.
newva=0x3a3000;newraw=len(b);page=0x1000;owner=newva;wrapperva=newva+0x900
t=json.loads((R/'work/ending_caption_builder_007/fixed_sprite_template.json').read_text(encoding='utf-8'))
payload=bytearray(page);payload[:2304]=bytes.fromhex(t['template_hex'])
for reloc in t['relocations']:
    if reloc['kind']=='owned_geometry':P(payload,reloc['offset'],owner+reloc['target_offset'])
    else:assert reloc['kind']=='primary_texture' and U(payload,reloc['offset'])==0
assert U(payload,0)==0 and U(payload,24)==0 # Inert, unarmed; no fabricated live resource.
wr=json.loads((R/'work/ending_caption_builder_008/wrapper_review.json').read_text())
code=bytearray.fromhex(wr['review_cases'][0]['hex'])
P(code,10,owner);P(code,111,(0x3a420-(wrapperva+115))&0xffffffff)
payload[0x900:0x973]=code
d=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);d.detail=True
decoded=list(d.disasm(code,wrapperva));assert len(decoded)==38 and sum(i.size for i in decoded)==115
assert decoded[4].op_str==f'esi, {hex(owner)}' and decoded[-1].operands[0].imm==0x3a420
hook=b'\xe8'+struct.pack('<I',(wrapperva-0x183402)&0xffffffff)
assert b[off(0x1833fd):off(0x1833fd)+5]==bytes.fromhex('e81e70ebff')
assert list(d.disasm(hook,0x1833fd))[0].operands[0].imm==wrapperva

# Compose the overlapping metadata move and new descriptor as ONE writer.
header=bytearray(b[:0x1000]);header[LO+SHIFT:HI+SHIFT]=b[LO:HI]
newdigest=hashlib.sha1(struct.pack('<I',page)+payload).digest()
header[LO:LO+56]=struct.pack('<9I',7,newva,page,newraw,page,B+0xaf0,0,B+0xaf6,B+0xaf6)+newdigest
header[0xaf0:0xaf6]=b'.kcap\0';header[0xaf6:0xaf8]=bytes(2)
fields=[0x14c,0x150,0x154,0x164,0x168,0x16c,0x170]+[TABLE+56*i+j for i in range(15) for j in (20,28,32)]
for o in fields:
    assert B+LO<=U(b,o)<B+HI
    P(header,o,U(b,o)+SHIFT)
P(header,0x11c,16);P(header,0x10c,newva+page-B)
text=bytearray(b[ss[0][3]:ss[0][3]+ss[0][4]])
text[off(0x1833fd)-ss[0][3]:off(0x1833fd)-ss[0][3]+5]=hook
textdigest=hashlib.sha1(struct.pack('<I',len(text))+text).digest()

writes=[];values=[]
def write(name,offset,data,why):
    expected=b[offset:offset+len(data)] if offset<len(b) else b''
    assert offset<=len(b) and (offset+len(data)<=len(b) or offset==len(b))
    writes.append(dict(writer=name,coordinate='XBE file offset',offset=offset,size=len(data),expected_source_sha256=H(expected),expected_source_hex=(expected.hex() if len(expected)<=20 else None),final_sha256=H(data),final_hex=(data.hex() if len(data)<=20 else None),purpose=why))
    values.append((offset,bytes(data)))
for o in fields:write('header_pointer_'+hex(o),o,header[o:o+4],'Relocate one declared typed metadata pointer by 0x38')
write('section_count',0x11c,header[0x11c:0x120],'15 to 16 sections')
write('image_virtual_extent',0x10c,header[0x10c:0x110],'Extend only the hypothetical image extent')
write('composed_header_metadata_and_descriptor',LO,header[LO:0xaf8],'Single composed writer: source-based metadata move, new descriptor, name and page counters')
write('diagnostic_hook',off(0x1833fd),hook,'Replace one complete shared CALL; index guards remain inside wrapper')
write('text_digest',TABLE+36,textdigest,'Digest of final text bytes, after planned hook, derived before application')
write('appended_inert_section',newraw,payload,'Append one owned page with initialized data, wrapper and unresolved initialization area left zero/unreachable')
ordered=sorted(values)
assert all(a+len(v)<=c for (a,v),(c,z) in zip(ordered,ordered[1:]))
candidate=bytearray(b)
for o,data in ordered:
    if o==len(candidate):candidate.extend(data)
    else:candidate[o:o+len(data)]=data
assert len(candidate)==len(b)+page
covered=set()
for o,data in values:covered.update(range(o,o+len(data)))
diff=[i for i in range(len(candidate)) if i>=len(b) or candidate[i]!=b[i]]
assert all(i in covered for i in diff)
inverse=bytearray(candidate[:len(b)])
for o,data in values:
    if o<len(b):inverse[o:o+len(data)]=b[o:o+len(data)]
assert inverse==b
for i,s in enumerate(ss):
    final=candidate[s[3]:s[3]+s[4]]
    if i==0:assert final==text
    else:assert final==b[s[3]:s[3]+s[4]]
    assert hashlib.sha1(struct.pack('<I',len(final))+final).digest()==candidate[TABLE+56*i+36:TABLE+56*i+56]
assert hashlib.sha1(struct.pack('<I',page)+candidate[newraw:newraw+page]).digest()==candidate[LO+36:LO+56]
assert candidate[0xb80:0x1000]==b[0xb80:0x1000] and candidate[4:0x104]==b[4:0x104]

# Reclassify only byte-pattern facts; do not convert a numeric match into a pointer.
hits=[]
for o in range(len(b)-3):
    value=U(b,o)
    if B+LO<=value<B+0xb80:
        kind='declared_typed_pointer' if o in fields else ('section_raw_size_not_pointer' if o==0x494 else 'unclassified_numeric_match')
        hits.append(dict(offset=o,value=value,classification=kind,preceding_E8_E9=(o>0 and b[o-1] in (0xe8,0xe9)),relative_interpretation_target=(hex((o-1+0x10000+5+struct.unpack_from('<i',b,o)[0])&0xffffffff) if o<0x2228e0 and o>0 and b[o-1] in (0xe8,0xe9) else None)))
residual=[h for h in hits if h['classification']=='unclassified_numeric_match' and 0x10aee<=h['value']<0x10b80]
source_pins={p:H((R/p).read_bytes()) for p in ['work/video_subtitle_offline_harness_001/header_model.py','work/video_subtitle_offline_harness_001/header_evidence.json','work/video_subtitle_offline_harness_001/header_operand_audit.json','work/ending_caption_builder_007/fixed_sprite_template.json','work/ending_caption_builder_008/wrapper_review.json','docs/development_selection_017.json']}
pe=0xb80+U(b,0xb80+0x3c);pe_n=struct.unpack_from('<H',b,pe+6)[0];pe_opt=struct.unpack_from('<H',b,pe+20)[0];pe_tab=pe+24+pe_opt;pe_end=pe_tab+40*pe_n
assert (pe,pe_n,pe_opt,pe_tab,pe_end)==(0xc70,16,0xe0,0xd68,0xfe8)
capacity={'status':'DUPLICATE_TABLE_HEADER_TAIL_REJECTED_CAPACITY','size_of_headers':0x1000,'DOS_MZ_offset':0xb80,'fixed_header_PE_pointer_field':0x13c,'fixed_header_PE_pointer_value':U(b,0x13c),'PE_signature_offset':pe,'PE_optional_header_bytes':pe_opt,'PE_section_count':pe_n,'PE_section_table_range':[pe_tab,pe_end],'header_tail_range':[pe_end,0x1000],'header_tail_bytes':0x1000-pe_end,'duplicate_XBE_table_bytes':16*56,'minimum_table_name_one_counter_bytes':16*56+6+2,'separate_residual_range':[HI,0xb80],'separate_residual_bytes':0xb80-HI,'first_text_va':ss[0][1],'header_growth_to_0x2000_virtual_overlap':[0x11000,0x12000],'zero_observation_is_not_free_space':True,'counter_alias_evidence':[{'section':sections[i]['name'],'head_pointer':hex(ss[i][7]),'tail_pointer':hex(ss[i][8]),'same_page':((ss[i][1]>>12)==((ss[i][1]+ss[i][2]-1)>>12))} for i in [10,12]]}
# One final bounded comparison: expanding the actual existing save-image section.
last=ss[-1];last_raw=b[last[3]:last[3]+last[4]]
assert last_raw[:4]==b'XPR0' and U(last_raw,4)==0x1000 and U(last_raw,8)==0x800
comparison_ranges=[]
for label,a,z in [('resource_name_setup',0x1db97a,0x1db99e),('save_image_dispatch',0x1dbb1d,0x1dbb40),('section_export_helper',0x1db74d,0x1db834),('section_name_lookup',0x1dc3e4,0x1dc44b),('section_load_unload_and_size',0x1dc44b,0x1dc494)]:
    raw=b[off(a):off(a)+z-a];original=source[off(a):off(a)+z-a];assert raw==original
    ins=list(d.disasm(raw,a));assert sum(i.size for i in ins)==len(raw)
    bounds={i.address for i in ins}
    for i in ins:
        if i.mnemonic.startswith('j') and i.operands[0].type==capstone.x86.X86_OP_IMM:
            target=i.operands[0].imm
            if a<=target<z:assert target in bounds
    comparison_ranges.append({'name':label,'start':hex(a),'end':hex(z),'sha256':H(raw),'original_actual017_equal':True,'listing':[f'{i.address:08x} {i.bytes.hex()} {i.mnemonic} {i.op_str}' for i in ins]})
def cstring(v):
    o=off(v);return b[o:b.index(0,o)].decode()
assert cstring(0x2d356c)=='$$XSIMAGE' and cstring(0x2d34c8)=='\\SaveImage.xbx'
last_alternative={'status':'REJECTED_FOR_THIS_DIAGNOSTIC_SCOPE','existing':{'name':'$$XSIMAGE','flags':'0x38','va':hex(last[1]),'virtual_size':hex(last[2]),'virtual_end':hex(last[1]+last[2]),'raw_offset':hex(last[3]),'raw_size':hex(last[4]),'raw_end':hex(last[3]+last[4]),'raw_sha256':H(last_raw),'embedded_magic':'XPR0','embedded_total_size':U(last_raw,4),'embedded_header_size':U(last_raw,8)},'same_appended_page_expansion_example':{'virtual_size':'0x3000','virtual_end':'0x3A44A0','raw_size':'0x3000','raw_end':'0x37D000','new_payload_va':'0x3A34A0','new_wrapper_va':'0x3A3DA0','existing_raw_bytes_can_be_preserved':True,'existing_resource_size_cannot_be_preserved_in_descriptor':True},'actual_consumer':{'section_literal_va':'0x2D356C','section_lookup_call':'0x1DB999 -> 0x1DC3E4','handle_saved_at':'EBP-0x1C','dispatch':'0x1DBB28..0x1DBB38 passes SaveImage path and that handle to 0x1DB74D','path_literal_va':'0x2D34C8','path':cstring(0x2d34c8),'load':'0x1DB7E6 -> 0x1DC44B uses native import and returns descriptor+4','size':'0x1DB7F5 -> 0x1DC48A returns descriptor+8','file_output':'0x1DB7FA..0x1DB806 passes returned size and loaded address to import[0x2D2CD0]','file_output_import_value':hex(U(b,off(0x2d2cd0))),'unload':'0x1DB811 -> 0x1DC46C uses native import','lookup_header_access':'0x1DC3FC/0x1DC402 load count and table from 0x1011C/0x10120; this specific consumer does not hardcode old table address'},'bounded_ranges':comparison_ranges,'reason':['Keeping flags 0x38 does not establish preload/executable behavior and the existing exporter may load/unload the section.','Changing 0x38 to 0x07 toggles all six low flag bits, changing inserted-resource/read-only/preload/executable/writable semantics.','Expanding descriptor size from 0x1000 to 0x3000 changes the count consumed by the SaveImage output path, exporting diagnostic tail bytes while embedded XPR total remains 0x1000.','Virtual-only or raw-only growth does not provide a mapped initialized executable region while preserving the existing consumer contract.','Avoiding these consequences would need extra consumer/kernel/format changes, which is a broader redesign, not the smaller placement alternative.'],'runtime_or_save_file_accessed':False}
out={'status':'STRUCTURAL_INERT_SIMULATION_PASS_COMPLETE_DIAGNOSTIC_PLAN_BLOCKED','actual017_xbe_sha256':H(b),'original_xbe_sha256':H(source),'source_image':selection['artifact'],'source_image_extent':{'offset':91541504,'bytes':len(b)},'full_iso_hash_repeated':False,'prior_pins':source_pins,'sections':sections,'duplicate_table_capacity':capacity,'last_existing_section_alternative':last_alternative,'header_metadata_source':{'offset':LO,'bytes':HI-LO,'sha256':H(b[LO:HI]),'source_original_equal':True,'shift':SHIFT,'typed_pointer_fields':fields,'residual_header_range':[0xaee,0xb80],'residual_numeric_matches':residual,'unclassified_numeric_matches':sum(h['classification']=='unclassified_numeric_match' for h in hits),'untyped_source_gaps':[[0x735,0x738],[0x801,0x804]]},'candidate_layout':{'new_section_va':hex(newva),'new_section_raw_offset':hex(newraw),'new_section_bytes':page,'new_head_and_tail_counter_pointer':'0x10AF6 (same single-page counter, structural proposal only)','proposed_flags':'0x07 (writable, preload, executable), not adopted','owner_va':hex(owner),'owner_bytes':2304,'wrapper_va':hex(wrapperva),'wrapper_bytes':115,'initialization_budget_start':hex(newva+0x980),'initialization_budget_bytes':0x680,'initialization_implemented':False,'armed':0,'live_texture_pointer':0,'new_image_size':hex(newva+page-B),'new_file_size':len(candidate)},'in_memory_simulation':{'complete_source_first_write_graph_for_inert_fixture':True,'writes':writes,'write_count':len(writes),'final_sha256':H(candidate),'header_sha256':H(candidate[:0x1000]),'differing_bytes_including_append':len(diff),'all_diffs_covered':True,'writers_nonoverlapping':True,'inverse_exact':True,'all_old_section_extents_preserved':True,'old_raw_sections_unchanged_except_hook':True,'section_digests_verified':16,'original_signature_bytes_preserved':True,'original_signature_authenticated_relation_invalidated':True,'image_or_payload_file_emitted':False,'native_execution':False},'complete_diagnostic_plan':{'writes':[],'placement_adopted':False,'init_required':True,'blockers':['Metadata and residual header computed-reference/ownership completeness is not established; prior linear sweep is not a full CFG proof.','Guest loader acceptance, modified-header authentication, new section flags and page-counter behavior are unverified.','Initialization code, its trigger/call ABI, texture lifetime choice and arming/disarming are not implemented or bounded by exact source writes.','XDVDFS file growth/repack and directory-entry update for a larger XBE are not part of this plan.','One-page initialization budget is a reservation proposal, not proof a complete initializer fits.']},'meaning':'The inert image exists only as a transient bytearray to check write composition and extents. It is not emitted, load-tested, approved or a complete diagnostic.'}
encoded=json.dumps(out,indent=2)+'\n';p=W/'placement_evidence.json'
if '--check' in sys.argv:assert p.read_text()==encoded
elif '--refresh' in sys.argv:p.write_text(encoded)
else:
    with p.open('x') as f:f.write(encoded)
print('PASS inert in-memory plan:',len(writes),'nonoverlapping writes;',len(diff),'explained differing bytes. Complete diagnostic remains blocked.')
