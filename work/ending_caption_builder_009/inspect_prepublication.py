from pathlib import Path
import sys,struct,json,hashlib,capstone
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2];W=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
b=(R/'extracted/disc/default.xbe').read_bytes();base=struct.unpack_from('<I',b,0x104)[0];n,t=struct.unpack_from('<II',b,0x11c);ss=[struct.unpack_from('<5I',b,t-base+i*56)[1:] for i in range(n)]
def off(v):return next(f+v-a for a,s,f,z in ss if a<=v<a+min(s,z))
sel=json.loads((R/'docs/development_selection_017.json').read_bytes())
with (R/sel['artifact']).open('rb') as f:f.seek(91541504);c=f.read(len(b))
assert H(c)=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce'
d=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);d.detail=True

ranges=[('frame_owner_loop',0x1a1620,0x1a1675),('frame_render',0x1a1cd0,0x1a1da4),('completion_dispatch',0x1750f0,0x17525c),('group_dictionary_load',0x1947a0,0x194824),('dictionary_reader',0x1f54b0,0x1f5679),('native_reader',0x207220,0x20749a),('wrapper_create',0x1eff00,0x1eff51),('dictionary_create_publish',0x1efdd0,0x1efe55),('wrapper_dictionary_insert',0x1f0060,0x1f009a),('wrapper_plugin_registration',0x1ed926,0x1ed941),('wrapper_plugin_constructor',0x1ed480,0x1ed498),('plugin_constructor_iteration',0x1f7010,0x1f7070),('raster_plugin_registration',0x1f1470,0x1f148b),('raster_destructor',0x1f2880,0x1f2910),('native_addref',0x2bac90,0x2bacc7),('native_release',0x2bacd0,0x2bad1d),('job_filename_construction',0x194510,0x1945f9)]
out={'scope':'Static candidate, no executable hook emitted or runtime observation. Source reads only; new009 output only.','actual017_xbe_sha256':H(c),'original_xbe_sha256':H(b),'selected_image':sel['artifact'],'xbe_image_offset':91541504,'ranges':[]}
for name,a,z in ranges:
 raw=c[off(a):off(a)+z-a];assert raw==b[off(a):off(a)+len(raw)]
 ins=list(d.disasm(raw,a));assert sum(i.size for i in ins)==len(raw),name
 out['ranges'].append({'name':name,'start':hex(a),'end':hex(z),'sha256':H(raw),'actual017_equal_original':True,'listing':[f'{i.address:08x} {i.bytes.hex():24} {i.mnemonic} {i.op_str}' for i in ins]})
assert c[off(0x1f558c):off(0x1f558c)+6]==bytes.fromhex('ff1530373900')
assert c[off(0x1947e4):off(0x1947e4)+5]==bytes.fromhex('e8c70c0600')
assert c[off(0x175205):off(0x175205)+5]==bytes.fromhex('e896f50100')
# Group entry A; dictionary entry D; replacement wrapper entry S. Original cdecl arguments remain on stack.
D=-0x10-8-12-16-4-4
S=D-0x18-8-12-4
assert D==-60 and S==-108 and D-S==48
out['candidate_hook']={'site':'0x1F558C','original_hex':'ff1530373900','original_target_slot':'0x393730','required_live_target':'0x207220','instruction_length':6,'candidate_replacement':'CALL rel32 plus NOP, not emitted','abi':'cdecl(stream, output_wrapper_pointer, chunk_size); caller removes 12 bytes at 0x1F5592; success EAX plus nonnull output checked separately','forwarding':'Clone the original three arguments, call original reader, remove clones with LEA ESP,[ESP+12], then preserve EFLAGS and all GPRs around integer-only capture; RET leaves original arguments for the caller. Preserve x87/SSE by not touching them.','entry_stack_return_guards':{'0x30':'0x1947E9','0x6C':'0x17520A'},'stack_delta_proof':{'group_entry_A':0,'dictionary_entry_D':D,'wrapper_entry_S':S},'context':'EBX descriptor and EBP job+0x40 are preserved by intervening frames; capture entry values, do not invent thread offsets.'}
out['identity_guards']={'job_array_base':'0x382480','job_stride':'0x54','job_cursor_base':'0x3824C0','job_count':'DWORD[0x382478]','filename':'bounded exact global_en.group at EBP-0x40; reject other full paths/variants unless explicitly separately established','descriptor':'EBX == [[EBP]+0x224] + signed WORD[EBP+0xC]*0x1C, index within DWORD[[EBP]+0x220]','resource_hash':'0x5EF60DA1','resource_type':4,'wrapper':'reader success, output nonnull, wrapper+4 == 0, wrapper+0x54 == 1, exact terminated fe_font_simple name at +0x10','platform':'expected reader and raster callback slots, regular type 0x40000, no secondary texture, dimensions/format as pinned008','limits':'Filename/hash/topology are runtime identity guards, not cryptographic verification of streamed bytes. Actual017 selected EN source and expected plugin registration remain explicit prerequisites.'}
out['failure_and_retirement']={'publication':'Wrapper inserted at 0x1F55BA only after extension parser succeeds at 0x1F55A8. Empty dictionary was already globally published by 0x1EFDD0. Later dictionary extension parsing can fail too.','failure':'Do not arm after reader success alone. Retain provisional ref, correlate dictionary success/failure at return 0x1947E9 and balance provisional ownership on failure. This needs a separately specified completion interception, not just the reader hook.','teardown_site':'0x1F28D5 calls 0x2BACD0 with primary native pointer; original raster owner reference is still held before this call.','conditional_leaf_release':'When disarmed and proven no queued/in-drain CPU references, release private ref first (count at least 2), then execute original release. Private release is integer leaf path; original release sees baseline reference count and retains native GPU completion behavior.','unclosed':'If matching raster destruction reenters during drain or precedes one-shot consumption, deferment can strand ownership. Existing008 tail-jump wrapper has no post-drain callback. No process-lifetime pin is authorized or adopted. Need a bounded drain-completion cleanup contract or proof that matching teardown cannot reenter the drain.'}
out['prior_pins']={q:H((R/q).read_bytes()) for q in ['work/ending_caption_builder_008/texture_lifetime_evidence.json','work/ending_caption_builder_008/TEXTURE_LIFETIME_REPORT.md','work/ending_caption_builder_004/asset_bindings.json','docs/development_selection_017.json']}
payload=json.dumps(out,indent=2)+'\n';p=W/'prepublication_evidence.json'
if '--check' in sys.argv:assert p.read_text(encoding='utf-8')==payload
else:
 with p.open('x',encoding='utf-8') as f:f.write(payload)
print('PASS',len(ranges),'bounded ranges; evidence SHA256',H(p.read_bytes()))
