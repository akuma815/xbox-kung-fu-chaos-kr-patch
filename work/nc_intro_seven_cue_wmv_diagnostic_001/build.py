import sys,pathlib,json,hashlib,subprocess,ctypes,math,ast,struct
from fractions import Fraction
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=P/'work/nc_intro_seven_cue_wmv_diagnostic_001'; S=P/'work/nc_intro_subtitles_001/source_verified.wmv'
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av,numpy as np
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
D=P/'work/nc_intro_user_feedback_draft_001/seven_cue_provisional_draft.json'; R=P/'work/nc_intro_partial_preview_002/render_plan.json'
assert sha(S)=='4584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91'
assert sha(D)=='24bc1c36724247b5380bea115d44bfd9a3b4549b8d996b62174c21821544a492'
plan=json.loads(R.read_text('utf-8')); draft=json.loads(D.read_text('utf-8')); cues=plan['cues']; assert len(cues)==7
pins={str(S):sha(S),str(D):sha(D),str(R):sha(R)}
for directory in ['nc_intro_partial_preview_002','nc_intro_blacktail_diagnostic_002','nc_intro_blacktail_independent_001','nc_intro_insertion_preflight_001']:
 b=P/'work'/directory;m=b/'artifact_manifest.json';pins[str(m)]=sha(m)
 for name,meta in json.loads(m.read_text('utf-8')).items():
  if isinstance(meta,dict) and 'sha256' in meta:
   f=b/name;assert sha(f)==meta['sha256'],str(f);pins[str(f)]=sha(f)
fontpath=next(pathlib.Path(k) for k in plan['inputs'] if k.lower().endswith('.ttf')); assert sha(fontpath)==plan['inputs'][str(fontpath)];pins[str(fontpath)]=sha(fontpath)
font=ImageFont.truetype(str(fontpath),32);cmap=TTFont(str(fontpath)).getBestCmap();masks={};bounds=[]
for cue in cues:
 d=next(x for x in draft['cues'] if x['cue_id']==cue['cue_id']);assert cue['proposed_lines']==d['proposed_lines'];assert cue['proposed_extended_media_pts_interval']==d['presentation_media_pts_interval']
 im=Image.new('RGBA',(640,368));dr=ImageDraw.Draw(im)
 for line in cue['line_details']:
  assert all(ord(ch) in cmap for ch in line['text']);dr.text(tuple(line['draw_xy']),line['text'],font=font,fill='white',stroke_width=2,stroke_fill='black')
 box=im.getbbox();assert box[0]>=32 and box[2]<=608 and box[1]>=18 and box[3]<=342
 masks[cue['cue_id']]=im;bounds.append({'cue_id':cue['cue_id'],'bounds':box});im.save(O/(cue['cue_id']+'_mask.png'))
F=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg']
base="tpad=stop_mode=clone:stop=147,setpts='if(gte(N,546),N*1001/(30000*TB),PTS)',fps=fps=30000/1001:round=near:eof_action=pass"
commands={};blank=Image.new('RGBA',(640,368));fps=Fraction(30000,1001)
for name in ['control_q2','seven_cue_q2']:
 args=[F,'-hide_banner','-nostdin','-n','-threads','1','-i',str(S)]
 if name=='seven_cue_q2':args+=['-f','rawvideo','-pixel_format','rgba','-video_size','640x368','-framerate','30000/1001','-i','pipe:0','-filter_complex_threads','1','-filter_complex','[0:v]'+base+'[base];[base][1:v]overlay=shortest=1,format=yuv420p[v]']
 else:args+=['-filter_complex_threads','1','-filter_complex','[0:v]'+base+',format=yuv420p[v]']
 args+=['-map','0:a:0','-map','[v]','-c:v','wmv2','-q:v','2','-pix_fmt','yuv420p','-threads','1','-fps_mode','passthrough','-c:a','copy','-map_metadata','-1','-metadata','title=Development-only provisional seven-cue WMV diagnostic' if name=='seven_cue_q2' else 'title=Development-only uncaptioned q2 control','-metadata','comment=NOT APPLIED TO GAME; 147 added held pictures; no translation or runtime approval','-packet_size','20480',str(O/(name+'.wmv'))]
 commands[name]=args
 with (O/(name+'_encode.log')).open('wb') as log:
  proc=subprocess.Popen(args,stdin=subprocess.PIPE if name=='seven_cue_q2' else subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=log,creationflags=0x08000000|0x4000)
  if name=='seven_cue_q2':
   for row in plan['frames']:
    active=row['subtitle_ids'];assert len(active)<=1;proc.stdin.write((masks[active[0]] if active else blank).tobytes())
   proc.stdin.close()
  assert proc.wait()==0,name
 print(name,(O/(name+'.wmv')).stat().st_size,flush=True)
assert all(sha(pathlib.Path(k))==v for k,v in pins.items())
(O/'render_plan.json').write_text(json.dumps({'policy':'Development-only, all seven captions provisional; group3 blank; no final approval, insertion, game selection or runtime claim.','inputs':pins,'commands':commands,'font':str(fontpath),'font_size':32,'glyphs_all_present':True,'cue_bounds':bounds,'cues':cues,'frames':plan['frames'],'source_audio_valid_end':plan['source_audio_valid_end'],'altered_pixel_policy':'Only seven alpha masks intentionally alter source image; entire video re-encoded lossily. Codec propagation may change pixels outside glyph regions and outside cue times. No header, resizing or crop. Final source black held for147 additional pictures.','source_to_output_mapping':'Original546 decoded pictures in original order, mapped one-to-one to nearest30000/1001 grid, ASF millisecond quantization;147 held final pictures appended. Measure actual delta during verification.','held':plan['held']},ensure_ascii=False,indent=2),'utf-8')
