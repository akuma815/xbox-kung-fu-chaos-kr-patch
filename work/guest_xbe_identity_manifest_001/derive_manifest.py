"""FILE-ONLY derivation. Reads only pinned reports, selected ISO slice and original XBE.
Writes new package artifacts only; no emulator, process, socket or private storage APIs.
"""
from pathlib import Path
import hashlib,json,struct,sys
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2];W=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
X=lambda v:f'0x{v:08X}'
def emit(name,value):
    text=json.dumps(value,indent=2)+'\n'
    if '--check' in sys.argv:
        if (W/name).read_text(encoding='utf-8')!=text:raise ValueError('Reproduction mismatch: '+name)
    else:
        with (W/name).open('x',encoding='utf-8') as f:f.write(text)
paths=['docs/development_selection_017.json','work/ending_diagnostic_plan_001/address_schema.json','work/ending_diagnostic_plan_001/PACKAGE_FREEZE.json','work/ending_caption_builder_009/PACKAGE_FREEZE.json','work/ending_caption_builder_009/prepublication_evidence.json','work/ending_caption_builder_009/placement_evidence.json']
pins={q:H((R/q).read_bytes()) for q in paths}
for folder in ['ending_diagnostic_plan_001','ending_caption_builder_009']:
    freeze=json.loads((R/'work'/folder/'PACKAGE_FREEZE.json').read_bytes())
    for name,sha in freeze['files'].items():
        q=f'work/{folder}/{name}'
        if H((R/q).read_bytes())!=sha:raise ValueError('Frozen file mismatch '+q)
        pins[q]=sha
selection=json.loads((R/paths[0]).read_bytes())
iso='build/poc_integrated_1014_017/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_017.iso'
iso_sha='36322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4'
if selection['artifact']!=iso or selection['sha256']!=iso_sha or (R/iso).stat().st_size!=3486926848:raise ValueError('Selected ISO identity metadata mismatch')
with (R/iso).open('rb') as f:f.seek(91541504);b=f.read(3653632)
if len(b)!=3653632 or H(b)!='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce':raise ValueError('Actual ISO XBE mismatch')
original=(R/'extracted/disc/default.xbe').read_bytes()
if H(original)!='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635':raise ValueError('Original XBE mismatch')
pins['extracted/disc/default.xbe']=H(original)
u=lambda o:struct.unpack_from('<I',b,o)[0]
if b[:4]!=b'XBEH':raise ValueError('Magic')
base,header_size,image_size=u(0x104),u(0x108),u(0x10c)
if (base,header_size,image_size,u(0x11c),u(0x120))!=(0x10000,0x1000,0x3924a0,15,0x1036c):raise ValueError('Mapping mismatch')
sections=[]
for i in range(u(0x11c)):
    off=u(0x120)-base+56*i
    flags,va,vs,fo,fs,np,refs,head,tail=struct.unpack_from('<9I',b,off)
    if not(0<=np-base<header_size and base<=va<va+vs<=base+image_size and 0<=fo<=fo+fs<=len(b)):raise ValueError('Extent')
    end=b.index(0,np-base,header_size);name=b[np-base:end].decode('ascii')
    digest=hashlib.sha1(struct.pack('<I',fs)+b[fo:fo+fs]).hexdigest()
    if digest!=b[off+36:off+56].hex():raise ValueError('Section digest')
    sections.append(dict(index=i,name=name,descriptor_file_offset=X(off),flags=X(flags),virtual_address=X(va),virtual_size=X(vs),virtual_end_exclusive=X(va+vs),raw_offset=X(fo),raw_size=X(fs),file_backed_virtual_end_exclusive=X(va+min(vs,fs)),disk_section_sha1=digest))
for a,c in zip(sections,sections[1:]):
    if int(a['virtual_end_exclusive'],16)>int(c['virtual_address'],16):raise ValueError('Overlapping section')
def mapping(va,n):
    matches=[s for s in sections if int(s['virtual_address'],16)<=va and va+n<=int(s['file_backed_virtual_end_exclusive'],16)]
    if len(matches)!=1 or n<=0:raise ValueError('Missing/ambiguous full mapping')
    s=matches[0];return s,int(s['raw_offset'],16)+va-int(s['virtual_address'],16)
entry=u(0x128)^0xa8fc57ab
if entry!=0x1d8cb0:raise ValueError('Entry')
s,o=mapping(entry,24)
if s['name']!='.text' or int(s['flags'],16)!=0x16:raise ValueError('Entry section')
# Whole-instruction boundaries from actual source and frozen address schema.
ranges=[('entry',entry,24,'Retail entry-point startup instructions; no reachability claim.'),('selected_revision',0x136722,37,'All code bytes modified relative to original; identifies patched XBE, not unique ISO.'),('reader_call_return',0x1f558c,9,'Native-reader indirect CALL and caller stack cleanup.'),('dictionary_return',0x1947e9,4,'Dictionary-return LEA boundary.'),('frame_call_return',0x1a163e,9,'Frame CALL and return TEST.'),('drain_call_return',0x1833fd,7,'Drain CALL and shared return MOV.'),('release_call_return',0x1f28d5,6,'Primary Release CALL and shared return POP.')]
reads=[]
for name,va,n,why in ranges:
    s,o=mapping(va,n)
    if s['name']!='.text' or int(s['flags'],16)&1:raise ValueError('Not readonly .text')
    raw=b[o:o+n]
    if name!='selected_revision' and raw!=original[o:o+n]:raise ValueError('Original-boundary changed')
    reads.append(dict(id=name,address=X(va),size=n,xbe_file_offset=X(o),iso_file_offset=X(91541504+o),section_index=s['index'],expected_hex=raw.hex(),comparison='exact_all_bytes_no_mask',purpose=why))
