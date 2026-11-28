exec((__import__('pathlib').Path('work/character_name_image_scope_001/trace.py')).read_text().split('rows=[]')[0])
s='\n'.join(f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(b[off(0x74830):off(0x75b00)],0x74830));(O/'signature_consumer_disasm.txt').write_text(s);print('\n'.join(l for l in s.splitlines() if '0x178' in l or '000751' in l or '000752' in l))
