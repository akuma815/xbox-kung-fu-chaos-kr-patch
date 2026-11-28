import json,struct,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
from collections import defaultdict,Counter
R=Path.cwd();O=R/'work/graphics_text_population_006';(O/'decoded').mkdir();H=lambda b:hashlib.sha256(b).hexdigest();old=defaultdict(list)
for p in ['002','003','004','005']:
 root=R/f'work/graphics_text_population_{p}'
 for x in json.loads((root/'visual_reviews.json').read_text(encoding='utf8')):
  if 'texture_ordinal' not in x:continue
  png=(R/'work/graphics_text_population_003'/x['png_relative_to_003']) if p=='004' else root/x['png']
  im=Image.open(png).convert('RGBA');old[(im.size,H(im.tobytes()))].append([x['asset_index'],x['texture_ordinal']])
a=json.loads((R/'work/graphics_text_population_005/remaining_texture_instances.json').read_text());cache={};new={};selected=[]
with next((R/'original').glob('*.iso')).open('rb') as f:
 for x in sorted(a,key=lambda x:(0 if x['asset_index'] in [57,59] else 1,x['asset_index'],x['texture_ordinal'])):
  ai=x['asset_index'];z=x['source_asset']
  if ai not in cache:f.seek(z['iso_offset']);cache[ai]=f.read(z['size']);assert H(cache[ai])==z['sha256']
  b=cache[ai];o=x['struct_offset'];assert H(b[o:o+x['struct_size']])==x['struct_sha256'];assert x['platform']==5 and x['xbox_format']==15;q=o+88;mips=[]
  for l in range(x['mip_levels']):
   w=max(1,x['width']>>l);h=max(1,x['height']>>l);n=struct.unpack_from('<I',b,q)[0];q+=4;assert n==((w+3)//4)*((h+3)//4)*16;raw=b[q:q+n];assert len(raw)==n;mips.append(dict(level=l,offset=q,length=n,sha256=H(raw)));q+=n
   if l==0:im=Image.frombytes('RGBA',(w,h),raw,'bcn',(3,'DXT5'));key=(im.size,H(im.tobytes()));x['rgba_sha256']=key[1];x['png']=f'decoded/{ai:03d}_{x["texture_ordinal"]:03d}_{x["name"]}.png';im.save(O/x['png'])
  assert q==o+x['struct_size'];x['mips']=mips;x['decode_status']='verified_BC3_complete_mip_bounds'
  if key in old:x.update(status_006='pixel_identical_to_prior_review_not_viewed',identical_to=old[key])
  elif key in new:x.update(status_006='pixel_identical_to_selected_006_not_viewed',identical_to=[new[key]])
  else:x['status_006']='selected_pending_view';new[key]=[ai,x['texture_ordinal']];selected.append(x)
for page,start in enumerate(range(0,len(selected),20)):
 group=selected[start:start+20];sheet=Image.new('RGB',(1200,250*((len(group)+3)//4)),(60,60,60));d=ImageDraw.Draw(sheet)
 for i,x in enumerate(group):
  im=Image.open(O/x['png']);im.thumbnail((294,210));px=i%4*300;py=i//4*250;sheet.paste(im,(px,py),im);d.text((px+2,py+211),f"{x['asset_index']}:{x['texture_ordinal']} {x['name']}\nANALYSIS mip0",fill='white');x['sheet_006']=f'sheet_{page:02d}.jpg'
 sheet.save(O/f'sheet_{page:02d}.jpg')
(O/'inventory.json').write_text(json.dumps(a,indent=2));print(Counter(x['status_006'] for x in a));print('selected',len(selected),'sheets',(len(selected)+19)//20)
