exec((__import__('pathlib').Path('work/character_name_image_scope_001/trace.py')).read_text().split('rows=[]')[0])
for start,end in [(0x16b300,0x16b490),(0x719f0,0x71b20)]:
 s='\n'.join(f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(b[off(start):off(end)],start));(O/f'disasm_{start:x}.txt').write_text(s);print(s)
