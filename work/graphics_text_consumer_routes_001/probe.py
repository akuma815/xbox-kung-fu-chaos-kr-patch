exec(open('work/graphics_text_consumer_routes_001/base.py').read())
for name in ['isl_theend','SkyTexture','SpecularTexture','sky_cubemap.dds','island_common','global_common','.dds']:
 pos=b.find(name.encode()+b'\0');print('\nNAME',name,'off',pos,'VA',hex(va(pos)) if pos>=0 else '')
 if pos<0:continue
 p=0
 while (p:=b.find(struct.pack('<I',va(pos)),p))>=0:
  print('ref',hex(va(p)),'pre',b[p-8:p].hex());start=p-1 if b[p-1]==0x68 else p-8
  print('\n'.join(f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(b[start:p+140],va(start))));p+=1
