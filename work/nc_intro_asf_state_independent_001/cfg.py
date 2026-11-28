from pathlib import Path
O=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\nc_intro_asf_state_independent_001')
exec((O/'audit_independent.py').read_text().split('ranges=')[0])
# Fully decode independently bounded functions and validate all direct internal branch destinations.
bounds=[('header',0x28e51b,0x28e90d),('payload',0x28e228,0x28e51b),('delivery',0x28a1fb,0x28aca5),('read_wrapper',0x285b21,0x285b4d),('stream_mapping',0x28634d,0x2863a4)]
res=[]
for name,a,z in bounds:
 raw=data(a,z);ins=list(cs.disasm(raw,a));assert sum(i.size for i in ins)==len(raw),(name,hex(ins[-1].address));starts={i.address for i in ins};branches=[];calls=[]
 for i in ins:
  if i.group(capstone.CS_GRP_JUMP) and i.operands[0].type==capstone.x86.X86_OP_IMM:
   dst=i.operands[0].imm;assert dst in starts,(name,hex(i.address),hex(dst));branches.append([hex(i.address),hex(dst)])
  if i.mnemonic=='call':calls.append([hex(i.address),i.op_str])
 (O/(name+'_complete.asm')).write_text('\n'.join(f'{i.address:08x} {i.bytes.hex():20} {i.mnemonic} {i.op_str}' for i in ins))
 res.append(dict(name=name,start=hex(a),end_exclusive=hex(z),sha256=hashlib.sha256(raw).hexdigest(),instruction_count=len(ins),direct_branches=branches,calls=calls))
(O/'bounded_control_flow.json').write_text(json.dumps(res,indent=2));print([(v['name'],v['instruction_count'],v['calls']) for v in res])
