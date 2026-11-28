from pathlib import Path
import hashlib,json,io,sys,math
import PIL,fontTools
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops,features
from fontTools.ttLib import TTFont
O=Path(__file__).resolve().parent;R=O.parent.parent;F=R.parent.parent/'Font';P=R/'work/action_hud_native_plan_001'
H=lambda b:hashlib.sha256(b).hexdigest()
def png(im):
 b=io.BytesIO();im.save(b,format='PNG',compress_level=9);return b.getvalue()
def save(im,p):p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(png(im))
def shift(im,x,y):
 a=Image.new('L',im.size);a.paste(im,(x,y));return a
plan=json.loads((P/'plan.json').read_text('utf8'));auth=R/'workspace/text/translation/hud_action_score_authored_001.json'
assert H(auth.read_bytes())==plan['pins'][str(auth.relative_to(R)).replace('\\','/')]
phrases={e['texture_name']:e['draft_text'] for e in json.loads(auth.read_text('utf8'))['entries']}
items=sorted(plan['items'],key=lambda i:i['name']!='hud_trip');fonts={};chars=sorted(set(''.join(phrases.values())))
for style,fn,pin in [('Galmuri','Galmuri11-Bold.ttf','5265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af'),('Gamja','GamjaFlower-Regular.ttf','39c519118fe8a8e78a402d0977ca05c4dd585228acd8dbf24df492ecfe9399cf')]:
 p=F/fn;assert H(p.read_bytes())==pin;t=TTFont(p);cm=t.getBestCmap();assert all(ord(c) in cm for c in chars)
 ns={str(i):sorted(set(n.toUnicode() for n in t['name'].names if n.nameID==i and n.platformID==3)) for i in [0,1,2,5,13,14]};assert any('Open Font License' in x for x in ns['13'])
 fonts[style]={'path':str(p),'sha256':pin,'metadata':ns,'cmap':{c:cm[ord(c)] for c in chars}};(O/style).mkdir(exist_ok=True)
 (O/(style+'_embedded_license.txt')).write_text('\n'.join(ns['13']+ns['14']),encoding='utf8')
 for c in chars:
  if not c.isspace():assert ImageFont.truetype(str(p),24).getmask(c).getbbox()
