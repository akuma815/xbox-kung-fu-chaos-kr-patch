import json,struct
from pathlib import Path
from PIL import Image,ImageDraw
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=R/'work/graphics_text_population_002';a=json.loads((O/'assets.json').read_text());ts=json.loads((O/'textures.json').read_text()); out=[]
with next((R/'original').glob('*.iso')).open('rb') as f:
 for t in ts:
  if t['asset_index']!=53 or t['xbox_format']!=15 or t['mip_levels']==1:continue
  f.seek(a[53]['iso_offset']);b=f.read(a[53]['size']);o=t['struct_offset'];w=t['width'];h=t['height'];sizes=[max(1,(max(1,w>>i)+3)//4)*max(1,(max(1,h>>i)+3)//4)*16 for i in range(t['mip_levels'])]
  # Existing Xbox-native format stores a total allocation and contiguous BC3 mip blocks. Only decode if exact whole-struct equation holds.
  print(t['name'],t['pixel_size'],sum(sizes),t['struct_size'],92+sum(sizes))
  cursor=o+88
  valid=True
  for z in sizes:
   if struct.unpack_from('<I',b,cursor)[0]!=z: valid=False;break
   cursor+=4+z
  if not valid or cursor!=o+t['struct_size']:continue
  im=Image.frombytes('RGBA',(w,h),b[o+92:o+92+sizes[0]],'bcn',(3,'DXT5'));fn=f"decoded/053_{t['texture_ordinal']:03d}_{t['name']}_mip0.png";im.save(O/fn);out.append(dict(**t,analysis_mip0_png=fn,mip_sizes=sizes))
(O/'mip0_analysis.json').write_text(json.dumps(out,indent=2),encoding='utf8')
sheet=Image.new('RGB',(1000,((len(out)+3)//4)*240),(55,55,55));d=ImageDraw.Draw(sheet)
for i,t in enumerate(out):
 x=i%4*250;y=i//4*240;im=Image.open(O/t['analysis_mip0_png']);im.thumbnail((244,200));sheet.paste(im,(x,y),im);d.text((x,y+201),f"{t['texture_ordinal']}: {t['name']}\nANALYSIS mip0 only",fill='white')
if out:sheet.save(O/'sheet_global_common_mip0.jpg')

