import os
os.environ['OMP_NUM_THREADS']='2'
from pathlib import Path
import sys,json,hashlib,struct,ctypes,subprocess
from fractions import Fraction
O=Path(__file__).parent; P=O.parents[1]; C=P/'work/jambanner_native_wmv_candidate_001'
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
H=lambda b:hashlib.sha256(b).hexdigest()
S=P/'work/remaining_banner_classification_001/jambanner/source.wmv'; T=C/'jambanner_all_positions_explicit_padding.wmv'
M=P/'work/jambanner_caption_preview_002/jambanner_korean_caption_review.mp4'
paths=[S,T,M,C/'corrected_encoded_packets.bin',C/'corrected_encoder_result.json',C/'corrected_limited_i420.yuv']+list(C.glob('*.json'))+list(C.glob('*.py'))+list(C.glob('*.wmv'))
paths=list(dict.fromkeys(paths));before={str(p):H(p.read_bytes()) for p in paths}
(O/'hashes_before.json').write_text(json.dumps(before,indent=2))
assert before[str(S)]=='4b76cfdbf9532ad10f112c8d4d708e05741c69135f29748c6a2e0f893bbad046'
assert before[str(T)]=='245056af1178b703d84202bf885f7e1f295ee18792ea2b21652952397f119217'
# Independently parse ASF from bytes. No producer parser imports or packet reports.
def parse(path):
 b=path.read_bytes();u=lambda p,n:int.from_bytes(b[p:p+n],'little');hs=u(16,8);p=30;video=[]
 while p<hs:
  n=u(p+16,8);g=b[p:p+16].hex();assert n>=24 and p+n<=hs
  if g=='a1dcab8c47a9cf118ee400c00c205365':
   assert u(p+40,8)==len(b); cnt=u(p+56,8);preroll=u(p+80,8);sz=u(p+92,4);assert sz==u(p+96,4)
  if g=='9107dcb7b7a9cf118ee600c00c205365' and b[p+24:p+40].hex()=='c0ef19bc4d5bcf11a8fd00805f5c442b':
   td=b[p+78:p+78+u(p+64,4)];bm=td[11:];video.append(dict(width=int.from_bytes(td[:4],'little'),height=int.from_bytes(td[4:8],'little'),bitmap=struct.unpack_from('<iiHH4sI',bm,4)[:-2]+(bm[16:20].decode(),int.from_bytes(bm[20:24],'little')),private=bm[40:].hex()))
  p+=n
 assert p==hs and u(hs+40,8)==cnt and u(hs+16,8)==50+cnt*sz
 active={};objects=[];packets=[]
 for k in range(cnt):
  d=b[hs+50+k*sz:hs+50+(k+1)*sz];q=0
  if d[0]&128:q=1+(d[0]&15)
  flags,prop=d[q:q+2];q+=2
  def take(n):
   nonlocal q
   assert q+n<=len(d);v=int.from_bytes(d[q:q+n],'little');q+=n;return v
  def field(t):return take([0,1,2,4][t])
  plen=field((flags>>5)&3) or sz;field((flags>>1)&3);pt=(flags>>3)&3;pad=field(pt);send=take(4);dur=take(2)
  multi=bool(flags&1);v=take(1) if multi else 1;num=v&63;lt=v>>6;fr=[]
  for j in range(num):
   stream=field(prop>>6);obj=field(prop>>4&3);off=field(prop>>2&3);rl=field(prop&3)
   if rl==1:
    delta=take(1);size=field(lt) if multi else plen-pad-q;end=q+size;pts=off
    while q<end:
     ln=take(1);blob=d[q:q+ln];q+=ln;assert q<=end;objects.append(dict(stream=stream&127,object=obj,pts=pts,sha=H(blob),size=ln,span=[k,1],key=bool(stream&128)));pts+=delta;obj+=1
    continue
   assert rl==8
   total=take(4);pts=take(4);size=field(lt) if multi else plen-pad-q
   assert q+size<=plen-pad;blob=d[q:q+size];q+=size;st=stream&127;key=(st,obj,pts)
   if off==0:assert key not in active;active[key]=[bytearray(),[],total,bool(stream&128)]
   a=active[key];assert off==len(a[0]) and total==a[2];a[0].extend(blob);a[1].append(k);assert len(a[0])<=total
   fr.append([st,obj,pts,off,size,total])
   if len(a[0])==total:
    objects.append(dict(stream=st,object=obj,pts=pts,sha=H(a[0]),size=total,span=[min(a[1]),max(a[1])-min(a[1])+1],key=a[3]));del active[key]
  assert q+pad==plen==sz;packets.append(dict(padding_type=pt,padding=pad,send=send,duration=dur,fragments=fr))
 assert not active
 p=hs+50+cnt*sz;indexes=[]
 while p<len(b):
  n=u(p+16,8);assert n>=24 and p+n<=len(b)
  if b[p:p+16].hex()=='90080033b1e5cf1189f400a0c90349cb':
   entries=u(p+52,4);assert n==56+6*entries
   for i in range(entries):
    start=u(p+56+6*i,4);span=u(p+60+6*i,2);assert start+span<=cnt
    keys=[o for o in objects if o['stream']==2 and o['key'] and o['span']==[start,span]];assert keys
    indexes.append([start,span])
  p+=n
 assert p==len(b)
 return dict(packet_count=cnt,packet_size=sz,preroll=preroll,packets=packets,objects=objects,indexes=indexes,video=video,eof=p)
