import pathlib,json
from PIL import Image,ImageDraw
O=pathlib.Path(__file__).resolve().parent;fs={f['index']:f for f in json.loads((O/'frames.json').read_text())}
ids=[15,16,17,18,293,294,307,308,309,310,337,338,339,365,366,368,369,391,392,393,402,403,404,405,406,407,451,452,632,633,665,666,1055,1056,1108,1109,2116,2117,2173,2174,2678,2679,2680,2681,2682,2683,2715,2716,2719,2720,3035,3036,3062,3063,3064,3065,3072,3073]
for start in range(0,len(ids),4):
 sheet=Image.new('RGB',(1280,1008),'#202020');d=ImageDraw.Draw(sheet)
 for j,i in enumerate(ids[start:start+4]):
  f=fs[i];x=j%2*640;y=j//2*504;sheet.paste(Image.open(O/f['file']),(x,y));d.text((x+4,y+482),f"f{i} PTS {f['time']:.3f}",fill='white')
 sheet.save(O/f'native_{start//4+1:02d}.png')
