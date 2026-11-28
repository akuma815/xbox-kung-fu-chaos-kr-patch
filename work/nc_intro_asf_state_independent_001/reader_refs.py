from pathlib import Path
O=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\nc_intro_asf_state_independent_001');exec((O/'audit_independent.py').read_text().split('ranges=')[0])
refs=[]
for s in sec:
 if s['flags']&4:
  for i in cs.disasm(b[s['raw']:s['raw']+s['size']],s['va']):
   if any(x.type==capstone.x86.X86_OP_MEM and x.mem.disp==0x1ae8 for x in i.operands):refs.append(f'{i.address:08x} {i.mnemonic} {i.op_str}')
(O/'reader_context_refs.txt').write_text('\n'.join(refs));print('\n'.join(x for x in refs if not 'push' in x))
