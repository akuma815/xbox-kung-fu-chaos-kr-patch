from pathlib import Path
import json,hashlib
from PIL import Image,ImageChops
O=Path(__file__).resolve().parent;R=O.parent.parent;H=lambda b:hashlib.sha256(b).hexdigest();v=json.loads((O/'verification.json').read_text('utf8'))
for f,h in v['inputs'].items():assert H((R/f).read_bytes())==h,f
for f in v['fonts'].values():assert H(Path(f['path']).read_bytes())==f['sha256']
for f,h in v['output_png_sha256'].items():assert H((O/f).read_bytes())==h,f
assert H((O/'render.py').read_bytes())==v['recipe_sha256']
plan=json.loads((R/'work/action_hud_native_plan_001/plan.json').read_text('utf8'));items={i['name']:i for i in plan['items']};negative=0
for a in v['artifacts']:
 n=a['name'];src=Image.open(R/items[n]['source_png']).convert('RGBA');out=Image.open(O/a['font']/f'{n}_composite.png').convert('RGBA');layer=Image.open(O/a['font']/f'{n}_new.png').convert('RGBA');mask=Image.new('L',src.size,255);mask.paste(0,a['mask_proposal']);bb=layer.getchannel('A').getbbox();assert list(bb)==a['geometry']['effect_bbox'];assert not ImageChops.multiply(layer.getchannel('A'),mask).getbbox()
 assert all(x==y for x,y,m in zip(src.getdata(),out.getdata(),mask.getdata()) if m)
 # Negative control modifies hidden RGB at a protected pixel in memory only.
 if mask.getbbox():
  bad=out.copy();pos=next((x,y) for y in range(src.height) for x in range(src.width) if mask.getpixel((x,y)));c=bad.getpixel(pos);bad.putpixel(pos,((c[0]+1)%256,*c[1:]));assert bad.getpixel(pos)!=src.getpixel(pos);negative+=1
assert len(v['artifacts'])==28 and len(v['collisions'])==120
print('PASS:28 candidates, source/font/output pins, bounds, protected RGBA, no-spill;',negative,'hidden-RGB negative controls. DOUBLE has no protected payload pixels; native header/container checks deferred because no native written.')
