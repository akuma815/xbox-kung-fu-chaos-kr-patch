from pathlib import Path
import json,hashlib
from PIL import Image,ImageChops
O=Path(__file__).resolve().parent;R=O.parent.parent;H=lambda b:hashlib.sha256(b).hexdigest();v=json.loads((O/'verification.json').read_text('utf-8'));c=json.loads((O/'coexistence.json').read_text('utf-8'))
for p,h in {**v['inputs'],**c['inputs']}.items():assert H((R/p).read_bytes())==h,p
for f in v['fonts'].values():assert H(Path(f['path']).read_bytes())==f['sha256']
assert H((O/'render.py').read_bytes())==v['renderer_sha256']
for p,h in v['outputs'].items():assert H((O/p).read_bytes())==h,p
for i in v['items']:
 source=Image.open(R/i['source_png']).convert('RGBA');assert H((R/i['source_png']).read_bytes())==i['source_sha256'];allowed=Image.open(O/(i['name']+'_allowed_mask.png'));outside=ImageChops.invert(allowed)
 for style,m in i['variants'].items():
  glyph=Image.open(O/style/(i['name']+'_glyph.png')).convert('RGBA');comp=Image.open(O/style/(i['name']+'_candidate.png')).convert('RGBA');assert H(glyph.tobytes())==m['glyph_RGBA_sha256'];assert H(comp.tobytes())==m['candidate_RGBA_sha256'];assert not ImageChops.multiply(glyph.getchannel('A'),outside).getbbox();assert not any(ImageChops.multiply(ch,outside).getbbox() for ch in ImageChops.difference(comp,source).split());assert min(m['margins_LTRB'])>=1
for s in c['scenarios']:assert H((O/s['png']).read_bytes())==s['sha256']
a=json.loads((O/'per_line_gradient_alternative.json').read_text('utf-8'));assert H((O/'verification.json').read_bytes())==a['baseline_verification_sha256']
for p,h in a['outputs'].items():assert H((O/p).read_bytes())==h
for entry in a['items']:
 name=entry['name'];style=entry['style'];sourceitem=next(x for x in v['items'] if x['name']==name);source=Image.open(R/sourceitem['source_png']).convert('RGBA');alt=Image.open(O/'per_line_gradient_alternative'/style/(name+'_candidate.png')).convert('RGBA');base=Image.open(O/style/(name+'_candidate.png')).convert('RGBA');outside=ImageChops.invert(Image.open(O/(name+'_allowed_mask.png')));assert alt.getchannel('A').tobytes()==base.getchannel('A').tobytes();assert not any(ImageChops.multiply(ch,outside).getbbox() for ch in ImageChops.difference(alt,source).split())
if (O/'SHA256.json').exists():
 for p,h in json.loads((O/'SHA256.json').read_text('utf-8')).items():assert H((O/p).read_bytes())==h,p
print('PASS: 22 glyph/candidate pairs; 11 sources; all protected RGBA/no spill; font and input pins; 10 coexistence diagnostics')