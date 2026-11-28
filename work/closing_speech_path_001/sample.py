from inspect import *
e=json.loads((ROOT/'work/non_title_subtitle_plan_001/evidence.json').read_text(encoding='utf-8-sig'))
print(e.keys())
for k,v in e.items():
 if isinstance(v,list):
  for r in v:
   if isinstance(r,dict) and 'adventure_closing_scene_en.streams' in str(r.get('path','')):print(json.dumps(r,indent=2))
print('stream tables')
for v in range(0x34f920,0x34f960,4):
 x=struct.unpack_from('<I',b,off(v))[0];print(hex(v),hex(x))
