import pathlib,json
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');B=P/'work/nc_intro_partial_preview_001';O=P/'work/nc_intro_partial_preview_002'
s=(B/'render.py').read_text('utf-8-sig').replace("O=P/'work/nc_intro_partial_preview_001'","O=P/'work/nc_intro_partial_preview_002'")
s=s.replace("D=P/'work/nc_intro_context_review_003/partial_korean_working_draft.json'","D=P/'work/nc_intro_user_feedback_draft_001/seven_cue_provisional_draft.json'").replace('9be5f25c81fdd2d75254d59a24bb50cf4e43ab6acce5dcb11f72fb24443f85b8','24bc1c36724247b5380bea115d44bfd9a3b4549b8d996b62174c21821544a492')
insert='''
B=P/'work/nc_intro_partial_preview_001'
frozen=json.loads((B/'artifact_manifest.json').read_text('utf-8'))
for name,meta in frozen.items():assert sha(B/name)==meta['sha256'],name
from fontTools.ttLib import TTFont
cmap=TTFont(str(font)).getBestCmap(); fnt=ImageFont.truetype(str(font),32)
for d in draft['cues']:
 if d['group_number'] not in [2,8]:continue
 lines=d['proposed_lines']
 assert ' '.join(lines)==d['korean_working_proposal']
 details=[]
 for j,line in enumerate(lines):
  assert all(ord(ch) in cmap for ch in line)
  box=fnt.getbbox(line,stroke_width=2);x=round((640-(box[2]-box[0]))/2)-box[0];y=321-(len(lines)-1-j)*40-box[3]
  mask=Image.new('RGBA',(640,368));ImageDraw.Draw(mask).text((x,y),line,font=fnt,fill='white',stroke_width=2,stroke_fill='black'); bounds=mask.getbbox()
  assert bounds[0]>=32 and bounds[2]<=608 and bounds[1]>=18 and bounds[3]<=342,(line,bounds)
  details.append({'text':line,'draw_xy':[x,y],'actual_rgba_bounds':bounds})
 layout['cues'].append({'cue_id':d['cue_id'],'unchanged_original_text':d['korean_working_proposal'],'proposed_lines':lines,'line_details':details,'proposed_extended_media_pts_interval':d['presentation_media_pts_interval'],'provenance':'User approximate Korean meaning, not verified English','wording_approved':False,'new_timing_approved':False})
layout['cues'].sort(key=lambda c:c['cue_id'])
for d in draft['cues']:
 if d['group_number'] in [1,4,5,6,7]:
  old=next(c for c in layout['cues'] if c['cue_id']==d['cue_id']);assert old['proposed_extended_media_pts_interval']==d['presentation_media_pts_interval'] and old['proposed_lines']==d['proposed_lines']
'''
s=s.replace('inputs={',insert+'\ninputs={')
s=s.replace("held=[c for c in draft['cues'] if c['korean_working_proposal'] is None]","held=[c['source_bound_original_record'] for c in draft['cues'] if c['korean_working_proposal'] is None]")
s += "\nfor name,meta in frozen.items():assert sha(B/name)==meta['sha256'],name\n"
(O/'render.py').write_text(s,'utf-8')
v=(B/'verify.py').read_text('utf-8-sig').replace('if t>=20.845692:','if t>=22.88:').replace('All five lines remain provisional and three held groups have no captions.','All seven lines remain provisional and group 3 has no captions.').replace("'original_picture'])}","'original_picture'])}")
(O/'verify.py').write_text(v,'utf-8')
