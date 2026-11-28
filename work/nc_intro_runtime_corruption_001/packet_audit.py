import pathlib,json,sys,hashlib,struct,statistics
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_runtime_corruption_001'
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av
paths={'source':P/'work/nc_intro_subtitles_001/source_verified.wmv','candidate':P/'work/nc_intro_complete_wmv_diagnostic_002/nine_card_q2.wmv'}
r={}
for k,p in paths.items():
 c=av.open(str(p));streams=[];packets=[]
 for s in c.streams:
  cc=s.codec_context;streams.append(dict(index=s.index,type=s.type,codec=cc.name,bitrate=cc.bit_rate,extradata=cc.extradata.hex(),width=getattr(cc,'width',None),height=getattr(cc,'height',None),format=cc.format.name,timebase=str(s.time_base)))
 for pk in c.demux():
  if pk.size:packets.append(dict(stream=pk.stream.index,type=pk.stream.type,pts=float(pk.pts*pk.time_base) if pk.pts is not None else None,bytes=pk.size,keyframe=pk.is_keyframe,head=bytes(pk)[:12].hex()))
 v=[x for x in packets if x['type']=='video'];a=[x for x in packets if x['type']=='audio'];dur=max(x['pts'] or 0 for x in v)
 peaks={}
 for window in [.1,.5,1,3]:peaks[str(window)]=max(sum(x['bytes'] for x in v if t['pts']<=x['pts']<t['pts']+window)*8/window for t in v)
 r[k]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'streams':streams,'packet_count':len(packets),'video_count':len(v),'audio_count':len(a),'video_bytes':sum(x['bytes'] for x in v),'max_video_packet':max(x['bytes'] for x in v),'first_packets':packets[:8],'peak_video_bits_per_second':peaks,'max_packet_record':max(v,key=lambda x:x['bytes']),'video_packets':v}
(O/'packet_metrics.json').write_text(json.dumps(r,indent=2),'utf-8')
for k,v in r.items():print(k,json.dumps({x:y for x,y in v.items() if x!='video_packets'},indent=2))
