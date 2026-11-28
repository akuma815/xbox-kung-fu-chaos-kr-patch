import pathlib,json,hashlib,subprocess
from PIL import Image,ImageDraw
D=pathlib.Path(__file__).parent;P=D.parent/'intro_en_transcription_001';O=D.parent/'intro_graphic_text_inventory_001'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,o):(D/n).write_text(json.dumps(o,indent=2),encoding='utf-8')
assert sha(P/'source_verified.wmv')=='fe02dd0d864e4c26664ce82f70a07ea2228a88e474ec7103f54c6a394f2b40eb'
F=json.loads((P/'ffmpeg_video_frames.json').read_text()); ranges=[(0,12),(18,22),(27,32),(34,38),(45,50),(59,65.231)]
ids=[r['frame'] for r in F if any(a<=r['pts_seconds']<b for a,b in ranges)]
E=json.loads((P/'stills_command.json').read_text())[0]
cmd=[E,'-hide_banner','-nostdin','-n','-threads','2','-i',str(P/'source_verified.wmv'),'-map','0:v:0','-an','-filter_threads','1','-vf','select='+ '+'.join('between(t\\,%s\\,%s)'%(a,b) for a,b in ranges),'-fps_mode','passthrough','-threads','2',str(D/'frame_%04d.png')]
save('command.json',cmd)
with (D/'decode.log').open('wb') as log:r=subprocess.run(cmd,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
assert r.returncode==0
files=sorted(D.glob('frame_*.png'));assert len(files)==len(ids),(len(files),len(ids))
rows=[]
for p,n in zip(files,ids):
 row=dict(F[n]);row.update(file=p.name,sha256=sha(p));rows.append(row)
save('frames.json',rows);save('ranges.json',ranges)
# Visual contact: all retained frames, at half size. Native PNG remains authoritative.
for start in range(0,len(rows),48):
 group=rows[start:start+48]; im=Image.new('RGB',(1280,204*((len(group)+3)//4)),(30,30,30)); dr=ImageDraw.Draw(im)
 for k,r in enumerate(group):
  x=k%4*320;y=k//4*204; im.paste(Image.open(D/r['file']).resize((320,184)),(x,y));dr.text((x+3,y+185),f"f{r['frame']} {r['pts_seconds']:.3f}",fill='white')
 im.save(D/('review_%02d.png'%(start//48+1)))
save('input_pins.json',{str(p):sha(p) for p in [P/'source_verified.wmv',P/'ffmpeg_video_frames.json',O/'REPORT.md',O/'inventory.json',O/'artifact_hashes.json']})
print('Retained frames',len(rows),'sheets',(len(rows)+47)//48)
