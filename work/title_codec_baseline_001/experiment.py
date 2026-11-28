from pathlib import Path
import csv,json,hashlib,subprocess,struct,uuid,re,sys,math
import numpy as np
import imageio_ffmpeg
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
SRC=ROOT/'extracted/disc/video/kfc_logo_en.wmv'; OUT=HERE/'candidate_original_content.wmv'
EXPECTED='0063e3c1594b0770d6a33b0c16b3a9ccc3702acb5480cfa69526759caf9e1e40'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(SRC)==EXPECTED
if OUT.exists() or (HERE/'result.json').exists():raise FileExistsError('Use fresh isolated directory for reproduction')
exe=imageio_ffmpeg.get_ffmpeg_exe(); commands=[]
def run(label,args,data=None):
 cmd=[exe,'-hide_banner','-nostdin']+args
 p=subprocess.run(cmd,input=data,capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW)
 (HERE/(label+'.log')).write_bytes(p.stderr)
 commands.append({'label':label,'argv':cmd,'returncode':p.returncode,'stdout_bytes':len(p.stdout),'stdout_sha256':hashlib.sha256(p.stdout).hexdigest()})
 (HERE/'commands.json').write_text(json.dumps(commands,indent=2))
 if p.returncode:raise RuntimeError(label+': '+p.stderr.decode(errors='replace')[-2000:])
 return p.stdout
version=run('version',['-version']).decode()
(HERE/'version.txt').write_text(version)
rows=list(csv.DictReader((ROOT/'work/title_region_plan_001/timed_object_schedule.csv').open()))
pts=[int(x['source_normalized_pts_ms']) for x in rows]; idx=[int(x['display_decode_index']) for x in rows]
assert len(rows)==300 and len(set(idx))==224 and pts[-1]==9974
raw=run('decode_source_yuv',['-i',str(SRC),'-map','0:v:0','-vf','showinfo','-fps_mode','passthrough','-pix_fmt','yuv420p','-f','rawvideo','-'])
framebytes=640*480*3//2;assert len(raw)==224*framebytes
# A balanced expression gives every object its exact original timestamp; no CFR approximation.
def expr(a,b):
 if b-a==1:return str(pts[a])
 m=(a+b)//2
 return f'if(lt(N,{m}),{expr(a,m)},{expr(m,b)})'
