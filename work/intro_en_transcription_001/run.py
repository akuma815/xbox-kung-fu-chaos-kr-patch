import os,sys,pathlib,json,hashlib,subprocess,time,ctypes,wave,re,importlib.metadata
from ctypes import wintypes
O=pathlib.Path(__file__).resolve().parent; P=O.parents[1]; T=P/'work/local_asr_tooling_001'
def save(n,d): (O/n).write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
k=ctypes.WinDLL('kernel32',use_last_error=True); k.GetCurrentProcess.restype=wintypes.HANDLE;k.SetPriorityClass.argtypes=[wintypes.HANDLE,wintypes.DWORD];k.GetPriorityClass.argtypes=[wintypes.HANDLE]
assert k.SetPriorityClass(k.GetCurrentProcess(),0x4000); assert k.GetPriorityClass(k.GetCurrentProcess())==0x4000
os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',DO_NOT_TRACK='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',TOKENIZERS_PARALLELISM='false',PYTHONDONTWRITEBYTECODE='1')
e=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text()); v=next(x for x in e['videos'] if x['path']=='video/intro_en.wmv'); ff=e['ffmpeg']
def run(n,args):
 cmd=[ff,'-hide_banner','-nostdin','-n','-threads','2']+args
 r=subprocess.run(cmd,capture_output=True,creationflags=0x08004000);(O/(n+'.log')).write_bytes(r.stderr);save(n+'_command.json',cmd);assert r.returncode==0
if sys.argv[1]=='prepare':
 inv=P/'work/remaining_translation_inventory_001/media_and_other_populations.json'; z=next(x for x in json.loads(inv.read_text(encoding='utf-8-sig'))['disc_entries'] if x['path']==v['path']);assert (z['offset'],z['size'])==(v['iso_offset'],v['size'])
 with (P/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:f.seek(v['iso_offset']);b=f.read(v['size'])
 assert hashlib.sha256(b).hexdigest()==v['sha256'];(O/'source_verified.wmv').write_bytes(b)
 pins={str(p):sha(p) for p in [inv,P/'work/non_title_subtitle_plan_001/evidence.json',pathlib.Path(ff),T/'requirements.lock.txt',T/'medium_model_manifest.json']}
 routes=[]
 for n in ['attractmovie.fes','specialtrailer.fes']:
  p=P/'extracted/jam/front_end_en'/n;s=p.read_text();assert 'filename="video\\intro"' in s;routes.append({'file':str(p),'sha256':sha(p),'text':s});pins[str(p)]=sha(p)
 save('source_identity.json',{'extent':v,'inventory':z,'routes':routes,'recorded_whole_iso_sha256_not_recomputed':e['source_recorded_sha256']});save('input_pins.json',pins)
 run('audio_decode',['-i',str(O/'source_verified.wmv'),'-map','0:a:0','-vn','-af','ashowinfo','-ac','1','-ar','16000','-c:a','pcm_s16le','-threads','2',str(O/'audio_16k_mono.wav')])
 import av
 packets=[]; audio=[];video=[];sample=0
 with av.open(str(O/'source_verified.wmv')) as c:
  for p in c.demux():
   pi=len(packets);packets.append({'index':pi,'stream':p.stream.type,'pts':p.pts,'dts':p.dts,'time_base':str(p.time_base),'duration':p.duration,'size':p.size,'pos':p.pos,'flush_packet':p.size==0})
   for f in p.decode():
    row={'index':len(audio) if p.stream.type=='audio' else len(video),'packet_index':pi,'pts':f.pts,'time_base':str(f.time_base),'time':float(f.pts*f.time_base) if f.pts is not None else None,'from_flush':p.size==0}
    if p.stream.type=='audio':row.update(samples=f.samples,sample_rate=f.sample_rate,cumulative_sample_start=sample,cumulative_sample_end=sample+f.samples);sample+=f.samples;audio.append(row)
    else:row.update(duration=f.duration,width=f.width,height=f.height);video.append(row)
 save('packet_and_decoded_times.json',{'packets':packets,'audio_frames':audio,'video_frames':video})
 with wave.open(str(O/'audio_16k_mono.wav')) as w: wav={'samples':w.getnframes(),'sample_rate':w.getframerate(),'channels':w.getnchannels(),'duration':w.getnframes()/w.getframerate(),'sha256':sha(O/'audio_16k_mono.wav')}
 save('timing_summary.json',{'nominal_container_seconds':v['nominal_seconds'],'decoded_native_samples':sample,'decoded_native_duration':sample/44100,'native_audio_first':audio[:1],'native_audio_last':audio[-2:],'flush_audio_samples':sum(x['samples'] for x in audio if x['from_flush']),'video_count':len(video),'video_first':video[:1],'video_last':video[-1:],'wav':wav,'mapping_note':'ASR time is cumulative PCM samples /16000; native audio table retains each frame PTS, cumulative samples and packet/flush source. Do not equate nominal container length or raw PTS to ASR time.'})
 print(json.dumps(json.loads((O/'timing_summary.json').read_text()),indent=2))
elif sys.argv[1]=='infer':
 assert importlib.metadata.version('faster-whisper')=='1.2.1'
 manifest=json.loads((T/'medium_model_manifest.json').read_text()); M=T/'models/medium.en'/manifest['revision']
 for x in manifest['files']: assert sha(M/x['file'])==x['sha256']
 save('model_pins.json',manifest);save('package_versions.json',{d.metadata['Name']:d.version for d in importlib.metadata.distributions()})
 assert not (O/'inference_started.json').exists(),'one-pass guard'
 save('inference_started.json',{'time':time.time(),'pid':os.getpid(),'priority':k.GetPriorityClass(k.GetCurrentProcess()),'environment':{x:os.environ[x] for x in ['HF_HUB_OFFLINE','HF_HUB_DISABLE_TELEMETRY','DO_NOT_TRACK','OMP_NUM_THREADS','MKL_NUM_THREADS','TOKENIZERS_PARALLELISM']}})
 import numpy as np
 from faster_whisper import WhisperModel
 start=time.time();cpu=time.process_time();m=WhisperModel(str(M),device='cpu',compute_type='int8',cpu_threads=2,num_workers=1,local_files_only=True)
 with wave.open(str(O/'audio_16k_mono.wav')) as w:a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768.0
 kwargs=dict(language='en',task='transcribe',beam_size=5,temperature=0.0,condition_on_previous_text=False,word_timestamps=True,vad_filter=False,initial_prompt=None)
 segs,info=m.transcribe(a,**kwargs);rows=[]
 for x in segs:
  d=x._asdict();d['words']=[z._asdict() for z in x.words];rows.append(d);print(x.start,x.end,x.text,flush=True)
 save('asr_medium_raw.json',{'status':'machine_only_unreviewed','translation_eligible':False,'model_revision':manifest['revision'],'settings':kwargs,'execution':{'device':'cpu','compute_type':'int8','threads':2,'workers':1,'priority_verified':k.GetPriorityClass(k.GetCurrentProcess())},'segments':rows,'info':{'language':info.language,'language_probability':info.language_probability,'duration':info.duration,'duration_after_vad':info.duration_after_vad},'wall_seconds':time.time()-start,'cpu_seconds':time.process_time()-cpu})
 print('DONE',flush=True)
