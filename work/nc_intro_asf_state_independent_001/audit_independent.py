from pathlib import Path
import struct,capstone,hashlib,json
P=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_asf_state_independent_001';b=(P/'extracted/disc/default.xbe').read_bytes();u=lambda p:struct.unpack_from('<I',b,p)[0];base=u(0x104);n=u(0x11c);sp=u(0x120)-base
sec=[dict(flags=u(sp+i*56),va=u(sp+i*56+4),vs=u(sp+i*56+8),raw=u(sp+i*56+12),size=u(sp+i*56+16)) for i in range(n)]
def data(a,z):
 s=next(s for s in sec if s['va']<=a<s['va']+s['size']);o=s['raw']+a-s['va'];return b[o:o+z-a]
cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);cs.detail=True
ranges=[(0x28e228,0x28e90d),(0x28a577,0x28a95d)]
lines=[]
for a,z in ranges:
 ins=list(cs.disasm(data(a,z),a));assert sum(i.size for i in ins)==z-a
 lines += [f'{i.address:08x} {i.bytes.hex():18} {i.mnemonic} {i.op_str}' for i in ins]
(O/'disassembly.txt').write_text('\n'.join(lines))
refs=[]
for s in sec:
 if s['flags']&4:
  for i in cs.disasm(b[s['raw']:s['raw']+s['size']],s['va']):
   if i.mnemonic=='call' and i.operands[0].type==capstone.x86.X86_OP_IMM and i.operands[0].imm in [0x28e51b,0x28e228,0x28a577]:refs.append(f'{i.address:08x} {i.mnemonic} {i.op_str}')
(O/'source_map.json').write_text(json.dumps(dict(sha256=hashlib.sha256(b).hexdigest(),sections=sec,refs=refs),indent=2));print(refs)
