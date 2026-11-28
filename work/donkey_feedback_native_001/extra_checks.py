import sys,json,copy
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;sys.path.insert(0,str(O));import pipeline as p
from PIL import Image
sel=json.loads((O/'selection.json').read_bytes());t,j,m,ms,assets=p.baseline();a=assets['hud_donkey'];im=Image.open(O/'hud_donkey_art.png').convert('RGBA');neg=[]
def reject(n,fn):
 try:fn()
 except (ValueError,KeyError,IndexError,AssertionError):neg.append(n)
 else:raise ValueError('Negative accepted '+n)
x=im.copy();x.putpixel((0,0),(255,0,0,255));reject('alpha_spill_before_restoration',lambda:p.art_pixels(x,a))
y=im.copy();y.putpixel((0,0),(1,2,3,0));reject('transparent_input_hidden_rgb',lambda:p.art_pixels(y,a))
reject('wrong_canvas',lambda:p.art_pixels(im.resize((128,16)),a))
z=copy.deepcopy(sel);z['font']['glyphs'].pop('\ubc14');reject('missing_required_glyph_record',lambda:p.check_selection(z))
z=copy.deepcopy(sel);z['assets']['hud_donkey']['literal']='\ubc14\ubcf4';reject('dropped_exclamation',lambda:p.check_selection(z))
p.js(O/'extra_checks.json',{'negative_rejections':neg,'glyph_coverage':sel['font']['glyphs'],'exact_utf8_hex':sel['assets']['hud_donkey']['literal'].encode().hex(),'alpha_support_claim':'selected art equals decoded native; original English support intentionally replaced inside envelope','color_claim':'established red gradient retained as tonal family; not exact old-text RGB at changed glyph pixels','runtime':'NOT_RUN'})
