import json
from pathlib import Path
from PIL import Image,ImageDraw
O=Path(__file__).resolve().parent;s=json.loads((O/'selection.json').read_text('utf8'));sheet=Image.new('RGB',(600,1300),(35,35,35));d=ImageDraw.Draw(sheet);y=5
for n in s['assets']:
 im=Image.open(O/'candidate_003'/(n+'_native.png'));d.text((5,y),n,fill='white');sheet.paste(im,(40,y+17),im);y+=im.height+30
sheet.save(O/'all11_decoded_review_v3.png')
