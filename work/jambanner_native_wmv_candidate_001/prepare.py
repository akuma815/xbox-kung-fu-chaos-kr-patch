import sys,pathlib,json,hashlib,ctypes
from fractions import Fraction
O=pathlib.Path(__file__).parent;P=O.parents[1];Q=P/'work/jambanner_caption_preview_002'
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av,numpy as np
from PIL import Image
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
S=P/'work/remaining_banner_classification_001/jambanner/source.wmv'
assert sha(S)=='4b76cfdbf9532ad10f112c8d4d708e05741c69135f29748c6a2e0f893bbad046'
pins={str(p):sha(p) for dn in ['jambanner_caption_preview_001','jambanner_caption_preview_002','nc_intro_microsoft_wmv_candidate_001','nc_intro_asf_compatibility_001','remaining_banner_classification_001','remaining_banner_followup_001'] for p in (P/'work'/dn).rglob('*') if p.is_file()}
for n,v in json.loads((Q/'artifact_hashes.json').read_text()).items():assert sha(Q/n)==v['sha256'],n
(O/'input_pins.json').write_text(json.dumps(pins,indent=2))
plan=json.loads((Q/'render_plan.json').read_text('utf8'));master=Q/'jambanner_korean_caption_review.mp4'
mask=np.array(Image.open(Q/'caption_mask.png'))
a=av.open(str(S));b=av.open(str(master));a.streams.video[0].codec_context.thread_count=2;b.streams.video[0].codec_context.thread_count=2
source=list(a.decode(video=0));proof=list(b.decode(video=0));a.close();b.close();assert len(source)==len(proof)==209
rows=[]
with (O/'rendered_i420.yuv').open('xb') as out:
 for i,(s,f,r) in enumerate(zip(source,proof,plan['frames'])):
  x=s.to_ndarray(format='rgb24');y=f.to_ndarray(format='rgb24')
  assert hashlib.sha256(y.tobytes()).hexdigest()==r['render_rgb_sha256']
  assert s.pts*s.time_base==f.pts*f.time_base==Fraction(str(r['seconds']))
  assert np.array_equal(x[mask==0],y[mask==0])
  if r['caption_opacity']==0:assert np.array_equal(x,y)
  raw=f.reformat(format='yuv420p').to_ndarray().tobytes();assert len(raw)==640*480*3//2;out.write(raw)
  rows.append(dict(index=i,ticks=int(s.pts*s.time_base*10000000),rgb_sha256=r['render_rgb_sha256'],i420_sha256=hashlib.sha256(raw).hexdigest()))
for i,r in enumerate(rows):r['duration_ticks']=(rows[i+1]['ticks']-r['ticks']) if i+1<len(rows) else 330000
assert rows[194]['ticks']-rows[193]['ticks']==6000000
c=av.open(str(S));streams=[dict(index=s.index,type=s.type,codec=s.codec_context.name,extra=s.codec_context.extradata.hex(),bitrate=s.codec_context.bit_rate) for s in c.streams];packets=[dict(stream=p.stream.index,pts=p.pts,timebase=str(p.time_base),duration=p.duration,size=p.size,sha256=hashlib.sha256(bytes(p)).hexdigest()) for p in c.demux() if p.size];c.close()
(O/'preflight.json').write_text(json.dumps(dict(status='DEVELOPMENT_ONLY_UNAPPROVED',wording=plan['wording'],geometry=[640,480],source_sha256=sha(S),master_sha256=sha(master),raw_sha256=sha(O/'rendered_i420.yuv'),frames=rows,source_streams=streams,source_packets=packets),ensure_ascii=False,indent=2),'utf8')
print(json.dumps(dict(streams=streams,frames=len(rows),objects=len(packets))))
