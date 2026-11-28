import pathlib
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');B=P/'work/nc_intro_seven_cue_wmv_diagnostic_001';O=P/'work/nc_intro_complete_wmv_diagnostic_002'
old=(B/'build.py').read_text('utf-8-sig'); prefix=old.split('D=P/')[0].replace("O=P/'work/nc_intro_seven_cue_wmv_diagnostic_001'","O=P/'work/nc_intro_complete_wmv_diagnostic_002'")
setup=r'''
B=P/'work/nc_intro_seven_cue_wmv_diagnostic_001';D=P/'work/nc_intro_complete_review_draft_002/complete_eight_group_draft.json';R=D.with_name('nine_card_rendering_manifest.json')
assert sha(S)=='4584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91'
assert sha(D)=='f4dce6d7c980773626d20139cd4008516b6c94483ef2f901b96506c9da182263'
assert sha(R)=='40d17f3ac6a0e1eaf00cf9cef266e292ccea2f6435829c98e766b21f3c8420c0'
oldplan=json.loads((B/'render_plan.json').read_text('utf-8'));manifest=json.loads(R.read_text('utf-8'));cards=manifest['cards'];assert len(cards)==9
pins={str(S):sha(S),str(D):sha(D),str(R):sha(R),str(B/'artifact_manifest.json'):sha(B/'artifact_manifest.json')}
for name,meta in json.loads((B/'artifact_manifest.json').read_text('utf-8')).items():
 f=B/name;assert sha(f)==meta['sha256'];pins[str(f)]=sha(f)
fontpath=pathlib.Path(oldplan['font']);assert sha(fontpath)==oldplan['inputs'][str(fontpath)];pins[str(fontpath)]=sha(fontpath)
font=ImageFont.truetype(str(fontpath),32);cmap=TTFont(str(fontpath)).getBestCmap();cues=[];masks={};bounds=[]
for card in cards:
 prior=next((c for c in oldplan['cues'] if c['cue_id']==card['card_id']),None)
 if prior:
  assert prior['proposed_lines']==card['proposed_lines'] and prior['proposed_extended_media_pts_interval']==card['presentation_media_pts_interval'];cue=prior
 else:
  details=[]
  for j,line in enumerate(card['proposed_lines']):
   box=font.getbbox(line,stroke_width=2);x=round((640-(box[2]-box[0]))/2)-box[0];y=321-(len(card['proposed_lines'])-1-j)*40-box[3];details.append({'text':line,'draw_xy':[x,y]})
  cue={'cue_id':card['card_id'],'proposed_lines':card['proposed_lines'],'unchanged_original_text':card['korean_text'],'proposed_extended_media_pts_interval':card['presentation_media_pts_interval'],'line_details':details}
 assert ' '.join(cue['proposed_lines'])==card['korean_text'];cues.append(cue)
 im=Image.new('RGBA',(640,368));dr=ImageDraw.Draw(im)
 for line in cue['line_details']:
  assert all(ord(ch) in cmap for ch in line['text']);dr.text(tuple(line['draw_xy']),line['text'],font=font,fill='white',stroke_width=2,stroke_fill='black')
 box=im.getbbox();assert box[0]>=32 and box[2]<=608 and box[1]>=18 and box[3]<=342;masks[cue['cue_id']]=im;bounds.append({'cue_id':cue['cue_id'],'bounds':box});im.save(O/(cue['cue_id']+'_mask.png'))
frames=[]
for original in oldplan['frames']:
 row=dict(original);t=row['preview_pts'];row['subtitle_ids']=[c['cue_id'] for c in cues if c['proposed_extended_media_pts_interval']['start_seconds']<=t<c['proposed_extended_media_pts_interval']['end_seconds']];assert len(row['subtitle_ids'])<=1;frames.append(row)
for card in cards:
 inds=[r['index'] for r in frames if card['card_id'] in r['subtitle_ids']];assert inds==list(range(card['calculated_preview_frame_range']['first_inclusive'],card['calculated_preview_frame_range']['end_exclusive']))
plan={'frames':frames,'cues':cues,'held':[],'source_audio_valid_end':oldplan['source_audio_valid_end']}
F=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg']
base="tpad=stop_mode=clone:stop=147,setpts='if(gte(N,546),N*1001/(30000*TB),PTS)',fps=fps=30000/1001:round=near:eof_action=pass"
'''
body=r'''
commands={};blank=Image.new('RGBA',(640,368));fps=Fraction(30000,1001)
args=list(oldplan['commands']['seven_cue_q2']);args[-1]=str(O/'nine_card_q2.wmv');args[args.index('title=Development-only provisional seven-cue WMV diagnostic')]='title=Development-only nine-card Korean review WMV diagnostic'
assert args[args.index('-filter_complex')+1]=='[0:v]'+base+'[base];[base][1:v]overlay=shortest=1,format=yuv420p[v]'
# Exact prior control process shares source, tpad/grid, encoder q2, pixel format, codec/filter1thread, audio copy, ASF packet size/order. Only caption overlay and title differ.
controlcmd=oldplan['commands']['control_q2'];assert controlcmd[controlcmd.index('-filter_complex')+1]=='[0:v]'+base+',format=yuv420p[v]'
for key in ['-c:v','-q:v','-pix_fmt','-fps_mode','-c:a','-packet_size','-filter_complex_threads']:
 assert args[args.index(key)+1]==controlcmd[controlcmd.index(key)+1]
commands['candidate']=args
with (O/'candidate_encode.log').open('wb') as log:
 proc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=log,creationflags=0x08000000|0x4000)
 for row in frames:proc.stdin.write((masks[row['subtitle_ids'][0]] if row['subtitle_ids'] else blank).tobytes())
 proc.stdin.close();assert proc.wait()==0
assert all(sha(pathlib.Path(k))==v for k,v in pins.items())
(O/'render_plan.json').write_text(json.dumps(dict(plan,inputs=pins,commands=commands,cue_bounds=bounds,font=str(fontpath),font_size=32,control_reuse={'path':str(B/'control_q2.wmv'),'sha256':sha(B/'control_q2.wmv'),'exact_source_filter_codec_audio_packetization_equivalence_checked':True},policy='Development-only9cards/8groups. Existing7cards unchanged. New3a/3b review timing and meaning not final. No source-English verification, game/ISO/native-renderer or Xbox compatibility approval.',altered_pixel_policy='Whole video reencoded lossily; captions and codec background propagation permitted. Original546pictures one-to-one with at most1ms grid rounding;147 held-final-background pictures. No header/crop/scale; original WMA copy.'),ensure_ascii=False,indent=2),'utf-8')
print('candidate bytes',(O/'nine_card_q2.wmv').stat().st_size,sha(O/'nine_card_q2.wmv'),flush=True)
'''
(O/'build.py').write_text(prefix+setup+body,'utf-8')
v=(B/'verify.py').read_text('utf-8-sig').replace("'control':O/'control_q2.wmv','candidate':O/'seven_cue_q2.wmv'","'control':B/'control_q2.wmv','candidate':O/'nine_card_q2.wmv'")
v=v.replace('==7','==9').replace('chosen={0,50,150,300,465,515,536,550,570,600,645,690,692}','chosen={0,50,150,242,243,280,329,330,375,416,417,465,515,536,550,570,600,645,690,692}').replace('All captions provisional; group3 blank. No speech-meaning or final timing approval.','Nine review cards cover eight groups; no final whole-meaning or timing approval.')
(O/'verify.py').write_text(v,'utf-8')
