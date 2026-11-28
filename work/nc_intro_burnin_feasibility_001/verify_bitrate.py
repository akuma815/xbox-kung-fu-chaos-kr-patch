import pathlib,sys,json,hashlib,struct,math
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_burnin_feasibility_001';sys.path.append(str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av,numpy as np
from PIL import Image,ImageDraw
FPROP=bytes.fromhex('a1dcab8c47a9cf118ee400c00c205365')
def header(path):
 b=path.read_bytes();i=b.find(FPROP);assert i>=0;v=struct.unpack_from('<6Q4I',b,i+40)
 return dict(zip(['file_size','creation_date','data_packets','play_duration_100ns','send_duration_100ns','preroll_ms','flags','min_packet_size','max_packet_size','max_bitrate'],v))
def inspect(path,name):
 c=av.open(str(path));r={'file':str(path),'size':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'asf_file_properties':header(path),'container_duration_us':c.duration,'start_time_us':c.start_time,'metadata':dict(c.metadata),'streams':[],'packets':{'audio':[],'video':[]}}
 for s in c.streams:
  cc=s.codec_context;d={'type':s.type,'codec':cc.name,'codec_tag':cc.codec_tag,'bit_rate':cc.bit_rate,'time_base':str(s.time_base),'start_time':s.start_time,'duration':s.duration,'extradata_hex':(cc.extradata or b'').hex(),'metadata':dict(s.metadata)}
  if s.type=='video':d.update(width=cc.width,height=cc.height,format=cc.format.name,sample_aspect_ratio=str(cc.sample_aspect_ratio),average_rate=str(s.average_rate),base_rate=str(s.base_rate),color_range=cc.color_range,colorspace=cc.colorspace,color_primaries=cc.color_primaries,color_trc=cc.color_trc)
  else:d.update(sample_rate=cc.sample_rate,channels=cc.channels,format=cc.format.name)
  r['streams'].append(d)
 for p in c.demux():
  if p.size:r['packets'][p.stream.type].append({'pts':p.pts,'dts':p.dts,'duration':p.duration,'time_base':str(p.time_base),'size':p.size,'sha256':hashlib.sha256(bytes(p)).hexdigest()})
 c.close();c=av.open(str(path));s=c.streams.audio[0];s.codec_context.thread_count=2;h=hashlib.sha256();samples=0;frames=[]
 for f in c.decode(s):h.update(f.to_ndarray().tobytes());samples+=f.samples;frames.append({'pts':f.pts,'time_base':str(f.time_base),'samples':f.samples})
 c.close();r['audio_decoded']={'pcm_planar_float_sha256':h.hexdigest(),'samples_per_channel':samples,'frames':frames};return r
paths={'source':P/'work/nc_intro_subtitles_001/source_verified.wmv','control':O/'control_bitrate.wmv','candidate':O/'candidate_bitrate.wmv'};out={n:inspect(p,n) for n,p in paths.items()}
cs={n:av.open(str(p)) for n,p in paths.items()}
for c in cs.values():c.streams.video[0].codec_context.thread_count=2
its={n:iter(c.decode(video=0)) for n,c in cs.items()};metrics={n:[] for n in ['control','candidate']};vframes={n:[] for n in paths};shots=[];last=None
for idx,sf in enumerate(its['source']):
 sa=sf.to_ndarray(format='yuv420p');row={};t=float(sf.pts*sf.time_base)
 for n,it in its.items():
  f=sf if n=='source' else next(it);arr=f.to_ndarray(format='yuv420p');ft=float(f.pts*f.time_base);vframes[n].append({'pts':f.pts,'time_base':str(f.time_base),'seconds':ft,'mean_y':float(arr[:368].mean()),'std_y':float(arr[:368].std())})
  if n!='source':
   mse=float(np.mean((arr.astype(np.float64)-sa)**2));metrics[n].append({'index':idx,'source_pts':t,'output_pts':ft,'mse_yuv':mse,'psnr_yuv_db':10*math.log10(255**2/mse) if mse else None})
  if idx in [29,30,45,89,90,300,545]:
   img=f.to_image();fn=f'{n}_bitrate_frame_{idx:03d}_{ft:.3f}s.png';img.save(O/fn);row[n]=fn
 if row:shots.append(row)
 last=idx
for n,it in its.items():
 if n!='source':assert next(it,None) is None
for c in cs.values():c.close()
for n in paths:out[n]['video_decoded_frames']=vframes[n]
comparison={}
a=out['source']
for n in ['control','candidate']:
 b=out[n];pa=a['packets']['audio'];pb=b['packets']['audio'];m=metrics[n];comparison[n]={'audio_packet_payloads_identical':[p['sha256'] for p in pa]==[p['sha256'] for p in pb],'audio_packet_timing_identical':pa==pb,'decoded_audio_identical':a['audio_decoded']==b['audio_decoded'],'audio_pcm_identical':a['audio_decoded']['pcm_planar_float_sha256']==b['audio_decoded']['pcm_planar_float_sha256'],'mean_mse_yuv':sum(x['mse_yuv'] for x in m)/len(m),'aggregate_psnr_yuv_db':10*math.log10(255**2/(sum(x['mse_yuv'] for x in m)/len(m))),'max_frame_pts_difference_seconds':max(abs(x['source_pts']-x['output_pts']) for x in m),'video_frame_count':len(m),'fits_original_member_byte_length':b['size']<=a['size'],'fits_original_sector_allocation':math.ceil(b['size']/2048)<=math.ceil(a['size']/2048),'sector_count':math.ceil(b['size']/2048)}
 assert comparison[n]['audio_packet_payloads_identical'] and comparison[n]['audio_pcm_identical']
(O/'verification_bitrate.json').write_text(json.dumps({'files':out,'comparison':comparison,'quality_per_frame':metrics,'captures':shots},indent=2));print(json.dumps(comparison,indent=2));print('source header',a['asf_file_properties']);print('source streams',a['streams']);print('candidate header',out['candidate']['asf_file_properties']);print('candidate streams',out['candidate']['streams'])

