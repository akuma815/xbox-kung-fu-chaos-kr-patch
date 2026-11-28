import pathlib,json
from PIL import Image,ImageDraw
O=pathlib.Path(__file__).resolve().parent;fs=json.loads((O/'frames.json').read_text())
for D in sorted(O.glob('range_*')):
 arr=[f for f in fs if pathlib.Path(f['file']).parent.name==D.name][::6]
 for start in range(0,len(arr),24):
  sheet=Image.new('RGB',(1280,1584),'#202020');d=ImageDraw.Draw(sheet)
  for j,f in enumerate(arr[start:start+24]):
   im=Image.open(O/f['file']);im.thumbnail((320,240));x=j%4*320;y=j//4*264;sheet.paste(im,(x,y));d.text((x+4,y+242),f"f{f['index']} PTS {f['time']:.3f}",fill='white')
  sheet.save(D/f'contact_{start//24+1:02d}.jpg',quality=93)