r={label:parse(path) for label,path in [('source',S),('candidate',T)]}
assert r['candidate']['packet_count']==58 and all(p['padding_type']==2 for p in r['candidate']['packets'])
assert r['candidate']['video'][0]==dict(width=640,height=480,bitmap=(640,480,1,24,'WMV2',921600),private='f6e8ae00')
(O/'asf_independent.json').write_text(json.dumps(r,indent=2))
def inspect(path):
 c=av.open(str(path));[setattr(s.codec_context,'thread_count',2) for s in c.streams];pk=[];vid=[];zeros=[];audio=[];extras=[s.codec_context.extradata.hex() for s in c.streams]
 for p in c.demux():
  if p.size:pk.append(dict(stream=p.stream.index+1,sha=H(bytes(p)),pts=str(p.pts*p.time_base),dts=str(p.dts*p.time_base),duration=str(p.duration*p.time_base),size=p.size,first=bytes(p)[0]))
  fs=p.decode()
  if p.size and p.stream.type=='video' and not fs:zeros.append(str(p.pts*p.time_base))
  for f in fs:
   if p.stream.type=='video':vid.append(dict(pts=str(f.pts*f.time_base),sha=H(f.to_ndarray(format='yuv420p').tobytes()),corner=f.to_ndarray(format='rgb24')[0,0].tolist(),width=f.width,height=f.height))
   else:audio.append(dict(pts=str(f.pts*f.time_base) if f.pts is not None else None,samples=f.samples,sha=H(f.to_ndarray().tobytes())))
 c.close();return dict(packets=pk,video=vid,zeros=zeros,audio=audio,extras=extras)
s=inspect(S);t=inspect(T)
for name,data in [('source',s),('candidate',t)]:
 for st in [1,2]:assert [(x['sha'],x['size']) for x in r[name]['objects'] if x['stream']==st]==[(x['sha'],x['size']) for x in data['packets'] if x['stream']==st]
sv=[x for x in s['packets'] if x['stream']==2];tv=[x for x in t['packets'] if x['stream']==2]
assert len(sv)==len(tv)==232 and [(x['pts'],x['duration']) for x in sv]==[(x['pts'],x['duration']) for x in tv]
assert s['zeros']==t['zeros'] and len(t['zeros'])==23
assert len(s['video'])==len(t['video'])==209 and [x['pts'] for x in s['video']]==[x['pts'] for x in t['video']]
assert [x for x in s['packets'] if x['stream']==1]==[x for x in t['packets'] if x['stream']==1]
assert s['audio']==t['audio'] and sum(x['samples'] for x in t['audio'])==342016 and s['extras'][0]==t['extras'][0]
enc=json.loads((C/'corrected_encoder_result.json').read_text());b=(C/'corrected_encoded_packets.bin').read_bytes();pos=0;ep=[]
for e in enc['packets']:
 n=struct.unpack_from('<I',b,pos)[0];pos+=4;blob=b[pos:pos+n];pos+=n;assert n==e['size'];ep.append(dict(sha=H(blob),pts=str(Fraction(e['time'],10000000)),first=blob[0]))
