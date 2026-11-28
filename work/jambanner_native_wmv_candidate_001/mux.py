import pathlib,sys,json,struct,ctypes
from fractions import Fraction
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/jambanner_native_wmv_candidate_001'
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'));import av
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
r=json.loads((O/'final_encoder_result.json').read_text());src=av.open(str(P/'work/remaining_banner_classification_001/jambanner/source.wmv'));template=av.open(str(P/'work/remaining_banner_classification_001/jambanner/source.wmv'))
out=av.open(str(O/'jambanner_mux_intermediate.wmv'),'w',format='asf',options={'packet_size':'20480'})
a=out.add_stream_from_template(src.streams.audio[0]);v=out.add_stream_from_template(template.streams.video[0]);v.codec_context.extradata=bytes.fromhex(r['private_data']);v.codec_context.bit_rate=1768448;v.time_base=Fraction(1,10000000)
out.metadata['title']='Unapproved development-only JAM Korean affiliation caption'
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
