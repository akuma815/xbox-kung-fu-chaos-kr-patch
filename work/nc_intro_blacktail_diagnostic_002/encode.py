import pathlib,json,hashlib,subprocess,ctypes,math
from fractions import Fraction
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_blacktail_diagnostic_002';B=P/'work/nc_intro_burnin_feasibility_001';S=P/'work/nc_intro_subtitles_001/source_verified.wmv'
manifest=json.loads((B/'artifact_manifest.json').read_text())
for name,m in manifest.items():assert hashlib.sha256((B/name).read_bytes()).hexdigest()==m['sha256'],name
E=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text());v=next(x for x in E['videos'] if x['path']=='video/nc_intro_en.wmv')
with (P/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:f.seek(v['iso_offset']);raw=f.read(v['size'])
assert raw==S.read_bytes() and hashlib.sha256(raw).hexdigest()==v['sha256']
mapping=json.loads((P/'work/nc_intro_subtitles_001/pcm_media_pts_map.json').read_text());frames=mapping['frames'] if 'frames' in mapping else mapping
print(type(mapping),list(mapping)[:5])
# Endpoint from verified final decoded frame, not nominal ASF duration.
audio_end=Fraction(str(mapping['frames'][-1]['media_pts_seconds']))+Fraction(mapping['frames'][-1]['samples'],44100)
fps=Fraction(30000,1001);last_base_index=545;last_required_index=math.ceil(audio_end*fps);added=last_required_index-last_base_index;assert added==147
args=[E['ffmpeg'],'-hide_banner','-nostdin','-n','-threads','2','-i',str(S),'-loop','1','-framerate','30000/1001','-i',str(B/'diagnostic_overlay.png'),'-filter_complex_threads','2','-filter_complex',f"[0:v:0][1:v:0]overlay=enable='gte(t,1)*lt(t,3)':shortest=1,format=yuv420p,tpad=stop_mode=clone:stop={added},setpts='if(gte(N,546),N*1001/(30000*TB),PTS)',fps=fps=30000/1001:round=near:eof_action=pass[v]",'-map','0:a:0','-map','[v]','-c:v','wmv2','-b:v','1727710','-pix_fmt','yuv420p','-threads','2','-fps_mode','passthrough','-c:a','copy','-map_metadata','-1','-metadata','title=nc_intro artificial caption and explicit black-tail diagnostic','-metadata','comment=Development diagnostic; artificial caption at 1-3 seconds; 147 added black pictures; not original timing evidence.','-packet_size','20480',str(O/'candidate_blacktail.wmv')]
(O/'encode_plan.json').write_text(json.dumps({'command':args,'source_sha256':v['sha256'],'audio_endpoint_seconds':float(audio_end),'endpoint_basis':'Final source decoded audio PTS 23.033514739229027 plus 2048 samples / 44100 Hz','added_picture_count':added,'original_picture_count':546,'expected_total_pictures':693,'last_required_grid_index':last_required_index,'last_grid_pts_seconds':float(last_required_index/fps),'purpose':'Deliberately place final black picture at or beyond valid audio endpoint; no padding to 26.199 seconds.'},indent=2))
r=subprocess.run(args,capture_output=True,creationflags=0x08000000|0x00004000);(O/'encode.log').write_bytes(r.stderr);assert r.returncode==0;print('bytes',(O/'candidate_blacktail.wmv').stat().st_size)



