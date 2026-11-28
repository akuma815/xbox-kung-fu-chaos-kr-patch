import pathlib,json,hashlib,ctypes,os,subprocess
from ctypes import wintypes
O=pathlib.Path(__file__).parent; P=O.parents[1]
k=ctypes.WinDLL('kernel32');k.GetCurrentProcess.restype=wintypes.HANDLE;k.SetPriorityClass.argtypes=[wintypes.HANDLE,wintypes.DWORD];assert k.SetPriorityClass(k.GetCurrentProcess(),0x4000)
os.environ.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',PYTHONDONTWRITEBYTECODE='1')
import av,numpy as np
import sys
sys.path.append(r'C:\Users\akuma\AppData\Local\Programs\Python\Python312\Lib\site-packages')
from PIL import Image,ImageDraw
sha=lambda b:hashlib.sha256(b).hexdigest()
def save(n,d):(O/n).write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf8')
m=json.loads((P/'work/remaining_subtitle_scope_002/matrix.json').read_text());out=[]
for v in m['videos']:
 if v['family'] not in ['warning','jambanner','msbanner']:continue
 name=v['family'];D=O/name;D.mkdir()
 with (P/m['source_iso']).open('rb') as f:f.seek(v['iso_offset']);b=f.read(v['bytes'])
 assert sha(b)==v['sha256'];src=D/'source.wmv';src.write_bytes(b)
 rows=[];afs=[];samples=[];imgs=[];nextt=0
 with av.open(str(src)) as c:
  for s in c.streams:s.codec_context.thread_count=2
  for packet in c.demux():
   for f in packet.decode():
    if packet.stream.type=='audio':
     a=f.to_ndarray();samples.append(a);afs.append({'pts':f.pts,'time_base':str(f.time_base),'samples':f.samples,'rate':f.sample_rate,'flush':packet.size==0})
    else:
     a=f.to_ndarray(format='rgb24');t=float(f.pts*f.time_base);rows.append({'index':len(rows),'pts':f.pts,'time':t,'duration':float(f.duration*f.time_base),'rgb_sha256':sha(a.tobytes()),'max':int(a.max()),'mean':float(a.mean()),'nonblack_pixels_gt16':int((a.max(axis=2)>16).sum())})
     if t>=nextt:
      im=Image.fromarray(a);im.save(D/('frame_%04d.png'%rows[-1]['index']));imgs.append((t,im.copy()));nextt+=0.5
 audio=np.concatenate(samples,axis=1);audio.astype('<f4').tofile(D/'decoded_stereo_float32.raw')
 ff=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg']
 cmd=[ff,'-hide_banner','-nostdin','-n','-threads','2','-i',str(src),'-map','0:a:0','-vn','-c:a','pcm_f32le','-threads','2',str(D/'audio.wav')];r=subprocess.run(cmd,capture_output=True,creationflags=0x08004000);(D/'audio_decode.log').write_bytes(r.stderr);assert r.returncode==0
 sheet=Image.new('RGB',(960,260*((len(imgs)+2)//3)),(30,30,30));d=ImageDraw.Draw(sheet)
 for i,(t,im) in enumerate(imgs):x=(i%3)*320;y=(i//3)*260;sheet.paste(im.resize((320,240)),(x,y));d.text((x+4,y+242),'%.3f s'%t,fill='white')
 sheet.save(D/'contact_sheet.png')
 rec={'source':v,'video_frames':rows,'audio_frames':afs,'audio':{'samples':audio.shape[1],'channels':audio.shape[0],'seconds':audio.shape[1]/44100,'peak':float(abs(audio).max()),'rms':float(np.sqrt(np.mean(audio**2))),'nonzero':int(np.count_nonzero(audio))},'decode_command':cmd}
 save(name+'.json',rec);out.append({'family':name,'video_count':len(rows),'first':rows[0],'last':rows[-1],'audio':rec['audio']})
save('summary.json',out);print(json.dumps(out,indent=2))

