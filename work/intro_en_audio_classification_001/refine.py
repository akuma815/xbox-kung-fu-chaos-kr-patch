import os
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
import pathlib,json,subprocess,ctypes,numpy as np,hashlib
from ctypes import wintypes
O=pathlib.Path(__file__).resolve().parent;P=O.parents[1];T=P/'work/intro_en_transcription_001'
k=ctypes.WinDLL('kernel32');k.GetCurrentProcess.restype=wintypes.HANDLE;k.SetPriorityClass.argtypes=[wintypes.HANDLE,wintypes.DWORD];assert k.SetPriorityClass(k.GetCurrentProcess(),0x4000)
e=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text());res=json.loads((O/'waveform_matches.json').read_text());c=res[1]['source']
def dec(b):
 r=subprocess.run([e['ffmpeg'],'-hide_banner','-nostdin','-threads','1','-i','pipe:0','-vn','-ac','1','-ar','4000','-f','f32le','pipe:1'],input=b,capture_output=True,creationflags=0x08004000);assert r.returncode==0;return np.frombuffer(r.stdout,dtype='<f4').astype(float)
x=dec((T/'audio_16k_mono.wav').read_bytes())
with (P/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:f.seek(c['offset']);b=f.read(c['size'])
assert hashlib.sha256(b).hexdigest()==res[1]['source_sha256'];y=dec(b)
def spectral(q):
 z=np.lib.stride_tricks.sliding_window_view(q,512)[::128]*np.hanning(512);z=np.log1p(np.abs(np.fft.rfft(z,axis=1))[:,4:240]);return z-z.mean(axis=0)
def corr(a,b):
 a=a-a.mean();b=b-b.mean();return float(np.sum(a*b)/np.sqrt(np.sum(a*a)*np.sum(b*b)))
rows=[]
for r in res[1]['windows']:
 s=round(r['intro_pcm_start_s']*4000);j=round(r['music_pcm_start_s']*4000);a=spectral(x[s:s+16000]);bb=spectral(y[j:j+16000]);r=dict(r);r['temporal_centered_log_spectral_correlation']=corr(a,bb);r['same_spectrum_time_reversed_control']=corr(a,bb[::-1]);rows.append(r)
# One-second boundary windows at already identified two alignments; no further track search.
fine=[]
for s in list(range(8,14))+list(range(54,68)):
 q=x[s*4000:(s+1)*4000];scores=[]
 for lag in [12.16525,14.532]:
  j=round((s+lag)*4000);scores.append({'lag':lag,'correlation':corr(q,y[j:j+len(q)])})
 fine.append({'intro_pcm_start_s':s,'intro_pcm_end_s':s+len(q)/4000,'alignments':scores,'rms':float(np.sqrt(np.mean(q*q)))})
(O/'spectral_and_boundary_checks.json').write_text(json.dumps({'spectral_windows':rows,'boundary_and_tail':fine},indent=2))
print([(r['intro_pcm_start_s'],round(r['temporal_centered_log_spectral_correlation'],3),round(r['same_spectrum_time_reversed_control'],3)) for r in rows]);print(fine)
a=json.loads((T/'asr_medium_raw.json').read_text());print('ASR structure',type(a),list(a)[:8])