filtertext='settb=1/1000,setpts='+expr(0,300).replace(',',r'\,')
(HERE/'pts_filter.txt').write_text(filtertext)
expanded=b''.join(raw[n*framebytes:(n+1)*framebytes] for n in idx)
(HERE/'recipe.json').write_text(json.dumps({'scope':'One original-content lossy codec diagnostic, no adopted equivalence or runtime claim','input_sha256':EXPECTED,'raw_yuv420p_expanded_sha256':hashlib.sha256(expanded).hexdigest(),'object_pts_ms':pts,'display_source_decode_index':idx,'quality_option':'q:v 2 diagnostic only, not approved animation quality','output':OUT.name},indent=2))
run('encode',['-f','rawvideo','-pixel_format','yuv420p','-video_size','640x480','-framerate','30','-i','pipe:0','-i',str(SRC),'-map','0:v:0','-map','1:a:0','-filter_script:v',str(HERE/'pts_filter.txt'),'-fps_mode','passthrough','-enc_time_base:v','1:1000','-c:v','wmv2','-q:v','2','-g','300','-threads:v','1','-pix_fmt','yuv420p','-c:a','copy','-map_metadata','-1','-packet_size','20480','-f','asf','-n',str(OUT)],expanded)
del expanded
# Parse both ASF containers including complete compressed media object bytes.
def parse(path):
 b=path.read_bytes();end=struct.unpack_from('<Q',b,16)[0];pos=30;headers=[];streams={}; props={}
 while pos<end:
  g=str(uuid.UUID(bytes_le=b[pos:pos+16]));sz=struct.unpack_from('<Q',b,pos+16)[0];headers.append({'guid':g,'size':sz})
  if g=='8cabdca1-a947-11cf-8ee4-00c00c205365':props=dict(zip(['file_size','creation_date','data_packets','play_duration_100ns','send_duration_100ns','preroll_ms','flags','min_packet_size','max_packet_size','maximum_bitrate'],struct.unpack_from('<6Q4I',b,pos+40)))
  if g=='b7dc0791-a9b7-11cf-8ee6-00c00c205365':
   typ=str(uuid.UUID(bytes_le=b[pos+24:pos+40]));l=struct.unpack_from('<I',b,pos+64)[0];sid=struct.unpack_from('<H',b,pos+72)[0]&127
   streams[sid]={'type_guid':typ,'type_specific_hex':b[pos+78:pos+78+l].hex()}
  pos+=sz
 packet_size=props['max_packet_size'];objs={};packet_times=[]
 for n in range(props['data_packets']):
  start=end+50+n*packet_size;p=start
  if b[p]&128:p+=1+(b[p]&15)
  flags,pr=b[p:p+2];p+=2
  def get(t):
   nonlocal p
   size=[0,1,2,4][t];v=int.from_bytes(b[p:p+size],'little');p+=size;return v
  plen=get((flags>>5)&3) or packet_size;seq=get((flags>>1)&3);padding=get((flags>>3)&3)
  send,dur=struct.unpack_from('<IH',b,p);p+=6;packet_times.append([send,dur])
  multi=bool(flags&1)
  if multi:pf=b[p];p+=1;pc=pf&63;lt=pf>>6
  else:pc=1;lt=0
  for j in range(pc):
   stream=get((pr>>6)&3);obj=get((pr>>4)&3);off=get((pr>>2)&3);rl=get(pr&3);rep=b[p:p+rl];p+=rl
   ln=get(lt) if multi else start+plen-padding-p
   def add(num,ts,offset,size,data):
    key=(stream&127,num,ts);v=objs.setdefault(key,{'stream':stream&127,'number':num,'pts_ms':ts-props['preroll_ms'],'size':size,'parts':[]})
    v['parts'].append((offset,data))
   if rl==1:
    q=p;ts=off;sub=0
    while q<p+ln:
     sz=b[q];q+=1;add(obj+sub,ts,0,sz,b[q:q+sz]);q+=sz;ts+=rep[0];sub+=1
    assert q==p+ln
   else:
    assert rl>=8,(n,j,rl)
    sz,ts=struct.unpack_from('<II',rep);add(obj,ts,off,sz,b[p:p+ln])
   p+=ln
  assert p<=start+plen-padding
 objects=[]
 for v in objs.values():
  parts=sorted(v.pop('parts'));data=b''
  for off,part in parts:assert off==len(data);data+=part
  assert len(data)==v['size'];v['sha256']=hashlib.sha256(data).hexdigest();objects.append(v)
 return {'sha256':sha(path),'bytes':len(b),'header_objects':headers,'file_properties':props,'streams':streams,'objects':objects,'packet_send_range':[packet_times[0],packet_times[-1]]}
