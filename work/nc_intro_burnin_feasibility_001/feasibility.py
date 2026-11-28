import sys,pathlib,json,hashlib,subprocess,struct
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=P/'work/nc_intro_burnin_feasibility_001'
sys.path.append(str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av
E=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text()); F=E['ffmpeg']; S=P/'work/nc_intro_subtitles_001/source_verified.wmv'
v=next(x for x in E['videos'] if x['path']=='video/nc_intro_en.wmv')
with (P/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:f.seek(v['iso_offset']);raw=f.read(v['size'])
assert raw==S.read_bytes() and hashlib.sha256(raw).hexdigest()=='4584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91'
def run(name,args):
 r=subprocess.run([F,'-hide_banner','-nostdin','-n','-threads','2',*args],capture_output=True,creationflags=0x08000000|0x00004000)
 (O/(name+'.log')).write_bytes(r.stderr+r.stdout);assert r.returncode==0,(name,r.returncode);return r
for arg in ['encoders','muxers']:
 r=run(arg,['-'+arg]); (O/(arg+'.txt')).write_bytes(r.stdout)
run('audio_copy',['-i',str(S),'-map','0:a:0','-c:a','copy',str(O/'audio_copy.wma')])
def aud(path):
 c=av.open(str(path));s=c.streams.audio[0];s.codec_context.thread_count=2
 packets=[{'pts':p.pts,'dts':p.dts,'duration':p.duration,'time_base':str(p.time_base),'size':p.size,'sha256':hashlib.sha256(bytes(p)).hexdigest()} for p in c.demux(s) if p.size];c.close()
 c=av.open(str(path));s=c.streams.audio[0];s.codec_context.thread_count=2;h=hashlib.sha256();n=0;frames=[]
 for f in c.decode(s):
  a=f.to_ndarray();h.update(a.tobytes());n+=f.samples;frames.append([f.pts,str(f.time_base),f.samples])
 c.close();return {'packets':packets,'pcm_planar_float_sha256':h.hexdigest(),'sample_count_per_channel':n,'frames':frames}
a=aud(S);b=aud(O/'audio_copy.wma')
result={'source_extent':v,'source_audio':a,'audio_copy':b,'encoded_packet_content_equal':[p['sha256'] for p in a['packets']]==[p['sha256'] for p in b['packets']],'pcm_identical':a['pcm_planar_float_sha256']==b['pcm_planar_float_sha256']}
(O/'initial_feasibility.json').write_text(json.dumps(result,indent=2));print({k:result[k] for k in ['encoded_packet_content_equal','pcm_identical']});assert result['encoded_packet_content_equal'] and result['pcm_identical']
