from pathlib import Path
import json, hashlib, io, sys
import PIL, fontTools
from PIL import Image,ImageFont,ImageDraw,ImageFilter,ImageChops,features
from fontTools.ttLib import TTFont
O=Path(__file__).resolve().parent; R=O.parent.parent; F=R.parent.parent/'Font'
H=lambda b:hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_text('utf8'))
def png(im):
 b=io.BytesIO();im.save(b,format='PNG',compress_level=9);return b.getvalue()
def save(im,p):p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(png(im))
def shift(im,x,y):
 r=Image.new('L',im.size);r.paste(im,(x,y));return r
P=R/'work/life_hud_native_plan_001'; plan=read(P/'plan.json'); masks={e['name']:e for e in read(P/'mask_clean_reference_addendum.json')['rows']}
inputs=[P/x for x in ['plan.json','source_and_noop.json','mask_clean_reference_addendum.json','FULL_PLAN_FEASIBILITY_ADDENDUM_002.md']]+[R/'work/action_hud_native_plan_001/plan.json',R/'work/lives_prefix_composition_001/evidence.json']
words={}
for fn in ['hud_combo_life_authored_001.json','hud_locked_bonus_authored_001.json']:
 p=R/'workspace/text/translation'/fn;inputs.append(p)
 words.update({e['texture_name']:e['draft_text'] for e in read(p)['entries']})
rows=[]
for e in plan['rows']:
 n=e['identity']['name']
 if n not in ['hud_lives','hud_lifeup']:
  assert words[n]==e['fixed_authored_wording_verbatim'];rows.append((n,n,words[n],False))
rows.extend([('EXPERIMENTAL_lives_prefix','hud_lives','목숨',True),('EXPERIMENTAL_lifeup_life','hud_lifeup','목숨 +1!',True),('EXPERIMENTAL_lifeup_energy','hud_lifeup','체력 회복!',True)])
fonts={};chars=sorted(set(''.join(r[2] for r in rows)))
for style,fn,pin in [('Galmuri','Galmuri11-Bold.ttf','5265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af'),('Gamja','GamjaFlower-Regular.ttf','39c519118fe8a8e78a402d0977ca05c4dd585228acd8dbf24df492ecfe9399cf')]:
 p=F/fn;assert H(p.read_bytes())==pin;tt=TTFont(p);cm=tt.getBestCmap();assert all(ord(c) in cm for c in chars)
 ns={str(i):sorted(set(n.toUnicode() for n in tt['name'].names if n.nameID==i and n.platformID==3)) for i in [0,1,2,5,13,14]};assert any('Open Font License' in s for s in ns['13'])
 fonts[style]={'path':str(p),'sha256':pin,'metadata':ns,'cmap':{c:cm[ord(c)] for c in chars}}
 (O/(style+'_embedded_license.txt')).write_text('\n'.join(ns['13']+ns['14']),encoding='utf8')
 for c in chars:
  if not c.isspace():assert ImageFont.truetype(str(p),48).getmask(c).getbbox()
