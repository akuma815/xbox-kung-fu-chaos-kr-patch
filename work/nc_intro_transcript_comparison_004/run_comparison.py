import os,sys,json,pathlib,hashlib,urllib.request,ctypes,time,wave,shutil
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work'); O=P/'nc_intro_transcript_comparison_004'; T=P/'local_asr_tooling_001'; S=P/'nc_intro_subtitles_001'
from ctypes import wintypes
kernel=ctypes.WinDLL("kernel32",use_last_error=True)
kernel.GetCurrentProcess.restype=wintypes.HANDLE
kernel.SetPriorityClass.argtypes=[wintypes.HANDLE,wintypes.DWORD]
kernel.GetPriorityClass.argtypes=[wintypes.HANDLE]
assert kernel.SetPriorityClass(kernel.GetCurrentProcess(),0x4000),ctypes.get_last_error()
assert kernel.GetPriorityClass(kernel.GetCurrentProcess())==0x4000
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(n,d): (O/n).write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf-8')
repo='Systran/faster-whisper-large-v3'
if sys.argv[1]=='prepare':
 inputs=[p for folder in [S,P/'nc_intro_context_review_003'] for p in folder.rglob('*') if p.is_file()]
 save('input_hashes_before.json',{str(p.relative_to(P)):sha(p) for p in inputs})
 assert sha(S/'audio_16k_mono.wav')=='0661afe1651e23b31313fafb200d2c95154142cf9d0fdac4b3da88dc53306b03'
 assert sha(S/'source_verified.wmv')=='4584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91'
 url=f'https://huggingface.co/api/models/{repo}?blobs=true'
 with urllib.request.urlopen(url) as r: d=json.load(r)
 save('model_api.json',d)
 print(json.dumps({'revision':d['sha'],'files':d['siblings'],'cardData':d.get('cardData')},indent=2))
elif sys.argv[1]=='download':
 d=json.loads((O/'model_api.json').read_text()); rev=d['sha']; M=T/'models'/'large-v3_comparison_004'/rev; M.mkdir(parents=True,exist_ok=False);rows=[]
 for f in d['siblings']:
  name=f['rfilename']
  if name=='.gitattributes':continue
  url=f'https://huggingface.co/{repo}/resolve/{rev}/{name}'; target=M/name;target.parent.mkdir(parents=True,exist_ok=True)
  urllib.request.urlretrieve(url,target); h=sha(target);assert target.stat().st_size==f['size']
  if f.get('lfs'):assert h==f['lfs']['sha256']
  rows.append({'file':name,'url':url,'bytes':target.stat().st_size,'sha256':h});print(name,target.stat().st_size,flush=True)
 save('model_manifest.json',{'repo':repo,'revision':rev,'local_path':str(M),'files':rows,'cardData':d.get('cardData')})
 for n in ['openai_whisper_LICENSE.txt','faster_whisper_LICENSE.txt','license_sources.json']:shutil.copyfile(T/n,O/n)
elif sys.argv[1]=='infer':
 for k,v in {'HF_HUB_OFFLINE':'1','HF_HUB_DISABLE_TELEMETRY':'1','DO_NOT_TRACK':'1','OMP_NUM_THREADS':'2','MKL_NUM_THREADS':'2','TOKENIZERS_PARALLELISM':'false'}.items():os.environ[k]=v
 import numpy as np
 from faster_whisper import WhisperModel
 manifest=json.loads((O/'model_manifest.json').read_text());M=pathlib.Path(manifest['local_path'])
 for f in manifest['files']:assert sha(M/f['file'])==f['sha256']
 assert sha(S/'audio_16k_mono.wav')=='0661afe1651e23b31313fafb200d2c95154142cf9d0fdac4b3da88dc53306b03'
 assert not (O/'inference_started.json').exists(),'One-pass guard'
 save('inference_started.json',{'started':time.time()});start=time.time()
 m=WhisperModel(str(M),device='cpu',compute_type='int8',cpu_threads=2,num_workers=1,local_files_only=True)
 kwargs=dict(language='en',task='transcribe',beam_size=5,temperature=0.0,condition_on_previous_text=False,word_timestamps=True,vad_filter=False,initial_prompt=None)
 with wave.open(str(S/'audio_16k_mono.wav')) as w:
  assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(16000,1,2)
  audio=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768.0
 segs,info=m.transcribe(audio,**kwargs); rows=[]
 for x in segs:
  d=x._asdict();d['words']=[z._asdict() for z in x.words];rows.append(d);print(x.start,x.end,x.text,flush=True)
 save('asr_large_v3.json',{'status':'machine_only_unreviewed','translation_eligible':False,'model_revision':manifest['revision'],'settings':kwargs,'execution':{'device':'cpu','compute_type':'int8','cpu_threads':2,'num_workers':1,'priority':'BELOW_NORMAL'},'segments':rows,'info':{'language':info.language,'language_probability':info.language_probability,'duration':info.duration},'elapsed_seconds':time.time()-start})
 before=json.loads((O/'input_hashes_before.json').read_text());save('input_integrity_after.json',{'all_unchanged':all(sha(P/n)==h for n,h in before.items()),'files':len(before)})

