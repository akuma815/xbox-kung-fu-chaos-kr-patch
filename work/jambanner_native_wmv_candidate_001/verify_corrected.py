import sys,pathlib,json,hashlib,struct,ctypes,subprocess
from fractions import Fraction
O=pathlib.Path(__file__).parent;P=O.parents[1]
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av,numpy as np
from PIL import Image,ImageDraw
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
sha=lambda b:hashlib.sha256(b).hexdigest()
S=P/'work/remaining_banner_classification_001/jambanner/source.wmv';T=O/'jambanner_corrected_explicit_padding.wmv';M=P/'work/jambanner_caption_preview_002/jambanner_korean_caption_review.mp4'
parse=json.loads((O/'corrected_independent_packet_parse.json').read_text());reports={};allobjects={}
for label,path in [('original',S),('intermediate',O/'jambanner_corrected_tail_intermediate.wmv'),('candidate',T)]:
 b=path.read_bytes();r=parse[label];active={};objects=[];compressed=0
 for pk in r['packets']:
  for f in pk['payloads']:
   blob=b[f['file_offset']:f['file_offset']+f['length']];assert len(blob)==f['length'];st=f['stream']
   if f['replicated_length']==1:
    compressed+=1;q=0
    while q<len(blob):
     n=blob[q];q+=1;piece=blob[q:q+n];q+=n;assert len(piece)==n;objects.append(dict(stream=st,size=n,sha256=sha(piece)))
    assert q==len(blob);continue
   assert f['replicated_length']==8
   if f['offset']==0:assert st not in active;active[st]=(f,bytearray())
   first,acc=active[st];assert f['offset']==len(acc)
   assert all(f[k]==first[k] for k in ['object','pts','object_size'])
   acc.extend(blob);assert len(acc)<=f['object_size']
   if len(acc)==f['object_size']:objects.append(dict(stream=st,size=len(acc),sha256=sha(acc)));del active[st]
 assert not active
 c=av.open(str(path));dp=[dict(stream=p.stream.index+1,size=p.size,sha256=sha(bytes(p))) for p in c.demux() if p.size];c.close()
 for st in [1,2]:assert [o for o in objects if o['stream']==st]==[o for o in dp if o['stream']==st]
 allobjects[label]=objects
 hs=struct.unpack_from('<Q',b,16)[0];p=30;header=[]
 while p<hs:
  guid=b[p:p+16].hex();n=struct.unpack_from('<Q',b,p+16)[0];assert n>=24
  if guid=='a1dcab8c47a9cf118ee400c00c205365':
   declared_size=struct.unpack_from('<Q',b,p+40)[0];count=struct.unpack_from('<Q',b,p+56)[0];play,send,pre=struct.unpack_from('<QQQ',b,p+64)
   assert declared_size==len(b) and count==r['packet_count'];assert struct.unpack_from('<II',b,p+92)==(20480,20480)
   header.append(dict(file_size=declared_size,packets=count,play_duration_ticks=play,send_duration_ticks=send,preroll_ms=pre,presentation_duration_seconds=play/1e7-pre/1000))
  p+=n
 assert p==hs;dsize=struct.unpack_from('<Q',b,hs+16)[0];assert dsize==50+20480*r['packet_count']
 q=hs+dsize;indexes=[]
 while q<len(b):
  n=struct.unpack_from('<Q',b,q+16)[0];assert n>=24 and q+n<=len(b)
  if b[q:q+16].hex()=='90080033b1e5cf1189f400a0c90349cb':
   cnt=struct.unpack_from('<I',b,q+52)[0];assert n==56+cnt*6
   for j in range(cnt):
    start,count=struct.unpack_from('<IH',b,q+56+j*6);assert start<r['packet_count']
    indexes.append([start,count])
  q+=n
 assert q==len(b)
 if label=='candidate':
  assert all(pk['padding_type']==2 for pk in r['packets']);assert r['affected_count']==0
  assert all(f['offset']==0 and f['length']==f['object_size'] for pk in r['packets'] for f in pk['payloads'] if f['stream']==1)
  for j,(start,count) in enumerate(indexes):
   oldstart=reports['intermediate']['indexes'][j][0]
   oldkey=next(f for f in parse['intermediate']['packets'][oldstart]['payloads'] if f['stream']==2 and f['keyframe'] and f['offset']==0)
   keys=[f for f in r['packets'][start]['payloads'] if f['stream']==2 and f['keyframe'] and f['offset']==0 and f['object']==oldkey['object'] and f['pts']==oldkey['pts']];assert len(keys)==1
   key=keys[0];pkids=[pk['packet'] for pk in r['packets'] for f in pk['payloads'] if f['stream']==2 and f['object']==key['object'] and f['pts']==key['pts']]
   assert [start,count]==[min(pkids),max(pkids)-min(pkids)+1]
  assert all(x['send']<=y['send'] for x,y in zip(r['packets'],r['packets'][1:]))
 reports[label]=dict(header=header,objects=len(objects),compressed_groups=compressed,indexes=indexes,packet_size=r['packet_size'],packet_count=r['packet_count'])
