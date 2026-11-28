"""Read-only ASF timing audit. Writes only new analysis artifacts; never media."""
from pathlib import Path
import struct,uuid,hashlib,json,subprocess,re,sys,array
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/'extracted/disc/video/kfc_logo_en.wmv'
EXPECTED='0063e3c1594b0770d6a33b0c16b3a9ccc3702acb5480cfa69526759caf9e1e40'
def main():
 b=SRC.read_bytes();assert hashlib.sha256(b).hexdigest()==EXPECTED
 out=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'work/analysis/title_timing_002.json'
 if out.exists():raise FileExistsError(out)
 end=struct.unpack_from('<Q',b,16)[0];pos=30;objects=[];props={}
 while pos<end:
  g=str(uuid.UUID(bytes_le=b[pos:pos+16]));size=struct.unpack_from('<Q',b,pos+16)[0];objects.append(dict(offset=pos,guid=g,size=size))
  if g=='8cabdca1-a947-11cf-8ee4-00c00c205365':
   names=['file_size','creation_date','data_packets','play_duration_100ns','send_duration_100ns','preroll_ms','flags','min_packet_size','max_packet_size','maximum_bitrate']
   values=struct.unpack_from('<6Q4I',b,pos+40)
   props={k:dict(value=v,offset=pos+40+(i*8 if i<6 else 48+(i-6)*4),unit=('100ns' if '100ns' in k else 'ms' if k=='preroll_ms' else 'raw')) for i,(k,v) in enumerate(zip(names,values))}
  pos+=size
 assert str(uuid.UUID(bytes_le=b[end:end+16]))=='75b22636-668e-11cf-a6d9-00aa0062ce6c'
 packet_size=props['max_packet_size']['value'];count=props['data_packets']['value'];packets=[];payloads=[]
 for n in range(count):
  start=end+50+n*packet_size;p=start
  if b[p]&128:p+=1+(b[p]&15)
  flags,pr=b[p:p+2];p+=2
  def get(t):
   nonlocal p
   size=[0,1,2,4][t];v=int.from_bytes(b[p:p+size],'little');p+=size;return v
  plen=get((flags>>5)&3) or packet_size;seq=get((flags>>1)&3);padding=get((flags>>3)&3)
  send,dur=struct.unpack_from('<IH',b,p);p+=6
  multi=bool(flags&1)
  if multi:pf=b[p];p+=1;pc=pf&63;lt=pf>>6
  else:pc=1;lt=0
  packets.append(dict(index=n,offset=start,send_ms=send,duration_ms=dur,padding=padding,payload_count=pc))
  for j in range(pc):
   stream=get((pr>>6)&3);obj=get((pr>>4)&3);off=get((pr>>2)&3);rl=get(pr&3);rep=b[p:p+rl];p+=rl
   ln=get(lt) if multi else start+plen-padding-p
   if rl==1:
    q=p;pts=off;sub=0
    while q<p+ln:
     sz=b[q];q+=1
     payloads.append(dict(packet=n,stream=stream&127,key=bool(stream&128),object=obj+sub,object_offset=0,object_size=sz,presentation_ms=pts,normalized_ms=pts-props['preroll_ms']['value'],payload_bytes=sz,compressed=True,small_payload_hex=b[q:q+sz].hex() if sz<=8 else None))
     q+=sz;pts+=rep[0];sub+=1
    assert q==p+ln
   else:
    assert rl>=8,('Unsupported replication',n,j,rl)
    sz,pts=struct.unpack_from('<II',rep)
    payloads.append(dict(packet=n,stream=stream&127,key=bool(stream&128),object=obj,object_offset=off,object_size=sz,presentation_ms=pts,normalized_ms=pts-props['preroll_ms']['value'],payload_bytes=ln))
   p+=ln
  assert p<=start+plen-padding,(n,p,start+plen-padding)
 exe=imageio_ffmpeg.get_ffmpeg_exe();runs={}
 for kind,mapping,flt in [('video','0:v:0','showinfo'),('audio','0:a:0','ashowinfo')]:
  cmd=[exe,'-hide_banner','-nostdin','-debug_ts','-i',str(SRC),'-map',mapping,('-vf' if kind=='video' else '-af'),flt,'-fps_mode','passthrough','-f','null','-']
  proc=subprocess.run(cmd,capture_output=True,text=True,errors='replace');assert proc.returncode==0,proc.stderr
  log=ROOT/f'work/analysis/title_timing_002_{kind}.log';log.write_text(proc.stderr,encoding='utf-8')
  frames=[]
  pattern=r'n:\s*(\d+) pts:\s*(-?\d+) pts_time:([\d.-]+).*?duration:\s*(\d+)' if kind=='video' else r'n:(\d+) pts:(-?\d+) pts_time:([\d.-]+).*?rate:(\d+) nb_samples:(\d+)'
  for m in re.finditer(pattern,proc.stderr):frames.append([int(m[1]),int(m[2]),m[3]]+[int(x) for x in m.groups()[3:]])
  demux=[dict(pts=int(m[1]),duration=int(m[2])) for m in re.finditer(r'demuxer -> .*?pkt_pts:(-?\d+).*? duration:(\d+)',proc.stderr)]
  runs[kind]=dict(command=cmd,returncode=proc.returncode,log=str(log.relative_to(ROOT)),frames=frames,demux_packets=demux)
 assert len(runs['video']['frames'])==224
 result=dict(source=str(SRC.relative_to(ROOT)),sha256_before=EXPECTED,sha256_after=hashlib.sha256(SRC.read_bytes()).hexdigest(),ffmpeg_version=subprocess.run([exe,'-version'],capture_output=True,text=True).stdout.splitlines()[0],header_objects=objects,file_properties=props,asf_packets=packets,asf_payloads=payloads,decode=runs)
 pcmcmd=[exe,'-v','error','-nostdin','-i',str(SRC),'-map','0:a:0','-c:a','pcm_s16le','-f','s16le','-']
 pcm=subprocess.run(pcmcmd,capture_output=True);assert pcm.returncode==0
 samples=array.array('h');samples.frombytes(pcm.stdout)
 nonzero=[i//2 for i,x in enumerate(samples) if x]
 vf=runs['video']['frames'];pts={x[1] for x in vf};vp=[x for x in payloads if x['stream']==2 and x['object_offset']==0];missing=[x for x in vp if x['normalized_ms'] not in pts]
 result['summary']=dict(video_media_objects=len(vp),decoded_video_frames=len(vf),objects_without_decoded_frame=len(missing),nonframe_object_sizes=sorted(set(x['object_size'] for x in missing)),video_last_object_pts_ms=vp[-1]['normalized_ms'],video_last_frame_pts_ms=vf[-1][1],video_last_frame_duration_ms=vf[-1][3],audio_total_samples_per_channel=sum(x[4] for x in runs['audio']['frames']),audio_final_sample_end_seconds=(runs['audio']['frames'][-1][1]+runs['audio']['frames'][-1][4])/44100,pcm_s16_sample_frames=len(samples)//2,pcm_s16_first_nonzero_frame=nonzero[0],pcm_s16_last_nonzero_frame=nonzero[-1],pcm_command=pcmcmd)
 checks=[]
 for h in sorted(set(x.get('small_payload_hex') for x in missing)):
  bits=''.join(f'{v:08b}' for v in bytes.fromhex(h))
  check=dict(payload_hex=h,count=sum(x.get('small_payload_hex')==h for x in missing),p_picture_bit=int(bits[0]),qscale=int(bits[1:6],2),skip_type=int(bits[6:8],2),row_skip_bits=bits[8:38],matches_ffmpeg_n71_FRAME_SKIPPED=(bits[0]=='1' and int(bits[1:6],2)>0 and bits[6:8]=='10' and bits[8:38]=='1'*30))
  assert check['matches_ffmpeg_n71_FRAME_SKIPPED'];checks.append(check)
 result['skip_picture_checks']=checks
 result['decoder_reference_urls']=['https://raw.githubusercontent.com/FFmpeg/FFmpeg/n7.1/libavcodec/wmv2dec.c','https://raw.githubusercontent.com/FFmpeg/FFmpeg/n7.1/libavcodec/wmv2.h','https://raw.githubusercontent.com/FFmpeg/FFmpeg/n7.1/libavcodec/h263dec.c']
 result['sha256_after']=hashlib.sha256(SRC.read_bytes()).hexdigest()
 assert result['sha256_after']==EXPECTED
 out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');assert json.loads(out.read_text())==result
 for k,r in runs.items():print(k,'frames',len(r['frames']),'first',r['frames'][0],'last',r['frames'][-1],'packets',len(r['demux_packets']))
 for s in [1,2]:
  ps=[p for p in payloads if p['stream']==s];print('stream',s,'raw pts',min(p['presentation_ms'] for p in ps),max(p['presentation_ms'] for p in ps),'unique objects',len(set((p['object'],p['presentation_ms']) for p in ps)))
 print('packet send range',packets[0],packets[-1]);print('sha256',result['sha256_after'])
if __name__=='__main__':main()
