exec((__import__('pathlib').Path('work/character_name_image_scope_001/trace.py')).read_text().split('rows=[]')[0])
for start,end in [(0x72520,0x72590),(0x147bc0,0x147c30),(0x19e7f0,0x19e820)]:
 s='\n'.join(f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(b[off(start):off(end)],start));(O/f'disasm_{start:x}.txt').write_text(s);print(s)
