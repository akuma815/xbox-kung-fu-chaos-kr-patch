from pathlib import Path
import hashlib,json,io,sys
import PIL,fontTools
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops,features
from fontTools.ttLib import TTFont
O=Path(__file__).resolve().parent;R=O.parent.parent;F=R.parent.parent/'Font'
H=lambda b:hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_text('utf-8'))
def png(im):
 b=io.BytesIO();im.save(b,format='PNG',compress_level=9);return b.getvalue()
def save(im,p):p.write_bytes(png(im))
def shift(im,x,y):
 a=Image.new('L',im.size);a.paste(im,(x,y));return a
P=R/'work/outcome_hud_native_plan_001/plan.json';W=R/'workspace/text/translation/hud_outcome_wording_authored_001.json';plan=read(P);word=read(W)
words={x['texture_name']:x['draft_text'] for x in word['entries']}
assert len(words)==11
fonts={};chars=sorted(set(''.join(words.values())))
for style,fn,pin in [('Galmuri','Galmuri11-Bold.ttf','5265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af'),('Gamja','GamjaFlower-Regular.ttf','39c519118fe8a8e78a402d0977ca05c4dd585228acd8dbf24df492ecfe9399cf')]:
 p=F/fn;assert H(p.read_bytes())==pin;t=TTFont(p);cm=t.getBestCmap();assert all(ord(c) in cm for c in chars)
 ns={str(i):sorted(set(n.toUnicode() for n in t['name'].names if n.nameID==i and n.platformID==3)) for i in [0,1,2,5,13,14]};assert any('Open Font License' in s for s in ns['13'])
 fonts[style]={'path':str(p),'sha256':pin,'metadata':ns,'glyphs':{c:{'unicode':ord(c),'glyph_name':cm[ord(c)],'outline_sha256':H(t['glyf'][cm[ord(c)]].compile(t['glyf']))} for c in chars}}
 (O/style).mkdir(exist_ok=True);(O/(style+'_embedded_license.txt')).write_text('\n'.join(ns['13']+ns['14']),encoding='utf-8')
 fonts[style]['license_sha256']=H((O/(style+'_embedded_license.txt')).read_bytes())
 for c in chars:
  if not c.isspace():assert ImageFont.truetype(str(p),48).getmask(c).getbbox()

