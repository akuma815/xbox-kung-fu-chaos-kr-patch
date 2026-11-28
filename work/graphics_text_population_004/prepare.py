import json,hashlib
from pathlib import Path
from collections import Counter
from PIL import Image,ImageDraw
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');P=R/'work/graphics_text_population_003';O=R/'work/graphics_text_population_004';H=lambda b:hashlib.sha256(b).hexdigest()
t=json.loads((P/'level_texture_inventory.json').read_text(encoding='utf8'));rv=json.loads((P/'visual_reviews.json').read_text(encoding='utf8'));seen={(x['asset_index'],x['texture_ordinal']):x for x in rv};pixels={}
for x in t:
 if (x['asset_index'],x['texture_ordinal']) in seen:pixels.setdefault(x['rgba_sha256'],[]).append([x['asset_index'],x['texture_ordinal']])
records=[]
for x in t:
 if not any(s in x['source_asset']['container'] for s in ['closing_scene','deleted_scene']):continue
 k=(x['asset_index'],x['texture_ordinal']);y=dict(x);records.append(y)
 if k in seen:y['status_004']='previously_viewed_003';continue
 if 'png' not in x:y['status_004']='unresolved_format';continue
 if x['rgba_sha256'] in pixels:y.update(status_004='pixel_identical_to_reviewed_003_not_reviewed_again',identical_to=pixels[x['rgba_sha256']]);continue
 y['status_004']='new_distinct_pixels_pending_view'
for ai in sorted(set(x['asset_index'] for x in records)):
 group=[x for x in records if x['asset_index']==ai and x['status_004']=='new_distinct_pixels_pending_view']
 for page,start in enumerate(range(0,len(group),20)):
  chunk=group[start:start+20];im=Image.new('RGB',(1200,((len(chunk)+3)//4)*250),(60,60,60));d=ImageDraw.Draw(im)
  for i,x in enumerate(chunk):
   px=i%4*300;py=i//4*250;src=Image.open(P/x['png']);assert H(src.tobytes())==x['rgba_sha256'];src.thumbnail((294,210));im.paste(src,(px,py),src);d.text((px+2,py+211),f"{ai}:{x['texture_ordinal']} {x['name']}\nANALYSIS source mip0",fill='white');x['sheet_004']=f'sheet_{ai:03d}_{page:02d}.jpg'
  im.save(O/f'sheet_{ai:03d}_{page:02d}.jpg')
(O/'inventory.json').write_text(json.dumps(records,indent=2,ensure_ascii=False),encoding='utf8');print(Counter(x['status_004'] for x in records));print([(ai,Counter(x['status_004'] for x in records if x['asset_index']==ai)) for ai in sorted(set(x['asset_index'] for x in records))])
