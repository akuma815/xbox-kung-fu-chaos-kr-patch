from inspect import *
f=next((ROOT/'original').glob('*.iso'))
with f.open('rb') as h:h.seek(22917120);x=h.read(4096)
for o in [0,556,724]:print(hex(o),x[o:o+80].hex())
for s in ['ang_outro_4star_advcs_01','ang_outro_4star_advcs_02','adventure_closing_scene\\ang_outro_4star_advcs_01.wav']:
 v=0
 for c in s.encode():v=(v*129+c)&0xffffffff
 print(s,hex(v&0x3fffffff),x.find(struct.pack('<I',v&0x3fffffff)))
