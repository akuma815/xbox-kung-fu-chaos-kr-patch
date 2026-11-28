import pathlib,json
from PIL import Image,ImageDraw
O=pathlib.Path(__file__).resolve().parent; fs={f['index']:f for f in json.loads((O/'frames.json').read_text())}
ranges=[(12,24),(294,312),(337,344),(363,373),(390,398),(408,416),(450,459),(628,640),(658,674),(699,706),(1052,1060),(1106,1114),(1550,1558),(1622,1629),(2113,2121),(2167,2176),(2680,2689),(2713,2725),(2749,2757),(3028,3037),(3058,3068),(3070,3079),(3096,3104)]
for a,b in ranges:
 arr=[fs[i] for i in range(a,b+1)];sheet=Image.new('RGB',(1280,((len(arr)+3)//4)*264),'#202020');d=ImageDraw.Draw(sheet)
 for j,f in enumerate(arr):
  im=Image.open(O/f['file']);im.thumbnail((320,240));x=j%4*320;y=j//4*264;sheet.paste(im,(x,y));d.text((x+3,y+242),f"f{f['index']} PTS {f['time']:.3f}",fill='white')
 sheet.save(O/f'edge_{a}_{b}.jpg',quality=95)
