import pathlib,json
from PIL import Image,ImageDraw
D=pathlib.Path(__file__).parent;F={r['frame']:r for r in json.loads((D/'frames.json').read_text())}
groups=[[150,151,195,196],[201,202,205,206],[467,468,469,470],[695,696,698,699],[841,842,848,849],[1136,1137,1139,1140],[1479,1480,1482,1483]]
for i,ids in enumerate(groups,1):
 im=Image.new('RGB',(1280,792),(30,30,30));dr=ImageDraw.Draw(im)
 for k,n in enumerate(ids):
  r=F[n];x=k%2*640;y=k//2*396;im.paste(Image.open(D/r['file']),(x,y));dr.text((x+4,y+370),f"f{n} PTS {r['pts_seconds']:.3f}",fill='white')
 im.save(D/f'native_boundaries_{i:02d}.png')
(D/'native_review_indices.json').write_text(json.dumps(groups,indent=2))
