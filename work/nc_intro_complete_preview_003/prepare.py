import pathlib
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');B=P/'work/nc_intro_partial_preview_001';O=P/'work/nc_intro_complete_preview_003'
s=(B/'render.py').read_text('utf-8-sig').replace("O=P/'work/nc_intro_partial_preview_001'","O=P/'work/nc_intro_complete_preview_003'").replace("D=P/'work/nc_intro_context_review_003/partial_korean_working_draft.json'","D=P/'work/nc_intro_complete_review_draft_002/complete_eight_group_draft.json'").replace('9be5f25c81fdd2d75254d59a24bb50cf4e43ab6acce5dcb11f72fb24443f85b8','f4dce6d7c980773626d20139cd4008516b6c94483ef2f901b96506c9da182263')
insert='''
M=P/'work/nc_intro_complete_review_draft_002/nine_card_rendering_manifest.json'
assert sha(M)=='40d17f3ac6a0e1eaf00cf9cef266e292ccea2f6435829c98e766b21f3c8420c0'
manifest=json.loads(M.read_text('utf-8'));old=json.loads((P/'work/nc_intro_partial_preview_002/render_plan.json').read_text('utf-8'))
frozen={}
for sub in ['nc_intro_partial_preview_001','nc_intro_partial_preview_002']:
 b=P/'work'/sub
 for name,meta in json.loads((b/'artifact_manifest.json').read_text('utf-8')).items():assert sha(b/name)==meta['sha256'];frozen[str(b/name)]=meta['sha256']
from fontTools.ttLib import TTFont
cmap=TTFont(str(font)).getBestCmap();fnt=ImageFont.truetype(str(font),32);cards=[]
for d in manifest['cards']:
 assert ' '.join(d['proposed_lines'])==d['korean_text']
 if d['group_number']!=3:
  c=next(c for c in old['cues'] if c['cue_id']==d['card_id']);assert c['unchanged_original_text']==d['korean_text'] and c['proposed_lines']==d['proposed_lines'] and c['proposed_extended_media_pts_interval']==d['presentation_media_pts_interval']
 else:
  details=[]
  for j,line in enumerate(d['proposed_lines']):
   box=fnt.getbbox(line,stroke_width=2);x=round((640-(box[2]-box[0]))/2)-box[0];y=321-(len(d['proposed_lines'])-1-j)*40-box[3];details.append({'text':line,'draw_xy':[x,y]})
  c={'cue_id':d['card_id'],'unchanged_original_text':d['korean_text'],'proposed_lines':d['proposed_lines'],'line_details':details,'proposed_extended_media_pts_interval':d['presentation_media_pts_interval']}
 for line in c['line_details']:
  assert all(ord(ch) in cmap for ch in line['text'])
  mask=Image.new('RGBA',(640,368));ImageDraw.Draw(mask).text(tuple(line['draw_xy']),line['text'],font=fnt,fill='white',stroke_width=2,stroke_fill='black');bounds=mask.getbbox();assert bounds[0]>=32 and bounds[2]<=608 and bounds[1]>=18 and bounds[3]<=342
 c['all_glyphs_and_safe_area_checked']=True;cards.append(c)
assert ' '.join(c['unchanged_original_text'] for c in cards if c['cue_id'].startswith('NCINTRO-M-003'))==next(c['korean_working_proposal'] for c in draft['cues'] if c['group_number']==3)
layout['cues']=cards
'''
s=s.replace('inputs={',insert+'\ninputs={').replace('[S,D,L,font]','[S,D,L,font,M]')
s=s.replace("held=[c for c in draft['cues'] if c['korean_working_proposal'] is None]","held=[]")
s=s.replace("for c in cues:assert c['unchanged_original_text']==next(d['korean_working_proposal'] for d in draft['cues'] if d['cue_id']==c['cue_id'])", "assert len(cues)==9")
s=s.replace('검토용 부분 자막 · 게임 미적용','전체 자막 검토본 · 게임 미적용').replace('nc_intro_partial_review.mp4','nc_intro_complete_review.mp4').replace('Developer partial Korean subtitle review','Developer complete-coverage Korean subtitle review').replace("'2'","'1'").replace('thread_count=2','thread_count=1')
s+='\nfor p,h in frozen.items():assert sha(pathlib.Path(p))==h\n'
(O/'render.py').write_text(s,'utf-8')
v=(P/'work/nc_intro_partial_preview_002/verify.py').read_text('utf-8-sig').replace('nc_intro_partial_review.mp4','nc_intro_complete_review.mp4').replace('300,465','300,370,465').replace('All seven lines remain provisional and group 3 has no captions.','Eight source groups covered by nine provisional cards; no final wording or new synchronization approval.').replace("'2'","'1'").replace('thread_count=2','thread_count=1')
(O/'verify.py').write_text(v,'utf-8')
