exec((__import__('pathlib').Path('work/character_name_image_scope_001/trace.py')).read_text().split('rows=[]')[0])
for start,end in [(0x57130,0x573d0),(0x16c510,0x16c800)]:
 s='\n'.join(f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(b[off(start):off(end)],start));(O/f'disasm_{start:x}.txt').write_text(s);print(s)
print([(hex(x),struct.unpack_from('<f',b,off(x))[0]) for x in [0x30ac3c,0x30ac38,0x30ac2c,0x30ac24,0x30aa64,0x30ab2c]])
print('sig strings',[(hex(va(m.start())),m.group().decode()) for m in re.finditer(rb'[ -~]{5,}',b) if b'sign' in m.group() and len(m.group())<40])
