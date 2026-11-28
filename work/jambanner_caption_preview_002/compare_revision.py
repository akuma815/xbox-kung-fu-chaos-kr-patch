import pathlib,json,hashlib,sys
O=pathlib.Path(__file__).parent;A=O.parent/'jambanner_caption_preview_001';sys.path.insert(0,str(O.parents[1]/'work/local_asr_tooling_001/venv/Lib/site-packages'));import av
old=json.loads((A/'render_plan.json').read_text('utf8'));new=json.loads((O/'render_plan.json').read_text('utf8'))
for k in ['wording','source','source_sha256','font','font_sha256','font_size','caption_color','opacity_method']:assert old[k]==new[k]
for a,b in zip(old['frames'],new['frames']):
 for k in ['index','source_pts','source_time_base','seconds','caption_opacity']:assert a[k]==b[k]
assert new['caption_bounds_half_open']==[213,442,425,456]
assert min(f['caption_background_min'] for f in new['frames'] if f['caption_opacity'])>=249
def audio(p):
 c=av.open(str(p));z=[(p.pts,p.dts,p.duration,str(p.time_base),hashlib.sha256(bytes(p)).hexdigest()) for p in c.demux(audio=0) if p.size];c.close();return z
assert audio(A/'jambanner_korean_caption_review_compatible.mp4')==audio(O/'jambanner_korean_caption_review_compatible.mp4')
(O/'revision_comparison.json').write_text(json.dumps({'previous_revision':str(A),'only_caption_design_change':'vertical translation upward2pixels','old_ink_bounds':[213,444,425,458],'new_ink_bounds':[213,442,425,456],'bottom_margin_pixels':24,'source_english_soft_gap_pixels':10,'minimum_source_background_channel_value_in_caption_bounds':249,'all209_picture_pts_and_opacity_identical':True,'wording_font_size_color_source_identical':True,'aac_packet_payloads_timestamps_duration_identical_to001':True,'design_status':'Conservative5percent bottom safe-area choice only; not user-approved or proven console capacity'},indent=2),'utf8')
print('revision comparison passed')
