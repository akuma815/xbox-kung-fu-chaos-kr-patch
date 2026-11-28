from pathlib import Path
import hashlib,json,subprocess,re,sys
import imageio_ffmpeg
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else HERE)
assert OUT==HERE or HERE in OUT.parents, "Outputs must stay inside title_region_plan_001"
OUT.mkdir(parents=True,exist_ok=True)
if (OUT/"extraction_manifest.json").exists(): raise FileExistsError("Choose a new output subdirectory for reproduction")
SRC=ROOT/'extracted/disc/video/kfc_logo_en.wmv'
AUDIT=ROOT/'work/analysis/title_timing_002.json'
EXPECTED='0063e3c1594b0770d6a33b0c16b3a9ccc3702acb5480cfa69526759caf9e1e40'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(SRC)==EXPECTED
ref=json.loads(AUDIT.read_text())
assert ref['sha256_before']==EXPECTED
exe=imageio_ffmpeg.get_ffmpeg_exe()
cmd=[exe,'-hide_banner','-nostdin','-i',str(SRC),'-map','0:v:0','-vf','showinfo','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
p=subprocess.run(cmd,capture_output=True)
assert p.returncode==0,p.stderr.decode(errors='replace')
log=p.stderr.decode(errors='replace');(OUT/'decode_showinfo.log').write_text(log,encoding='utf8')
ms=list(re.finditer(r'n:\s*(\d+) pts:\s*(-?\d+) pts_time:([\d.-]+).*?duration:\s*(\d+)',log))
assert len(ms)==224 and len(p.stdout)==224*640*480*3
assert [[int(m[1]),int(m[2]),m[3],int(m[4])] for m in ms]==ref['decode']['video']['frames']
frames=[]; (OUT/'frames').mkdir(exist_ok=True)
for m in ms:
 n,pts,duration=int(m[1]),int(m[2]),int(m[4]); raw=p.stdout[n*640*480*3:(n+1)*640*480*3];im=Image.frombytes('RGB',(640,480),raw);f=OUT/'frames'/f'decoded_{n:03d}_pts_{pts:05d}ms.png';im.save(f)
 frames.append(dict(decode_index=n,normalized_pts_ms=pts,raw_asf_presentation_ms=pts+6486,decoded_duration_ms=duration,file=f.relative_to(OUT).as_posix(),png_sha256=sha(f),rgb24_sha256=hashlib.sha256(raw).hexdigest()))
font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',15)
for batch in range(0,len(frames),32):
 sheet=Image.new('RGB',(1280,8*145),(28,28,28));d=ImageDraw.Draw(sheet)
 for i,f in enumerate(frames[batch:batch+32]):
  x=i%4*320;y=i//4*145;im=Image.open(OUT/f['file']);im.thumbnail((320,120));sheet.paste(im,(x+(320-im.width)//2,y));d.text((x+6,y+122),f"n={f['decode_index']:03d} PTS={f['normalized_pts_ms']} ms",font=font,fill='white')
 sheet.save(OUT/f'contact_{batch//32+1:02d}.jpg',quality=95)
assert sha(SRC)==EXPECTED
(OUT/'extraction_manifest.json').write_text(json.dumps(dict(source=SRC.relative_to(ROOT).as_posix(),source_sha256_before=EXPECTED,source_sha256_after=sha(SRC),audit_sha256=sha(AUDIT),command=cmd,ffmpeg_version=subprocess.run([exe,'-version'],capture_output=True,text=True).stdout.splitlines()[0],frames=frames),indent=2)+'\n',encoding='utf8')
print('Extracted',len(frames),'exact PTS-bound images; source hash unchanged:',sha(SRC))