# Every changed source executable byte must lie in the selected-revision fingerprint.
patch=reads[1];po=int(patch['xbe_file_offset'],16);code_diffs=[i for i in range(0x1000,0x2228e0) if b[i]!=original[i]]
if not code_diffs or not all(po<=i<po+patch['size'] for i in code_diffs):raise ValueError('Patch coverage')
points=json.loads((R/'work/ending_diagnostic_plan_001/address_schema.json').read_bytes())['points'];events=[]
for p in points:
    va=int(p['va'],16);raw=bytes.fromhex(p['expected_instruction_hex'])
    hit=[r for r in reads if int(r['address'],16)<=va and va+len(raw)<=int(r['address'],16)+r['size']]
    if len(hit)!=1:raise ValueError('Event not covered '+p['event'])
    r=hit[0];delta=va-int(r['address'],16)
    if bytes.fromhex(r['expected_hex'])[delta:delta+len(raw)]!=raw:raise ValueError('Event mismatch')
    events.append(dict(event=p['event'],address=X(va),read_id=r['id'],offset_in_read=delta,instruction_hex=raw.hex(),phase=p['phase']))
m=dict(schema_version=1,status='FILE_ONLY_PROSPECTIVE_NOT_RUNTIME_VERIFIED',baseline=dict(selection='KFC-DEVELOPMENT-ISO017',iso_path=iso,iso_bytes=3486926848,iso_sha256=iso_sha,iso_full_hash_recomputed=False,iso_hash_basis='Pinned selection and existing frozen evidence; this pass hashes the actual XBE slice only.',xbe_iso_offset=91541504,xbe_bytes=len(b),xbe_sha256=H(b),original_xbe_sha256=H(original)),disk_mapping=dict(address_basis='Guest Xbox virtual addresses, fixed preferred load; no relocation fallback.',base_address=X(base),header_size=X(header_size),image_size=X(image_size),image_end_exclusive=X(base+image_size),section_table_va=X(u(0x120)),section_count=len(sections),entry_encoded_disk=X(u(0x128)),entry_decode='retail XOR 0xA8FC57AB',entry_va=X(entry),debug_xor_candidate=X(u(0x128)^0x94859d4b),debug_candidate_in_image=False,translation='For unique section fully covering [VA, VA+size): raw_offset+(VA-section_va). Header maps file offset=VA-base only in [base,base+header_size). BSS, gaps, boundary crossing and missing mappings fail.',sections=sections),identity_stage=dict(id='fixed_text_identity',read_count=len(reads),total_bytes=sum(r['size'] for r in reads),max_total_bytes=512,reads=reads,conditions=['Future separately authorized stopped-guest virtual-memory read only; current CPU/address-space mapping must be established by debugger contract.','All seven reads belong to one uninterrupted stopped-context epoch. Read errors, missing bytes, unknown mapping, wrong address and any mismatch fail closed.','No header, stack, pointer chasing, writable data, BSS or arbitrary probing in this stage.','Mismatch before natural loading means not identified, not necessarily wrong game. Do not search memory or silently relocate.','Do not compare through a breakpoint that overwrites guest code. Breakpoint semantics/removal must be established separately.']),events=events,early_wait_candidate=dict(address=X(entry),kind='Original decoded retail entry; candidate execution breakpoint only.',reachability_verified=False,installation_authorized=False,limits=['Must establish breakpoint semantics and approved bounded resume separately. No injected INT3, guest call or EIP edit.','At initial BIOS stop image may not exist. Even a hit at this EIP is not identity: all fingerprints must pass.','Missed/timeout/hit without bytes is unresolved. Source entry does not prove normal boot reaches it or all other sections are loaded.','Natural entry precedes resource loading; code match does not prove EN texture identity, thread identity or title display.']),mutability=dict(compared='Only fixed-address instruction bytes in .text, flags 0x16 (preload, executable, head-page readonly; writable bit clear). These source bytes are not import/thunk data. No general self-modification absence is proven; any alteration fails rather than masking it.',disk_only=['Header signature and encoded entry/kernel-thunk fields are disk decoding inputs; no runtime equality assumed.','Section raw offsets/sizes/digests bind source bytes; they are not evidence that all sections are resident.'],runtime_mutable_excluded=['Section reference counts, shared-page counters and other loader-maintained metadata.','Import thunk resolution, TLS/data/BSS and all runtime objects.','Certificate size: entry 0x1D8CC6 conditionally stores through the certificate pointer read at 0x10118.','PE relocation metadata and any loader-normalized fields; no expected runtime value is invented.']),claims=dict(success='All 96 whitelisted bytes match the pinned fixed-address XBE fingerprint in the supplied capture; limited identity guard only.',not_proven=['Whole loaded-image cryptographic identity','Unique ISO017 media identity: other ISOs can contain the identical XBE','Full image residency or active instruction-fetch address space','Natural reachability or completed boot','Guest Xbox thread mapping (unknown; vCPU is not guest thread)','EN asset identity, stack qualification, owner lifetime, drain/release correlation','Runtime authorized or executed']),input_pins=pins)
if m['identity_stage']['total_bytes']!=96:raise ValueError('Budget')
# Protect all read frozen inputs, original and ISO XBE slice against an accidental change.
for path,sha in pins.items():
    if H((R/path).read_bytes())!=sha:raise ValueError('Input changed '+path)
with (R/iso).open('rb') as f:f.seek(91541504);after=f.read(len(b))
if after!=b:raise ValueError('ISO slice changed')
emit('identity_manifest.json',m)
print('PASS_SOURCE_DERIVATION: 7 exact reads, 96 bytes; 8 event boundaries; no runtime')
