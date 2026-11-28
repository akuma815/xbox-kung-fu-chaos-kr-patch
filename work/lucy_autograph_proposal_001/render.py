from pathlib import Path
import io,json,hashlib,platform
import PIL,fontTools
from PIL import Image,ImageDraw,ImageFont,ImageFilter,features
from fontTools.ttLib import TTFont
O=Path(__file__).resolve().parent;R=O.parent.parent;S=R/'work/character_autograph_scope_001';F=R.parent.parent/'Font/GamjaFlower-Regular.ttf'
H=lambda b:hashlib.sha256(b).hexdigest()
fontpin='39c519118fe8a8e78a402d0977ca05c4dd585228acd8dbf24df492ecfe9399cf'
assert H(F.read_bytes())==fontpin
native=(S/'native/lucy_sign.bin').read_bytes();assert H(native)=='ea3541fde46ef3e76a360218592f62c90672152be34ab3c93fade0e886cb5414'
assert len(native)==65628 and native[:92]+native[92:]==native
src=Image.frombytes('RGBA',(256,256),native[92:],'bcn',(3,'DXT5'))
assert Image.open(S/'decoded/lucy_sign.png').convert('RGBA').tobytes()==src.tobytes()
# Immutable original ISO range reread, no writes or whole-image hash claim.
with (R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:
 f.seek(352959156);assert f.read(65628)==native
font=TTFont(F);cm=font.getBestCmap();chars='루시캐논';assert all(ord(c) in cm for c in chars)
metadata={str(i):sorted(set(n.toUnicode() for n in font['name'].names if n.nameID==i)) for i in [0,1,2,3,4,5,6,8,9,11,12,13,14]}
assert any('Open Font License' in s for s in metadata['13'])
(O/'font_metadata.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf8')
(O/'font_embedded_license.txt').write_text('\n'.join(metadata['13']+metadata['14']),encoding='utf8')
def save(im,name):
 b=io.BytesIO();im.save(b,format='PNG',compress_level=9);(O/name).write_bytes(b.getvalue())
env=(28,48,236,200)
mask=Image.new('L',src.size);ImageDraw.Draw(mask).rectangle((28,48,235,199),fill=255)
# Explicit synthetic transparent replacement reference, not recovered original background.
clean=src.copy();clean.paste((0,0,0,0),env)
canvas=Image.new('L',(1024,1024));metrics=[]
for text,box in [('루시',(42,52,210,121)),('캐논',(63,125,231,195))]:
 ft=ImageFont.truetype(str(F),112*4)
 for ch in text:assert ft.getmask(ch).getbbox()
 layer=Image.new('L',(1600,1000));ImageDraw.Draw(layer).text((100,50),text,font=ft,fill=255,stroke_width=0)
 original=layer.getbbox();layer=layer.crop(original).rotate(8,resample=Image.Resampling.BICUBIC,expand=True)
 layer=layer.crop(layer.getbbox());w,h=layer.size
 scale=min((box[2]-box[0])*4/w,(box[3]-box[1])*4/h)
 size=(round(w*scale),round(h*scale));layer=layer.resize(size,Image.Resampling.LANCZOS)
 x=box[0]*4+((box[2]-box[0])*4-size[0])//2;y=box[1]*4+((box[3]-box[1])*4-size[1])//2
 layer=layer.filter(ImageFilter.MinFilter(9)) # deterministic font thinning, 2-native-pixel total nominal stroke reduction
 canvas.paste(layer,(x,y))
 metrics.append({'text':text,'layout_reservation_xyxy':box,'source_raster_ink_bbox':original,'rotation_degrees_ccw':8,'rotated_raster_size':(w,h),'uniform_fit_scale':scale,'high_resolution_placement_xywh':(x,y,*size)})
alpha=canvas.resize((256,256),Image.Resampling.LANCZOS).point(lambda x:round(x*235/255))
assert alpha.getbbox()[0]>=28 and alpha.getbbox()[1]>=48 and alpha.getbbox()[2]<=236 and alpha.getbbox()[3]<=200
candidate=clean.copy();ink=Image.new('RGBA',(256,256),(222,222,222,0));ink.putalpha(alpha)
# Keep transparent reference RGB zero; apply neutral constant ink RGB only where alpha>0.
for y in range(48,200):
 for x in range(28,236):
  a=alpha.getpixel((x,y))
  if a:candidate.putpixel((x,y),(222,222,222,a))
changed=Image.new('L',src.size);outside=0;diff=0
for y in range(256):
 for x in range(256):
  if candidate.getpixel((x,y))!=src.getpixel((x,y)):
   diff+=1;changed.putpixel((x,y),255)
   if not mask.getpixel((x,y)):outside+=1
assert outside==0
for im,name in [(src,'source.png'),(clean,'synthetic_transparent_reference.png'),(candidate,'lucy_korean_proposal.png'),(mask,'maximum_write_envelope.png'),(changed,'exact_rgba_difference_mask.png'),(alpha,'proposed_ink_alpha.png')]:save(im,name)
for bg,label in [((24,24,24),'dark'),((128,128,128),'gray'),((240,240,240),'light')]:
 board=Image.new('RGB',(544,296),bg);d=ImageDraw.Draw(board)
 d.text((8,8),'SOURCE - Lucy / Cannon',fill=(255,80,80));d.text((280,8),'PROPOSAL - font rendering',fill=(255,80,80))
 for im,x in [(src,8),(candidate,280)]:board.paste(im,(x,32),im)
 save(board,'comparison_'+label+'_native_scale.png')
blocks=[y*64+x for y in range(12,50) for x in range(7,59)]
proof={'status':'local_only_unintegrated_proposal','human_approval':'not_received','distribution_eligible':False,'name':'루시 캐논','lines':['루시','캐논'],'source_native_sha256':H(native),'source_png_sha256':H((S/'decoded/lucy_sign.png').read_bytes()),'source_rgba_sha256':H(src.tobytes()),'source_native_offset':352959156,'native_header_sha256':H(native[:92]),'native_payload_sha256':H(native[92:]),'font_path':str(F),'font_sha256':fontpin,'glyph_map':{c:cm[ord(c)] for c in chars},'tools':{'python':platform.python_version(),'Pillow':PIL.__version__,'fontTools':fontTools.__version__,'freetype':features.version('freetype2')},'parameters':{'supersample':4,'font_size_before_fit':112,'ink_rgb':[222,222,222],'alpha_cap':235,'high_resolution_min_filter_kernel':9,'outline':0,'shadow':0,'slant_shear':0,'line_metrics':metrics},'source_alpha_bbox':src.getchannel('A').getbbox(),'proposal_alpha_bbox':alpha.getbbox(),'source_alpha_max':max(src.getchannel('A').getdata()),'proposal_alpha_max':max(alpha.getdata()),'maximum_write_envelope_xyxy':env,'provisional_editable_bc3_block_indices':blocks,'block_index_rule':'row*64+column; 16 bytes/block after 92-byte native header','exact_changed_rgba_pixel_count':diff,'outside_envelope_changed_pixel_count':outside,'clean_reference':'Synthetic RGBA zero inside maximum envelope; exact decoded original outside. This is an investigative proposal, not a recovered source or final adopted mask.','unchanged_roundtrip':'Exact header/payload byte split and join; independently decoded existing PNG match; original ISO native range reread. No recompression roundtrip or native candidate constructed.','native_container_changed':False,'other_eight_signatures_changed':False,'runtime_tested':False}
proof['output_sha256']={p.name:H(p.read_bytes()) for p in sorted(O.glob('*.png'))}
(O/'verification.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:proof[k] for k in ['proposal_alpha_bbox','exact_changed_rgba_pixel_count','outside_envelope_changed_pixel_count','glyph_map']},ensure_ascii=False))

