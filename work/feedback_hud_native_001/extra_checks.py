import sys,json
sys.dont_write_bytecode=True
import pipeline as p
from PIL import Image
sel=json.loads((p.O/'selection.json').read_text('utf8'));t,j,m,ms,assets=p.baseline();neg=[]
def reject(label,fn):
 try:fn()
 except (ValueError,AssertionError):neg.append(label)
 else:raise AssertionError('Accepted '+label)
a=assets['hud_good'];im=Image.open(p.R/sel['assets']['hud_good']['path']).convert('RGBA')
bad=im.copy();bad.putpixel((0,0),(1,2,3,255));reject('art_alpha_outside_mask',lambda:p.art_pixels(bad,a))
bad2=im.copy();bad2.putpixel((0,0),(1,2,3,0));reject('transparent_input_hidden_rgb',lambda:p.art_pixels(bad2,a))
reject('wrong_canvas',lambda:p.art_pixels(im.resize((128,16)),a))
original=p.encode_block
p.encode_block=lambda pixels:bytes(8)+original(pixels)[8:]
reject('encoder_alpha_loss_rejected_in_prepare',lambda:p.prepare(sel));p.encode_block=original
out=(p.O/'candidate_001/global_en.txd').read_bytes();files={}
for n,a in assets.items():
 b=out[a['s']:a['e']];path=p.O/(n+'.native');p.save(path,b);assert path.read_bytes()==b;files[n]={'path':path.name,'size':len(b),'sha256':p.H(b)}
p.js(p.O/'extra_checks.json',{'negative_rejections':neg,'native_files':files})
