"""Deterministic new glyph texture. No game assets are modified."""
import hashlib, io, json, sys
from pathlib import Path
import PIL, fontTools
from PIL import Image, ImageDraw, ImageFont, features
from fontTools.ttLib import TTFont
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
FONT=ROOT.parents[1]/'Font/Galmuri11.ttf'
EXPECTED='2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f'
TEXT='\uc7a0\uae40'
EDITABLE=(12,4,116,28)
def sha(b): return hashlib.sha256(b).hexdigest()
def write(name,data):
 (OUT/name).write_bytes(data)
 assert (OUT/name).read_bytes()==data
 return {'sha256':sha(data),'bytes':len(data)}
def png(im):
 b=io.BytesIO(); im.save(b,format='PNG',compress_level=9); return b.getvalue()
def render(size,stroke):
 font=ImageFont.truetype(io.BytesIO(FONT.read_bytes()),size)
 scratch=Image.new('L',(256,96),0)
 ImageDraw.Draw(scratch).text((16,16),TEXT,font=font,fill=255,stroke_width=stroke,stroke_fill=255)
 box=scratch.getbbox(); assert box and box[0]>0 and box[1]>0 and box[2]<256 and box[3]<96
 ink=scratch.crop(box); w,h=ink.size
 assert w<=104 and h<=24
 xy=((128-w)//2,(32-h)//2)
 alpha=Image.new('L',(128,32),0); alpha.paste(ink,xy)
 im=Image.new('RGBA',(128,32),(255,255,255,0)); im.putalpha(alpha)
 b=alpha.getbbox(); assert b and b[0]>=12 and b[1]>=4 and b[2]<=116 and b[3]<=28
 assert all(a==0 for y in range(32) for x in range(128) if not (12<=x<116 and 4<=y<28) for a in [alpha.getpixel((x,y))])
 assert all(r==g==b==255 for r,g,b,a in im.getdata())
 return im,dict(font_size=size,stroke_width=stroke,ink_dimensions=[w,h],alpha_bounds=list(b),ink_pixels=sum(a>0 for a in alpha.getdata()),alpha_values=sorted(set(alpha.getdata())),text_advance=font.getlength(TEXT),scratch_ink_bounds=list(box),placement=list(xy))
def main():
 fb=FONT.read_bytes(); assert sha(fb)==EXPECTED
 with TTFont(io.BytesIO(fb)) as tt:
  cmap=tt.getBestCmap(); glyphs={f'U+{ord(c):04X}':cmap.get(ord(c)) for c in TEXT}
  assert all(n and n!='.notdef' and tt.getGlyphID(n)>0 for n in glyphs.values())
  versions=sorted({n.toUnicode() for n in tt['name'].names if n.nameID==5})
  license_text='\n'.join(sorted({n.toUnicode() for n in tt['name'].names if n.nameID in (0,13,14) and n.platformID in (0,3)}))
  assert 'Open Font License' in license_text or 'OFL' in license_text
 outputs={}; samples=[]
 for size,stroke in [(24,0),(26,0),(24,1)]:
  im,metrics=render(size,stroke); name=f'sample_{size}_{stroke}.png'
  outputs[name]=write(name,png(im)); metrics['file']=name; samples.append(metrics)
  bg=Image.new('RGBA',im.size,'#202020'); bg.alpha_composite(im)
  outputs[f'preview_{size}_{stroke}.png']=write(f'preview_{size}_{stroke}.png',png(bg.convert('RGB')))
 selected,metrics=render(24,1)
 data=png(selected); assert data==png(render(24,1)[0])
 outputs['fe_locked_ko.png']=write('fe_locked_ko.png',data)
 assert Image.open(io.BytesIO(data)).mode=='RGBA'
 outputs['font_license_metadata.txt']=write('font_license_metadata.txt',(license_text+'\n').encode())
 source=ROOT/'work/graphics_text_population_002/decoded/058_043_fe_locked.png'
 builder=ROOT/'workspace/scripts/build_menu_font_candidates_002.py'
 report=dict(status='NEW_FONT_RENDERED_ARTWORK_STATIC_ONLY',text=TEXT,codepoints=glyphs,canvas=[128,32],mode='RGBA',alpha='straight; white RGB at all pixels, alpha defines coverage',editable=list(EDITABLE),outside_editable_nonzero_alpha=0,font={'path':str(FONT),'sha256':EXPECTED,'versions':versions,'license':'SIL Open Font License 1.1','license_url':'https://github.com/quiple/galmuri/blob/main/ofl.md'},inputs={'text_utf8_sha256':sha(TEXT.encode()),'reference_original_png':{'path':str(source),'sha256':sha(source.read_bytes()),'use':'Visual reference only; no source pixels used'},'existing_builder':{'path':str(builder),'sha256':sha(builder.read_bytes())}},script_sha256=sha(Path(__file__).read_bytes()),dependencies={'python':sys.version.split()[0],'pillow':PIL.__version__,'fonttools':fontTools.__version__,'freetype':features.version('freetype2')},selected=metrics,selection_reason='Size 24 with 1 pixel white font stroke retains legible counters and gives the closest bold impression of these three technical samples. Actual ink is centered, without stretch, resampling, or clipping.',samples=samples,outputs=outputs,validation={'cmap_no_missing_substitution':True,'nonempty_glyphs':True,'uncropped_scratch_render':True,'repeat_render_identical':True,'rgba_readback':True},limits=['Artwork only, pending alpha-aware codec and consumer-path verification.','No runtime or in-game visual claim.','No TXD, JAM, executable, ISO or rejected image edits.'])
 for c in TEXT:
  f=ImageFont.truetype(io.BytesIO(fb),24); mask=f.getmask(c); assert mask.getbbox()
 write('verification.json',(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
 print(json.dumps({'selected':metrics,'output':outputs['fe_locked_ko.png']},ensure_ascii=False))
if __name__=='__main__': main()

