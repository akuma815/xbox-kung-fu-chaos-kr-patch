import pathlib,json,hashlib,subprocess,ctypes
from PIL import Image,ImageDraw
D=pathlib.Path(__file__).parent; P=D.parent/'intro_en_transcription_001'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,o):(D/n).write_text(json.dumps(o,indent=2),encoding='utf-8')
assert sha(P/'source_verified.wmv')=='fe02dd0d864e4c26664ce82f70a07ea2228a88e474ec7103f54c6a394f2b40eb'
F=json.loads((P/'ffmpeg_video_frames.json').read_text()); ids=sorted(set(min(F,key=lambda f:abs(f['pts_seconds']-t))['frame'] for t in range(66)))
E=json.loads((P/'stills_command.json').read_text())[0]
cmd=[E,'-hide_banner','-nostdin','-n','-threads','2','-i',str(P/'source_verified.wmv'),'-map','0:v:0','-an','-filter_threads','1','-vf','select='+ '+'.join('eq(n\\,%s)'%n for n in ids),'-fps_mode','passthrough','-threads','2',str(D/'sample_%03d.png')]
save('command.json',cmd)
with (D/'decode.log').open('wb') as log:
 r=subprocess.run(cmd,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
assert r.returncode==0
samples=[]
for k,n in enumerate(ids,1):
 p=D/('sample_%03d.png'%k); row=dict(F[n]); row.update(file=p.name,sha256=sha(p));samples.append(row)
save('samples.json',samples)
for start in range(0,len(samples),12):
 group=samples[start:start+12]; im=Image.new('RGB',(1280,396*((len(group)+1)//2)),(40,40,40)); dr=ImageDraw.Draw(im)
 for k,r in enumerate(group):
  x=(k%2)*640;y=(k//2)*396; im.paste(Image.open(D/r['file']),(x,y)); dr.text((x+5,y+370),f"{r['file']} f{r['frame']} PTS {r['pts_seconds']:.3f}s",fill='white')
 im.save(D/('contact_%02d.png'%(start//12+1)))
save('input_pins.json',{str(p):sha(p) for p in [P/'source_verified.wmv',P/'ffmpeg_video_frames.json',P/'source_stills.json',P/'source_identity.json']})
print(len(F),len(samples))
