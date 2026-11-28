import pathlib,sys,json,hashlib,ctypes
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_asf_compatibility_001';sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'));import av
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
files={'before':P/'work/nc_intro_microsoft_tail_dummy_002/nc_intro_microsoft_wmv8_tail7.wmv','after':O/'nc_intro_016_explicit_padding.wmv'};res={}
for name,p in files.items():
 rows={}
 for typ in ['video','audio']:
  c=av.open(str(p));s=next(s for s in c.streams if s.type==typ);s.codec_context.thread_count=1;rr=[]
  for f in c.decode(s):
   data=f.to_ndarray(format='yuv420p').tobytes() if typ=='video' else f.to_ndarray().tobytes()
   rr.append(dict(pts=f.pts,timebase=str(f.time_base),sha256=hashlib.sha256(data).hexdigest()))
  c.close();rows[typ]=rr
 res[name]=rows
assert res['before']==res['after']
(O/'decoded_frame_hashes.json').write_text(json.dumps(res,indent=2));print('EXACT video',len(res['before']['video']),'audio',len(res['before']['audio']))
