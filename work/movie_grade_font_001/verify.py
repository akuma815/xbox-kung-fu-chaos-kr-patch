from pathlib import Path
import json,hashlib
from PIL import Image
O=Path(__file__).resolve().parent;R=O.parent.parent;H=lambda b:hashlib.sha256(b).hexdigest();v=json.loads((O/'verification.json').read_text('utf8'))
for p,h in v['input_sha256'].items():assert H((R/p).read_bytes())==h
for f in v['fonts'].values():assert H(Path(f['path']).read_bytes())==f['sha256']
for p,h in v['output_sha256'].items():assert H((O/p).read_bytes())==h
assert H((O/'render.py').read_bytes())==v['recipe_sha256']
for a in v['artifacts']:
 n=a['name'];sty=a['style'];e=a['envelope'];src=next((R/'work/graphics_text_population_002/decoded').glob('058_*_'+n+'.png'));s=Image.open(src).convert('RGBA');c=Image.open(O/sty/(n+'_composite.png')).convert('RGBA');l=Image.open(O/sty/(n+'_new.png')).convert('RGBA')
 assert H(src.read_bytes())==a['source_png_sha256']
 protected=[(x,y) for y in range(s.height) for x in range(s.width) if not (e[0]<=x<e[2] and e[1]<=y<e[3])]
 assert all(s.getpixel(p)==c.getpixel(p) and l.getpixel(p)[3]==0 for p in protected)
 if protected:
  p=protected[0];z=c.copy();r,g,b,al=z.getpixel(p);z.putpixel(p,(r^1,g,b,al));assert not all(s.getpixel(p)==z.getpixel(p) for p in protected)
 else:assert n=='hud_straight_to_video'
 assert min(a['margins_LTRB'])>=1
print('PASS: all inputs/fonts/outputs pinned; exact protected RGBA; alpha/margins; hidden-RGB negative mutation detected for all 8 nonempty protected regions. Straight-to-video has zero protected pixels by design.')