s=parse(SRC);c=parse(OUT)
(HERE/'source_asf.json').write_text(json.dumps(s,indent=2));(HERE/'candidate_asf.json').write_text(json.dumps(c,indent=2))
def sid(p,t):return next(int(k) for k,v in p['streams'].items() if v['type_guid']==t)
audioguid='f8699e40-5b4d-11cf-a8fd-00805f5c442b';videoguid='bc19efc0-5b4d-11cf-a8fd-00805f5c442b'
sa=[o for o in s['objects'] if o['stream']==sid(s,audioguid)];ca=[o for o in c['objects'] if o['stream']==sid(c,audioguid)]
sv=[o for o in s['objects'] if o['stream']==sid(s,videoguid)];cv=[o for o in c['objects'] if o['stream']==sid(c,videoguid)]
dec=run('decode_candidate_yuv',['-i',str(OUT),'-map','0:v:0','-vf','showinfo','-fps_mode','passthrough','-pix_fmt','yuv420p','-f','rawvideo','-'])
log=(HERE/'decode_candidate_yuv.log').read_text();dp=[int(m[1]) for m in re.finditer(r'n:\s*\d+ pts:\s*(-?\d+)',log)];assert len(dec)==len(dp)*framebytes
# YUV sample-level exact/error metrics, no image creation or editing.
source=np.frombuffer(raw,np.uint8).reshape(224,framebytes); cand=np.frombuffer(dec,np.uint8).reshape(len(dp),framebytes)
metrics=[]; prev=None;held=[]
for i,t in enumerate(pts):
 if t not in dp:continue
 ci=dp.index(t);ref=source[idx[i]];now=cand[ci];d=now.astype(np.int16)-ref.astype(np.int16)
 regions={'full_YUV':d,'full_Y':d[:640*480]}
 y=d[:640*480].reshape(480,640);n=idx[i]
 if 44<=n<=215:regions['copyright_Y']=y[392:440,120:520]
 if 52<=n<=156:regions['settled_TM_Y']=y[212:248,514:560]
 if 157<=n<=180:regions['moving_TM_Y']=y[190:276,508:580]
 if n>=181:regions['film_top_Y']=y[0:50,:];regions['film_right_Y']=y[:,584:640]
 if n==0 or n>=216:regions['whole_protected_YUV']=d
 stat={}
 for name,v in regions.items():
  mse=float(np.square(v.astype(np.float64)).mean());stat[name]={'samples':int(v.size),'changed':int(np.count_nonzero(v)),'mae':float(np.abs(v).mean()),'max_absolute_error':int(np.abs(v).max()),'mse':mse,'psnr_db':10*math.log10(255**2/mse) if mse else None}
 metrics.append({'object_index':i,'pts_ms':t,'source_decode_index':n,'metrics':stat})
 if i and idx[i]==idx[i-1] and pts[i-1] in dp:held.append({'object_index':i,'changed_yuv_samples_vs_previous':int(np.count_nonzero(now!=cand[dp.index(pts[i-1])]))})
(HERE/'pixel_metrics.json').write_text(json.dumps(metrics,indent=2));(HERE/'hold_drift.json').write_text(json.dumps(held,indent=2))
audio={}
for label,path in [('source',SRC),('candidate',OUT)]:
 pcm=run(label+'_audio',['-i',str(path),'-map','0:a:0','-af','ashowinfo','-c:a','pcm_s16le','-f','s16le','-'])
 alog=(HERE/(label+'_audio.log')).read_text();af=[tuple(map(int,m.groups())) for m in re.finditer(r'pts:(-?\d+).*?rate:(\d+) nb_samples:(\d+)',alog)]
 audio[label]={'pcm_sha256':hashlib.sha256(pcm).hexdigest(),'pcm_bytes':len(pcm),'frames':len(af),'last_frame':af[-1],'endpoint_seconds':(af[-1][0]+af[-1][2])/af[-1][1]}
result={'scope':'Diagnostic only; no adopted codec equivalence, Korean edit, product build, release or Xbox runtime claim','source_sha256_before':EXPECTED,'source_sha256_after':sha(SRC),'candidate_sha256':sha(OUT),'ffmpeg_binary':exe,'ffmpeg_sha256':sha(Path(exe)),'python_version':sys.version,'input_hashes':{str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'work/title_region_plan_001/timed_object_schedule.csv',ROOT/'work/title_region_plan_001/region_plan.json']},'source_video_objects':len(sv),'candidate_video_objects':len(cv),'candidate_decoded_frames':len(dp),'object_pts_equal':[o['pts_ms'] for o in sv]==[o['pts_ms'] for o in cv],'decoded_pts_equal_original_objects':dp==pts,'audio_payload_hashes_equal':[o['sha256'] for o in sa]==[o['sha256'] for o in ca],'audio_object_pts_equal':[o['pts_ms'] for o in sa]==[o['pts_ms'] for o in ca],'audio_objects':[len(sa),len(ca)],'audio_codec_private_equal':s['streams'][sid(s,audioguid)]==c['streams'][sid(c,audioguid)],'audio_decode':audio,'held_intervals_compared':len(held),'held_intervals_with_pixel_drift':sum(x['changed_yuv_samples_vs_previous']>0 for x in held),'full_yuv_changed_samples_sum':sum(x['metrics']['full_YUV']['changed'] for x in metrics),'full_yuv_samples_sum':sum(x['metrics']['full_YUV']['samples'] for x in metrics),'source_file_properties':s['file_properties'],'candidate_file_properties':c['file_properties']}
assert sha(SRC)==EXPECTED
(HERE/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
