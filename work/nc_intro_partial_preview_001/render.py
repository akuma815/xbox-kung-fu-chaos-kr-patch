import sys,pathlib,json,hashlib,subprocess,math,ctypes
from fractions import Fraction
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=P/'work/nc_intro_partial_preview_001'
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av,numpy as np
from PIL import Image,ImageDraw,ImageFont
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
S=P/'work/nc_intro_subtitles_001/source_verified.wmv'; D=P/'work/nc_intro_context_review_003/partial_korean_working_draft.json'; L=P/'work/nc_intro_partial_layout_001/layout_review.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(S)=='4584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91'
assert sha(D)=='9be5f25c81fdd2d75254d59a24bb50cf4e43ab6acce5dcb11f72fb24443f85b8'
layout=json.loads(L.read_text('utf-8'));draft=json.loads(D.read_text('utf-8'));font=pathlib.Path(layout['font']);assert sha(font)==layout['inputs']['font_sha256']
F=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg']
inputs={str(p):sha(p) for p in [S,D,L,font]}
cues=layout['cues'];held=[c for c in draft['cues'] if c['korean_working_proposal'] is None]
for c in cues:assert c['unchanged_original_text']==next(d['korean_working_proposal'] for d in draft['cues'] if d['cue_id']==c['cue_id'])
subtitlefont=ImageFont.truetype(str(font),32);headerfont=ImageFont.truetype(str(font),20)
header=Image.new('RGB',(640,40),(24,29,37));ImageDraw.Draw(header).text((320,20),'검토용 부분 자막 · 게임 미적용',font=headerfont,anchor='mm',fill=(255,219,128))
fps=Fraction(30000,1001); audio_end=23.079954648526076; n=math.ceil(audio_end*fps)+1
V=O/'nc_intro_partial_review.mp4'
args=[F,'-hide_banner','-nostdin','-n','-threads','2','-f','rawvideo','-pixel_format','rgb24','-video_size','640x408','-framerate','30000/1001','-i','pipe:0','-threads','2','-i',str(S),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-threads','2','-c:a','aac','-b:a','192k','-ar','44100','-map_metadata','-1','-metadata','title=Developer partial Korean subtitle review - NOT APPLIED TO GAME','-movflags','+faststart',str(V)]
log=(O/'encode.log').open('wb');proc=subprocess.Popen(args,stdin=subprocess.PIPE,stderr=log,stdout=subprocess.DEVNULL,creationflags=0x08000000|0x00004000)
c=av.open(str(S));c.streams.video[0].codec_context.thread_count=2; it=iter(c.decode(video=0));records=[];last=None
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
