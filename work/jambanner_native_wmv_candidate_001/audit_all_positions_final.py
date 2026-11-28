import pathlib,sys,json,hashlib,struct,subprocess,ctypes
from fractions import Fraction
O=pathlib.Path(__file__).parent;P=O.parents[1];sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'));import av
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
sha=lambda b:hashlib.sha256(b).hexdigest();T=O/'jambanner_all_positions_explicit_padding.wmv'
r=json.loads((O/'corrected_encoder_result.json').read_text());schedule=json.loads((O/'preflight.json').read_text('utf8'))['frames'];assert len(r['packets'])==209 and [(x['time'],x['duration']) for x in r['packets']]==[(x['ticks'],x['duration_ticks']) for x in schedule]
expected=[]
with (O/'corrected_encoded_packets.bin').open('rb') as f:
 for x in r['packets']:
  n=struct.unpack('<I',f.read(4))[0];data=f.read(n);assert n==x['size'];expected.append(dict(pts=Fraction(x['time'],10000000),sha256=sha(data),size=n,key=bool(x['status']&1)))
 assert not f.read(1)
tail=json.loads((O/'synthetic_tail_test.json').read_text());positions=json.loads((O/'corrected_input_and_tail_analysis.json').read_text())['no_picture_objects'];tail['terminal_pts_ms']=[x['pts_ms'] for x in positions];tailbytes=bytes.fromhex(tail['synthetic_tail_hex'])
expected += [dict(pts=Fraction(t,1000),sha256=sha(tailbytes),size=6,key=False) for t in tail['terminal_pts_ms']]
expected.sort(key=lambda x:x['pts'])
c=av.open(str(T));got=[dict(pts=p.pts*p.time_base,sha256=sha(bytes(p)),size=p.size,key=p.is_keyframe) for p in c.demux(video=0) if p.size];c.close();assert expected==got
c=av.open(str(T));pictures=[];zeros=[]
for p in c.demux(video=0):
 if p.size:
  fs=p.decode();pictures.extend(fs)
  if not fs:zeros.append(int(p.pts*p.time_base*1000))
c.close();assert len(pictures)==209 and zeros==tail['terminal_pts_ms'];corners={}
for i in [0,135,194,207,208]:corners[str(i)]=pictures[i].to_ndarray(format='rgb24')[0,0].tolist()
assert max(corners['194'])-min(corners['194'])<=2 and all(234<=x<=240 for x in corners['194']);assert all(14<=x<=20 for x in corners['207']);assert all(x<=2 for x in corners['208'])
c=av.open(str(P/'work/remaining_banner_classification_001/jambanner/source.wmv'));original_times=[(p.pts*p.time_base,p.duration*p.time_base) for p in c.demux(video=0) if p.size];c.close();c=av.open(str(T));final_times=[(p.pts*p.time_base,p.duration*p.time_base) for p in c.demux(video=0) if p.size];c.close();assert original_times==final_times and len(final_times)==232
# Independent source-packet contributor envelope check after final repack.
a=json.loads((O/'all_positions_independent_packet_parse.json').read_text());base=a['intermediate']['packets'];new=a['candidate']['packets'];intervals=[]
for pk in base:
 for f in pk['payloads']:intervals.append((pk,f))
for pk in new:
 contributor=set()
 for f in pk['payloads']:
  for old,g in intervals:
   if (f['stream'],f['object'],f['pts'])==(g['stream'],g['object'],g['pts']) and g['offset']<f['offset']+f['length'] and f['offset']<g['offset']+g['length']:contributor.add(old['packet'])
 assert contributor;start=min(base[i]['send'] for i in contributor);end=max(base[i]['send']+base[i]['duration'] for i in contributor);assert pk['send']==start and pk['duration']==end-start
# ASF stream type-data has matching geometry and a real uncompressed buffer capacity.
b=T.read_bytes();hs=struct.unpack_from('<Q',b,16)[0];p=30;video=[]
while p<hs:
 n=struct.unpack_from('<Q',b,p+16)[0]
 if b[p:p+16].hex()=='9107dcb7b7a9cf118ee600c00c205365':
  type_len=struct.unpack_from('<I',b,p+64)[0];td=b[p+78:p+78+type_len]
  if b[p+24:p+40].hex()=='c0ef19bc4d5bcf11a8fd00805f5c442b':
   width,height=struct.unpack_from('<II',td,0);bitmap=td[11:];bw,bh=struct.unpack_from('<ii',bitmap,4);bits=struct.unpack_from('<H',bitmap,14)[0];buf=struct.unpack_from('<I',bitmap,20)[0];assert (width,height,bw,bh,bits,buf)==(640,480,640,480,24,921600);assert bitmap[16:20]==b'WMV2' and bitmap[40:].hex()==r['private_data'];video.append(dict(width=width,height=height,bits=bits,biSizeImage=buf,private=bitmap[40:].hex()))
 p+=n
assert len(video)==1
F=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg'];cmd=[F,'-hide_banner','-nostdin','-threads','2','-xerror','-err_detect','explode','-i',str(T),'-map','0:a','-map','0:v','-threads','2','-f','null','-'];proc=subprocess.run(cmd,capture_output=True,creationflags=0x08004000);(O/'final_strict_explode.log').write_bytes(proc.stderr);assert proc.returncode==0
frozen=json.loads((O/'artifact_manifest.json').read_text());assert all(sha((O/n).read_bytes())==v['sha256'] for n,v in frozen.items())
result=dict(status='OFFLINE_VERIFIED_DEVELOPMENT_CANDIDATE_NATIVE_NOT_RUN',sha256=sha(b),bytes=len(b),all209_producer_packets_exact=True,picture_timestamps_exact=True,all23_no_picture_packets_exact=True,no_picture_pts_ms=zeros,all232_video_object_pts_and_durations_match_original=True,decoded_pictures=209,fade_corner_rgb=corners,video_header=video,packet_timing_envelopes_verified=True,strict_explode_pass=True,rejected_evidence_manifest_still_exact=True,intermediate_hold='All17 original no-picture slots restored; subsequent15 real payloads are I-pictures, resetting the identified native rounding state',remaining_native_test='Exact640x480 artifact: uninterrupted6.433–7.033hold, caption clearance7.033, fade-to-black7.500, terminal/audio-drain/natural transition; then skip/re-entry separately.',wording_layout='UNAPPROVED_NOT_GAME_SELECTED')
(O/'final_audit.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))

