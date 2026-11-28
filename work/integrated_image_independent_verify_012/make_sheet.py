from PIL import Image,ImageDraw
import pathlib
W=pathlib.Path(__file__).resolve().parent
ps=sorted(W.glob('*_actual_decoded.png'));assert len(ps)==11
sheet=Image.new('RGB',(1200,900),(30,30,30));d=ImageDraw.Draw(sheet);d.text((12,8),'ACTUAL ISO012 decoded sprites / native dimensions / static only, not gameplay',fill='white')
for i,p in enumerate(ps):
 im=Image.open(p).convert('RGBA');y=35+i*77;d.text((8,y),p.stem,fill='white')
 for x,bg in [(230,24),(500,112),(770,235)]:
  c=Image.new('RGBA',im.size,(bg,bg,bg,255));c.alpha_composite(im);sheet.paste(c.convert('RGB'),(x,y))
sheet.save(W/'actual_art_review.png')

