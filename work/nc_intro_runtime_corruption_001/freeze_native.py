import pathlib,sys,json,hashlib,struct
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_runtime_corruption_001';sys.path.insert(0,str(P/'work/video_subtitle_path_001'))
from trace import b,off
import capstone
assert hashlib.sha256(b).hexdigest()=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
ranges=[('native_video_type_data_parse',0x28cab5,0x28cb2f),('native_video_buffer_allocate',0x288d3f,0x288d65),('native_byte_supplier',0x286db7,0x286f4c),('native_video_metadata',0x286123,0x286293),('native_video_decoder_init',0x288cb2,0x288da1),('native_codec_ext_header_dispatch',0x28bb6f,0x28bbe3),('native_wmv2_ext_header',0x2902cf,0x290373),('native_codec_tag_selection',0x293bc2,0x293c41)]
cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);out=[]
for name,a,z in ranges:
 raw=b[off(a):off(a)+z-a];ins=list(cs.disasm(raw,a));assert sum(i.size for i in ins)==len(raw)
 out.append(dict(name=name,va=hex(a),end_va=hex(z),file_offset=off(a),sha256=hashlib.sha256(raw).hexdigest(),bytes=raw.hex(),instructions=[f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in ins]))
(O/'native_decoder_ranges.json').write_text(json.dumps(out,indent=2),'utf-8')
metrics=json.loads((O/'packet_metrics.json').read_text());heads=json.loads((O/'asf_headers.json').read_text());s=next(x for x in heads['source'] if 'video_fields' in x);c=next(x for x in heads['candidate'] if 'video_fields' in x);assert s['video_fields']==c['video_fields'];assert s['type_data'][:-8]==c['type_data'][:-8]
for k,d in metrics.items():
 v=d['video_packets'];print(k,'keyframes',sum(x['keyframe'] for x in v),'over40960',sum(x['bytes']>40960 for x in v),'over65535',sum(x['bytes']>65535 for x in v),'pre266max',max(x['bytes'] for x in v[:267]))

