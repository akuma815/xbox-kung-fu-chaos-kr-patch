import pathlib,sys,json,hashlib,ctypes,struct
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_asf_compatibility_001'
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'));sys.path.insert(0,str(P/'work/video_subtitle_path_001'));from trace import b,off
import capstone
assert hashlib.sha256(b).hexdigest()=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
ranges=[('packet_header_parser',0x28e51b,0x28e90d),('payload_parser',0x28e228,0x28e51b),('video_packet_delivery',0x28a577,0x28a95d)]
out=[]
for name,a,z in ranges:
 raw=b[off(a):off(a)+z-a];ins=list(cs.disasm(raw,a));assert sum(i.size for i in ins)==len(raw)
 out.append(dict(name=name,start=hex(a),end=hex(z),sha256=hashlib.sha256(raw).hexdigest(),bytes=raw.hex(),instructions=[f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in ins]))
(O/'native_asf_ranges.json').write_text(json.dumps(out,indent=2))
r=json.loads((O/'asf_packet_audit.json').read_text());res={}
for name,v in r.items():
 pad=0;origin=None;affected=[]
 for pk in v['packets']:
  if (pk['flags']>>3)&3:pad=pk['padding'];origin=pk['packet']
  elif not pk['flags']&1 and pad:
   f=next(x for x in v['fragments'] if x['packet']==pk['packet'])
   affected.append(dict(packet=pk['packet'],stale_padding=pad,previous_padding_packet=origin,correct_fragment=f['size'],native_fragment=f['size']-pad,stream=f['stream'],object=f['object'],object_size=f['object_size'],fragment_offset=f['offset'],raw_pts=f['pts']))
 res[name]={'affected_single_payload_packets':affected,'count':len(affected)}
print(json.dumps(res,indent=2));(O/'stale_padding_model.json').write_text(json.dumps(res,indent=2))
api={}
try:
 dll=ctypes.WinDLL('wmvcore.dll')
 for n in ['WMCreateWriter','WMCreateProfileManager','WMCreateSyncReader','WMCreateWriterFileSink']:
  try:api[n]=bool(getattr(dll,n))
  except AttributeError:api[n]=False
except Exception as e:api['error']=repr(e)
(O/'microsoft_writer_availability.json').write_text(json.dumps(api,indent=2));print(api)
