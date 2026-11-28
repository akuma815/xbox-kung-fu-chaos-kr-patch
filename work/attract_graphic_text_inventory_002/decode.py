import pathlib,json,hashlib,subprocess,re,ctypes
from PIL import Image,ImageDraw
O=pathlib.Path(__file__).resolve().parent; W=O.parent
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
src=W/'attract_audio_classification_001/source_verified.wmv'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='9cee252aaf8822193849dbdbeb3c99b820e133f5519fd6095ac1d8ebf205d0a7'
ff=json.loads((W/'attract_graphic_text_inventory_001/command.json').read_text())[0]
vs=json.loads((W/'attract_audio_classification_001/packet_and_decoded_times.json').read_text())['video_frames']; ptsmap={x['pts']:x for x in vs}
ranges=[(0,16.5),(20,24.5),(34,39),(50,55),(69,74),(88,93),(100,105)]
manifest=[];commands=[]
for a,b in ranges:
 D=O/f'range_{a}_{b}'; D.mkdir(exist_ok=False)
 cmd=[ff,'-hide_banner','-nostdin','-n','-threads','2','-ss',str(a),'-copyts','-i',str(src),'-map','0:v:0','-an','-to',str(b),'-vf',f'select=gte(t\\,{a})*lt(t\\,{b}),showinfo','-fps_mode','passthrough','-threads','2','-compression_level','1',str(D/'f_%04d.png')]
 commands.append(cmd);r=subprocess.run(cmd,capture_output=True,creationflags=0x08004000);(D/'decode.log').write_bytes(r.stderr);assert r.returncode==0
 pts=[int(x) for x in re.findall(rb' n:\s*\d+ pts:\s*(\d+)',r.stderr)];files=sorted(D.glob('f_*.png'));assert len(pts)==len(files),(len(pts),len(files))
 fs=[]
 for p,f in zip(pts,files):
  assert p in ptsmap,p
  rec={**ptsmap[p],'file':str(f.relative_to(O)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()};fs.append(rec);manifest.append(rec)
 sampled=fs[::6]
 for start in range(0,len(sampled),24):
  sheet=Image.new('RGB',(1280,1056),'#202020');d=ImageDraw.Draw(sheet)
  for j,f in enumerate(sampled[start:start+24]):
   im=Image.open(O/f['file']);im.thumbnail((320,240));x=j%4*320;y=j//4*264;sheet.paste(im,(x,y));d.text((x+4,y+242),f"f{f['index']} PTS {f['time']:.3f}",fill='white')
  sheet.save(D/f'contact_{start//24+1:02d}.jpg',quality=93)
 print(a,b,len(fs),flush=True)
 (O/'frames.json').write_text(json.dumps(manifest,indent=2));(O/'commands.json').write_text(json.dumps(commands,indent=2))
