exec((__import__('pathlib').Path('work/character_name_image_scope_001/trace.py')).read_text().split('rows=[]')[0])
for name in ['bioload.fes','START_GAME_BIO','dojo_deleted_scene']:
 p=b.find(name.encode()+b'\0');print(name,hex(va(p)) if p>=0 else None)
 if p<0:continue
 for m in re.finditer(re.escape(struct.pack('<I',va(p))),b):
  q=m.start();print(hex(va(q)));start=q-35;print('\n'.join(f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(b[start:q+130],va(start))))
for start,end in [(0x387c0,0x38a90)]:
 s='\n'.join(f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(b[off(start):off(end)],start));(O/f'disasm_{start:x}.txt').write_text(s);print(s)
