import sys,pathlib,json,hashlib,subprocess,ctypes,math,ast,struct
from fractions import Fraction
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=P/'work/nc_intro_microsoft_wmv_candidate_001'; S=P/'work/nc_intro_subtitles_001/source_verified.wmv'
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av,numpy as np
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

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


A=P/'workspace/text/translation/nc_intro_user_approval_001.json';V=P/'work/nc_intro_complete_preview_003/nc_intro_complete_review.mp4'
assert sha(A)=='38be9723f39eb6fcb74c142a1847ae22d782e815c27939897546feeb895f72b0'
assert sha(V)=='f9b1c2d449a497ed36b0ac4b52ef7ab91501ab246465297c98f495e13d4504bd'
for path in [A,V,P/'work/nc_intro_complete_wmv_diagnostic_002/nine_card_q2.wmv']:pins[str(path)]=sha(path)
(O/'render_plan.json').write_text(json.dumps(dict(plan,inputs=pins,cue_bounds=bounds),ensure_ascii=False,indent=2),'utf-8')
args=json.loads((P/'work/nc_intro_complete_wmv_diagnostic_002/render_plan.json').read_text('utf-8'))['commands']['candidate'];args=args[:args.index('-map')]+['-map','[v]','-an','-c:v','rawvideo','-pix_fmt','yuv420p','-threads','1','-fps_mode','passthrough','-f','rawvideo',str(O/'rendered_i420.yuv')]
with (O/'render.log').open('wb') as log:
 proc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=log,creationflags=0x08000000|0x4000)
 blank=Image.new('RGBA',(640,368))
 for row in frames:proc.stdin.write((masks[row['subtitle_ids'][0]] if row['subtitle_ids'] else blank).tobytes())
 proc.stdin.close();assert proc.wait()==0
assert (O/'rendered_i420.yuv').stat().st_size==693*353280
(O/'render_command.json').write_text(json.dumps(args,indent=2))
print('Rendered 693 exact pre-encode pipeline frames',flush=True)
