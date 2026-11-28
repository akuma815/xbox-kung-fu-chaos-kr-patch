exec((__import__('pathlib').Path(__file__).parent/'audit.py').read_text().split("x=json.loads")[0])
for s in ss:
 if not s[0]&4:continue
 for q in range(s[3],s[3]+s[4]-4):
  if b[q]==0xe8 and va(q)+5+struct.unpack_from('<i',b,q+1)[0]==0xaa150:
   a=va(q);print(hex(a));print(dump(a-35,a+25))
for a in (0x2fe774,0x2fe794):print(hex(a),b[off(a):off(a)+50])
