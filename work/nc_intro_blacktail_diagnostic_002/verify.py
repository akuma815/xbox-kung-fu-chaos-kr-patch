import sys,pathlib,json,hashlib,struct,ast,ctypes,subprocess
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_blacktail_diagnostic_002';B=P/'work/nc_intro_burnin_feasibility_001';sys.path.append(str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av,numpy as np
FPROP=bytes.fromhex('a1dcab8c47a9cf118ee400c00c205365')
# Reuse only the two read-only inspection functions. Never execute the prior script's write section.
tree=ast.parse((B/'verify.py').read_text(encoding='utf-8-sig'));node=ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['header','inspect']],type_ignores=[]);exec(compile(node,str(B/'verify.py'),'exec'))
S=P/'work/nc_intro_subtitles_001/source_verified.wmv';C=B/'candidate_bitrate.wmv';N=O/'candidate_blacktail.wmv'
files={name:inspect(path,name) for name,path in [('source',S),('baseline001',C),('blacktail002',N)]};a=files['baseline001'];b=files['blacktail002'];src=files['source']
pa=src['packets']['audio'];pb=b['packets']['audio'];comparison={'audio_packets_content_and_timing_identical_to_source':pa==pb,'audio_pcm_identical_to_source':src['audio_decoded']['pcm_planar_float_sha256']==b['audio_decoded']['pcm_planar_float_sha256'],'audio_decode_all_frames_identical_to_source':src['audio_decoded']==b['audio_decoded'],'first_546_video_packets_identical_to_001':a['packets']['video']==b['packets']['video'][:546]}
for key in comparison:assert comparison[key],key
ca=av.open(str(C));cb=av.open(str(N));ca.streams.video[0].codec_context.thread_count=2;cb.streams.video[0].codec_context.thread_count=2;ia=iter(ca.decode(video=0));rows=[];pre_equal=True
for i,f in enumerate(cb.decode(video=0)):
 arr=f.to_ndarray(format='yuv420p');row={'index':i,'pts':f.pts,'time_base':str(f.time_base),'seconds':float(f.pts*f.time_base),'sha256_yuv420p':hashlib.sha256(arr.tobytes()).hexdigest(),'mean_y':float(arr[:368].mean()),'std_y':float(arr[:368].std())}
 if i<546:
  old=next(ia);same=np.array_equal(arr,old.to_ndarray(format='yuv420p')) and old.pts==f.pts and old.time_base==f.time_base;row['identical_to_001']=same;pre_equal &= same
 else:assert np.all(arr[:368]==16) and np.all(arr[368:]==128);row['added_uniform_black']=True
 if i in [45,545,546,691,692]:f.to_image().save(O/f'decoded_frame_{i:03d}_{row["seconds"]:.3f}s.png')
 rows.append(row)
assert next(ia,None) is None;ca.close();cb.close();assert len(rows)==693 and pre_equal
comparison.update(pre_tail_decoded_pixels_and_timestamps_identical_to_001=pre_equal,original_decoded_pictures=546,total_decoded_pictures=len(rows),added_black_pictures=len(rows)-546,last_picture_seconds=rows[-1]['seconds'],first_added_picture_seconds=rows[546]['seconds'],candidate_bytes=N.stat().st_size,original_bytes=S.stat().st_size,fits_original_member_length=N.stat().st_size<=S.stat().st_size)
end=json.loads((O/'encode_plan.json').read_text())['audio_endpoint_seconds'];comparison['last_picture_at_or_after_valid_audio_end']=rows[-1]['seconds']>=end;comparison['last_picture_after_audio_end_ms']=(rows[-1]['seconds']-end)*1000;assert comparison['last_picture_at_or_after_valid_audio_end']
F=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg'];r=subprocess.run([F,'-hide_banner','-nostdin','-threads','2','-i',str(N),'-map','0:a:0','-map','0:v:0','-f','null','-'],capture_output=True,creationflags=0x08000000|0x00004000);(O/'full_decode.log').write_bytes(r.stderr);assert r.returncode==0;comparison['ffmpeg_full_decode_returncode']=r.returncode
manifest=json.loads((B/'artifact_manifest.json').read_text())
for name,m in manifest.items():assert hashlib.sha256((B/name).read_bytes()).hexdigest()==m['sha256'],name
comparison['frozen001_manifest_all_files_unchanged']=True
v=next(x for x in json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['videos'] if x['path']=='video/nc_intro_en.wmv')
with (P/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:f.seek(v['iso_offset']);raw=f.read(v['size'])
assert raw==S.read_bytes() and hashlib.sha256(raw).hexdigest()==v['sha256'];comparison['source_extent_and_copy_unchanged']=True
(O/'verification.json').write_text(json.dumps({'comparison':comparison,'files':files,'video_frames':rows},indent=2));print(json.dumps(comparison,indent=2));print('headers',b['asf_file_properties']);print('metadata',b['metadata']);print('last video packet',b['packets']['video'][-1])
