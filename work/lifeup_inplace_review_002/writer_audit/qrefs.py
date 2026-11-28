exec((__import__('pathlib').Path(__file__).parent/'audit.py').read_text().split("x=json.loads")[0])
print(dump(0x1833e0,0x183420))
for v in (0x38da10,):
 q=0
 while (q:=b.find(struct.pack('<I',v),q))>=0:
  a=va(q);q+=1
  if a:print(dump(a-1,a+35));print()
