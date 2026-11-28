import sys,math,json,struct
sys.dont_write_bytecode=True
from pathlib import Path
from PIL import Image,ImageDraw,ImageChops
import pipeline as p
R=p.R;O=p.O;H=p.H
out=(O/'candidate_001/global_en.txd').read_bytes();t,j,m,ms,aa=p.baseline();imgs={};native_images={};report={'inputs':{}};pins={}
def save(im,path):
 path.parent.mkdir(exist_ok=True,parents=True)
 if path.exists():p.require(Image.open(path).convert(im.mode).tobytes()==im.tobytes(),'Existing diagnostic drift')
 else:p.png(path,im)
for name,(s,e) in p.natives(t).items():
 w,h=struct.unpack_from('<HH',t,s+80);fmt=t[s+87]
 if fmt!=15:continue
 old=Image.frombytes('RGBA',(w,h),p.decode_bc3(t[s+92:e],w,h));new=Image.frombytes('RGBA',(w,h),p.decode_bc3(out[s+92:e],w,h))
 if name in p.N:imgs['Source',name]=old;imgs['BC3',name]=new
 else:
  p.require(t[s:e]==out[s:e],'Neighbor changed');native_images[name]=old;pins[name]={'native_sha256':H(t[s:e]),'rgba_sha256':H(old.tobytes())}
# Digits reside in unchanged global_common.txd, not global_en.txd.
common=(R/'extracted/jam/global_common/global_common.txd').read_bytes()
p.require(H(common)=='fd1c91d4f4918776d8e8a305eec1d4a4b4f65fe57cfb21940f50fce8f8abcff7','Common source mismatch')
for a in json.loads((R/'work/graphics_text_population_002/textures.json').read_text('utf8')):
 if a['asset_index']==53 and a['name'] in ['0','1','2']:
  s=a['struct_offset'];e=s+a['struct_size'];p.require(H(common[s:e])==a['struct_sha256'],'Digit native mismatch');im=Image.frombytes('RGBA',(a['width'],a['height']),p.decode_bc3(common[s+92:e],a['width'],a['height']));native_images[a['name']]=im;pins[a['name']]={'container':'global_common.txd','native_sha256':H(common[s:e]),'rgba_sha256':H(im.tobytes())}
# Neighbor recipes use original unchanged token textures and first matching table entries.
ctx=json.loads((R/'work/hud_graphics_consumer_context_001/context.json').read_text('utf8'));alphabet={}
for e in ctx['alphabet47']:alphabet.setdefault(e['token'],e)
assets={e['texture']['name']:e['texture'] for e in ctx['assets']}
assets.update({e['name']:e for e in json.loads((R/'work/graphics_text_population_002/textures.json').read_text('utf8')) if e['asset_index']==53 and e.get('png')})
recipes=['d k','D k','d K','D K','dw','Dw','2 k C','10 k C','2 K C','10 K C'];collisions=[]
for style in ['Source','BC3']:
 board=Image.new('RGB',(3200,60+len(recipes)*155),(45,45,45));d=ImageDraw.Draw(board);d.text((8,8),style+' exact token advance 0.8; base / trough / terminal .95 / terminal .99',fill='white')
 for ri,recipe in enumerate(recipes):
  for ci,(label,sx,sy,alpha) in enumerate([('base',25.6,25.6,1),('trough',19.2,19.2,1),('terminal95',32,19.2,.5),('terminal99',62.9248,14.08,.1)]):
   width=math.ceil(sum(alphabet[c]['width_units']*sx*.8 for c in recipe)+100);height=math.ceil(sy)+2;canvas=Image.new('RGBA',(width,height));occupancy=Image.new('L',canvas.size);x=0;pairs=[];previous=[]
   for c in recipe:
    e=alphabet[c];n=e['texture'];sz=(round(e['width_units']*sx),round(sy));im=imgs.get((style,n))
    if n is None:
     x+=e['width_units']*sx*.8;continue
    if im is None:
     a=assets[n];im=native_images[n]
    im=im.resize(sz,Image.Resampling.BILINEAR);a=Image.new('L',canvas.size);a.paste(im.getchannel('A'),(round(x),0));strong=a.point(lambda v:255 if v>=32 else 0)
    for pc,pa in previous:
     ov=ImageChops.multiply(strong,pa);count=sum(v>0 for v in ov.getdata())
     if count:pairs.append({'left':pc,'right':c,'overlap_alpha_ge32_pixels':count})
    previous.append((c,strong));im.putalpha(im.getchannel('A').point(lambda v:round(v*alpha)));canvas.alpha_composite(im,(round(x),0));x+=e['width_units']*sx*.8
   collisions.append({'font':style,'recipe':recipe,'view':label,'scale_xy':[sx,sy],'diagnostic_alpha':alpha,'collisions':pairs});save(canvas,O/'compositions'/style/f'{ri:02}_{label}.png');d.text((8+ci*800,40+ri*155),recipe+' '+label,fill='white');board.paste(canvas,(8+ci*800,60+ri*155),canvas)
 save(board,O/f'composition_{style}.png')

p.js(O/'neighbor_recipes.json',{'recipes':recipes,'advance_factor':.8,'collisions':collisions,'unchanged_native_pins':pins,'runtime':'NOT_RUN','terminal_samples':'Ideal-decimal diagnostic geometry and nominal alpha; actual tint/channel/rounding unverified','boundary':'Source and BC3 decoded from exact current009/candidate natives; no PNG game substitution'})
