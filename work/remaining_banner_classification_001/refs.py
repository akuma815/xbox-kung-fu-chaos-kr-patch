import sys,pathlib,json,hashlib,io,contextlib
O=pathlib.Path(__file__).parent;P=O.parents[1];sys.path.insert(0,str(P/'work/video_subtitle_path_001'))
from trace import *
rows=[]
for s in [b'japanwarn.fes\0',b'devmicrosoft.fes\0',b'front_end_ja\0',b'front_end_ja.group\0']:
 o=b.find(s)
 if o<0:rows.append({'s':s.decode(),'found':False});continue
 v=va(o);rr=refs(v);rows.append({'s':s.decode(),'va':hex(v),'refs':[hex(x) for x in rr]})
 for r in rr:
  print(s,hex(r));das(r-16,r+32)
(O/'string_refs.json').write_text(json.dumps(rows,indent=2));print(rows)
