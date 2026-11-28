import os,pathlib,json,hashlib,wave,ctypes,time,sys
sys.stdout.reconfigure(encoding='utf-8')
from ctypes import wintypes
for k,v in {'HF_HUB_OFFLINE':'1','HF_HUB_DISABLE_TELEMETRY':'1','DO_NOT_TRACK':'1','OMP_NUM_THREADS':'2','MKL_NUM_THREADS':'2','TOKENIZERS_PARALLELISM':'false'}.items():os.environ[k]=v
W=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work');O=W/'nc_intro_locale_dialogue_review_001'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(n,d):(O/n).write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf-8')
k=ctypes.WinDLL('kernel32',use_last_error=True);k.GetCurrentProcess.restype=wintypes.HANDLE;k.SetPriorityClass.argtypes=[wintypes.HANDLE,wintypes.DWORD];k.GetPriorityClass.argtypes=[wintypes.HANDLE]
assert k.SetPriorityClass(k.GetCurrentProcess(),0x4000);assert k.GetPriorityClass(k.GetCurrentProcess())==0x4000
manifest=json.loads((W/'nc_intro_transcript_comparison_004/model_manifest.json').read_text());M=pathlib.Path(manifest['local_path']);assert manifest['revision']=='edaa852ec7e145841d8ffdb056a99866b5f0a478'
for f in manifest['files']:assert sha(M/f['file'])==f['sha256']
assert sha(M/'model.bin')=='69f74147e3334731bc3a76048724833325d2ec74642fb52620eda87352e3d4f1'
import numpy as np
from faster_whisper import WhisperModel
model=WhisperModel(str(M),device='cpu',compute_type='int8',cpu_threads=2,num_workers=1,local_files_only=True)
for lang in ['fr']:
 guard=O/f'{lang}_inference_started.json';assert not guard.exists();save(guard.name,{'time':time.time(),'pid':os.getpid(),'actual_priority':k.GetPriorityClass(k.GetCurrentProcess())});start=time.time()
 with wave.open(str(O/f'{lang}_16k_mono.wav')) as w:audio=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768.0
 settings=dict(language=lang,task='transcribe',beam_size=5,temperature=0.0,condition_on_previous_text=False,word_timestamps=True,vad_filter=False,initial_prompt=None)
 segs,info=model.transcribe(audio,**settings);rows=[]
 for x in segs:
  d=x._asdict();d['words']=[z._asdict() for z in x.words];rows.append(d);save(f'{lang}_segments_partial.json',rows);print(lang,x.start,x.end,x.text,flush=True)
 save(f'{lang}_asr_large_v3.json',{'status':'machine_only_unreviewed','translation_eligible':False,'locale_assumption':'Forced language based on filename; inspect machine hypothesis for linguistic consistency, not human listening verification.','model_revision':manifest['revision'],'model_sha256':sha(M/'model.bin'),'settings':settings,'execution':{'device':'cpu','compute_type':'int8','cpu_threads':2,'num_workers':1,'actual_priority':k.GetPriorityClass(k.GetCurrentProcess())},'segments':rows,'info':{'language':info.language,'language_probability':info.language_probability,'duration':info.duration},'elapsed_seconds':time.time()-start})
b=json.loads((O/'input_integrity_before.json').read_text());save('input_integrity_after.json',{'prior_pins_all_unchanged':all(sha(W/n)==h for n,h in b['pins'].items()),'extra_all_unchanged':all(sha(pathlib.Path(n))==h for n,h in b['extra'].items())})

