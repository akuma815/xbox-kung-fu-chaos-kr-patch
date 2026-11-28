exec((__import__('pathlib').Path('work/character_name_image_scope_001/trace.py')).read_text().split('rows=[]')[0])
for start,end in [(0x1495a0,0x1495f0),(0x19e820,0x19e8f0),(0x72000,0x72100)]:
 s='\n'.join(f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(b[off(start):off(end)],start));(O/f'disasm_{start:x}.txt').write_text(s);print(s)
# obtain callsites to class constructor
for target in [0x5c880]:
 print('constructor callers',[(hex(va(i)),hex(target)) for i in range(0,len(b)-5) if b[i]==0xe8 and va(i) and va(i)+5+struct.unpack_from('<i',b,i+1)[0]==target])
