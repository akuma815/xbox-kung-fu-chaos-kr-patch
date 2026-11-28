from pathlib import Path
import json,hashlib,io,struct
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');P=R/'work/crate_label_proposal_001';O=R/'work/crate_label_proposal_002'
H=lambda b:hashlib.sha256(b).hexdigest()
def js(n,v):(O/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
def fh(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
pins=json.loads((P/'input_pins_after.json').read_text());pins.update({str(p.relative_to(R)):fh(p) for p in P.iterdir() if p.is_file()});assert all(fh(R/p)==h for p,h in pins.items());js('input_pins_before.json',pins)
src=Image.open(P/'source_mip0.png').convert('RGBA');a=np.array(src);params=json.loads((P/'parameters.json').read_text(encoding='utf8'));mask=Image.open(P/'editable_mask_mip0.png');m=np.array(mask)>0
# Finite vertical-column donor interpolation; source-derived, explicitly synthetic.
bright=(a[:,:,0].astype(int)>=188)&(a[:,:,1].astype(int)>=177)&(a[:,:,2].astype(int)>=143)&m
remove=np.array(Image.fromarray((bright*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)))>0;remove &=m
out=a.copy(); donors=[]
for r in params['regions']:
 x0,y0,x1,y1=r['box']
 for x in range(x0,x1):
  for y in range(y0,y1):
   if not remove[y,x]:continue
   # Same-column clean exemplars maintain board/groove alignment. Bounded support within original region +/-8 vertically.
   lo=next((yy for yy in range(y-1,max(-1,y0-9),-1) if not remove[yy,x] and not bright[yy,x]),None)
   hi=next((yy for yy in range(y+1,min(128,y1+8)) if not remove[yy,x] and not bright[yy,x]),None)
   if lo is None:lo=hi
   if hi is None:hi=lo
   assert lo is not None
   t=0 if hi==lo else (y-lo)/(hi-lo)
   out[y,x,:3]=np.rint(a[lo,x,:3]*(1-t)+a[hi,x,:3]*t).astype('uint8');donors.append([x,y,lo,hi])
plate=Image.fromarray(out);plate.save(O/'synthetic_textured_plate.png');Image.fromarray((remove*255).astype('uint8')).save(O/'english_removal_mask.png');mask.save(O/'allowed_mask.png')
fontpath=Path(r'C:\Windows\Fonts\NotoSansKR-Regular.ttf');assert fh(fontpath)==json.loads((P/'font_provenance.json').read_text())['sha256']
out=plate.copy();glyphmask=Image.new('L',src.size)
for r in params['regions']:
 x0,y0,x1,y1=r['box'];font=ImageFont.truetype(str(fontpath),r['size']);bbs=[font.getbbox(t) for t in r['lines']];hs=[b[3]-b[1] for b in bbs];yy=y0+(y1-y0-sum(hs)-2*(len(hs)-1))//2
 for t,bb,hh in zip(r['lines'],bbs,hs):
  xx=x0+(x1-x0-(bb[2]-bb[0]))//2;ImageDraw.Draw(glyphmask).text((xx-bb[0],yy-bb[1]),t,font=font,fill=255);yy+=hh+2
out=Image.composite(Image.new('RGBA',src.size,(232,225,199,255)),out,glyphmask);out.putalpha(src.getchannel('A'));out.save(O/'proposal_rgba_mip0.png');glyphmask.save(O/'korean_ink_mask.png');assert np.array_equal(np.array(out)[~m],a[~m])
f=io.BytesIO();out.save(f,format='DDS',pixel_format='DXT5');enc=f.getvalue()[128:];raw=(P/'source_mip0.bc3').read_bytes();patched=bytearray(raw);writes=[]
for by in range(32):
 for bx in range(32):
  if m[by*4,bx*4]:
   j=(by*32+bx)*16;patched[j+8:j+16]=enc[j+8:j+16];writes.append([j+8,raw[j+8:j+16].hex(),patched[j+8:j+16].hex()])
(O/'isolated_mip0_rgb_only.bc3').write_bytes(patched);dec=Image.frombytes('RGBA',(128,128),bytes(patched),'bcn',(3,'DXT5'));dec.save(O/'isolated_bc3_decode_mip0.png');assert np.array_equal(np.array(dec)[~m],a[~m]);assert np.array_equal(np.array(dec)[:,:,3],a[:,:,3])
sheet=Image.new('RGBA',(512,128))
for i,im in enumerate([src,Image.open(P/'isolated_bc3_decode_mip0.png'),out,dec]):sheet.paste(im,(128*i,0))
sheet.save(O/'comparison_native_source_001_002rgba_002bc3.png');sheet.resize((2048,512),Image.Resampling.NEAREST).save(O/'comparison_diagnostic_4x.png')
js('donor_map.json',donors);js('isolated_expected_rgb_writes.json',writes);params.update(clean_plate='Synthetic per-pixel same-column interpolation, source-bright mask thresholds RGB>=188,177,143 then 3x3 dilation, constrained to unchanged001 allowed masks. Nearest unmasked same-column donors within original region plus/minus8 rows. No recovered-background claim.',human_approval=False);js('parameters.json',params)
after={p:fh(R/p) for p in pins};assert after==pins;js('input_pins_after.json',after);js('checks.json',dict(prior_and_original_pin_count=len(pins),unchanged=True,outside_mask_rgba_unchanged=True,bc3_outside_mask_rgba_unchanged=True,alpha_bytes_preserved=True,removed_source_text_pixels=int(remove.sum()),untouched_inside_plate_pixels=int((m&~remove).sum()),whole_original_iso_checked=True,human_approval=False,runtime=False,release=False))
print('done',int(remove.sum()))
