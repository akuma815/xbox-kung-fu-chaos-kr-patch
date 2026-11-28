from pathlib import Path
import hashlib,json,io,sys
import PIL,fontTools
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops,features
from fontTools.ttLib import TTFont
O=Path(__file__).resolve().parent; R=O.parent.parent; F=R.parent.parent/'Font'; P=R/'work/movie_grade_native_plan_001'
H=lambda b:hashlib.sha256(b).hexdigest()
def png(im):
 b=io.BytesIO();im.save(b,format='PNG',compress_level=9);return b.getvalue()
def save(im,p):p.write_bytes(png(im))
def shift(im,x,y):
 a=Image.new('L',im.size);a.paste(im,(x,y));return a
terms=json.loads((P/'current008_and_consumer.json').read_text('utf8'))['terms']; masks={x['name']:x for x in json.loads((P/'exact_masks_and_format.json').read_text('utf8'))['masks']}
source={x['name']:{k:x[k] for k in ['source_png','source_png_sha256','rgba_sha256_reference_decoder']} for x in json.loads((P/'source_and_noop.json').read_text('utf8'))['english']}
fixed=['\ucd08\ub300\ubc15','\ub73b\ubc16\uc758 \ud765\ud589\uc791','\ubcf8\uc804','\ub9dd\uc791','\ube44\ub514\uc624 \uc9c1\ud589'];assert [x['wording'] for x in terms]==fixed
fonts={}; chars=sorted(set(''.join(fixed)))
for style,fn,pin in [('Galmuri','Galmuri11-Bold.ttf','5265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af'),('Gamja','GamjaFlower-Regular.ttf','39c519118fe8a8e78a402d0977ca05c4dd585228acd8dbf24df492ecfe9399cf')]:
 p=F/fn;assert H(p.read_bytes())==pin;t=TTFont(p);cm=t.getBestCmap();assert all(ord(c) in cm for c in chars)
 ns={str(i):sorted(set(n.toUnicode() for n in t['name'].names if n.nameID==i and n.platformID==3)) for i in [0,1,2,5,13,14]};assert any('Open Font License' in s for s in ns['13'])
 fonts[style]={'path':str(p),'sha256':pin,'metadata':ns,'cmap':{c:cm[ord(c)] for c in chars}};(O/style).mkdir(exist_ok=True)
 (O/(style+'_embedded_license.txt')).write_text('\n'.join(ns['13']+ns['14']),encoding='utf8')
 for c in chars:
  if not c.isspace():assert ImageFont.truetype(str(p),48).getmask(c).getbbox()