assert pos==len(b)
real=[p for p in tv if p['pts'] not in t['zeros']];assert len(real)==209 and [(p['sha'],p['pts']) for p in real]==[(p['sha'],p['pts']) for p in ep]
assert all(p['first']>>7==0 for p in real[194:209])
assert t['video'][193]['pts']=='6433/1000' and t['video'][194]['pts']=='7033/1000'
assert [t['video'][i]['corner'] for i in [194,207,208]]==[[237]*3,[17]*3,[0]*3]
# Compare software decode with actual corrected encoder payloads only, no repeat insertion.
d=av.CodecContext.create('wmv2','r');d.width=640;d.height=480;d.thread_count=2;d.extradata=bytes.fromhex(enc['private_data']);pos=0;decoded=[]
for e in enc['packets']:
 n=struct.unpack_from('<I',b,pos)[0];pos+=4;p=av.Packet(b[pos:pos+n]);pos+=n;p.pts=e['time'];p.dts=e['time'];p.time_base=Fraction(1,10000000)
 decoded.extend([(str(f.pts*f.time_base),H(f.to_ndarray(format='yuv420p').tobytes())) for f in d.decode(p)])
assert not d.decode(None) and decoded==[(x['pts'],x['sha']) for x in t['video']]
# Independently regenerate only color conversion in memory; never re-encode.
c=av.open(str(M));c.streams.video[0].codec_context.thread_count=2;raw=(C/'corrected_limited_i420.yuv').open('rb');ranges=[]
for i,f in enumerate(c.decode(video=0)):
 clean=av.VideoFrame.from_ndarray(f.to_ndarray(format='rgb24'),format='rgb24');y=clean.reformat(format='yuv420p',dst_colorspace='ITU601',dst_color_range=1).to_ndarray();assert raw.read(460800)==y.tobytes();ranges.append([int(y[:480].min()),int(y[:480].max())])
assert i==208 and not raw.read(1) and ranges[0][1]==235 and ranges[-1]==[16,16];raw.close();c.close()
ff=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg'];cmd=[ff,'-hide_banner','-nostdin','-threads','2','-xerror','-err_detect','explode','-i',str(T),'-map','0:a','-map','0:v','-threads','2','-f','null','-'];proc=subprocess.run(cmd,capture_output=True,creationflags=0x08004000);(O/'strict_decode.log').write_bytes(proc.stderr);assert proc.returncode==0
for f in ['final_disposition.json','final_audit.json','final_verification.json','final_artifact_manifest.json']:json.loads((C/f).read_text())
manifest=json.loads((C/'final_artifact_manifest.json').read_text());assert all(H((C/n).read_bytes())==v['sha256'] for n,v in manifest.items())
after={str(p):H(p.read_bytes()) for p in paths};assert before==after;(O/'hashes_after.json').write_text(json.dumps(after,indent=2))
result=dict(status='INDEPENDENT_OFFLINE_PASS_NATIVE_NOT_RUN',sha256=H(T.read_bytes()),bytes=T.stat().st_size,video_objects=232,decoded_pictures=209,no_picture_positions=t['zeros'],audio_objects=22,audio_samples=342016,all_object_times_exact=True,compressed_WMA_and_PCM_exact=True,encoder_payloads_exact=True,source_fragment_coverage_and_demux_exact=True,limited_range_input_all209_exact=True,fade=[t['video'][i] for i in range(194,209)],post_hold_all15_actual_payload_type_bits_I=True,without_repeats_decode_hashes_identical=True,ASF_packet_count=58,explicit_padding_all=True,EOF_structural=True,index_spans_complete=True,strict_decode_pass=True,hashes_unchanged=True,limits=['Wording/layout unapproved','Not game selected or release eligible','Actual game native hold/fade/audio-drain/natural transition and skip/re-entry not run','I-picture rounding reset bounds only identified state hazard, not all native state'])
(O/'result.json').write_text(json.dumps(result,indent=2));(O/'media_details.json').write_text(json.dumps(dict(source=s,candidate=t,conversion_ranges=ranges),indent=2));print(json.dumps(result,indent=2))

