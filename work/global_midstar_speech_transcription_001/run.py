import os,sys,json,pathlib,hashlib,struct,wave,time,ctypes,importlib.metadata
from ctypes import wintypes
sys.stdout.reconfigure(encoding='utf-8',errors='backslashreplace');sys.stderr.reconfigure(encoding='utf-8',errors='backslashreplace')
O=pathlib.Path(__file__).resolve().parent; P=O.parents[1]; T=P/'work/local_asr_tooling_001'
os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',DO_NOT_TRACK='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',TOKENIZERS_PARALLELISM='false',PYTHONDONTWRITEBYTECODE='1')
k=ctypes.WinDLL('kernel32',use_last_error=True); k.GetCurrentProcess.restype=wintypes.HANDLE;k.SetPriorityClass.argtypes=[wintypes.HANDLE,wintypes.DWORD];k.GetPriorityClass.argtypes=[wintypes.HANDLE];assert k.SetPriorityClass(k.GetCurrentProcess(),0x4000);assert k.GetPriorityClass(k.GetCurrentProcess())==0x4000
sha=lambda b:hashlib.sha256(b).hexdigest()
def hp(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(n,v): (O/n).write_text(json.dumps(v,indent=2,ensure_ascii=False),encoding='utf8')
def poly(s):
 h=0
 for c in s.encode():h=(h*129+c)&0xffffffff
 return h
if sys.argv[1]=='prepare':
 import av
 assert av.__version__=='19.0.2' and sys.version_info[:2]==(3,12)

 I=P/'work/global_ending_speech_inventory_001'
 a=json.loads((I/'inventory.json').read_text())
 batch=[]
 for token in ['three_star','four_star']:
  row=next(x for x in a['selector_rows'] if x['token']==token)
  group=sorted([m for m in a['members'] if m['index'] in row['folder_record']['member_indices']],key=lambda m:m['name'])
  assert len(group)==15 and [m['name'].rsplit('\\',1)[-1][:-4] for m in group]==row['generated_names']
  batch.extend(group)
 assert len(batch)==30
 save('selected_batch.json',batch)
 for n,h in json.loads((I/'input_pins.json').read_text()).items():assert hp(P/n)==h,n
 ip=P/'work/remaining_translation_inventory_001/media_and_other_populations.json'
 inv=next(x for x in json.loads(ip.read_text(encoding='utf-8-sig'))['disc_entries'] if x['path']==a['archive'])
 iso=P/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
 assert (inv['offset'],inv['size'])==(a['iso_offset'],a['bytes'])==(111947776,19644416)
 with iso.open('rb') as f:
  f.seek(inv['offset']);b=f.read(inv['size']);f.seek(inv['directory_entry_offset']);dr=f.read(14+len(a['archive']))
  for r in json.loads((I/'code_evidence.json').read_text())['ranges']:
   f.seek(r['iso_offset']);rawcode=f.read(len(bytes.fromhex(r['hex'])));assert rawcode.hex()==r['hex'] and sha(rawcode)==r['sha256']
 assert sha(b)==a['sha256']=='7f06bbe0d9ec6126ad10f5ccffa60d749a71bcea4b3eec4b4afcfc5fd1dee64c'
 assert dr.hex()==a['disc_directory_record_hex'] and dr[14:].decode()==a['archive'] and struct.unpack_from('<II',dr,4)==(inv['sector'],inv['size'])
 start,length=struct.unpack_from('<II',b,4);count=struct.unpack_from('<I',b,0x220)[0]
 assert start+length==len(b) and count==485
 for token in ['three_star','four_star']:
  row=next(x for x in a['selector_rows'] if x['token']==token);fr=row['folder_record'];q=fr['offset']
  assert struct.unpack_from('<3I',b,q)==(poly(row['folder']),fr['unknown'],15)
  assert list(struct.unpack_from('<15I',b,q+12))==fr['member_indices']
 members=[]
 for m in batch:
  assert m==next(x for x in a['members'] if x['name']==m['name'])
  suffix=m['name'].rsplit('\\',1)[-1].replace('ang_outro_','').replace('.wav','')
  expected=m['sha256'];name=m['name'];r=m['record_offset'];words=struct.unpack_from('<7I',b,r);n=r+words[1]
  assert r==0x22c+28*m['index'] and list(words)==m['record_words']
  assert b[n:b.index(0,n)].decode()==name and words[0]==poly(name) and words[5]==8
  assert words[2]*2048==m['offset'] and words[3]==m['size'] and inv['offset']+m['offset']==m['iso_offset']
  raw=b[m['offset']:m['offset']+m['size']];assert sha(raw)==expected==m['sha256'];assert raw[:4]==b'RIFF' and raw[8:12]==b'WAVE';assert struct.unpack_from('<I',raw,4)[0]+8==len(raw)
  chunks=[];pos=12
  while pos+8<=len(raw):
   tag=raw[pos:pos+4].decode('ascii');size=struct.unpack_from('<I',raw,pos+4)[0];chunks.append(dict(tag=tag,offset=pos+8,size=size,header_hex=raw[pos+8:pos+8+min(size,40)].hex() if tag!='data' else None));pos+=8+size+(size%2)
  fmt=next(x for x in chunks if x['tag']=='fmt ');assert struct.unpack_from('<HHIIHHHH',raw,fmt['offset'])==(0x69,1,22050,12403,36,4,2,64);assert pos==len(raw) and any(x['tag']=='spch' for x in chunks)
  src=O/(suffix+'_source.wav');src.write_bytes(raw);packets=[];frames=[];resampled=[];pcm=[];native=0;outs=0;res=av.AudioResampler(format='s16',layout='mono',rate=16000)
  def output(f,fi,flush):
   global outs
   arr=f.to_ndarray();pcm.append(arr.tobytes());resampled.append(dict(index=len(resampled),native_frame_index=fi,resampler_flush=flush,pts=f.pts,time_base=str(f.time_base),samples=f.samples,cumulative_start=outs,cumulative_end=outs+f.samples));outs+=f.samples
  with av.open(str(src)) as c:
   s=c.streams.audio[0];meta=dict(codec=s.codec_context.name,sample_rate=s.codec_context.sample_rate,channels=s.codec_context.channels,duration=s.duration,time_base=str(s.time_base),start_time=s.start_time,format= s.codec_context.format.name if s.codec_context.format else None)
   assert meta['codec']=='adpcm_ima_xbox' and meta['sample_rate']==22050 and meta['channels']==1
   for p in c.demux(s):
    pi=len(packets);packets.append(dict(index=pi,pts=p.pts,dts=p.dts,time_base=str(p.time_base),duration=p.duration,size=p.size,pos=p.pos,flush=p.size==0,sha256=sha(bytes(p))))
    for f in p.decode():
     fi=len(frames);frames.append(dict(index=fi,packet_index=pi,pts=f.pts,time_base=str(f.time_base),samples=f.samples,sample_rate=f.sample_rate,decoder_flush=p.size==0,cumulative_start=native,cumulative_end=native+f.samples,pcm_sha256=sha(f.to_ndarray().tobytes())));native+=f.samples
     for q in res.resample(f):output(q,fi,False)
   for q in res.resample(None):output(q,None,True)
  data=next(x for x in chunks if x['tag']=='data');assert data['size']%36==0 and native==data['size']//36*64
  wav=O/(suffix+'_16k_mono.wav')
  with wave.open(str(wav),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(b''.join(pcm))
  timing=dict(native_samples=native,native_seconds=native/22050,pcm_samples=outs,pcm_seconds=outs/16000,decoder_flush_samples=sum(f['samples'] for f in frames if f['decoder_flush']),resampler_flush_samples=sum(f['samples'] for f in resampled if f['resampler_flush']),mapping='ASR t = output sample index / 16000. Native cumulative samples / 22050; PTS retained separately. Resampler delay is emitted at flush. No runtime or audible-onset mapping established.')
  save(suffix+'_decode_map.json',dict(source=m,record_words=words,wave_chunks=chunks,decoder=meta,packets=packets,native_frames=frames,resampled_frames=resampled,timing=timing,pcm_sha256=hp(wav)));members.append(dict(suffix=suffix,source=m,decoder=meta,timing=timing));print(suffix,timing,flush=True)
 pins=[ip,T/'medium_model_manifest.json',T/'requirements.lock.txt']
 for directory in ['global_ending_speech_inventory_001','adventure_4star_speech_transcription_001','adventure_remaining_speech_transcription_002','global_5star_speech_transcription_001']:
  pins+=list((P/'work'/directory).glob('*'))
 pins=[p for p in pins if p.is_file()]
 save('source_identity.json',dict(iso=str(iso),iso_size=iso.stat().st_size,archive=inv,archive_sha256=sha(b),disc_directory_record_hex=dr.hex(),members=members,recorded_original_iso_sha256='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2',whole_iso_hash_not_recomputed=True));save('input_pins.json',{str(p):hp(p) for p in pins});save('decoder_versions.json',dict(pyav=av.__version__,ffmpeg_libraries=av.library_versions))
elif sys.argv[1]=='infer':
 import numpy as np
 from faster_whisper import WhisperModel
 assert importlib.metadata.version('faster-whisper')=='1.2.1' and sys.version_info[:2]==(3,12)
 manifest=json.loads((T/'medium_model_manifest.json').read_text());M=T/'models/medium.en'/manifest['revision']
 assert manifest['revision']=='a29b04bd15381511a9af671baec01072039215e3'
 assert next(x['sha256'] for x in manifest['files'] if x['file']=='model.bin')=='11b220779aea4c6f3ce9d2549c8a95ea869ed84066864b999531ef53e594fe5b'
 for x in manifest['files']:assert hp(M/x['file'])==x['sha256']
 save('model_pins.json',manifest);save('package_versions.json',{d.metadata['Name']:d.version for d in importlib.metadata.distributions()})
 assert not (O/'inference_started.json').exists(),'one-pass guard'
 save('inference_started.json',dict(pid=os.getpid(),time=time.time(),priority=k.GetPriorityClass(k.GetCurrentProcess()),environment={x:os.environ[x] for x in ['HF_HUB_OFFLINE','HF_HUB_DISABLE_TELEMETRY','DO_NOT_TRACK','OMP_NUM_THREADS','MKL_NUM_THREADS','TOKENIZERS_PARALLELISM']},script_sha256=hp(pathlib.Path(__file__))))
 start=time.time();cpu=time.process_time();model=WhisperModel(str(M),device='cpu',compute_type='int8',cpu_threads=2,num_workers=1,local_files_only=True);load=time.time()-start
 for member in json.loads((O/'source_identity.json').read_text(encoding='utf8'))['members']:
  suffix=member['suffix']
  assert k.GetPriorityClass(k.GetCurrentProcess())==0x4000
  wav=O/(suffix+'_16k_mono.wav')
  with wave.open(str(wav)) as w:audio=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768.0
  settings=dict(language='en',task='transcribe',beam_size=5,temperature=0.0,condition_on_previous_text=False,word_timestamps=True,vad_filter=False,initial_prompt=None)
  t=time.time();c=time.process_time();segments,info=model.transcribe(audio,**settings);rows=[]
  for s in segments:
   d=s._asdict();d['words']=[z._asdict() for z in s.words];rows.append(d)
  save(suffix+'_asr_raw.json',dict(status='machine_only_unreviewed',translation_eligible=False,settings=settings,model_revision=manifest['revision'],pcm_sha256=hp(wav),segments=rows,info=info._asdict() if hasattr(info,'_asdict') else dict(language=info.language,language_probability=info.language_probability,duration=info.duration,duration_after_vad=info.duration_after_vad),wall_seconds=time.time()-t,cpu_seconds=time.process_time()-c))
  print(suffix, 'persisted', flush=True)
 save('execution.json',dict(model_load_wall_seconds=load,total_wall_seconds=time.time()-start,cpu_seconds=time.process_time()-cpu,priority_verified=k.GetPriorityClass(k.GetCurrentProcess()),device='cpu',compute_type='int8',cpu_threads=2,num_workers=1,passes_per_member=1));print('DONE',flush=True)