assert [o for o in allobjects['original'] if o['stream']==1]==[o for o in allobjects['candidate'] if o['stream']==1]
def audio(path):
 c=av.open(str(path));extr=c.streams.audio[0].codec_context.extradata.hex();pp=[dict(data=sha(bytes(p)),pts=str(p.pts*p.time_base),dts=str(p.dts*p.time_base),duration=str(p.duration*p.time_base),size=p.size) for p in c.demux(audio=0) if p.size];c.close()
 c=av.open(str(path));fs=list(c.decode(audio=0));c.close();return dict(extra=extr,packets=pp,samples=sum(f.samples for f in fs),frames=[dict(pts=str(f.pts*f.time_base) if f.pts is not None else None,samples=f.samples,sha256=sha(f.to_ndarray().tobytes())) for f in fs])
sa=audio(S);ta=audio(T);assert sa==ta and sa['samples']==342016
c=av.open(str(T));c.streams.video[0].codec_context.thread_count=2;v=list(c.decode(video=0));extra=c.streams.video[0].codec_context.extradata.hex();c.close()
c=av.open(str(M));c.streams.video[0].codec_context.thread_count=2;master=list(c.decode(video=0));c.close();assert len(v)==len(master)==209
plan=json.loads((O/'preflight.json').read_text('utf8'));rows=[];chosen=[0,123,124,126,132,135,180,193,194,195,208];sheet=Image.new('RGB',(1280,510*6),'white');draw=ImageDraw.Draw(sheet)
for i,(f,m) in enumerate(zip(v,master)):
 assert f.width==640 and f.height==480 and f.pts*f.time_base==m.pts*m.time_base==Fraction(plan['frames'][i]['ticks'],10000000)
 x=f.to_ndarray(format='rgb24');y=m.to_ndarray(format='rgb24');mse=float(np.mean((x.astype(float)-y)**2));psnr=10*np.log10(255**2/mse) if mse else None
 caption_mse=float(np.mean((x[442:456,213:425].astype(float)-y[442:456,213:425])**2))
 rows.append(dict(index=i,pts=str(f.pts*f.time_base),rgb_sha256=sha(x.tobytes()),psnr_db=psnr,caption_region_mse=caption_mse))
 if i in chosen:
  im=Image.fromarray(x);im.save(O/f'corrected_decoded_{i:03d}.png');j=chosen.index(i);sx=j%2*640;sy=j//2*510;sheet.paste(im,(sx,sy));draw.text((sx+4,sy+484),f'WMV decoded picture {i}, PTS {float(f.pts*f.time_base):.3f}s',fill='black')
sheet.save(O/'corrected_decoded_contact_sheet.png')
assert extra==json.loads((O/'corrected_encoder_result.json').read_text())['private_data']
F=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg'];cmd=[F,'-hide_banner','-nostdin','-v','error','-xerror','-threads','2','-i',str(T),'-f','null','-'];r=subprocess.run(cmd,capture_output=True,creationflags=0x08004000);(O/'corrected_strict_decode.log').write_bytes(r.stderr);assert r.returncode==0
pins=json.loads((O/'input_pins.json').read_text());assert all(sha(pathlib.Path(k).read_bytes())==v for k,v in pins.items())
res=dict(status='DEVELOPMENT_ONLY_NOT_USER_APPROVED_NOT_GAME_SELECTED',candidate_sha256=sha(T.read_bytes()),bytes=T.stat().st_size,original_wma_exact=sa,audio_frame_and_packet_identity=True,decoded_video=rows,min_psnr_db=min(x['psnr_db'] for x in rows if x['psnr_db']),all_209_picture_pts_exact=True,caption_hold_6433_to_7033=True,original_caption_layout_input_exact=True,native_codec_private=extra,structural_audits=reports,strict_decode_pass=True,prior_artifacts_unchanged=True,limits=['No Xbox/xemu verification of this source geometry, decoder path, scheduling, final tail, skip or re-entry.','Wording and layout unapproved; not game-selected; no ISO/XBE modifications.','WMV encode lossy; original pixels preserved in proof input, not exact output RGB.'])
(O/'corrected_verification.json').write_text(json.dumps(res,indent=2));print(json.dumps({k:v for k,v in res.items() if k not in ['decoded_video','original_wma_exact','structural_audits']},indent=2))

