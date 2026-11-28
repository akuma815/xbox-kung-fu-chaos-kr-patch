import pathlib,sys,json,struct,hashlib,ctypes,subprocess
from fractions import Fraction
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');B=P/'work/nc_intro_microsoft_wmv_candidate_001';O=P/'work/nc_intro_microsoft_tail_dummy_002';S=B/'nc_intro_microsoft_wmv8.wmv';T=O/'nc_intro_microsoft_wmv8_tail7.wmv';A=P/'work/nc_intro_subtitles_001/source_verified.wmv'
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'));import av,numpy as np
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
sha=lambda b:hashlib.sha256(b).hexdigest();hashfile=lambda p:sha(p.read_bytes());pins={str(p):hashfile(p) for p in [S,A,B/'final_encoder_result.json',B/'final_encoded_packets.bin',B/'render_plan.json',B/'rendered_i420.yuv',P/'workspace/text/translation/nc_intro_user_approval_001.json']}
r=json.loads((B/'final_encoder_result.json').read_text(encoding='utf-8'));plan=json.loads((B/'render_plan.json').read_text(encoding='utf-8'));idx=[round(x['time']*30000/1001/10000000) for x in r['packets']];assert len(idx)==555 and idx[:546]==list(range(546)) and idx[-1]==685 and max(idx)==685
# Recheck every omitted raw input against its latest emitted input, not merely an old report.
rawpath=B/'rendered_i420.yuv';rows=[];last=None;last_index=None
with rawpath.open('rb') as f:
 for i in range(693):
  data=f.read(353280);assert len(data)==353280
  if i in idx:last=data;last_index=i
  else:assert data==last
  if i>=685:assert data[:640*368]==bytes([16])*(640*368) and data[640*368:]==bytes([128])*(640*368//2)
  rows.append({'index':i,'latest_real_input':last_index,'real':i in idx,'raw_sha256':sha(data),'cue_ids':plan['frames'][i]['subtitle_ids']})
 assert not f.read(1)
# Entire skip picture derived from fields. P1,q3,row mode2,23 all-skip rows; remaining header options match six native capability bits.
bits='1'+format(3,'05b')+'10'+'1'*23+'10'+'0'+'1'+'0'+'1'+'0'+'0'+'0';dummy=int(bits,2).to_bytes(5,'big');assert dummy.hex()=='8effffff28'
assert not T.exists()
source=av.open(str(S));out=av.open(str(T),'w',format='asf',options={'packet_size':'20480'});streams={s.index:out.add_stream_from_template(s) for s in source.streams};v=streams[source.streams.video[0].index];assert v.codec_context.extradata.hex()=='eee8be00';v.codec_context.bit_rate=1768448
out.metadata.update(source.metadata);packets=[]
for pk in source.demux():
 if pk.size:typ=pk.stream.type;pk.stream=streams[pk.stream.index];packets.append((Fraction(pk.pts)*pk.time_base,0 if typ=='audio' else 1,pk))
for i in range(686,693):
 pk=av.Packet(dummy);pk.pts=pk.dts=round(Fraction(i*1001,30000)*1000);pk.duration=round(Fraction((i+1)*1001,30000)*1000)-pk.pts;pk.time_base=Fraction(1,1000);pk.is_keyframe=False;pk.stream=v;packets.append((pk.pts*pk.time_base,1,pk))
for _,_,pk in sorted(packets,key=lambda x:x[:2]):out.mux(pk)
out.close();source.close()

def inspect(p):
 c=av.open(str(p));ss=[{'index':s.index,'type':s.type,'codec':s.codec_context.name,'extradata':s.codec_context.extradata.hex(),'timebase':str(s.time_base)} for s in c.streams];pp=[]
 for pk in c.demux():
  if pk.size:pp.append({'stream':pk.stream.index,'type':pk.stream.type,'pts':pk.pts,'dts':pk.dts,'duration':pk.duration,'timebase':str(pk.time_base),'size':pk.size,'key':pk.is_keyframe,'sha256':sha(bytes(pk)),'hex':bytes(pk).hex() if pk.size<=5 else None})
 c.close();c=av.open(str(p))
 for s in c.streams:s.codec_context.thread_count=1
 ff=[]
 for f in c.decode():
  video=isinstance(f,av.VideoFrame);arr=f.to_ndarray(format='yuv420p') if video else f.to_ndarray();ff.append({'type':'video' if video else 'audio','pts':f.pts,'timebase':str(f.time_base),'shape':list(arr.shape),'dtype':str(arr.dtype),'sha256':sha(arr.tobytes())})
 c.close();return {'streams':ss,'packets':pp,'frames':ff}
base=inspect(S);new=inspect(T);orig=inspect(A);vp=lambda x:[p for p in x['packets'] if p['type']=='video'];ap=lambda x:[p for p in x['packets'] if p['type']=='audio'];af=lambda x:[p for p in x['frames'] if p['type']=='audio'];vf=lambda x:[p for p in x['frames'] if p['type']=='video']
assert len(vp(base))==555 and len(vp(new))==562 and len(vf(new))==555
assert vp(new)[:555]==vp(base);assert ap(new)==ap(base)==ap(orig);assert vf(new)==vf(base);assert af(new)==af(base)==af(orig);assert new['streams']==base['streams']
assert [p['pts'] for p in vp(new)[555:]]==[round(Fraction(i*1001,30000)*1000) for i in range(686,693)];assert all(p['hex']==dummy.hex() for p in vp(new)[555:]);assert vp(new)[-1]['pts']==23090
# Audio-clock end is established by original decoded stream evidence, not ASF nominal duration.
audioend=plan['source_audio_valid_end'];assert abs(audioend-23.079954648526076)<1e-9 and 23.09>audioend
F=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text(encoding='utf-8'))['ffmpeg'];cmd=[F,'-hide_banner','-nostdin','-threads','1','-xerror','-err_detect','explode','-i',str(T),'-map','0:a','-map','0:v','-threads','1','-f','null','-'];proc=subprocess.run(cmd,capture_output=True,creationflags=0x08000000|0x4000);(O/'strict_decode.log').write_bytes(proc.stderr);assert proc.returncode==0
assert all(hashfile(pathlib.Path(p))==h for p,h in pins.items())
res={'variant':str(T),'bytes':T.stat().st_size,'sha256':hashfile(T),'input_pins':pins,'video_packets':562,'real_video_packets_preserved':555,'decoded_video_pictures':555,'tail_dummy_count':7,'intermediate_sample_hold_positions':131,'last_real_input':685,'tail_inputs':list(range(686,693)),'last_video_packet_seconds':23.09,'source_audio_valid_end_seconds':audioend,'margin_seconds':23.09-audioend,'all_real_video_payloads_and_packet_times_unchanged':True,'all_video_pixels_and_decoded_times_unchanged':True,'all_original_audio_packets_pcm_times_unchanged':True,'all_omitted_raw_inputs_equal_latest_real':True,'all_tail_raw_inputs_exact_black':True,'no_real_predictive_frame_after_dummy_tail':True,'strict_decode_exit':proc.returncode,'stream_metadata':new['streams'],'packet_schedule':new['packets'],'decoded_frames':new['frames'],'input_sample_hold_schedule':rows,'scope':'Development candidate only; no Xbox playback, native sample-hold/EOF/audio-drain/skip/reentry verification'}
(O/'verification.json').write_text(json.dumps(res,indent=2,ensure_ascii=False),'utf-8');print(json.dumps({k:v for k,v in res.items() if k not in ['packet_schedule','decoded_frames','input_sample_hold_schedule','input_pins']},indent=2))

