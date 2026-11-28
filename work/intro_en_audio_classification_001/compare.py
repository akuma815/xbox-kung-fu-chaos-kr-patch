import os
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
import pathlib,json,hashlib,subprocess,ctypes,wave,numpy as np
from ctypes import wintypes
O=pathlib.Path(__file__).resolve().parent; P=O.parents[1]; T=P/'work/intro_en_transcription_001'
k=ctypes.WinDLL('kernel32');k.GetCurrentProcess.restype=wintypes.HANDLE;k.SetPriorityClass.argtypes=[wintypes.HANDLE,wintypes.DWORD];assert k.SetPriorityClass(k.GetCurrentProcess(),0x4000)
def sha(b):return hashlib.sha256(b).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,indent=2),encoding='utf8')
e=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text()); inv=json.loads((P/'work/remaining_translation_inventory_001/media_and_other_populations.json').read_text(encoding='utf-8-sig'));ff=e['ffmpeg']
pins={str(p):sha(p.read_bytes()) for p in [T/'audio_16k_mono.wav',T/'asr_medium_raw.json',T/'source_verified.wmv',P/'extracted/jam/front_end_en/credits.inf',P/'work/non_title_subtitle_plan_001/evidence.json',P/'work/remaining_translation_inventory_001/media_and_other_populations.json']};save('input_pins.json',pins)
assert pins[str(T/'source_verified.wmv')]=='fe02dd0d864e4c26664ce82f70a07ea2228a88e474ec7103f54c6a394f2b40eb'
pcs=[dict(archive=a['path'],**m) for a in e['speech'] for m in a['members'] if m['wave_format_tag']==1];save('five_pcm_members.json',pcs)
credits=(P/'extracted/jam/front_end_en/credits.inf').read_text(encoding='cp1252').splitlines();save('credits_excerpt.json',[{'line':i+1,'text':s} for i,s in enumerate(credits) if 325<=i<=338])
choices=[x for x in inv['disc_entries'] if x['path'] in ['music/kung_fu_fightin_original.wav','music/enter_the_dragon_original.wav']];save('finite_music_inventory.json',[x for x in inv['disc_entries'] if x['path'].startswith('music/')])
cmds=[]
def decode(b,label):
 cmd=[ff,'-hide_banner','-nostdin','-threads','1','-i','pipe:0','-vn','-ac','1','-ar','4000','-f','f32le','pipe:1'];r=subprocess.run(cmd,input=b,capture_output=True,creationflags=0x08004000);assert r.returncode==0;(O/(label+'_decode.log')).write_bytes(r.stderr);cmds.append({'label':label,'command':cmd});return np.frombuffer(r.stdout,dtype='<f4').astype(np.float64)
x=decode((T/'audio_16k_mono.wav').read_bytes(),'intro');results=[]
def matches(q,y):
 n=len(q); q=q-q.mean();N=1<<(len(y)+n-2).bit_length();corr=np.fft.irfft(np.fft.rfft(y,N)*np.fft.rfft(q[::-1],N),N)[n-1:len(y)];cs=np.r_[0,np.cumsum(y)];cs2=np.r_[0,np.cumsum(y*y)];den=np.sqrt(np.maximum(1e-20,(cs2[n:]-cs2[:-n])-(cs[n:]-cs[:-n])**2/n)*sum(q*q));v=corr/den;j=int(np.argmax(np.abs(v)));return j,float(v[j])
with (P/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:
 for c in choices:
  f.seek(c['offset']);b=f.read(c['size']);h=sha(b);y=decode(b,pathlib.Path(c['path']).stem);rows=[]
  for s in range(0,64,4):
   q=x[s*4000:(s+4)*4000];j,r=matches(q,y);rows.append({'intro_pcm_start_s':s,'intro_pcm_end_s':s+4,'music_pcm_start_s':j/4000,'music_pcm_end_s':j/4000+4,'normalized_waveform_correlation':r,'lag_music_minus_intro_s':j/4000-s})
  results.append({'source':c,'source_sha256':h,'decoded_samples_4000':len(y),'decoded_duration_s':len(y)/4000,'windows':rows});print(c['path'],[(z['intro_pcm_start_s'],round(z['music_pcm_start_s'],3),round(z['normalized_waveform_correlation'],3)) for z in rows],flush=True)
save('waveform_matches.json',results);save('decode_commands.json',cmds);save('input_integrity_after.json',{p:sha(pathlib.Path(p).read_bytes())==h for p,h in pins.items()})
