import sys,pathlib,json,hashlib,subprocess,math,ctypes
from fractions import Fraction
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=P/'work/nc_intro_complete_preview_003'
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av,numpy as np
from PIL import Image,ImageDraw,ImageFont
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
S=P/'work/nc_intro_subtitles_001/source_verified.wmv'; D=P/'work/nc_intro_complete_review_draft_002/complete_eight_group_draft.json'; L=P/'work/nc_intro_partial_layout_001/layout_review.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(S)=='4584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91'
assert sha(D)=='f4dce6d7c980773626d20139cd4008516b6c94483ef2f901b96506c9da182263'
layout=json.loads(L.read_text('utf-8'));draft=json.loads(D.read_text('utf-8'));font=pathlib.Path(layout['font']);assert sha(font)==layout['inputs']['font_sha256']
F=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg']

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

inputs={str(p):sha(p) for p in [S,D,L,font,M]}
cues=layout['cues'];held=[]
assert len(cues)==9
subtitlefont=ImageFont.truetype(str(font),32);headerfont=ImageFont.truetype(str(font),20)
header=Image.new('RGB',(640,40),(24,29,37));ImageDraw.Draw(header).text((320,20),'전체 자막 검토본 · 게임 미적용',font=headerfont,anchor='mm',fill=(255,219,128))
fps=Fraction(30000,1001); audio_end=23.079954648526076; n=math.ceil(audio_end*fps)+1
V=O/'nc_intro_complete_review.mp4'
args=[F,'-hide_banner','-nostdin','-n','-threads','1','-f','rawvideo','-pixel_format','rgb24','-video_size','640x408','-framerate','30000/1001','-i','pipe:0','-threads','1','-i',str(S),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-threads','1','-c:a','aac','-b:a','192k','-ar','44100','-map_metadata','-1','-metadata','title=Developer complete-coverage Korean subtitle review - NOT APPLIED TO GAME','-movflags','+faststart',str(V)]
log=(O/'encode.log').open('wb');proc=subprocess.Popen(args,stdin=subprocess.PIPE,stderr=log,stdout=subprocess.DEVNULL,creationflags=0x08000000|0x00004000)
c=av.open(str(S));c.streams.video[0].codec_context.thread_count=1; it=iter(c.decode(video=0));records=[];last=None
for i in range(n):
 t=float(Fraction(i,1)/fps)
 if i<546:
  f=next(it); last=f.to_image();srcpts=float(f.pts*f.time_base)
 else: srcpts=18.184
 canvas=Image.new('RGB',(640,408));canvas.paste(last,(0,40));canvas.paste(header,(0,0));draw=ImageDraw.Draw(canvas);active=[]
 for cue in cues:
  iv=cue['proposed_extended_media_pts_interval']
  if iv['start_seconds']<=t<iv['end_seconds']:
   active.append(cue['cue_id'])
   for line in cue['line_details']:
    x,y=line['draw_xy'];draw.text((x,y+40),line['text'],font=subtitlefont,fill='white',stroke_width=2,stroke_fill='black')
 records.append({'index':i,'preview_pts':t,'source_picture_pts':srcpts,'subtitle_ids':active,'original_picture':i<546})
 proc.stdin.write(canvas.tobytes())
assert next(it,None) is None
proc.stdin.close();assert proc.wait()==0;log.close();c.close()
assert all(sha(pathlib.Path(k))==v for k,v in inputs.items())
(O/'render_plan.json').write_text(json.dumps({'inputs':inputs,'command':args,'python':sys.version,'av_version':av.__version__,'source_size':[640,368],'output_size':[640,408],'header_pixels':40,'original_picture_count':546,'output_picture_count':n,'source_audio_valid_end':audio_end,'mapping':'1x; original pictures 0..545 mapped one-to-one to nearest 30000/1001 grid; original final black picture held through audio tail; no crop or scale; audio retains input PTS via FFmpeg AAC encode.','cues':cues,'held':held,'frames':records},ensure_ascii=False,indent=2),'utf-8')
print(V, V.stat().st_size,sha(V))

for p,h in frozen.items():assert sha(pathlib.Path(p))==h
