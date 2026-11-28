import pathlib,sys,json,struct,ctypes
from fractions import Fraction
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_microsoft_wmv_candidate_001'
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'));import av
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
r=json.loads((O/'final_encoder_result.json').read_text());src=av.open(str(P/'work/nc_intro_subtitles_001/source_verified.wmv'));template=av.open(str(P/'work/nc_intro_complete_wmv_diagnostic_002/nine_card_q2.wmv'))
out=av.open(str(O/'nc_intro_microsoft_wmv8.wmv'),'w',format='asf',options={'packet_size':'20480'})
a=out.add_stream_from_template(src.streams.audio[0]);v=out.add_stream_from_template(template.streams.video[0]);v.codec_context.extradata=bytes.fromhex(r['private_data']);v.codec_context.bit_rate=1768448;v.time_base=Fraction(1,10000000)
out.metadata['title']='Development-only Microsoft WMV8 nine-card diagnostic'
packets=[]
for pk in src.demux(audio=0):
 if pk.size:pk.stream=a;packets.append((Fraction(pk.pts)*pk.time_base,0,pk))
with (O/'final_encoded_packets.bin').open('rb') as f:
 for row in r['packets']:
  n=struct.unpack('<I',f.read(4))[0];pk=av.Packet(f.read(n));assert n==row['size'];pk.pts=pk.dts=row['time'];pk.duration=row['duration'];pk.time_base=Fraction(1,10000000);pk.is_keyframe=bool(row['status']&1);pk.stream=v;packets.append((Fraction(pk.pts)*pk.time_base,1,pk))
 assert not f.read(1)
for _,_,pk in sorted(packets,key=lambda x:x[:2]):out.mux(pk)
out.close();src.close();template.close()
print('Muxed genuine compressed video and original WMA packets')
