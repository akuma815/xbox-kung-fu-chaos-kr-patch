import json
from pathlib import Path
from PIL import Image,ImageDraw
O=Path(__file__).resolve().parent;s=json.loads((O/'selection.json').read_text('utf8'));sheet=Image.new('RGB',(1500,1700),(60,60,60));d=ImageDraw.Draw(sheet);y=5
for n in s['assets']:
 im=Image.open(O/'candidate_003'/(n+'_native.png'));base=s['assets'][n]['events'][0]['consumer_base'];d.text((5,y),n,fill='white')
 for col,f in enumerate([1,.75,.5]):
  z=im.resize(tuple(round(v*f) for v in base),Image.Resampling.BILINEAR);sheet.paste(z,(col*500+(500-z.width)//2,y+20),z)
 y+=150
sheet.save(O/'consumer_scales_review_v3.png')
