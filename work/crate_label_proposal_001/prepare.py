from pathlib import Path
import json,hashlib,struct,io,sys
from PIL import Image,ImageDraw,ImageFont,features
from fontTools.ttLib import TTFont
import PIL
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=R/'work/crate_label_proposal_001'
H=lambda b:hashlib.sha256(b).hexdigest()
def fh(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def js(n,a): (O/n).write_text(json.dumps(a,ensure_ascii=False,indent=2),encoding='utf8')
pins={}
for d in ['work/environment_graphics_review_001','work/graphics_text_population_003','work/graphics_text_population_006']:
 for p in (R/d).rglob('*'):
  if p.is_file():pins[str(p.relative_to(R))]=fh(p)
for rel,h in json.loads((R/'work/environment_graphics_review_001/fixed_input_pins.json').read_text()).items():
 assert fh(R/rel)==h,rel
 pins[rel]=h
iso=next((R/'original').glob('*.iso')); profile=json.loads((R/'workspace/config/source_profile.json').read_text()); assert iso.stat().st_size==profile['source']['size_bytes']; assert fh(iso)==profile['source']['sha256'];pins[str(iso.relative_to(R))]=profile['source']['sha256']
js('input_pins_before.json',pins)
x=next(x for x in json.loads((R/'work/graphics_text_population_003/level_texture_inventory.json').read_text()) if x['name']=='din_crate'); z=x['source_asset']
with iso.open('rb') as f:f.seek(z['iso_offset']);b=f.read(z['size'])
assert H(b)==z['sha256']; off=x['struct_offset'];native=b[off:off+x['struct_size']];assert H(native)==x['struct_sha256'];(O/'source_native_struct.bin').write_bytes(native)
mips=[]; q=88
for i in range(8):
 n=struct.unpack_from('<I',native,q)[0];q+=4;w=max(1,128>>i);raw=native[q:q+n];im=Image.frombytes('RGBA',(w,w),raw,'bcn',(3,'DXT5'));im.save(O/f'source_mip{i}.png');(O/f'source_mip{i}.bc3').write_bytes(raw);mips.append(dict(level=i,width=w,height=w,native_offset=q,txd_offset=off+q,iso_offset=z['iso_offset']+off+q,size=n,sha256=H(raw),rgba_sha256=H(im.tobytes())));q+=n
assert q==len(native);src=Image.open(O/'source_mip0.png').convert('RGBA'); assert src.tobytes()==Image.open(R/'work/graphics_text_population_003/decoded/023_010_din_crate.png').convert('RGBA').tobytes()
fontpath=Path(r'C:\Windows\Fonts\NotoSansKR-Regular.ttf');ft=TTFont(fontpath); labels=['파손 주의','취급 주의']; assert all(ord(c) in ft.getBestCmap() for c in ''.join(labels) if c!=' ')
js('font_provenance.json',dict(path=str(fontpath),sha256=fh(fontpath),names=[dict(id=n.nameID,value=n.toUnicode()) for n in ft['name'].names if n.nameID in [0,1,2,5,13,14]],pillow=PIL.__version__,freetype=features.version('freetype2'),fonttools=__import__('fontTools').__version__,distribution='Local deterministic rasterization only; no font binary copied. Embedded SIL OFL 1.1 license metadata.'))
# Candidate masks are half-open, aligned to 4-pixel BC3 block boundaries.
regions=[dict(id='fragile',box=[28,4,116,16],lines=['파손 주의'],size=11),dict(id='care',box=[16,80,108,112],lines=['취급','주의'],size=15)]
mask=Image.new('L',src.size);md=ImageDraw.Draw(mask);out=src.copy();glyphs=[]
for r in regions:
 x0,y0,x1,y1=r['box']; md.rectangle((x0,y0,x1-1,y1-1),fill=255)
 # Explicit synthetic clean plate: horizontal interpolation between immediate left/right source pixels per row. Not recovered hidden wood.
 for y in range(y0,y1):
  a=src.getpixel((x0-1,y));b=src.getpixel((x1,y))
  for x2 in range(x0,x1):
   t=(x2-x0+1)/(x1-x0+1);out.putpixel((x2,y),tuple(round(a[k]*(1-t)+b[k]*t) for k in range(3))+(src.getpixel((x2,y))[3],))
 font=ImageFont.truetype(str(fontpath),r['size']); boxes=[font.getbbox(t) for t in r['lines']]; heights=[bb[3]-bb[1] for bb in boxes];total=sum(heights)+2*(len(heights)-1); assert total<=y1-y0
 yy=y0+(y1-y0-total)//2
 for t,bb,hh in zip(r['lines'],boxes,heights):
  ww=bb[2]-bb[0];assert ww<=x1-x0;xx=x0+(x1-x0-ww)//2;g=Image.new('L',src.size);ImageDraw.Draw(g).text((xx-bb[0],yy-bb[1]),t,font=font,fill=255);ink=g.getbbox();assert ink[0]>=x0 and ink[1]>=y0 and ink[2]<=x1 and ink[3]<=y1
  overlay=Image.new('RGBA',src.size,(232,225,199,255));out=Image.composite(overlay,out,g);glyphs.append(dict(text=t,font_size=r['size'],ink_box=ink));yy+=hh+2
out.putalpha(src.getchannel('A'));out.save(O/'proposal_rgba_mip0.png');mask.save(O/'editable_mask_mip0.png')
assert all(a==b for a,b,m in zip(src.getdata(),out.getdata(),mask.getdata()) if m==0)
# Only selected BC3 RGB bytes are encoded. Source alpha bytes and untouched blocks are copied verbatim.
f=io.BytesIO();out.save(f,format='DDS',pixel_format='DXT5');enc=f.getvalue();assert enc[84:88]==b'DXT5';payload=enc[128:];assert len(payload)==16384
raw=(O/'source_mip0.bc3').read_bytes();patched=bytearray(raw);blocks=[]
for by in range(32):
 for bx in range(32):
  if mask.getpixel((bx*4,by*4))==255:
   assert all(mask.getpixel((bx*4+dx,by*4+dy))==255 for dy in range(4) for dx in range(4));j=(by*32+bx)*16;patched[j+8:j+16]=payload[j+8:j+16];blocks.append(dict(x=bx,y=by,offset=j+8,length=8,source_sha256=H(raw[j+8:j+16]),target_hex=patched[j+8:j+16].hex()))
(O/'isolated_mip0_rgb_only.bc3').write_bytes(patched);dec=Image.frombytes('RGBA',(128,128),bytes(patched),'bcn',(3,'DXT5'));dec.save(O/'isolated_bc3_decode_mip0.png')
assert dec.getchannel('A').tobytes()==src.getchannel('A').tobytes();assert all(a==b for a,b,m in zip(src.getdata(),dec.getdata(),mask.getdata()) if m==0)
# Native-sized comparison, without scaling any texture. Separate enlargement is explicitly diagnostic.
sheet=Image.new('RGBA',(128*3,128));
for i,im in enumerate([src,out,dec]):sheet.paste(im,(128*i,0))
sheet.save(O/'comparison_native_source_rgba_bc3.png');sheet.resize((1536,512),Image.Resampling.NEAREST).save(O/'comparison_diagnostic_4x.png')
mipsheet=Image.new('RGBA',(256,128),(40,40,40,255));xx=0
for i in range(8):
 im=Image.open(O/f'source_mip{i}.png');mipsheet.paste(im,(xx,0));xx+=im.width
mipsheet.save(O/'source_all_mips_native.png')
js('parameters.json',dict(labels=labels,regions=regions,glyphs=glyphs,clean_plate='Synthetic horizontal interpolation from immediate left and right source pixels per row, strictly inside each candidate rectangle. No authentic hidden background claim.',ink_rgb=[232,225,199],alpha='Source alpha retained exactly',mip_policy='Only isolated mip0 BC3 feasibility test. Mips1-7 unchanged, no usable complete native proposal or container patch.',human_approval=False,runtime_verified=False,release_eligible=False))
js('source_binding.json',dict(texture=x,mips=mips,source_iso_sha256=pins[str(iso.relative_to(R))],font_hash=fh(fontpath)))
js('isolated_expected_rgb_writes.json',blocks)
after={p:fh(R/p) for p in pins};assert after==pins;js('input_pins_after.json',after)
js('checks.json',dict(source_whole_iso_sha256_verified=True,prior_files_checked=len(pins),all_before_after_unchanged=True,review_fixed_pins_match=True,all_8_mips_bounds_exact=True,mip0_rgba_matches_prior=True,all_required_cmap_glyphs=True,complete_font_ink_boxes_inside_masks=True,outside_mask_rgba_unchanged=True,bc3_outside_mask_rgba_unchanged=True,bc3_alpha_bytes_preserved=True,source_native_noop_copy_identical=H((O/'source_native_struct.bin').read_bytes())==x['struct_sha256'],bc3_changed_blocks=len(blocks),container_replacement=False,complete_mip_candidate=False))
print('DONE',len(pins),'pins',glyphs)

