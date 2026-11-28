import pathlib,json,hashlib
O=pathlib.Path(__file__).parent
v=json.loads((O/'verification.json').read_text('utf-8'))
v['visual_review']={'method':'Actual decoded MP4 stills and contact sheet visually inspected','all_five_cues_seen':True,'held_2_3_8_representative_frames_seen_blank':True,'camera_and_no_no_on_black_seen':True,'no_clipped_glyphs_in_inspected_frames':True,'normal_speed_playback_or_listening':False}
(O/'verification.json').write_text(json.dumps(v,ensure_ascii=False,indent=2),'utf-8')
files={p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in O.iterdir() if p.is_file() and p.name!='artifact_manifest.json'}
(O/'artifact_manifest.json').write_text(json.dumps(files,ensure_ascii=False,indent=2),'utf-8')
for name in ['nc_intro_partial_review.mp4','검토안내.txt','actual_preview_contact_sheet.jpg','preview_frame_050_1.668s.png','preview_frame_600_20.020s.png','preview_frame_645_21.521s.png']:print(name,files[name])