def render(text,style,size,env,kind):
 top=size[1]==64; ss=4 if style=='Gamja' else 1; outline=2 if top else 1; shadow=outline; stroke=(1 if not top else 2) if style=='Gamja' else 0
 rejected=[]
 for pt in range((80 if top else 40) if style=='Gamja' else (48 if top else 24),9,-1):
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
 palette={'gold':[(255,250,151),(255,210,20),(188,113,0),(255,213,19)],'green':[(175,255,126),(56,232,13),(16,129,5),(89,229,11)],'red':[(255,159,158),(242,83,90),(167,35,44),(240,92,100)]}[kind]
 im=Image.new('RGBA',local.size);lay=Image.new('RGBA',local.size,(20,13,9,0));lay.putalpha(sb.point(lambda v:v*175//255));im.alpha_composite(lay)
 lay=Image.new('RGBA',local.size,(51,30,9,0) if kind=='gold' else (20,28,16,0) if kind=='green' else (54,18,25,0));lay.putalpha(ob);im.alpha_composite(lay)
 lay=Image.new('RGBA',local.size);d=ImageDraw.Draw(lay);b=local.getbbox()
 for y in range(local.height):
  t=max(0,min(1,(y-b[1])/max(1,b[3]-b[1]-1)))*3;i=min(2,int(t));u=t-i;c=tuple(round(palette[i][k]*(1-u)+palette[i+1][k]*u) for k in range(3));d.line((0,y,local.width,y),fill=(*c,255))
 lay.putalpha(local);im.alpha_composite(lay)
 edge=ImageChops.subtract(local,shift(local,0,1));lay=Image.new('RGBA',local.size,(*palette[0],0));lay.putalpha(edge.point(lambda v:v*140//255));im.alpha_composite(lay)
 x=(env[0]+env[2]-im.width)//2;y=(env[1]+env[3]-im.height)//2
 result=Image.new('RGBA',size);result.paste(im,(x,y));mask=Image.new('L',size);mask.paste(local,(x,y));bb=result.getchannel('A').getbbox(); margins=[bb[0]-env[0],bb[1]-env[1],env[2]-bb[2],env[3]-bb[3]];assert min(margins)>=1
 return result,mask,{'font_px':pt,'fill_stroke_px':stroke,'outline_px':outline,'shadow_xy':[shadow,shadow],'supersampling':ss,'resample':'BOX' if ss>1 else 'none','effect_bbox':bb,'margins_LTRB':margins,'fit_rejections':rejected}

report={'status':'Candidate only; wording reviewed but human approval false; no production choice','fonts':fonts,'literal_utf8_sha256':{t:H(t.encode()) for t in fixed},'input_sha256':{str(p.relative_to(R)):H(p.read_bytes()) for p in P.glob('*') if p.name in ['REPORT.md','exact_masks_and_format.json','current008_and_consumer.json','source_and_noop.json']},'versions':{'Python':sys.version,'Pillow':PIL.__version__,'fontTools':fontTools.__version__,'FreeType':features.version_module('freetype2')},'recipe_sha256':H(Path(__file__).read_bytes()),'artifacts':[]};imgs={}
for idx,t in enumerate(terms):
 n=t['name'];env=masks[n]['editable_half_open'];sp=R/source[n]['source_png'];assert H(sp.read_bytes())==source[n]['source_png_sha256'];src=Image.open(sp).convert('RGBA');assert H(src.tobytes())==source[n]['rgba_sha256_reference_decoder'];imgs['Source',n]=src
 clean=src.copy();clean.paste((0,0,0,0),env);assert H(clean.tobytes())==masks[n]['clean_reference_rgba_sha256'];save(clean,O/(n+'_clean.png'))
 for style in fonts:
  layer,mask,m=render(t['wording'],style,src.size,env,'gold' if idx<2 else 'green' if idx==2 else 'red');again,_,_=render(t['wording'],style,src.size,env,'gold' if idx<2 else 'green' if idx==2 else 'red');assert png(layer)==png(again)
  out=clean.copy();out.paste(layer.crop(env),env[:2]); outside=Image.new('L',src.size,255);ImageDraw.Draw(outside).rectangle((env[0],env[1],env[2]-1,env[3]-1),fill=0)
  assert all(a==b for a,b,o in zip(src.getdata(),out.getdata(),outside.getdata()) if o);assert not ImageChops.multiply(layer.getchannel('A'),outside).getbbox()
  for label,im in [('new',layer),('mask',mask),('composite',out)]:save(im,O/style/(n+'_'+label+'.png'))
  imgs[style,n]=out; sizes={'native':src.size,'consumer':tuple(map(int,t['consumer_base_dimensions'])),'consumer75':tuple(round(float(v)*.75) for v in t['consumer_base_dimensions'])}
  alphas={}
  for k,sz in sizes.items():
   im=out if k=='native' else out.resize(sz,Image.Resampling.BILINEAR);save(im,O/style/(n+'_'+k+'.png'));a=im.getchannel('A');alphas[k]={'size':sz,'bbox':a.getbbox(),'pixels_alpha_ge128':sum(v>=128 for v in a.getdata())}
  report['artifacts'].append({'name':n,'literal':t['wording'],'style':style,'source_png_sha256':H(sp.read_bytes()),'clean_rgba_sha256':H(clean.tobytes()),'rgba_sha256':H(out.tobytes()),'repeat_render_png_identical':True,'outside_rgba_exact':True,'new_alpha_outside_zero':True,'envelope':env,'sizes_alpha':alphas,**m})
for mode in ['native','consumer','consumer75']:
 cw=540 if mode=='native' else 300;rh=270 if mode=='native' else 175
 sheet=Image.new('RGB',(cw*3,rh*5+40),(38,42,48));d=ImageDraw.Draw(sheet);d.text((12,10),mode+' | SOURCE / GALMURI / GAMJA | actual pixel sizes, BILINEAR reductions; NOT GAMEPLAY',fill='white')
 for row,t in enumerate(terms):
  for col,style in enumerate(['Source','Galmuri','Gamja']):
   im=imgs[style,t['name']];sz=im.size if mode=='native' else tuple(round(float(v)*(0.75 if mode=='consumer75' else 1)) for v in t['consumer_base_dimensions']);im=im if sz==im.size else im.resize(sz,Image.Resampling.BILINEAR)
   x=col*cw;y=40+row*rh;d.text((x+8,y),style+' '+t['name'].replace('hud_',''),fill='white')
   for j,bg in enumerate([(20,23,28),(112,112,112),(235,235,227)]):
    yy=y+22+j*(im.height+10);b=Image.new('RGBA',im.size,(*bg,255));b.alpha_composite(im);sheet.paste(b.convert('RGB'),(x+(cw-im.width)//2,yy))
 save(sheet,O/('comparison_'+mode+'.png'))
report['output_sha256']={str(p.relative_to(O)):H(p.read_bytes()) for p in O.rglob('*') if p.is_file() and (p.suffix=='.png' or p.name.endswith('_embedded_license.txt') or p.name=='render.py')};(O/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print([(a['style'],a['name'],a['font_px'],a['margins_LTRB']) for a in report['artifacts']]);print('PASS 10 candidates; repeated renders identical; outside RGBA exact')



