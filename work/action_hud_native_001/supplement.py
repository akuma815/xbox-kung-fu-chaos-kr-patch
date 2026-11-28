import sys,json,struct
sys.dont_write_bytecode=True
from unittest.mock import patch
from PIL import Image
import numpy as np
import pipeline as p
O=p.O;R=p.R
selection=json.loads((O/'selection.json').read_text('utf8'));p.check_selection(selection)
class MissingFont:
 def getBestCmap(self):return {}
with patch('fontTools.ttLib.TTFont',return_value=MissingFont()):
 try:p.check_selection(selection)
 except ValueError:missing=True
 else:raise ValueError('Missing glyph accepted')
# BC3 color four-entry rule even for c0<=c1; selector3 cannot become BC1 transparent black.
fixtures=[]
for c0,c1 in [(0,65535),(31,31),(65535,0)]:
 b=bytes([255,0])+bytes(6)+struct.pack('<HHI',c0,c1,0xffffffff)
 ref=p.decode_bc3(b,4,4);pil=Image.frombytes('RGBA',(4,4),b,'bcn',(3,'DXT5')).tobytes();p.require(max(abs(x-y) for x,y in zip(ref,pil))<=1,'BC3 endpoint boundary')
 p.require(all(ref[i]==255 for i in range(3,len(ref),4)),'BC3 selector3 transparent bug');fixtures.append({'c0':c0,'c1':c1,'rgba_sha256':p.H(ref)})
review=json.loads((O/'review.json').read_text('utf8'));neighbors=json.loads((O/'neighbor_recipes.json').read_text('utf8'))
p.js(O/'supplemental_checks.json',{'missing_glyph_rejected':missing,'BC3_four_color_boundaries':fixtures,'collision_cases':{s:sum(bool(x['collisions']) for x in neighbors['collisions'] if x['font']==s) for s in ['Source','BC3']},'all14_alpha_exact':all(x['alpha_max_error']==0 for x in review['metrics'].values()),'runtime':'NOT_RUN'})
