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
EXPECTED_PINS={'work\\feedback_hud_native_plan_001\\source_and_noop.json': 'beea73bf0fee36dbed74a875ba7043b45323735f7bf1c75300ef140cdbb00b35', 'work\\feedback_hud_native_plan_001\\consumer.json': 'f79f41471fb8317766e07ae08b4fc88e7772ff8c7944c112fbc0795190d63eba', 'workspace\\text\\translation\\hud_feedback_authored_001.json': '29927b6f266e0a562a67913e33bdd3becf3ceac2d9f9f7286cda9a93a08ea931', 'work\\hud_feedback_wording_review_001\\REPORT.md': 'e310f90a682c4acfb96ad1d611801a152363d72063ab27cb0b7b6432301dddd6'}
for path,h in EXPECTED_PINS.items():assert H((R/path).read_bytes())==h
S=J('work/feedback_hud_native_plan_001/source_and_noop.json')
auth=J('workspace/text/translation/hud_feedback_authored_001.json'); A={e['texture_name']:e['draft_text'] for e in auth['entries']}
items=S['english'];chars=sorted(set(''.join(A[i['name']] for i in items)));fonts={};images={};records=[]
def save(im,p):
 p=O/p;p.parent.mkdir(parents=True,exist_ok=True);im.save(p,compress_level=9)
def dump(v,p):(O/p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n','utf8')
for style,fn,h in [('Galmuri','Galmuri11-Bold.ttf','5265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af'),('Gamja','GamjaFlower-Regular.ttf','39c519118fe8a8e78a402d0977ca05c4dd585228acd8dbf24df492ecfe9399cf')]:
 p=F/fn;assert H(p.read_bytes())==h;t=TTFont(p);cm=t.getBestCmap();assert all(ord(c) in cm for c in chars)
 ns={str(k):sorted(set(n.toUnicode() for n in t['name'].names if n.nameID==k and n.platformID==3)) for k in [0,1,2,5,13,14]}
 fonts[style]=dict(path=str(p),sha256=h,metadata=ns,cmap={c:cm[ord(c)] for c in chars});(O/(style+'_license.txt')).write_text('\n'.join(ns['13']+ns['14']),'utf8')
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
 palettes={'green':[(120,255,72),(48,228,0),(16,154,0)],'red':[(255,100,103),(245,53,51),(190,35,37)],'gold':[(255,244,90),(255,218,0),(227,158,0)],'cream':[(255,255,255),(255,255,221),(246,240,185)]}
 cols=palettes[kind];lay=Image.new('RGBA',(w,h));d=ImageDraw.Draw(lay)
 for y in range(h):
  z=y/max(1,h-1)*2;i=min(1,int(z));u=z-i;c=tuple(round(cols[i][k]*(1-u)+cols[i+1][k]*u) for k in range(3));d.line((0,y,w,y),fill=(*c,255))
 lay.putalpha(fill);out.alpha_composite(lay);return out,dict(font_px=pt,outline_px=outline,supersampling=ss,line_gap_px=gap,fill_stroke_px=0,shadow=False,effect_size=[w,h],resampling='BOX' if ss>1 else 'none',palette=cols)

for i in items:
 n=i['name'];p=R/i['source_png'];assert H(p.read_bytes())==i['source_png_sha256'];src=Image.open(p).convert('RGBA');images['Source',n]=src;save(src,Path('source')/(n+'.png'))
 rect=i['proposed_edit']['rectangle_half_open'];clean=src.copy();clean.paste((0,0,0,0),rect);assert H(clean.tobytes())==i['proposed_edit']['clean_reference_rgba_sha256'];save(clean,Path('clean')/(n+'.png'))
 for style in fonts:
  raw=A[n];pt=24 if style=='Galmuri' else 32;kind='gold' if n=='hud_good' else 'red' if n=='hud_so_boring' else 'green'
  glyph,g=raster(raw,style,pt,1,kind);assert glyph.width<=rect[2]-rect[0] and glyph.height<=rect[3]-rect[1],(n,style,glyph.size)
  xy=((rect[0]+rect[2]-glyph.width)//2,(rect[1]+rect[3]-glyph.height)//2);layer=Image.new('RGBA',src.size);layer.paste(glyph,xy);outside=Image.new('L',src.size,255);outside.paste(0,rect);assert not ImageChops.multiply(layer.getchannel('A'),outside).getbbox()
  out=clean.copy();out.paste(layer.crop(rect),rect[:2]);assert all(a==b for a,b,q in zip(src.getdata(),out.getdata(),outside.getdata()) if q)
  repeat,_=raster(raw,style,pt,1,kind);assert repeat.tobytes()==glyph.tobytes();images[style,n]=out;save(out,Path(style)/(n+'_composite.png'));save(layer,Path(style)/(n+'_new.png'))
  records.append(dict(name=n,font=style,raw_phrase=raw,layout_text=raw,raw_utf8_sha256=H(raw.encode()),geometry=g,mask=rect,effect_bbox=layer.getchannel('A').getbbox(),one_pixel_all_sides_fit=glyph.width<=rect[2]-rect[0]-2 and glyph.height<=rect[3]-rect[1]-2,protected_rgba_exact=True,protected_pixel_count=sum(bool(x) for x in outside.getdata()),no_spill=True,status='FIT_PASS',human_approval=False,selected_for_build=False))
for label,size,alpha in [('native',(256,32),255),('descriptor',(256,32),255),('diagnostic75',(192,24),255),('half_fade',(256,32),128)]:
 board=Image.new('RGB',(1080,680),(45,45,45));d=ImageDraw.Draw(board);d.text((10,8),label+' | Source / Galmuri / Gamja | dark / gray / light | NOT runtime',fill='white')
 for row,i in enumerate(items):
  n=i['name'];d.text((10,35+row*160),n,fill='white')
  for col,style in enumerate(['Source','Galmuri','Gamja']):
   im=images[style,n].resize(size,Image.Resampling.BILINEAR);im.putalpha(im.getchannel('A').point(lambda a:round(a*alpha/255)))
   save(im,Path(style)/(n+'_'+label+'.png'))
   for k,bg in enumerate([20,110,230]):
    tile=Image.new('RGBA',(270,36),(bg,bg,bg,255));tile.alpha_composite(im,(1,1));board.paste(tile.convert('RGB'),(220+col*280,55+row*160+k*38))
 save(board,Path('comparison_'+label+'.png'))
pins={str(p.relative_to(R)):H(p.read_bytes()) for p in [R/'work/feedback_hud_native_plan_001/source_and_noop.json',R/'work/feedback_hud_native_plan_001/consumer.json',R/'workspace/text/translation/hud_feedback_authored_001.json',R/'work/hud_feedback_wording_review_001/REPORT.md']}
dump(dict(status='UNAPPROVED DEVELOPMENT; four units only; DONKEY held and excluded',pins=pins,fonts=fonts,records=records,versions=dict(Pillow=PIL.__version__,fontTools=fontTools.__version__,FreeType=features.version_module('freetype2')),limits='Native and descriptor diagnostics are same dimensions, not actual GPU size. Half fade and 75 percent are diagnostic fixtures. No native encoding or runtime.'),'verification.json')
print(json.dumps([dict(name=x['name'],font=x['font'],geometry=x['geometry'],margin=x['one_pixel_all_sides_fit']) for x in records]))
