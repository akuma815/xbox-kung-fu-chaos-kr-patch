import pathlib,json,hashlib,subprocess
from PIL import Image,ImageDraw
O=pathlib.Path(__file__).resolve().parent; W=O.parent; A=W/'attract_audio_classification_001'; src=A/'source_verified.wmv'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='9cee252aaf8822193849dbdbeb3c99b820e133f5519fd6095ac1d8ebf205d0a7'
vs=json.loads((A/'packet_and_decoded_times.json').read_text())['video_frames']
selected=[min(vs,key=lambda f:abs(f['time']-s)) for s in range(132)]; selected=list({f['index']:f for f in selected}.values())
ff=json.loads((W/'non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg']; expr='+'.join('eq(n\\,%d)'%f['index'] for f in selected)
cmd=[ff,'-hide_banner','-nostdin','-n','-threads','2','-i',str(src),'-map','0:v:0','-an','-vf','select='+expr,'-fps_mode','passthrough','-threads','2',str(O/'sample_%03d.png')]
r=subprocess.run(cmd,capture_output=True,creationflags=0x08004000); (O/'decode.log').write_bytes(r.stderr); (O/'command.json').write_text(json.dumps(cmd,indent=2)); assert r.returncode==0
for i,f in enumerate(selected,1):
 f['file']='sample_%03d.png'%i; f['sha256']=hashlib.sha256((O/f['file']).read_bytes()).hexdigest()
(O/'samples.json').write_text(json.dumps(selected,indent=2))
for start in range(0,len(selected),24):
 sheet=Image.new('RGB',(1280,6*264),'#202020');d=ImageDraw.Draw(sheet)
 for j,f in enumerate(selected[start:start+24]):
  im=Image.open(O/f['file']); im.thumbnail((320,240)); x=j%4*320;y=j//4*264;sheet.paste(im,(x,y));d.text((x+4,y+242),f"{f['file']} f{f['index']} PTS {f['time']:.3f}",fill='white')
 sheet.save(O/('contact_%02d.jpg'%(start//24+1)),quality=92)
print('Saved',len(selected),'exact sampled frames and six sheets')
