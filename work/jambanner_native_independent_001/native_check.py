from pathlib import Path
import sys,struct,hashlib,json
O=Path(__file__).parent;P=O.parents[1];sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import capstone
x=P/'extracted/disc/default.xbe';b=x.read_bytes();h=hashlib.sha256(b).hexdigest();assert h=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda p:struct.unpack_from('<I',b,p)[0];base=u(0x104);num=u(0x11c);tab=u(0x120)-base
sections=[struct.unpack_from('<5I',b,tab+56*i) for i in range(num)]
def get(va,n):
 for flags,start,vs,raw,rs in sections:
  if start<=va and va+n<=start+rs:return b[raw+va-start:raw+va-start+n]
 raise ValueError(hex(va))
cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
a=0x290f00;data=get(a,0x291120-a);ins=[dict(address=hex(i.address),mnemonic=i.mnemonic,operands=i.op_str,bytes=i.bytes.hex()) for i in cs.disasm(data,a)]
# Disassemble exact known boundaries too, independently from source bytes.
points={}
for va,n in [(0x291085,10),(0x291102,10),(0x290f63,20),(0x29040f,0x5c)]:
 points[hex(va)]=[dict(address=hex(i.address),mnemonic=i.mnemonic,operands=i.op_str,bytes=i.bytes.hex()) for i in cs.disasm(get(va,n),va)]
assert points['0x291085'][0]['mnemonic']=='mov' and points['0x291085'][0]['operands']=='dword ptr [esi + 0x144], 1'
assert points['0x291102'][0]['mnemonic']=='xor' and points['0x291102'][0]['operands']=='dword ptr [esi + 0x144], 1'
assert hashlib.sha256(x.read_bytes()).hexdigest()==h
r=dict(source_xbe=str(x),before_sha256=h,after_sha256=h,points=points,header_disassembly=ins,limit='Fixed source-range static evidence only; not full native-state or runtime proof')
(O/'native_state_independent.json').write_text(json.dumps(r,indent=2));print(json.dumps(points,indent=2))
