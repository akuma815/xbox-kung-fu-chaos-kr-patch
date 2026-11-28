exec((__import__('pathlib').Path('work/character_name_image_scope_001/trace.py')).read_text().split('rows=[]')[0])
for name in ['Shao_Sign','Master_Sign']:
 p=b.find(name.encode()+b'\0');print(name,hex(va(p)))
 for m in re.finditer(re.escape(struct.pack('<I',va(p))),b):
  q=m.start();print('ref',hex(va(q)));print(b[q-40:q+44].hex());
  if va(q)<0x2c0000:print('\n'.join(f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(b[q-20:q+100],va(q-20))))
