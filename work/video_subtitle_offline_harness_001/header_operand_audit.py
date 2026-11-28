"""Heuristic decoded operand audit. Does NOT certify all code/data consumers."""
from pathlib import Path
import sys,json
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[1]
sys.path.insert(0,str(R/'work/video_subtitle_path_001'))
from trace import capstone,b,ss
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);md.detail=True;md.skipdata=True
found=[]
for s in ss:
 if not s[0]&4:continue
 for i in md.disasm(b[s[3]:s[3]+s[4]],s[1]):
  if i.id==0:continue
  for op in i.operands:
   v=op.imm if op.type==capstone.x86.X86_OP_IMM else op.mem.disp if op.type==capstone.x86.X86_OP_MEM else -1
   if 0x106b4<=v<0x10b80:found.append(dict(va=i.address,op=i.mnemonic+' '+i.op_str,value=v,kind='immediate' if op.type==capstone.x86.X86_OP_IMM else 'memory_displacement'))
out=json.dumps(dict(scope='Linear sweep heuristic, not CFG or consumer completeness proof',results=found),indent=2)+'\n'
if '--check' in sys.argv:assert (D/'header_operand_audit.json').read_text()==out
else:(D/'header_operand_audit.json').write_text(out)
print('operand audit matches:',len(found))
