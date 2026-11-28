import pathlib,sys,json,hashlib,ctypes
O=pathlib.Path(__file__).parent;P=O.parents[1];sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av,numpy as np
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
sha=lambda b:hashlib.sha256(b).hexdigest()
S=P/'work/remaining_banner_classification_001/jambanner/source.wmv';M=P/'work/jambanner_caption_preview_002/jambanner_korean_caption_review.mp4'
c=av.open(str(S));vs=c.streams.video[0];schedule=[]
for p in c.demux(vs):
 if not p.size:continue
 frames=p.decode();schedule.append(dict(pts_ms=p.pts,duration_ms=p.duration,size=p.size,key=p.is_keyframe,sha256=sha(bytes(p)),payload_hex=bytes(p).hex() if p.size<20 else None,decoded_picture_count=len(frames)))
c.close();assert len(schedule)==232 and sum(x['decoded_picture_count'] for x in schedule)==209
empty=[x for x in schedule if x['decoded_picture_count']==0];assert len(empty)==23
c=av.open(str(M));c.streams.video[0].codec_context.thread_count=2;rows=[]
with (O/'corrected_limited_i420.yuv').open('xb') as raw:
 for i,f in enumerate(c.decode(video=0)):
  rgb=f.to_ndarray(format='rgb24')
  clean=av.VideoFrame.from_ndarray(rgb,format='rgb24')
  yuv=clean.reformat(format='yuv420p',dst_colorspace='ITU601',dst_color_range=1)
  assert yuv.color_range==1
  arr=yuv.to_ndarray();blob=arr.tobytes();assert len(blob)==460800;raw.write(blob)
  restored=yuv.to_ndarray(format='rgb24');mse=float(np.mean((restored.astype(float)-rgb)**2))
  rows.append(dict(index=i,pts=str(f.pts*f.time_base),sha256=sha(blob),range=int(yuv.color_range),y_min=int(arr[:480].min()),y_max=int(arr[:480].max()),roundtrip_psnr_db=float(10*np.log10(255**2/mse)) if mse else None,source_corner_rgb=rgb[0,0].tolist(),roundtrip_corner_rgb=restored[0,0].tolist()))
c.close();assert len(rows)==209 and rows[0]['y_max']==235 and rows[208]['y_max']==16
r=dict(status='CORRECTED_INPUT_ONLY_NOT_ENCODED',source_sha256=sha(S.read_bytes()),master_sha256=sha(M.read_bytes()),corrected_i420_sha256=sha((O/'corrected_limited_i420.yuv').read_bytes()),matrix='ITU601',range='MPEG limited',frames=rows,source_video_objects=schedule,no_picture_objects=empty,hold_no_picture_objects=[x for x in empty if x['pts_ms']<7033],terminal_no_picture_objects=[x for x in empty if x['pts_ms']>7500],blocker='Six original terminal no-picture objects need geometry/feature-specific repeat-syntax and native lifetime applicability verification. Existing 640x368 terminal packet is not directly reusable at 640x480; do not insert intermediate skip packets blindly because native rounding state can differ.')
(O/'corrected_input_and_tail_analysis.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items() if k not in ['frames','source_video_objects','no_picture_objects','hold_no_picture_objects','terminal_no_picture_objects']},indent=2));print('terminal objects:',r['terminal_no_picture_objects'])
