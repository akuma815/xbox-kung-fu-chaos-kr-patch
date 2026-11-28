import json, hashlib, struct, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, __version__ as pillow_version
from fontTools.ttLib import TTFont
R=Path(__file__).resolve().parents[2]; W=Path(__file__).parent; S=R/'work/remaining_scene_text_scope_001'
H=lambda b:hashlib.sha256(b).hexdigest()
def dump(n,v): (W/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
fontpath=R.parents[1]/'Font/Galmuri7.ttf'
font=TTFont(fontpath); cmap=font.getBestCmap(); term='\ucd9c\uad6c'
assert all(ord(c) in cmap for c in term)
f=ImageFont.truetype(str(fontpath),8)
mask=Image.new('1',(32,16)); ImageDraw.Draw(mask).text((0,0),term,font=f,fill=1)
bbox=mask.getbbox(); glyph=mask.crop(bbox); assert glyph.size==(15,7)
fontinfo={'path':str(fontpath),'sha256':H(fontpath.read_bytes()),'cmap':{f'U+{ord(c):04X}':cmap[ord(c)] for c in term},'license':[(n.nameID,n.toUnicode()) for n in font['name'].names if n.nameID in (13,14) and n.platformID==3],'font_size_px':8,'ink_size':glyph.size,'advance':f.getlength(term),'render':'Pillow '+pillow_version+' mode 1, no scaling, no stroke, no antialiasing','glyph_origin':[24,29],'wording_status':'parent-selected development proposal, not human artwork approval'}
dump('font_pin.json',fontinfo)
rows=[r for r in json.loads((S/'assets.json').read_text()) if r['identity']['name'] in ('sci_exit','scics_exit')]
base=Image.open(S/rows[0]['mips_fresh'][0]['png']).convert('RGBA'); a=np.array(base)
# Explicit synthetic reference, not recovered historical artwork: row donor x=47.
clean=a.copy(); clean[29:38,18:45]=a[29:38,47:48]
cleanim=Image.fromarray(clean); proposed=cleanim.copy(); proposed.paste((123,133,130,255),(24,29,39,36),glyph)
p=np.array(proposed); delta=p.astype(float)-a.astype(float); cdelta=clean.astype(float)-a.astype(float)
plan=[]; sourcepins={}; allviews=[]
baseinfo=json.loads((S/'baseline.json').read_text()); orig=R/baseinfo['original']['path']; cur=R/baseinfo['current011']['path']
with orig.open('rb') as fi,cur.open('rb') as fc:
 for row in rows:
  name=row['identity']['name']; off=row['native_008']['iso_offset']; size=row['identity']['struct_size']; fi.seek(off); native=fi.read(size); fc.seek(row['current011']['iso_offset']); current=fc.read(size)
  assert H(native)==row['identity']['struct_sha256']; assert native==current
  sourcepins[name]={'identity':row['identity'],'source_asset':row['source_asset'],'current011_native_sha256':H(current),'source_native_sha256':H(native),'iso_offsets':{'original':off,'current011':row['current011']['iso_offset']}}
  views=[]
  for m in row['mips_fresh']:
   lev=m['level']; w=m['width']; h=m['height']; im=Image.open(S/m['png']).convert('RGBA'); src=np.array(im); assert H(src.tobytes())==m['rgba_sha256']; raw=native[m['relative_native_offset']:m['relative_native_offset']+m['size']]; assert H(raw)==m['encoded_sha256']
   decoded=Image.frombytes('RGBA',(w,h),raw,'bcn',(3,'DXT5')); assert decoded.tobytes()==src.tobytes()
   # Local signed delta box-filtered independently; never resample the source door.
   d=np.stack([np.array(Image.fromarray(delta[:,:,ch].astype('float32'),mode='F').resize((w,h),Image.Resampling.BOX)) for ch in range(4)],axis=2)
   cd=np.stack([np.array(Image.fromarray(cdelta[:,:,ch].astype('float32'),mode='F').resize((w,h),Image.Resampling.BOX)) for ch in range(4)],axis=2)
   target=np.clip(np.rint(src.astype(float)+d),0,255).astype('uint8'); cref=np.clip(np.rint(src.astype(float)+cd),0,255).astype('uint8'); target[:,:,3]=src[:,:,3]; cref[:,:,3]=src[:,:,3]
   changed=np.any(target!=src,axis=2); rawout=bytearray(raw); touched=[]
   # Index-only BC3 diagnostic. Keep alpha and endpoint bytes exact; palette derived from source decoder.
   for by in range((h+3)//4):
    for bx in range((w+3)//4):
     ys=slice(by*4,min(h,by*4+4)); xs=slice(bx*4,min(w,bx*4+4))
     if not changed[ys,xs].any():continue
     pos=(by*((w+3)//4)+bx)*16; block=raw[pos:pos+16]; palette=[]
     for ix in range(4):
      bb=block[:12]+struct.pack('<I',sum(ix<<(2*j) for j in range(16)))
      palette.append(Image.frombytes('RGBA',(4,4),bb,'bcn',(3,'DXT5')).getpixel((0,0))[:3])
     indices=struct.unpack_from('<I',block,12)[0]
     for yy in range(by*4,min(h,by*4+4)):
      for xx in range(bx*4,min(w,bx*4+4)):
       if not changed[yy,xx]:continue
       ii=(yy%4)*4+xx%4; ix=int(np.argmin([sum((int(target[yy,xx,k])-col[k])**2 for k in range(3)) for col in palette])); indices=(indices&~(3<<(2*ii)))|(ix<<(2*ii))
     struct.pack_into('<I',rawout,pos+12,indices); touched.append([bx,by])
   sim=Image.frombytes('RGBA',(w,h),bytes(rawout),'bcn',(3,'DXT5')); sa=np.array(sim); assert np.array_equal(sa[~changed],src[~changed]); assert np.array_equal(sa[:,:,3],src[:,:,3])
   prefix=f'{name}_mip{lev}'; outputs={}
   for typ,img in [('original',im),('clean_reference_PROPOSED',Image.fromarray(cref)),('proposed',Image.fromarray(target)),('decoded_simulation_NOT_GAME_OUTPUT',sim),('edit_mask',Image.fromarray(changed.astype('uint8')*255))]:
    fn=f'{prefix}_{typ}.png'; img.save(W/fn); outputs[typ]={'file':fn,'sha256':H((W/fn).read_bytes()),'rgba_sha256':H(img.convert('RGBA').tobytes())}
   xy=np.argwhere(changed); bounds=[int(xy[:,1].min()),int(xy[:,0].min()),int(xy[:,1].max()+1),int(xy[:,0].max()+1)] if len(xy) else None
   error=np.abs(sa.astype(int)-target.astype(int)); plan.append({'asset':name,'level':lev,'dimensions':[w,h],'source':m,'edit_bounds_half_open':bounds,'edit_pixel_count':int(changed.sum()),'touched_blocks_xy':touched,'bc3_blocks_count':len(touched),'outside_mask_decoded_exact':True,'alpha_exact':True,'endpoints_exact':True,'encoded_blocks_outside_touched_exact':all(raw[i:i+16]==rawout[i:i+16] for i in range(0,len(raw),16) if [((i//16)%((w+3)//4)),((i//16)//((w+3)//4))] not in touched),'decoded_vs_proposed_max_channel_error':int(error.max()),'decoded_changed_pixels':int(np.any(sa!=src,axis=2).sum()),'outputs':outputs,'native_write_status':'NOT_WRITTEN; approval and clean reference unresolved'})
   views.append((lev,im,Image.fromarray(target),sim))
  allviews.append((name,views))
dump('source_identity.json',{'scope_report_sha256':H((S/'REPORT.md').read_bytes()),'assets_json_sha256':H((S/'assets.json').read_bytes()),'whole_iso_hashes_inherited_not_rehashed':baseinfo,'assets':sourcepins}); dump('per_mip_plan.json',plan)
# Each asset and every mip shown separately, original / proposal / decoded diagnostic.
for name,views in allviews:
 sheet=Image.new('RGB',(1100,670),(35,35,35)); draw=ImageDraw.Draw(sheet)
 draw.text((8,8),name+' | ORIGINAL / PROPOSED / FIXED-PALETTE BC3 SIMULATION (NOT GAME OUTPUT)',fill='white')
 for row,(lev,im,prop,sim) in enumerate(views):
  y=30+row*90; draw.text((5,y),f'MIP {lev}: {im.width}x{im.height}',fill='white')
  for col,img in enumerate((im,prop,sim)):
   # Full door at m0 plus all lower mips, bounded height.
   scale=max(1,min(8,70//img.height)); img=img.resize((img.width*scale,img.height*scale),Image.Resampling.NEAREST); sheet.paste(img,(155+col*300,y))
 sheet.save(W/f'{name}_all_mips_review.png')
review=Image.new('RGB',(1000,560),(35,35,35)); dr=ImageDraw.Draw(review)
for i,(label,im) in enumerate([('ORIGINAL',base),('SYNTHETIC CLEAN: UNAPPROVED',cleanim),('PROPOSED Galmuri7 at 8px',proposed),('BC3 INDEX-ONLY DIAGNOSTIC',Image.open(W/'sci_exit_mip0_decoded_simulation_NOT_GAME_OUTPUT.png'))]):
 x=(i%2)*500; y=(i//2)*280; dr.text((x+5,y+5),label,fill='white'); review.paste(im.crop((12,24,52,44)).resize((480,240),Image.Resampling.NEAREST),(x+5,y+25))
review.save(W/'plaque_review.png')
print(json.dumps({'font':fontinfo,'plan':[{k:v for k,v in x.items() if k in ('asset','level','edit_bounds_half_open','edit_pixel_count','decoded_vs_proposed_max_channel_error','decoded_changed_pixels')} for x in plan]},ensure_ascii=False))