def render(text,style,size,env,kind,no_shadow=False):
 top=size[1]==64; ss=4 if style=='Gamja' else 1; outline=2 if top else 1; shadow=0 if no_shadow else outline; stroke=(1 if not top else 2) if style=='Gamja' else 0
 rejected=[]
 for pt in ([24] if no_shadow else range((80 if top else 29) if style=='Gamja' else (48 if top else 24),9,-1)):
  font=ImageFont.truetype(fonts[style]['path'],pt*ss,layout_engine=ImageFont.Layout.BASIC);bb=font.getbbox(text,stroke_width=stroke*ss); pad=10*ss
  local=Image.new('L',(((bb[2]-bb[0]+pad*2+ss-1)//ss)*ss,((bb[3]-bb[1]+pad*2+ss-1)//ss)*ss));ImageDraw.Draw(local).text((pad-bb[0],pad-bb[1]),text,font=font,fill=255,stroke_width=stroke*ss)
  if ss>1:local=local.resize((round(local.width/ss),round(local.height/ss)),Image.Resampling.BOX)
  b=local.getbbox();local=local.crop((b[0]-outline-shadow,b[1]-outline-shadow,b[2]+outline+shadow,b[3]+outline+shadow))
  ob=local.filter(ImageFilter.MaxFilter(2*outline+1)); sb=shift(ob,shadow,shadow);effects=ImageChops.lighter(ob,sb).getbbox();w,h=effects[2]-effects[0],effects[3]-effects[1]
  if w<=env[2]-env[0]-2 and h<=env[3]-env[1]-2:break
  rejected.append({'font_px':pt,'effects_size':[w,h]})
 else:raise RuntimeError('FIT FAILURE '+text)
 # Crop effects with one extra transparent pixel, then center. No visible pixels are clipped.
 crop=(effects[0]-1,effects[1]-1,effects[2]+1,effects[3]+1);local=local.crop(crop);ob=ob.crop(crop);sb=sb.crop(crop)
 palette=[(255,255,255),(255,255,239),(255,255,198),(255,255,222)]
 im=Image.new('RGBA',local.size);lay=Image.new('RGBA',local.size,(0,0,0,0));lay.putalpha(sb.point(lambda v:v*175//255));im.alpha_composite(lay)
 lay=Image.new('RGBA',local.size,(0,0,0,0));lay.putalpha(ob);im.alpha_composite(lay)
 lay=Image.new('RGBA',local.size);d=ImageDraw.Draw(lay);b=local.getbbox()
 for y in range(local.height):
  t=max(0,min(1,(y-b[1])/max(1,b[3]-b[1]-1)))*3;i=min(2,int(t));u=t-i;c=tuple(round(palette[i][k]*(1-u)+palette[i+1][k]*u) for k in range(3));d.line((0,y,local.width,y),fill=(*c,255))
 lay.putalpha(local);im.alpha_composite(lay)
 edge=ImageChops.subtract(local,shift(local,0,1));lay=Image.new('RGBA',local.size,(*palette[0],0));lay.putalpha(edge.point(lambda v:v*140//255));im.alpha_composite(lay)
 x=(env[0]+env[2]-im.width)//2;y=(env[1]+env[3]-im.height)//2
 result=Image.new('RGBA',size);result.paste(im,(x,y));mask=Image.new('L',size);mask.paste(local,(x,y));bb=result.getchannel('A').getbbox(); margins=[bb[0]-env[0],bb[1]-env[1],env[2]-bb[2],env[3]-bb[3]];assert min(margins)>=1
 return result,mask,{'font_px':pt,'fill_stroke_px':stroke,'outline_px':outline,'shadow_xy':[shadow,shadow],'supersampling':ss,'resample':'BOX' if ss>1 else 'none','effect_bbox':bb,'margins_LTRB':margins,'fit_rejections':rejected}

report={'status':'Diagnostic candidates only; no masks, wording or art adopted','fonts':fonts,'inputs':{},'versions':{'Python':sys.version,'Pillow':PIL.__version__,'fontTools':fontTools.__version__,'FreeType':features.version_module('freetype2')},'artifacts':[]};imgs={}
for f in [P/'plan.json',P/'plan_summary.json',P/'REPORT.md',P/'STYLE3_TERMINAL_ADDENDUM_001.md',auth,R/'work/hud_graphics_consumer_context_001/context.json',R/'work/graphics_text_population_002/textures.json']:
 report['inputs'][str(f.relative_to(R))]=H(f.read_bytes())
for it in items:
 n=it['name'];text=phrases[n];assert text==it['working_phrase'];pr=it['proposals'][1];env=pr['rectangle_half_open'];sp=R/it['source_png'];assert H(sp.read_bytes())==it['source_png_sha256'];report['inputs'][it['source_png']]=H(sp.read_bytes());src=Image.open(sp).convert('RGBA');imgs['Source',n]=src
 clean=src.copy();clean.paste((0,0,0,0),env);assert H(clean.tobytes())==pr['clean_RGBA_sha256'];save(clean,O/'clean'/f'{n}.png')
 outside=Image.new('L',src.size,255);outside.paste(0,env)
 for style in fonts:
  layer,fill,m=render(text,style,src.size,env,'cream');again,_,_=render(text,style,src.size,env,'cream');assert png(layer)==png(again)
  out=clean.copy();out.paste(layer.crop(env),env[:2]);assert not ImageChops.multiply(layer.getchannel('A'),outside).getbbox()
  assert all(a==b for a,b,q in zip(src.getdata(),out.getdata(),outside.getdata()) if q)
  for label,im in [('new',layer),('fill',fill),('composite',out)]:save(im,O/style/f'{n}_{label}.png')
  imgs[style,n]=out
  views={'native':src.size,'normal':(round(src.width*.7),22),'repeat1':(round(src.width*.625),20),'smallest':(round(src.width*.55),18),'diagnostic75':(round(src.width*.55*.75),13)}
  for label,sz in views.items():
   for filt in ['BILINEAR','NEAREST']:
    im=out.resize(sz,getattr(Image.Resampling,filt));save(im,O/style/f'{n}_{label}_{filt}.png')
  report['artifacts'].append({'name':n,'phrase':text,'phrase_utf8_sha256':H(text.encode()),'font':style,'mask_proposal':env,'mask_adopted':False,'clean_rgba_sha256':H(clean.tobytes()),'source_native_sha256':it['source_native_sha256'],'geometry':m,'views':views,'consumer_status':'provisional stress only; exact style unresolved' if n in ['hud_taunt','hud_counter'] else 'ordinary action scale or shared style3; see report','protected_pixel_pass':True,'no_spill_pass':True,'repeat_render_identical':True})
# Actual pixel-scale review boards, all sources viewed separately before generation.
for label,scale in [('native',1),('normal',.7),('smallest',.55),('diagnostic75',.55*.75)]:
 board=Image.new('RGB',(1050,60+len(items)*100),(35,38,42));d=ImageDraw.Draw(board);d.text((10,10),label+' | Source / Galmuri / Gamja | actual pixels, dark / gray / light',fill='white')
 for row,it in enumerate(items):
  n=it['name'];y=50+row*100;d.text((8,y),n,fill='white')
  for col,style in enumerate(['Source','Galmuri','Gamja']):
   src=imgs[style,n];sz=(round(src.width*scale),round(src.height*scale));im=src.resize(sz,Image.Resampling.BILINEAR)
   for j,bg in enumerate([(18,20,24),(110,110,110),(230,230,230)]):
    tile=Image.new('RGBA',(270,sz[1]+2),(*bg,255));tile.alpha_composite(im,(2,1));board.paste(tile.convert('RGB'),(205+col*280,y+j*(sz[1]+1)))
 save(board,O/f'comparison_{label}.png')
# Neighbor recipes use original unchanged token textures and first matching table entries.
ctx=json.loads((R/'work/hud_graphics_consumer_context_001/context.json').read_text('utf8'));alphabet={}
for e in ctx['alphabet47']:alphabet.setdefault(e['token'],e)
assets={e['texture']['name']:e['texture'] for e in ctx['assets']}
assets.update({e['name']:e for e in json.loads((R/'work/graphics_text_population_002/textures.json').read_text('utf8')) if e['asset_index']==53 and e.get('png')})
recipes=['d k','D k','d K','D K','dw','Dw','2 k C','10 k C','2 K C','10 K C'];collisions=[]
for style in ['Source','Galmuri','Gamja']:
 board=Image.new('RGB',(3200,60+len(recipes)*155),(45,45,45));d=ImageDraw.Draw(board);d.text((8,8),style+' exact token advance 0.8; base / trough / terminal .95 / terminal .99',fill='white')
 for ri,recipe in enumerate(recipes):
  for ci,(label,sx,sy,alpha) in enumerate([('base',25.6,25.6,1),('trough',19.2,19.2,1),('terminal95',32,19.2,.5),('terminal99',62.9248,14.08,.1)]):
   width=math.ceil(sum(alphabet[c]['width_units']*sx*.8 for c in recipe)+100);height=math.ceil(sy)+2;canvas=Image.new('RGBA',(width,height));occupancy=Image.new('L',canvas.size);x=0;pairs=[];previous=[]
   for c in recipe:
    e=alphabet[c];n=e['texture'];sz=(round(e['width_units']*sx),round(sy));im=imgs.get((style,n))
    if n is None:
     x+=e['width_units']*sx*.8;continue
    if im is None:
     a=assets[n];f=R/'work/graphics_text_population_002'/a['png'];report['inputs'][str(f.relative_to(R))]=H(f.read_bytes());im=Image.open(f).convert('RGBA')
    im=im.resize(sz,Image.Resampling.BILINEAR);a=Image.new('L',canvas.size);a.paste(im.getchannel('A'),(round(x),0));strong=a.point(lambda v:255 if v>=32 else 0)
    for pc,pa in previous:
     ov=ImageChops.multiply(strong,pa);count=sum(v>0 for v in ov.getdata())
     if count:pairs.append({'left':pc,'right':c,'overlap_alpha_ge32_pixels':count})
    previous.append((c,strong));im.putalpha(im.getchannel('A').point(lambda v:round(v*alpha)));canvas.alpha_composite(im,(round(x),0));x+=e['width_units']*sx*.8
   collisions.append({'font':style,'recipe':recipe,'view':label,'scale_xy':[sx,sy],'diagnostic_alpha':alpha,'collisions':pairs});save(canvas,O/'compositions'/style/f'{ri:02}_{label}.png');d.text((8+ci*800,40+ri*155),recipe+' '+label,fill='white');board.paste(canvas,(8+ci*800,60+ri*155),canvas)
 save(board,O/f'composition_{style}.png')
# Explicit 24px Trip core with only decorative shadow removed, no glyph shrink.
it=items[0];env=it['proposals'][1]['rectangle_half_open'];text=phrases[it['name']]
layer,fill,m=render(text,'Galmuri',(128,32),env,'cream',True);again,_,_=render(text,'Galmuri',(128,32),env,'cream',True);assert png(layer)==png(again)
for label,sz in [('native',(128,32)),('normal',(90,22)),('smallest',(70,18)),('diagnostic75',(53,13))]:save(layer.resize(sz,Image.Resampling.BILINEAR),O/'Trip24_no_shadow'/f'{label}.png')
report['trip24_alternative']={'phrase':text,'font':'Galmuri','geometry':m,'change':'Remove 1px offset shadow only; keep black 1px outline and exact24px core; no condense','repeat_identical':True}
report['collisions']=collisions;report['recipe_sha256']=H(Path(__file__).read_bytes());report['output_png_sha256']={str(f.relative_to(O)):H(f.read_bytes()) for f in sorted(O.rglob('*.png'))};(O/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps([{'name':a['name'],'font':a['font'],'px':a['geometry']['font_px'],'bbox':a['geometry']['effect_bbox'],'rejected':a['geometry']['fit_rejections']} for a in report['artifacts']],ensure_ascii=False))
print('Collision cases',sum(bool(c['collisions']) for c in collisions),'/',len(collisions))
