exec((__import__('pathlib').Path(__file__).parent/'audit.py').read_text().split("x=json.loads")[0])
for v in (0x38da10,0x14e50):
 print('REFS',hex(v));needle=struct.pack('<I',v);q=0
 while (q:=b.find(needle,q))>=0:
  a=va(q);print(hex(a) if a else q);q+=1
print(dump(0x2bc850,0x2bc950))