palettes={'green':[(170,255,130),(53,235,12),(16,130,5),(74,230,22)],'red':[(255,164,152),(248,61,56),(165,25,26),(244,80,72)],'gold':[(255,255,176),(255,213,24),(186,113,6),(255,216,45)],'cream':[(255,255,255),(255,255,239),(255,255,198),(255,255,222)],'purple':[(255,255,255),(255,245,255),(201,141,216),(248,219,255)]}
def render(raw,style,size,env,color):
 ss=4 if style=='Gamja' else 1;stroke=1 if style=='Gamja' else 0;outline=1 if size[1]==32 else 2; shadow=outline; rejected=[]
 for pt in range((32 if style=='Gamja' else 24)*(size[1]//32),9,-1):
  f=ImageFont.truetype(fonts[style]['path'],pt*ss,layout_engine=ImageFont.Layout.BASIC);b=f.getbbox(raw,stroke_width=stroke*ss);pad=8*ss
  local=Image.new('L',(((b[2]-b[0]+2*pad+ss-1)//ss)*ss,((b[3]-b[1]+2*pad+ss-1)//ss)*ss));ImageDraw.Draw(local).text((pad-b[0],pad-b[1]),raw,font=f,fill=255,stroke_width=stroke*ss)
  if ss>1:local=local.resize((local.width//ss,local.height//ss),Image.Resampling.BOX)
  ob=local.filter(ImageFilter.MaxFilter(2*outline+1));sb=shift(ob,shadow,shadow);b=ImageChops.lighter(ob,sb).getbbox();w,h=b[2]-b[0],b[3]-b[1]
  if w<=env[2]-env[0]-2 and h<=env[3]-env[1]-2:break
  rejected.append({'font_px':pt,'effect_size':[w,h]})
 else:raise RuntimeError('No fit: '+raw)
 local=local.crop(b);ob=ob.crop(b);sb=sb.crop(b);im=Image.new('RGBA',local.size)
 lay=Image.new('RGBA',im.size,(0,0,0,0));lay.putalpha(sb.point(lambda x:x*180//255));im.alpha_composite(lay)
 lay=Image.new('RGBA',im.size,(16,12,16,0));lay.putalpha(ob);im.alpha_composite(lay)
 lay=Image.new('RGBA',im.size);d=ImageDraw.Draw(lay);ib=local.getbbox();pal=palettes[color]
 for y in range(im.height):
  t=max(0,min(1,(y-ib[1])/max(1,ib[3]-ib[1]-1)))*3;i=min(2,int(t));u=t-i;c=tuple(round(pal[i][k]*(1-u)+pal[i+1][k]*u) for k in range(3));d.line((0,y,im.width,y),fill=(*c,255))
 lay.putalpha(local);im.alpha_composite(lay)
 edge=ImageChops.subtract(local,shift(local,0,1));lay=Image.new('RGBA',im.size,(*pal[0],0));lay.putalpha(edge.point(lambda x:x*125//255));im.alpha_composite(lay)
 x=(env[0]+env[2]-im.width)//2;y=(env[1]+env[3]-im.height)//2;result=Image.new('RGBA',size);result.paste(im,(x,y));fill=Image.new('L',size);fill.paste(local,(x,y));bb=result.getchannel('A').getbbox();m=[bb[0]-env[0],bb[1]-env[1],env[2]-bb[2],env[3]-bb[3]];assert min(m)>=1
 return result,fill,{'font_px':pt,'supersampling':ss,'fill_reinforcement':stroke,'outline_px':outline,'shadow_xy':[shadow,shadow],'bbox':bb,'margin_LTRB':m,'rejected_sizes':rejected}
report={'status':'UNSELECTED_CANDIDATES_ONLY','human_approval':False,'native_adoption':False,'fonts':fonts,'software':{'python':sys.version,'pillow':PIL.__version__,'fonttools':fontTools.__version__,'freetype':features.version_module('freetype2')},'inputs':{str(p.relative_to(R)):H(p.read_bytes()) for p in inputs},'historical_lifeup_immutable':words['hud_lifeup'],'renderer_sha256':H(Path(__file__).read_bytes()),'items':[]}
for ident,name,raw,experimental in rows:
 row=next(e for e in plan['rows'] if e['identity']['name']==name);mr=masks[name];src=Image.open(R/row['source_png']).convert('RGBA');assert H((R/row['source_png']).read_bytes())==mr['source_png_sha256'];assert H(src.tobytes())==row['identity']['rgba_sha256']
 prop=mr['proposals'][0];assert prop['name']=='source_envelope';env=prop['rectangle_half_open'];clean=src.copy();clean.paste((0,0,0,0),env);assert H(clean.tobytes())==prop['clean_RGBA_sha256']
 mask=Image.new('L',src.size);ImageDraw.Draw(mask).rectangle((env[0],env[1],env[2]-1,env[3]-1),fill=255);outside=ImageChops.invert(mask);save(clean,O/(ident+'_clean.png'));save(mask,O/(ident+'_proposed_mask.png'))
 color='purple' if name=='hud_lifeup' else 'cream' if name in ['hud_lastlife','hud_lives'] else 'gold' if name=='hud_bonus' else 'red' if 'less' in name or 'no_extra' in name else 'green'
 consumer=row['consumer_descriptors'];kind=consumer[0]['class'] if consumer else 'UNKNOWN'
 entry={'id':ident,'source_name':name,'text':raw,'text_utf8_sha256':H(raw.encode()),'experimental':experimental,'status':'UNSELECTED','source_png':row['source_png'],'source_sha256':mr['source_png_sha256'],'source_individually_viewed':True,'source_size':src.size,'mask':env,'mask_status':'proposed, not adopted','clean_RGBA_sha256':H(clean.tobytes()),'color':color,'consumer':kind,'consumer_descriptor':consumer,'actual_minimum':'unresolved; no positive global minimum claimed','variants':{}}
 for style in fonts:
  im,fill,meta=render(raw,style,src.size,env,color);im2,fill2,meta2=render(raw,style,src.size,env,color);assert png(im)==png(im2) and png(fill)==png(fill2) and meta==meta2
  assert not ImageChops.multiply(im.getchannel('A'),outside).getbbox();comp=clean.copy();comp.paste(im.crop(env),(env[0],env[1]));assert not any(ImageChops.multiply(ch,outside).getbbox() for ch in ImageChops.difference(comp,src).split())
  pt=next(((x,y) for y in range(src.height) for x in range(src.width) if outside.getpixel((x,y))),None)
  if pt:
   bad=comp.copy();r,g,b,a=bad.getpixel(pt);bad.putpixel(pt,((r+1)%256,g,b,a));assert any(ImageChops.multiply(ch,outside).getbbox() for ch in ImageChops.difference(bad,src).split())
  save(im,O/style/(ident+'_glyph.png'));save(fill,O/style/(ident+'_fill.png'));save(comp,O/style/(ident+'_candidate.png'));meta.update({'repeat_identical':True,'protected_RGBA_exact':True,'hidden_RGB_negative_test':bool(pt),'no_alpha_spill':True,'candidate_RGBA_sha256':H(comp.tobytes()),'glyph_RGBA_sha256':H(im.tobytes())});entry['variants'][style]=meta
 views=[('native',src.size)]
 if kind=='banner27':views += [('descriptor_base',(256,32)),('half_base_stress_NOT_minimum',(128,16))]
 elif kind=='feedback7':views += [('descriptor_NOT_final_projection',(128,32)),('half_native_stress_NOT_minimum',(64,16))]
 elif name=='hud_lastlife':views += [('style2_t0_fullalpha_diagnostic',(384,48)),('style2_t05_fullalpha_diagnostic',(192,24)),('style2_t09_fullalpha_diagnostic',(131,16))]
 elif name=='hud_lives':views += [('style0_line2_24px_unit',(96,24)),('16px_unit_stress_NOT_minimum',(64,16))]
 else:views += [('75pct_native_stress_NOT_consumer',tuple(round(v*.75) for v in src.size)),('half_native_stress_NOT_consumer',tuple(round(v*.5) for v in src.size))]
 entry['views']=[{'label':l,'size':s} for l,s in views];rh=max([src.height]+[s[1] for l,s in views])+26;sheet=Image.new('RGB',(1560,28+rh*3*len(views)),(205,205,205));d=ImageDraw.Draw(sheet);d.text((8,5),ident+' | Original / Galmuri / Gamja | diagnostic only',fill='black');yy=28
 for label,dims in views:
  for bg in [(16,16,20),(118,118,118),(240,240,236)]:
   for j,style in enumerate(['Original','Galmuri','Gamja']):
    x=j*520;d.rectangle((x,yy,x+519,yy+rh-1),fill=bg);d.text((x+4,yy+2),label+' '+str(dims)+' '+style,fill='white' if bg[0]<128 else 'black');a=src if style=='Original' else Image.open(O/style/(ident+'_candidate.png')).convert('RGBA');a=a.resize(dims,Image.Resampling.BILINEAR);sheet.paste(a,(x+(520-dims[0])//2,yy+23),a)
   yy+=rh
 save(sheet,O/(ident+'_diagnostics.png'));report['items'].append(entry)
report['outputs']={str(p.relative_to(O)):H(p.read_bytes()) for p in sorted(O.rglob('*')) if p.suffix in ['.png','.txt'] and p.name not in ['comparison_native.png','Galmuri_EXPERIMENTAL_composition.png','Gamja_EXPERIMENTAL_composition.png','popup_source_slices.txt']}
(O/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('PASS',len(rows),'phrases',len(rows)*2,'candidates')
