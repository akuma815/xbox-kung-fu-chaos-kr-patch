from trace import *
for v in [0x2eeba8,0x139cb0,0x140b50,0x13a0d0]:
 print(hex(v),[hex(x) for x in refs(v)])
for v in [0x2eeba8,0x2ec384]:print(hex(v),[hex(x) for x in struct.unpack_from('<12I',b,off(v))])
for s in [b'VIDEO\0',b'STYLE_HUD_SUBTITLE\0']:
 start=0
 while (o:=b.find(s,start))>=0:
  print(s,hex(o),hex(va(o)),[hex(x) for x in refs(va(o))]);start=o+1
# direct call xrefs only selected targets
for t in [0x139cb0,0x140b50]:
 found=[]
 for o in range(len(b)-5):
  if b[o]==0xe8:
   try:
    v=va(o)
    if v+5+struct.unpack_from('<i',b,o+1)[0]==t:found.append(hex(v))
   except StopIteration:pass
 print('calls',hex(t),found)
