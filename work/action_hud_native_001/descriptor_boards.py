import sys
sys.dont_write_bytecode=True
from PIL import Image,ImageDraw
import pipeline as p
O=p.O;R=p.R
_,_,_,_,assets=p.baseline()
for mode,scale in [('consumer',.7),('smallest',.55),('consumer75',.55*.75)]:
 sheet=Image.new('RGB',(900,110*len(p.N)+40),(38,42,48));d=ImageDraw.Draw(sheet);d.text((10,10),mode+' descriptor aspect | SOURCE / ART / BC3 | NOT GAMEPLAY',fill='white')
 for row,n in enumerate(p.N):
  a=assets[n];src=Image.frombytes('RGBA',(a['w'],a['h']),p.decode_bc3(a['payload'],a['w'],a['h']));sel=__import__('json').loads((O/'selection.json').read_text('utf8'));art=Image.fromarray(p.art_pixels(Image.open(R/sel['assets'][n]['path']),a)[0]);native=Image.open(O/'candidate_001'/(n+'_native.png'))
  for col,im in enumerate([src,art,native]):
   im=im.resize((round(a['w']*scale),round(32*scale)),Image.Resampling.BILINEAR);x=col*300;y=40+row*110;d.text((x+8,y),n,fill='white')
   for k,bg in enumerate([24,112,235]):
    tile=Image.new('RGBA',im.size,(bg,bg,bg,255));tile.alpha_composite(im);sheet.paste(tile.convert('RGB'),(x+(300-im.width)//2,y+22+k*(im.height+3)))
 p.png(O/('comparison_'+mode+'_descriptor.png'),sheet)