def render(lines,style,size,env,kind):
 ss=4 if style=='Gamja' else 1;outline=2;shadow=2;stroke=1 if style=='Gamja' else 0;gap=8
 rejects=[]
 for pt in range(80 if style=='Gamja' else 60,9,-1):
  font=ImageFont.truetype(fonts[style]['path'],pt*ss,layout_engine=ImageFont.Layout.BASIC)
  bbs=[font.getbbox(line,stroke_width=stroke*ss) for line in lines]
  widths=[b[2]-b[0] for b in bbs];heights=[b[3]-b[1] for b in bbs]
  ww=max(widths);hh=sum(heights)+gap*ss*(len(lines)-1);pad=10*ss
  local=Image.new('L',(((ww+pad*2+ss-1)//ss)*ss,((hh+pad*2+ss-1)//ss)*ss));d=ImageDraw.Draw(local);yy=pad
  for line,b,w,h in zip(lines,bbs,widths,heights):
   d.text((pad+(ww-w)//2-b[0],yy-b[1]),line,font=font,fill=255,stroke_width=stroke*ss);yy+=h+gap*ss
  if ss>1:local=local.resize((local.width//ss,local.height//ss),Image.Resampling.BOX)
  ob=local.filter(ImageFilter.MaxFilter(5));sb=shift(ob,2,2);effects=ImageChops.lighter(ob,sb).getbbox();w,h=effects[2]-effects[0],effects[3]-effects[1]
  if w<=env[2]-env[0]-2 and h<=env[3]-env[1]-2:break
  rejects.append({'font_px':pt,'effect_size':[w,h],'reason':'effect extent exceeds source-snapped capacity with 1px guard'})
 else:raise RuntimeError('No fit')
 crop=(effects[0]-1,effects[1]-1,effects[2]+1,effects[3]+1);local=local.crop(crop);ob=ob.crop(crop);sb=sb.crop(crop)
 palette={'red':[(255,155,150),(248,58,55),(175,28,29),(245,75,70)],'green':[(162,255,115),(50,231,10),(14,132,4),(68,231,12)],'gold':[(255,252,166),(255,210,22),(190,116,4),(255,216,28)]}[kind]
 im=Image.new('RGBA',local.size);lay=Image.new('RGBA',local.size,(16,13,10,0));lay.putalpha(sb.point(lambda v:v*190//255));im.alpha_composite(lay)
 lay=Image.new('RGBA',local.size,{'red':(57,15,17,0),'green':(14,37,10,0),'gold':(66,35,8,0)}[kind]);lay.putalpha(ob);im.alpha_composite(lay)
 lay=Image.new('RGBA',local.size);d=ImageDraw.Draw(lay);b=local.getbbox()
 for y in range(local.height):
  t=max(0,min(1,(y-b[1])/max(1,b[3]-b[1]-1)))*3;i=min(2,int(t));u=t-i;c=tuple(round(palette[i][k]*(1-u)+palette[i+1][k]*u) for k in range(3));d.line((0,y,local.width,y),fill=(*c,255))
 lay.putalpha(local);im.alpha_composite(lay)
 edge=ImageChops.subtract(local,shift(local,0,1));lay=Image.new('RGBA',local.size,(*palette[0],0));lay.putalpha(edge.point(lambda v:v*125//255));im.alpha_composite(lay)
 x=(env[0]+env[2]-im.width)//2;y=(env[1]+env[3]-im.height)//2;result=Image.new('RGBA',size);result.paste(im,(x,y));mask=Image.new('L',size);mask.paste(local,(x,y));bb=result.getchannel('A').getbbox();m=[bb[0]-env[0],bb[1]-env[1],env[2]-bb[2],env[3]-bb[3]];assert min(m)>=1
 return result,mask,{'font_px':pt,'fill_stroke_px':stroke,'outline_px':2,'shadow_xy':[2,2],'supersampling':ss,'line_gap_px':gap if len(lines)>1 else None,'effect_bbox':bb,'margins_LTRB':m,'fit_rejections':rejects}

report={'status':'unadopted_candidates_only','fonts':fonts,'inputs':{str(P.relative_to(R)):H(P.read_bytes()),str(W.relative_to(R)):H(W.read_bytes())},'software':{'python':sys.version,'Pillow':PIL.__version__,'fontTools':fontTools.__version__,'freetype':features.version_module('freetype2')},'renderer_sha256':H(Path(__file__).read_bytes()),'items':[],'diagnostic_scale_semantics':'base; 75 percent base; half base (opening at t=0.2 if source arithmetic applies). Full-alpha contrast diagnostics, not GPU output or zero-alpha start gate.'}
wraps={'hud_fail_must_kill_the_boss':2,'hud_fail_must_smash_door':2,'hud_defeat_boss_to_pass':1}
for item in plan['items']:
 name=item['name'];raw=words[name];assert raw==item['wording'];lines=[raw]
 if name in wraps:
  tokens=raw.split(' ');n=wraps[name]+1;lines=[' '.join(tokens[:n]),' '.join(tokens[n:])]
 assert ' '.join(lines)==raw
 source=Image.open(R/item['source_png']).convert('RGBA');assert H((R/item['source_png']).read_bytes())==item['source_png_sha256'];size=source.size
 m=next(x for x in item['mask_proposals'] if x['name']=='source_snapped');env=m['rectangle_half_open'];clean=source.copy();clean.paste((0,0,0,0),env);assert H(clean.tobytes())==m['clean_RGBA_sha256'];save(clean,O/(name+'_clean.png'))
 allowed=Image.new('L',size);ImageDraw.Draw(allowed).rectangle((env[0],env[1],env[2]-1,env[3]-1),fill=255);save(allowed,O/(name+'_allowed_mask.png'));outside=ImageChops.invert(allowed)
 color='green' if name in ('fe_pass','hud_boss_defeated') else 'gold' if name=='hud_the_end' else 'red'
 entry={'name':name,'raw_text':raw,'raw_utf8_sha256':H(raw.encode()),'layout_text':'\n'.join(lines),'line_break_replaces_existing_space':len(lines)>1,'source_png':item['source_png'],'source_sha256':item['source_png_sha256'],'source_individually_viewed':True,'source_size':size,'consumer_base':item['events'][0]['consumer_base'],'events':[x['enum'] for x in item['events']],'mask':env,'clean_RGBA_sha256':H(clean.tobytes()),'color':color,'variants':{}}
 for style in fonts:
  im,mask,meta=render(lines,style,size,env,color);im2,mask2,meta2=render(lines,style,size,env,color);assert png(im)==png(im2) and png(mask)==png(mask2) and meta==meta2
  assert not ImageChops.multiply(im.getchannel('A'),outside).getbbox();comp=clean.copy();comp.paste(im.crop(env),(env[0],env[1]));assert not any(ImageChops.multiply(ch,outside).getbbox() for ch in ImageChops.difference(comp,source).split())
  bad=comp.copy();bad.putpixel((0,0),(1,2,3,4));# use first protected pixel, even if zero-alpha
  px=next((x,y) for y in range(size[1]) for x in range(size[0]) if outside.getpixel((x,y)))
  bad=comp.copy();r,g,b,a=bad.getpixel(px);bad.putpixel(px,((r+1)%256,g,b,a));assert any(ImageChops.multiply(ch,outside).getbbox() for ch in ImageChops.difference(bad,source).split())
  save(im,O/style/(name+'_glyph.png'));save(mask,O/style/(name+'_fill.png'));save(comp,O/style/(name+'_candidate.png'))
  meta.update({'glyph_RGBA_sha256':H(im.tobytes()),'fill_mask_sha256':H(mask.tobytes()),'candidate_RGBA_sha256':H(comp.tobytes()),'repeat_identical':True,'protected_RGBA_exact':True,'hidden_RGB_negative_test':True,'no_alpha_spill':True})
  entry['variants'][style]=meta
 # full-width original plus variants, backgrounds three rows, four scales => larger sheet no shrinking
 sw=1560;rowh=size[1]+24;sheet=Image.new('RGB',(sw,24+rowh*12),(220,220,220));d=ImageDraw.Draw(sheet);d.text((8,5),name+' | original / Galmuri / Gamja | actual pixels, not gameplay',fill=(0,0,0));yy=24
 for label,factor in [('native',None),('base',1),('base75',.75),('opening_half',.5)]:
  dims=size if factor is None else tuple(round(v*factor) for v in entry['consumer_base'])
  for bg in [(16,16,20),(118,118,118),(240,240,236)]:
   for si,style in enumerate(['Original','Galmuri','Gamja']):
    x=si*520;d.rectangle((x,yy,x+519,yy+rowh-1),fill=bg);d.text((x+4,yy+2),label+' '+str(dims)+' '+style,fill=(255,255,255) if bg[0]<128 else (0,0,0));im=source if style=='Original' else Image.open(O/style/(name+'_candidate.png')).convert('RGBA');im=im.resize(dims,Image.Resampling.BILINEAR);sheet.paste(im,(x+(520-dims[0])//2,yy+22),im)
   yy+=rowh
 save(sheet,O/(name+'_diagnostics.png'));report['items'].append(entry)
report['outputs']={str(p.relative_to(O)):H(p.read_bytes()) for p in sorted(O.rglob('*')) if p.is_file() and p.suffix in ('.png','.txt') and 'per_line_gradient_alternative' not in p.parts}
(O/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS',len(report['items']),'assets',sum(len(x['variants']) for x in report['items']),'variants')
for x in report['items']:print(x['name'],repr(x['layout_text']),{s:v['font_px'] for s,v in x['variants'].items()})