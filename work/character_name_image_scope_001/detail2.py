exec((__import__('pathlib').Path('work/character_name_image_scope_001/trace.py')).read_text().split('rows=[]')[0])
print('vtable',[(hex(0x306bd8+i*4),hex(u(off(0x306bd8)+4*i))) for i in range(40)])
for start,end in [(0x5c980,0x5cb00),(0x72d00,0x73120),(0x5c700,0x5c820)]:
 s='\n'.join(f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(b[off(start):off(end)],start));(O/f'disasm_{start:x}.txt').write_text(s);print(s)
