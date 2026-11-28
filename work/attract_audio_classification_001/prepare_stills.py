import pathlib,json,re,subprocess,hashlib
O=pathlib.Path(__file__).resolve().parent;P=O.parents[1]
def save(n,d): (O/n).write_text(json.dumps(d,indent=2),encoding='utf8')
t=json.loads((O/'packet_and_decoded_times.json').read_text()); rows=[];cum=0
for l in (O/'audio_decode.log').read_text().splitlines():
 m=re.search(r'n:(\d+) pts:(-?\d+) pts_time:([^ ]+).*?rate:(\d+) nb_samples:(\d+)',l)
 if m:
  n,pts,ts,rate,samples=m.groups();samples=int(samples);rows.append({'frame':int(n),'filter_pts':int(pts),'time_base':'1/'+rate,'filter_pts_seconds':float(ts),'samples':samples,'cumulative_sample_start':cum,'cumulative_sample_end':cum+samples,'asr_start_seconds':cum/44100,'asr_end_seconds':(cum+samples)/44100});cum+=samples
save('ffmpeg_audio_sample_map.json',{'frames':rows,'total_native_samples':cum,'note':'Each PCM sample span maps to this filter PTS span; resampled 16k WAV concatenates samples. PTS gaps/overlaps and final decoder flush are retained rather than padded/truncated. Resampling final count rounded to 2096112.'})
assert cum==5777408
vs=t['video_frames'];selected=[min(vs,key=lambda f:abs(f['time']-s)) for s in [0,5,15,25,35,45,55,65,75,85,95,105,115,125,130]]
ff=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg'];expr='+'.join('eq(n\\,%d)'%f['index'] for f in selected)
cmd=[ff,'-hide_banner','-nostdin','-n','-threads','2','-i',str(O/'source_verified.wmv'),'-map','0:v:0','-an','-vf','showinfo,select='+expr,'-fps_mode','passthrough','-threads','2',str(O/'source_still_%02d.png')]
r=subprocess.run(cmd,capture_output=True,creationflags=0x08004000);(O/'video_decode_and_stills.log').write_bytes(r.stderr);save('stills_command.json',cmd);assert r.returncode==0
ffrows=[]
for l in r.stderr.decode(errors='replace').splitlines():
 m=re.search(r'n:\s*(\d+)\s+pts:\s*(-?\d+)\s+pts_time:([^ ]+).*?duration:\s*(\d+)\s+duration_time:([^ ]+)',l)
 if m:ffrows.append({'frame':int(m[1]),'pts':int(m[2]),'pts_seconds':float(m[3]),'duration':int(m[4]),'duration_seconds':float(m[5])})
assert len(ffrows)==len(vs)
for i,f in enumerate(selected,1):
 assert ffrows[f['index']]['pts']==f['pts'];f['file']='source_still_%02d.png'%i;f['sha256']=hashlib.sha256((O/f['file']).read_bytes()).hexdigest()
save('source_stills.json',selected);save('ffmpeg_video_frames.json',ffrows)
print('stills',len(selected),'video frames',len(ffrows),'last',ffrows[-1])

