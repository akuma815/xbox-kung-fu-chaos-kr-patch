from pathlib import Path
import json,hashlib,struct,re
from collections import Counter
from PIL import Image,ImageDraw
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');P=R/'work/graphics_text_population_002';O=R/'work/graphics_text_population_003'; (O/'decoded').mkdir()
H=lambda b:hashlib.sha256(b).hexdigest()
a=json.loads((P/'assets.json').read_text(encoding='utf8')); ts=json.loads((P/'textures.json').read_text(encoding='utf8'));previous=json.loads((P/'visual_reviews.json').read_text(encoding='utf8'));seen={(x['asset_index'],x['texture_ordinal']) for x in previous}
# Scope all original root level TXD metadata; decode verified BC3 mip0 only, without treating decode as inspection.
selected=[i for i,x in enumerate(a) if x['container'].endswith('.level')];records=[]
with next((R/'original').glob('*.iso')).open('rb') as f:
 for ai in selected:
  asset=a[ai];f.seek(asset['iso_offset']);b=f.read(asset['size']);assert H(b)==asset['sha256']
  for t in [x for x in ts if x['asset_index']==ai]:
   assert (ai,t['texture_ordinal']) not in seen
   x=dict(t,source_asset=asset,review_status='not_inspected',decode_status='unresolved');records.append(x)
   if t['platform']!=5 or t['xbox_format']!=15 or t['unknown']!=0:continue
   off=t['struct_offset'];w=t['width'];h=t['height'];sizes=[max(1,(max(1,w>>i)+3)//4)*max(1,(max(1,h>>i)+3)//4)*16 for i in range(t['mip_levels'])];cursor=off+88;valid=True
   for size in sizes:
    if cursor+4+size>off+t['struct_size'] or struct.unpack_from('<I',b,cursor)[0]!=size:valid=False;break
    cursor+=4+size
   if not valid or cursor!=off+t['struct_size']:continue
   raw=b[off+92:off+92+sizes[0]];im=Image.frombytes('RGBA',(w,h),raw,'bcn',(3,'DXT5'));fn=f"decoded/{ai:03d}_{t['texture_ordinal']:03d}_{t['name']}.png";im.save(O/fn);x.update(decode_status='decoded_BC3_mip0',png=fn,mip_sizes=sizes,rgba_sha256=H(im.tobytes()),pixel_sha256=H(raw))
for ai in selected:
 group=[t for t in records if t['asset_index']==ai and 'png' in t]
 for page,start in enumerate(range(0,len(group),20)):
  chunk=group[start:start+20];sheet=Image.new('RGB',(1200,((len(chunk)+3)//4)*250),(65,65,65));d=ImageDraw.Draw(sheet)
  for i,t in enumerate(chunk):
   x=i%4*300;y=i//4*250;im=Image.open(O/t['png']);im.thumbnail((294,210));sheet.paste(im,(x+(294-im.width)//2,y),im);d.text((x+2,y+211),f"{ai}:{t['texture_ordinal']} {t['name']}\n{t['width']}x{t['height']} ANALYSIS mip0",fill='white');t['sheet']=f'sheet_{ai:03d}_{page:02d}.jpg'
  sheet.save(O/f'sheet_{ai:03d}_{page:02d}.jpg')
(O/'level_texture_inventory.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
summary=dict(scope='All 26 root .level TXD members; original source identity inherited and each full TXD hash freshly verified',assets=len(selected),textures=len(records),decoded=Counter(x['decode_status'] for x in records),prior_visual_review_overlap=0,source_sha256='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2',prior_assets_index_sha256=H((P/'assets.json').read_bytes()))
(O/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print(json.dumps(summary,indent=2));print('name leads',[(x['asset_index'],x['texture_ordinal'],x['name']) for x in records if re.search('sign|text|poster|board|label|shop|book|crate|barrel|banner',x['name'],re.I)])
