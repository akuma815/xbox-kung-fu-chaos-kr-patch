import pathlib,sys,json,hashlib,ctypes
O=pathlib.Path(__file__).parent;P=O.parents[1];B=P/'work/nc_intro_microsoft_wmv_candidate_001';sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'));import av,numpy as np
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();manifest=json.loads((B/'artifact_manifest.json').read_text());names=['render.py','render_command.json','rendered_i420.yuv','verification.json'];pins={str(B/n):sha(B/n) for n in names};assert all(pins[str(B/n)]==manifest[n]['sha256'] for n in names)
S=P/'work/nc_intro_subtitles_001/source_verified.wmv';assert sha(S)=='4584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91'
plan=json.loads((B/'render_plan.json').read_text('utf8'));cmd=json.loads((B/'render_command.json').read_text());assert cmd[cmd.index('-i')+1]==str(S);assert 'nc_intro_complete_review.mp4' not in ' '.join(cmd)
c=av.open(str(S));c.streams.video[0].codec_context.thread_count=1;src={};meta=[]
for f in c.decode(video=0):
 a=f.to_ndarray(format='yuv420p');src[round(float(f.pts*f.time_base),6)]=a;meta.append(dict(pts=float(f.pts*f.time_base),format=f.format.name,color_range=f.color_range,colorspace=f.colorspace))
c.close();rows=[];top_equal=[];blank=[];unsub=[]
with (B/'rendered_i420.yuv').open('rb') as raw:
 for i,r in enumerate(plan['frames']):
  b=raw.read(353280);assert len(b)==353280;a=np.frombuffer(b,dtype=np.uint8).reshape(552,640);y=a[:368];target=src[round(r['source_picture_pts'],6)]
  diff=int(np.max(np.abs(y[:240].astype(int)-target[:240].astype(int))));top_equal.append(diff==0)
  if not r['subtitle_ids']:unsub.append(dict(index=i,all_yuv_exact_source=bool(np.array_equal(a,target))))
  if i>=685:assert np.all(y==16) and np.all(a[368:]==128);blank.append(i)
  rows.append(dict(index=i,y_min=int(y.min()),y_max=int(y.max()),outside_subtitle_top240_max_delta=diff,subtitle_ids=r['subtitle_ids']))
 assert not raw.read(1)
# Actual JAM metadata comparison, with no conversion/encode writes.
M=P/'work/jambanner_caption_preview_002/jambanner_korean_caption_review.mp4';c=av.open(str(M));f=next(c.decode(video=0));jam_meta=dict(format=f.format.name,color_range=f.color_range,colorspace=f.colorspace,original_rgb_corner=f.to_ndarray(format='rgb24')[0,0].tolist(),unqualified_reformat_y_corner=int(f.reformat(format='yuv420p').to_ndarray()[0,0]));c.close()
observ=json.loads((P/'docs/iso017_runtime_user_confirmation_001.json').read_text('utf8'));ver=json.loads((B/'verification.json').read_text('utf8'))
result=dict(conclusion='JAM full-range metadata carryover does not apply to the verified ISO017 encoder input route.',pins=pins,nc_intro_source_sha256=sha(S),nc_intro_source_metadata_unique=sorted(set((m['format'],m['color_range'],m['colorspace']) for m in meta)),nc_intro_actual_input_source=cmd[cmd.index('-i')+1],nc_intro_filter=cmd[cmd.index('-filter_complex')+1],nc_intro_preview_mp4_is_pinned_reference_but_not_decoder_input=True,nc_intro_raw_frames=len(rows),outside_subtitle_top240_exact_source_frames=sum(top_equal),outside_subtitle_top240_denominator=len(rows),subtitle_free_full_yuv_exact_source=sum(x['all_yuv_exact_source'] for x in unsub),subtitle_free_denominator=len(unsub),terminal_raw_frames_685_to692_exact_Y16_UV128=True,all_frame_y_extrema=rows,jam_lossless_master_frame_metadata=jam_meta,prior_verification_checks=ver['checks'],iso017_user_observed_scope=observ['observed_scope'],iso017_user_observation_unchanged=True,limits=['This tests the specific full-range ingestion defect, not overall colorimetry/quality certification.','Original source may contain coding overshoot outside16..235; that alone is not a range conversion fault.','No new native run, encode, approved wording change, ISO/XBE change or reinterpretation of the user playback result.'])
(O/'range_applicability_017_addendum.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='all_frame_y_extrema'},indent=2));assert all(sha(pathlib.Path(k))==v for k,v in pins.items())
final=json.loads((O/'final_artifact_manifest.json').read_text());assert all(sha(O/n)==v['sha256'] for n,v in final.items())

