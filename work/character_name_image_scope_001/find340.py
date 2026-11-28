exec((__import__('pathlib').Path('work/character_name_image_scope_001/trace.py')).read_text().split('rows=[]')[0])
for m in re.finditer(re.escape(struct.pack('<I',0x340)),b[:2800000]):
 q=m.start();start=max(0,q-25);ins=list(md.disasm(b[start:q+70],va(start)));s='\n'.join(f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in ins)
 if any('0x340]' in i.op_str for i in ins):print(s+'\n')
