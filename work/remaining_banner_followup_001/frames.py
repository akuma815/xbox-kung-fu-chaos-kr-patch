import pathlib,sys,json,ctypes,hashlib
from ctypes import wintypes
O=pathlib.Path(__file__).parent;P=O.parents[1];sys.path.append(r'C:\Users\akuma\AppData\Local\Programs\Python\Python312\Lib\site-packages')
k=ctypes.WinDLL('kernel32');k.GetCurrentProcess.restype=wintypes.HANDLE;k.SetPriorityClass.argtypes=[wintypes.HANDLE,wintypes.DWORD];assert k.SetPriorityClass(k.GetCurrentProcess(),0x4000)
import av,numpy as np
from PIL import Image,ImageDraw
src=P/'work/remaining_banner_classification_001/jambanner/source.wmv';assert hashlib.sha256(src.read_bytes()).hexdigest()=='4b76cfdbf9532ad10f112c8d4d708e05741c69135f29748c6a2e0f893bbad046'
rows=[];ims=[]
with av.open(str(src)) as c:
 c.streams.video[0].codec_context.thread_count=2
 for i,f in enumerate(c.decode(video=0)):
  t=float(f.pts*f.time_base);a=f.to_ndarray(format='rgb24');roi=a[405:440,140:500];g=roi.mean(axis=2);mask=g<220
  ys,xs=np.where(mask);bounds=[int(xs.min()+140),int(ys.min()+405),int(xs.max()+141),int(ys.max()+406)] if len(xs) else None
  rows.append({'frame':i,'pts_seconds':t,'roi':[140,405,500,440],'pixels_below220':len(xs),'bbox_below220':bounds,'min':int(roi.min())})
  if t>=3.8:
   im=Image.fromarray(roi).resize((720,70));ims.append((i,t,im))
  if i in [120,126,129,132,135,180,181,182,183,184,185,186,187,188,189,190,191,192,193,194,195,196,197,198,199,200,201,202,203,204,205,206,207,208]:Image.fromarray(a).save(O/('frame_%03d.png'%i))
sheet=Image.new('RGB',(1440,100*((len(ims)+1)//2)),(30,30,30));d=ImageDraw.Draw(sheet)
for j,(i,t,im) in enumerate(ims):x=j%2*720;y=j//2*100;sheet.paste(im,(x,y));d.text((x+5,y+75),f'frame {i} | {t:.3f}s',fill='white')
sheet.save(O/'affiliation_strip.png');(O/'affiliation_roi_measurements.json').write_text(json.dumps(rows,indent=2));print([(r['frame'],r['pts_seconds'],r['pixels_below220'],r['bbox_below220']) for r in rows if r['pts_seconds']>=3.8])
