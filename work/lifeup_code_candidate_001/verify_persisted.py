"""Persisted verification, no builder imports, writes only its own report."""
from pathlib import Path
import struct,hashlib,json,capstone
D=Path(__file__).resolve().parent;R=D.parents[1]
H=lambda b:hashlib.sha256(b).hexdigest()
src=(R/'extracted/disc/default.xbe').read_bytes();out=(D/'default.lifeup_code_ONLY_NOT_RUNNABLE.development.xbe').read_bytes()
with (R/'build/poc_integrated_1010_011/KungFuChaos_Integrated1010_HUD62_FallbackPNG_Dev_011.iso').open('rb') as f:f.seek(91541504);cur=f.read(3653632)
assert H(src)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
assert H(cur)=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce'
assert len(out)==len(src)==len(cur)==3653632
# Fixed profile .text has VA=file+10000. Explicit final code from reviewed A.
body=bytes.fromhex('576a035f680000803fe85f86f9ff5f8b15e4d938008a426484c0608b5e108b5b506a0058ba0000003f740489d089cae8070000006184c07465eb2b89432889436489533c895350c360837e0c03741089cb31c0b90000803f89cae8dcffffff61a110da3800c3')
hook=bytes.fromhex('e821780600');assert len(body)==102 and out[0x188b03:0x188b69]==body and out[0x121325:0x12132a]==hook
allowed=[(0x188b03,0x188b69),(0x121325,0x12132a),(0x390,0x3a4)]
diffs=[i for i in range(len(src)) if cur[i]!=out[i]]
assert all(any(a<=i<z for a,z in allowed) for i in diffs)
assert out[0x126722:0x126747]==cur[0x126722:0x126747]
assert src[4:0x104]==out[4:0x104] # original signature retained, not valid acceptance proof
base,n,table=struct.unpack_from('<I',out,0x104)[0],struct.unpack_from('<I',out,0x11c)[0],struct.unpack_from('<I',out,0x120)[0]
assert n==15
checks=[]
for i in range(n):
 p=table-base+56*i;assert src[p:p+36]==out[p:p+36]
 o,size=struct.unpack_from('<II',out,p+12);digest=hashlib.sha1(struct.pack('<I',size)+out[o:o+size]).digest()
 assert digest==out[p+36:p+56];checks.append(digest.hex())
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);md.detail=True
for lo,hi in [(0x198b03,0x198b3e),(0x198b3e,0x198b4b),(0x198b4b,0x198b69),(0x131325,0x13132a)]:
 ii=list(md.disasm(out[lo-0x10000:hi-0x10000],lo));assert ii[0].address==lo and sum(i.size for i in ii)==hi-lo
 assert all(i.address+i.size==(ii[k+1].address if k+1<len(ii) else hi) for k,i in enumerate(ii))
 if lo in (0x198b3e,0x198b4b):assert ii[-1].mnemonic=='ret'
plan=json.loads((D/'expected_writes.json').read_text(encoding='utf8'))['writes'];rebuild=bytearray(src);occupied=set()
for w in plan:
 p=w['offset'];old=bytes.fromhex(w['expected_hex']);new=bytes.fromhex(w['final_hex']);assert src[p:p+len(old)]==old and len(old)==len(new)
 r=set(range(p,p+len(new)));assert not r&occupied;occupied|=r;rebuild[p:p+len(new)]=new
assert bytes(rebuild)==out
back=bytearray(out)
for lo,hi in allowed:back[lo:hi]=cur[lo:hi]
assert bytes(back)==cur
fresh=D/'clean_reproduction';identical=[]
for name in ['expected_writes.json','host_checks.json','liveness_checks.json','final_disassembly.txt','artifact_verification.json','default.lifeup_code_ONLY_NOT_RUNNABLE.development.xbe']:
 assert (D/name).read_bytes()==(fresh/name).read_bytes();identical.append(name)
report=dict(status='PASS_TARGET_CHECKS_ONLY_ISA_PROFILE_GATE_UNMET',output_sha256=H(out),size=len(out),changed_from_011=len(diffs),source_first_reconstruction=True,current011_inverse=True,clean_build_identical_files=identical,all_15_section_digests=checks,exact_102_plus_5=True,source_and_prior_bytes_preserved=True,retail_signature_acceptance='NOT_VERIFIED',runtime='NOT_RUN',atlas='NOT_INTEGRATED_128x64_REQUIRED',checker_sha256=H(Path(__file__).read_bytes()))
(D/'persisted_verification.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8');print(json.dumps(report,indent=2))

