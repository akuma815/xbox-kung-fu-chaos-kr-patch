import pathlib,sys,json,hashlib,struct,ctypes,subprocess,copy,re
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=P/'work/nc_intro_blacktail_independent_001'; B=P/'work/nc_intro_burnin_feasibility_001'; N=P/'work/nc_intro_blacktail_diagnostic_002'
sys.path.append(str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av,numpy as np
from PIL import Image,ImageDraw
from fontTools.ttLib import TTFont
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):return {'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())}
paths={'source':P/'work/nc_intro_subtitles_001/source_verified.wmv','baseline':B/'candidate_bitrate.wmv','control':B/'control_bitrate.wmv','candidate':N/'candidate_blacktail.wmv'}
pins={k:pin(p) for k,p in paths.items()}
assert pins['candidate']=={'bytes':4343245,'sha256':'5e7f3c46b2d615fecb1654f898bbfb7bc0fc810388616a2a715921baea8bc7ba'}
assert pin(N/'artifact_manifest.json')['sha256']=='9ab7cf44e6c28f581c919bd76ae3e32e32e268e3c40650ff69e64376491aa8d0'
assert pin(N/'REPORT.md')['sha256']=='77de0c5a0822d2acd85c2062e921a3f3ed632c672bdc4d8392a38d3c9a77bfb1'
def manifests():
 for folder in [B,N]:
  for n,v in json.loads((folder/'artifact_manifest.json').read_text()).items():
   actual=pin(folder/n);assert actual['sha256']==v['sha256'],n
manifests()
def inspect(path,label,save=False):
 r={'packets':{'audio':[],'video':[]},'frames':{'audio':[],'video':[]}}
 with av.open(str(path)) as c:
  r['container']={'duration':c.duration,'start_time':c.start_time,'metadata':c.metadata};r['streams']=[]
  for s in c.streams:
   s.codec_context.thread_count=2
   r['streams'].append({'type':s.type,'codec':s.codec_context.name,'tag':s.codec_context.codec_tag,'extradata':(s.codec_context.extradata or b'').hex(),'time_base':str(s.time_base),'duration':s.duration,'start_time':s.start_time,'metadata':s.metadata})
  for pkt in c.demux():
   if pkt.size:r['packets'][pkt.stream.type].append({'sha':sha(bytes(pkt)),'pts':pkt.pts,'dts':pkt.dts,'duration':pkt.duration,'time_base':str(pkt.time_base),'size':pkt.size})
 for typ in ['audio','video']:
  with av.open(str(path)) as c:
   getattr(c.streams,typ)[0].codec_context.thread_count=2
   for i,f in enumerate(c.decode(**{typ:0})):
    ar=f.to_ndarray() if typ=='audio' else f.to_ndarray(format='yuv420p')
    row={'pts':f.pts,'time_base':str(f.time_base),'seconds':float(f.pts*f.time_base) if f.pts is not None else None,'sha':sha(ar.tobytes())}
    if typ=='audio':row.update(samples=f.samples,rate=f.sample_rate,end=float(f.pts*f.time_base)+f.samples/f.sample_rate if f.pts is not None else None)
    else:
     row.update(width=f.width,height=f.height,black=bool(np.all(ar[:f.height]==16) and np.all(ar[f.height:]==128)))
     if save and i in [29,30,45,89,90,544,545,546,691,692]:Image.fromarray(f.to_ndarray(format='rgb24')).save(O/f'{label}_{i:03}.png')
    r['frames'][typ].append(row)
 return r
R={k:inspect(p,k,k in ['candidate','control']) for k,p in paths.items()}
audio_clock=re.findall(r'n:\d+ pts:(\d+) pts_time:.*?rate:(\d+) nb_samples:(\d+)',(O/'audio_clock.log').read_text())
assert audio_clock
last_pts,rate,ns=map(int,audio_clock[-1]);audio_end=(last_pts+ns)/rate
def validate(r):
 a=r['candidate'];b=r['baseline'];s=r['source']
 assert len(a['frames']['video'])==693,'picture count'
 assert len(a['packets']['video'])==693,'packet count'
 assert a['packets']['video'][:546]==b['packets']['video'],'video packet prefix'
 assert a['frames']['video'][:546]==b['frames']['video'],'video decoded prefix'
 assert a['packets']['audio']==s['packets']['audio'],'audio packets'
 assert a['frames']['audio']==s['frames']['audio'],'audio PCM/timestamps'
 assert [{k:x[k] for k in ['codec','tag','extradata','time_base']} for x in a['streams'] if x['type']=='audio']==[{k:x[k] for k in ['codec','tag','extradata','time_base']} for x in s['streams'] if x['type']=='audio'],'audio codec parameters'
 vf=a['frames']['video'];assert all(x['black'] for x in vf[546:]),'tail black'
 assert all(0.0329<=y['seconds']-x['seconds']<=0.0341 for x,y in zip(vf,vf[1:])),'presentation order/cadence'
 assert vf[-1]['seconds']>=audio_end,'audio coverage'
validate(R)
# Independent filesystem walk; read only directory bytes and scoped source media.
iso=next((P/'original').glob('*.iso')); entries=[]
with iso.open('rb') as f:
 f.seek(65536);h=f.read(2048);assert h[:20]==h[-20:]==b'MICROSOFT*XBOX*MEDIA'
 root=struct.unpack_from('<II',h,20);dirs=set()
 def walk(sec,size,parent):
  assert (sec,size) not in dirs;dirs.add((sec,size));f.seek(sec*2048);data=f.read(size);seen=set()
  def node(off):
   assert off not in seen and off+14<=size;seen.add(off)
   l,r,start,n,attr,nlen=struct.unpack_from('<HHIIBB',data,off);assert nlen and off+14+nlen<=size
   name=data[off+14:off+14+nlen].decode('ascii');path=parent+'/'+name if parent else name
   e={'path':path,'sector':start,'size':n,'entry_offset':sec*2048+off,'directory':bool(attr&16)};entries.append(e)
   if l:node(l*4)
   if r:node(r*4)
   if attr&16 and n:walk(start,n,path)
  if size:node(0)
 walk(*root,'')
 target=[e for e in entries if e['path'].lower()=='video/nc_intro_en.wmv'];assert len(target)==1;t=target[0];assert t['sector']*2048==3472615424 and t['size']==5448871
 f.seek(t['sector']*2048);assert f.read(t['size'])==paths['source'].read_bytes()
fs={'target':t,'length_field_offset':t['entry_offset']+8,'same_extent_entries':[e for e in entries if e['sector']==t['sector']],'overlap_entries':[e for e in entries if e!=t and e['size'] and e['sector']*2048<t['sector']*2048+t['size'] and e['sector']*2048+e['size']>t['sector']*2048],'total_entries':len(entries)}
assert not fs['overlap_entries']
# Negative witnesses exercise the exact validator on tampered independent observations.
witness=[]
for name,mutation in [('changed_audio_payload',lambda r:r['candidate']['packets']['audio'][0].update(sha='00'*32)),('changed_audio_pcm',lambda r:r['candidate']['frames']['audio'][-1].update(sha='00'*32)),('invalid_tail_presentation',lambda r:r['candidate']['frames']['video'][-1].update(seconds=18.2)),('nonblack_tail',lambda r:r['candidate']['frames']['video'][-1].update(black=False))]:
 q=copy.deepcopy(R);mutation(q)
 try:validate(q);raise RuntimeError('Missed negative '+name)
 except AssertionError as e:witness.append({'name':name,'rejection':str(e),'kind':'mutated observation, not physical media'})
for name,data in [('corrupt_header',b'\0'*1024+paths['candidate'].read_bytes()[1024:]),('truncated',paths['candidate'].read_bytes()[:len(paths['candidate'].read_bytes())//2])]:
 p=O/(name+'.wmv');p.write_bytes(data)
 try:
  q=copy.deepcopy(R);q['candidate']=inspect(p,name);validate(q);raise RuntimeError('Missed corrupt media')
 except (AssertionError,av.error.FFmpegError) as e:witness.append({'name':name,'rejection':str(e),'kind':'physical media','pin':pin(p)})
# Font map and actual overlay bounds, with no missing-character fallback.
design=json.loads((B/'caption_design.json').read_text(encoding='utf8'));font=pathlib.Path(design['font']);cmap=TTFont(font).getBestCmap();assert design['text']=='라이트!' and all(ord(c) in cmap for c in design['text']);assert sha(font.read_bytes())==design['font_sha256'];bounds=Image.open(B/'diagnostic_overlay.png').getbbox();assert list(bounds)==design['rgba_bounds']
# ASF object parsing independent of producer code.
def asf(p):
 data=p.read_bytes();out=[];off=30
 for _ in range(struct.unpack_from('<I',data,24)[0]):
  guid=data[off:off+16].hex();size=struct.unpack_from('<Q',data,off+16)[0];assert size>=24
  x={'guid':guid,'size':size,'sha':sha(data[off:off+size])}
  if guid=='a1dcab8c47a9cf118ee400c00c205365':
   x.update(dict(zip(['file_size','creation','packets','play_duration','send_duration','preroll'],struct.unpack_from('<6Q',data,off+40))))
   x.update(dict(zip(['flags','min_packet','max_packet','max_bitrate'],struct.unpack_from('<4I',data,off+88))))
  out.append(x);off+=size
 return out
metadata={k:asf(p) for k,p in paths.items()}
# Seek is an offline demux/decode observation only, not Xbox skip behavior.
seeks=[]
for seconds in [1,3,18.2,22.9,23.08]:
 with av.open(str(paths['candidate'])) as c:
  s=c.streams.video[0];s.codec_context.thread_count=2;c.seek(int(seconds/s.time_base),stream=s,backward=True)
  frames=list(c.decode(video=0));seeks.append({'requested':seconds,'first':float(frames[0].pts*frames[0].time_base) if frames else None,'last':float(frames[-1].pts*frames[-1].time_base) if frames else None,'count':len(frames)})
# Strict FFmpeg decode, hidden low priority, no UI.
F=json.loads((N/'encode_plan.json').read_text())['command'][0]
cmd=[F,'-hide_banner','-nostdin','-v','warning','-xerror','-err_detect','explode','-threads','2','-i',str(paths['candidate']),'-map','0:a:0','-map','0:v:0','-f','null','-']
p=subprocess.run(cmd,capture_output=True,creationflags=0x08000000|0x4000);(O/'strict_decode.log').write_bytes(p.stderr);assert p.returncode==0
manifests();assert pins=={k:pin(p) for k,p in paths.items()}
result={'result':'PASS bounded independent static diagnostic only','pins':pins,'filesystem':fs,'media':R,'asf':metadata,'negative_witnesses':witness,'seek_observations':seeks,'font':design,'ffmpeg_command':cmd,'ffmpeg_exit':p.returncode,'audio_endpoint_sample_clock':audio_end}
(O/'evidence.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'result':result['result'],'filesystem':fs,'witnesses':witness,'seeks':seeks},indent=2))






