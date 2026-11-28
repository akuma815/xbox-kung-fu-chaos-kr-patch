import sys,json,hashlib,io,math,struct
from pathlib import Path
sys.dont_write_bytecode=True
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops,features
import PIL,fontTools
from fontTools.ttLib import TTFont
O=Path(__file__).resolve().parent; R=O.parents[1]; F=R.parent.parent/'Font'
sys.path[:0]=[str(R/'workspace/scripts'),str(R/'work/locked_label_native_codec_001')]
from analyze_jam import txd
from bc3_reference import decode_bc3
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda p:json.loads((R/p).read_text('utf8'))
P=J('work/combo_score_native_plan_001/plan.json'); S=J('work/combo_score_native_plan_001/source_and_noop.json')
def save(im,p):
 p=O/p;p.parent.mkdir(parents=True,exist_ok=True);im.save(p,compress_level=9)
def dump(v,p): (O/p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n','utf8')
pins=dict(P['pins'])
for p in ['work/combo_score_native_plan_001/plan.json','work/combo_score_native_plan_001/source_and_noop.json','work/combo_score_native_plan_001/composition_baseline.json']:
 pins[p]=H((R/p).read_bytes())
for p,h in pins.items():assert H((R/p).read_bytes())==h
auth={}
for p in ['workspace/text/translation/hud_combo_life_authored_001.json','workspace/text/translation/hud_ko_kill_authored_001.json']:
 auth.update({e['texture_name']:e['draft_text'] for e in J(p)['entries']})
items=[i for i in P['items'] if i['changed_target']]
chars=sorted(set(''.join(i['phrase'] for i in items)));fonts={}
for style,fn,h in [('Galmuri','Galmuri11-Bold.ttf','5265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af'),('Gamja','GamjaFlower-Regular.ttf','39c519118fe8a8e78a402d0977ca05c4dd585228acd8dbf24df492ecfe9399cf')]:
 f=F/fn;assert H(f.read_bytes())==h;t=TTFont(f);cm=t.getBestCmap();assert all(ord(c) in cm for c in chars)
 ns={str(i):sorted(set(n.toUnicode() for n in t['name'].names if n.nameID==i and n.platformID==3)) for i in [0,1,2,5,13,14]}
 assert any('Open Font License' in x for x in ns['13']);fonts[style]=dict(path=str(f),sha256=h,metadata=ns,cmap={c:cm[ord(c)] for c in chars})
 (O/(style+'_license.txt')).write_text('\n'.join(ns['13']+ns['14']),'utf8')
images={}; records=[];sources={e['name']:e for e in S['english']}
for n,s in sources.items():
 p=R/s['source_png'];assert H(p.read_bytes())==s['source_png_sha256'];pins[s['source_png']]=H(p.read_bytes());im=Image.open(p).convert('RGBA');assert H(im.tobytes())==s['rgba_sha256_reference_decoder'];images['Source',n]=im;save(im,Path('source')/(n+'.png'))
def raster(text,style,pt,outline,kind):
 ss=4 if style=='Gamja' else 1;f=ImageFont.truetype(fonts[style]['path'],pt*ss,layout_engine=ImageFont.Layout.BASIC)
 lines=[]
 for line in text.split('\n'):
  b=f.getbbox(line);m=Image.new('L',((b[2]-b[0])+8*ss,(b[3]-b[1])+8*ss));ImageDraw.Draw(m).text((4*ss-b[0],4*ss-b[1]),line,font=f,fill=255)
  if ss>1:m=m.resize((math.ceil(m.width/ss),math.ceil(m.height/ss)),Image.Resampling.BOX)
  m=m.crop(m.getbbox());lines.append(m)
 gap=2 if len(lines)>1 else 0;w=max(m.width for m in lines)+2*outline;h=sum(m.height for m in lines)+gap*(len(lines)-1)+2*outline
 fill=Image.new('L',(w,h));y=outline
 for m in lines:fill.paste(m,((w-m.width)//2,y));y+=m.height+gap
 edge=fill.filter(ImageFilter.MaxFilter(2*outline+1));out=Image.new('RGBA',(w,h));out.putalpha(edge)
 palettes={'red':[(255,100,103),(245,53,51),(190,35,37)],'gold':[(255,244,90),(255,218,0),(227,158,0)],'cream':[(255,255,255),(255,255,221),(246,240,185)]}
 cols=palettes[kind];lay=Image.new('RGBA',(w,h));d=ImageDraw.Draw(lay)
 for y in range(h):
  z=y/max(1,h-1)*2;i=min(1,int(z));u=z-i;c=tuple(round(cols[i][k]*(1-u)+cols[i+1][k]*u) for k in range(3));d.line((0,y,w,y),fill=(*c,255))
 lay.putalpha(fill);out.alpha_composite(lay);return out,dict(font_px=pt,outline_px=outline,supersampling=ss,line_gap_px=gap,fill_stroke_px=0,shadow=False,effect_size=[w,h],resampling='BOX' if ss>1 else 'none',palette=cols)
views={}
for it in items:
 n=it['name'];raw=it['phrase'];assert raw==auth[n];src=images['Source',n];pr=it['proposals'][0];rect=pr['rect'];clean=src.copy();clean.paste((0,0,0,0),rect);assert H(clean.tobytes())==pr['clean_rgba_sha256'];save(clean,Path('clean')/(n+'.png'))
 layout=raw.replace(' ','\n',1) if n in ['hud_last_combo','hud_too_slow','hud_wrong_button'] else raw
 assert layout.replace('\n',' ')==raw
 kind='red' if n=='hud_last_combo' else 'gold' if n in ['hud_too_slow','hud_wrong_button','hud_super_kill'] else 'cream'
 if n=='hud_last_combo':v={'native':src.size,'actual':(96,48)}
 elif n in ['hud_too_slow','hud_wrong_button']:v={'native':src.size,'actual':(67,34)}
 elif n=='hud_pts':v={'native':src.size,**{f'actual{h}':(2*h,h) for h in [22,24,25,28,32]},'terminal95':(80,24),'terminal99':(157,18)}
 else:
  units=4 if n=='hud_kill' else 8;v={'native':src.size,'style0_trough':(round(units*19.2),19),'style3base':(round(units*25.6),26),'terminal95':(units*32,19),'terminal99':(round(units*62.9248),14)}
  if n=='hud_super_kill':v['feedback']=(384,48)
 smallest=min((z for k,z in v.items() if not k.startswith('terminal')),key=lambda z:z[1]);v['diagnostic75']=(round(smallest[0]*.75),round(smallest[1]*.75));views[n]=v
 for style in fonts:
  pt=(11 if style=='Galmuri' else 16) if n=='hud_last_combo' else (24 if style=='Galmuri' else 32)
  glyph,g=raster(layout,style,pt,1,kind);rec=dict(name=n,font=style,raw_phrase=raw,layout_text=layout,raw_utf8_sha256=H(raw.encode()),mask=rect,mask_label='source_snapped',mask_adopted=False,geometry=g,views=v)
  rec['one_pixel_all_sides_fit']=glyph.width<=rect[2]-rect[0]-2 and glyph.height<=rect[3]-rect[1]-2
  if not rec['one_pixel_all_sides_fit']:
   rec['explicit_alternative']='Same font size, strokes, text and source-snapped mask; allow 0/1 vertical margin instead of 1/1. No shrink. Tight edge is a review risk.'
   save(glyph,Path(style)/(n+'_unplaced_fit_failure.png'))
  if glyph.width>rect[2]-rect[0] or glyph.height>rect[3]-rect[1]:
   rec.update(status='FIT_FAILURE_NO_SHRINK',capacity=[rect[2]-rect[0]-2,rect[3]-rect[1]-2]);save(glyph,Path(style)/(n+'_unplaced_fit_failure.png'));records.append(rec);continue
  layer=Image.new('RGBA',src.size);xy=((rect[0]+rect[2]-glyph.width)//2,(rect[1]+rect[3]-glyph.height)//2);layer.paste(glyph,xy);outside=Image.new('L',src.size,255);outside.paste(0,rect);assert not ImageChops.multiply(layer.getchannel('A'),outside).getbbox()
  out=clean.copy();out.paste(layer.crop(rect),rect[:2]);assert all(a==b for a,b,q in zip(src.getdata(),out.getdata(),outside.getdata()) if q)
  again,_=raster(layout,style,pt,1,kind);assert again.tobytes()==glyph.tobytes();images[style,n]=out
  save(layer,Path(style)/(n+'_new.png'));save(out,Path(style)/(n+'_composite.png'))
  for label,sz in v.items():
   for method in ['BILINEAR','NEAREST']:save(out.resize(sz,getattr(Image.Resampling,method)),Path(style)/(n+'_'+label+'_'+method+'.png'))
  rec.update(status='FIT_PASS',effect_bbox=layer.getchannel('A').getbbox(),protected_rgba_exact=True,no_spill=True,repeat_render_identical=True);records.append(rec)
 for style in fonts:images[style,'hud_ko']=images['Source','hud_ko']
for mode in ['native','actual','diagnostic75']:
 board=Image.new('RGB',(1100,50+len(sources)*230),(42,42,42));d=ImageDraw.Draw(board);d.text((10,10),mode+' | Source / Galmuri / Gamja | exact diagnostic pixels on dark/gray/light',fill='white')
 for row,n in enumerate(sources):
  d.text((5,40+row*230),n,fill='white');v=views.get(n,{'native':(64,32),'actual':(51,26),'diagnostic75':(38,19)});sz=v.get(mode,v.get('style3base',v.get('actual22')))
  for col,style in enumerate(['Source','Galmuri','Gamja']):
   im=images.get((style,n))
   if im is None:d.text((180+col*300,60+row*230),'FIT FAILURE',fill='red');continue
   im=im.resize(sz,Image.Resampling.BILINEAR)
   for k,bg in enumerate([20,110,230]):
    tile=Image.new('RGBA',(290,sz[1]+2),(bg,bg,bg,255));tile.alpha_composite(im,(1,1));board.paste(tile.convert('RGB'),(180+col*300,55+row*230+k*(sz[1]+3)))
 save(board,Path('comparison_'+mode+'.png'))
report=dict(status='Unadopted transparent font candidates. No native encoding or final approval.',input_pins=pins,fonts=fonts,versions=dict(python=sys.version,Pillow=PIL.__version__,fontTools=fontTools.__version__,FreeType=features.version_module('freetype2')),records=records,ko='Exact source RGBA retained; zero new Koreanized asset count',source_inspection='All seven individually viewed; red LAST COMBO; gold errors and SUPER KILL; cream PTS/KILL/KO; dark edges, no separate ornaments',consumer_limits='Integer-rounded CPU diagnostics, not GPU, animation timing, trigger or visibility proof')
dump(report,'verification.json')
print(json.dumps([dict(name=r['name'],font=r['font'],status=r['status'],geometry=r['geometry']) for r in records]))
