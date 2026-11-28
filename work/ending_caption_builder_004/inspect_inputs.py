from pathlib import Path
import json,struct
R=Path(__file__).resolve().parents[2]
for p in ['work/integrated_image_independent_verify_017/verification.json','work/integrated_development_image_017/candidate.expected_writes.json']:
 j=json.loads((R/p).read_bytes());print(p, list(j)[:20])
 def walk(o):
  if isinstance(o,dict):
   if any(v=='global_en.group' for v in o.values() if isinstance(v,str)):print({k:v for k,v in o.items() if not isinstance(v,(dict,list))})
   for k,v in o.items():
    if k=='global_en.group':print(k,v if not isinstance(v,dict) else {a:b for a,b in v.items() if not isinstance(b,(dict,list))})
    walk(v)
  elif isinstance(o,list):
   for v in o:walk(v)
 walk(j)
j=json.loads((R/'work/analysis/ui_font_requirements_018.json').read_bytes());print('style',j['style_evidence']['4'])
f=(R/'work/expanded_font_dictionary_007_three_font/assets/fe_font_simple.abc').read_bytes();print('font header',struct.unpack_from('<7I',f))
