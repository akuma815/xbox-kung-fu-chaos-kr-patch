import sys,pathlib,json,hashlib,ctypes,subprocess
from fractions import Fraction
O=pathlib.Path(__file__).parent; P=O.parents[1]
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av,numpy as np
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,d):(O/n).write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')
S=P/'work/remaining_banner_classification_001/jambanner/source.wmv'
assert sha(S)=='4b76cfdbf9532ad10f112c8d4d708e05741c69135f29748c6a2e0f893bbad046'
frozen={str(p):sha(p) for dn in ['remaining_banner_classification_001','remaining_banner_followup_001','jambanner_caption_preview_001'] for p in (P/'work'/dn).rglob('*') if p.is_file()}
font=pathlib.Path(r'C:\Windows\Fonts\malgunbd.ttf'); text='Argonaut Games PLC 그룹 소속'
cmap=TTFont(str(font)).getBestCmap(); assert all(ord(c) in cmap for c in text)
fnt=ImageFont.truetype(str(font),14)
mask=Image.new('L',(640,480)); ImageDraw.Draw(mask).text((320,442),text,font=fnt,anchor='mt',fill=255)
bbox=mask.getbbox();assert bbox[1]>=440 and bbox[3]<=458 and bbox[0]>=32 and bbox[2]<=608
mask.save(O/'caption_mask.png');maskarr=np.array(mask)
c=av.open(str(S));c.streams.video[0].codec_context.thread_count=2
frames=[(f.pts,f.time_base,f.to_ndarray(format='rgb24')) for f in c.decode(video=0)];c.close()
assert len(frames)==209 and all(a.shape==(480,640,3) for _,_,a in frames)
# Contrast-based opacity matching uses the original text's core on white, before moving shadow.
stable=255-frames[132][2][414:429,170:472].mean(2); core=stable>35
ref=float(stable[core].mean())
opacity={i:float(np.clip(((255-frames[i][2][414:429,170:472].mean(2))[core].mean())/ref,0,1)) for i in range(124,132)}
V=O/'video_lossless.mp4';out=av.open(str(V),'w');st=out.add_stream('libx264rgb',rate=30);st.width=640;st.height=480;st.pix_fmt='rgb24';st.time_base=Fraction(1,1000);st.codec_context.time_base=Fraction(1,1000);st.codec_context.thread_count=2;st.options={'crf':'0','preset':'medium','bf':'0'}
rows=[];expected=[]
for i,(pts,tb,a) in enumerate(frames):
 op=opacity.get(i,1.0) if 124<=i<=193 else 0.0
 alpha=maskarr.astype(float)*op/255
 b=np.rint(a*(1-alpha[:,:,None])+110*alpha[:,:,None]).astype('uint8')
 assert np.array_equal(a[maskarr==0],b[maskarr==0])
 if not op:assert np.array_equal(a,b)
 # Background under the added text is nearly white for every caption picture.
 region=a[bbox[1]:bbox[3],bbox[0]:bbox[2]]
 rows.append({'index':i,'source_pts':pts,'source_time_base':str(tb),'seconds':float(pts*tb),'caption_opacity':op,'caption_background_min':int(region.min()) if op else None,'render_rgb_sha256':hashlib.sha256(b.tobytes()).hexdigest()})
 expected.append(b)
 f=av.VideoFrame.from_ndarray(b,format='rgb24');f.pts=pts;f.time_base=tb
 for packet in st.encode(f):out.mux(packet)
for packet in st.encode():out.mux(packet)
out.close()
F=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg']
M=O/'jambanner_korean_caption_review.mp4'
cmd=[F,'-hide_banner','-nostdin','-n','-threads','2','-i',str(V),'-threads','2','-i',str(S),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-threads','2','-map_metadata','-1','-metadata','title=Unapproved additive Korean affiliation caption - development review only','-movflags','+faststart',str(M)]
r=subprocess.run(cmd,capture_output=True,creationflags=0x08004000);(O/'encode_audio.log').write_bytes(r.stderr);assert r.returncode==0
c=av.open(str(M));decoded=list(c.decode(video=0));c.close();assert len(decoded)==209
chosen={0,123,124,126,129,132,135,138,180,193,194,195,208};thumbs=[]
for i,f in enumerate(decoded):
 assert float(f.pts*f.time_base)==rows[i]['seconds']
 a=f.to_ndarray(format='rgb24');assert np.array_equal(a,expected[i]),i
 if i in chosen:
  name=f'preview_{i:03d}_{rows[i]["seconds"]:.3f}s.png';Image.fromarray(a).save(O/name);thumbs.append((name,Image.fromarray(a)))
def audio(p):
 c=av.open(str(p));fs=list(c.decode(audio=0));c.close();return fs,np.concatenate([f.to_ndarray() for f in fs],axis=1)
sf,sa=audio(S);af,aa=audio(M)
# AAC encoder priming/alignment measured rather than assumed.
candidates=[]
for lag in range(0,2049):
 n=min(sa.shape[1],aa.shape[1]-lag)
 if n<=0:continue
 if lag%1==0:
  z=sa[0,80000:90000];w=aa[0,80000+lag:90000+lag];candidates.append((float(np.corrcoef(z,w)[0,1]),lag))
_,lag=max(candidates);n=min(sa.shape[1],aa.shape[1]-lag)
assert n==sa.shape[1]
aligned=aa[:,lag:lag+n];corr=[float(np.corrcoef(sa[ch],aligned[ch])[0,1]) for ch in range(2)];assert min(corr)>.98
starts=np.cumsum([0]+[f.samples for f in af]);timing=[];idx=0
for f in sf:
 if f.pts is not None:
  k=idx+lag;j=int(np.searchsorted(starts,k,side='right')-1);t=float(af[j].pts*af[j].time_base)+(k-starts[j])/44100
  timing.append({'source_pts':float(f.pts*f.time_base),'preview_pts':t,'delta_ms':1000*(t-float(f.pts*f.time_base))})
 idx+=f.samples
sheet=Image.new('RGB',(1280,510*((len(thumbs)+1)//2)),(230,230,230));d=ImageDraw.Draw(sheet)
for i,(name,im) in enumerate(thumbs):
 x=(i%2)*640;y=(i//2)*510;sheet.paste(im,(x,y));d.text((x+8,y+483),name,fill='black')
sheet.save(O/'decoded_contact_sheet.png')
assert all(sha(pathlib.Path(k))==v for k,v in frozen.items())
save('render_plan.json',{'wording':text,'status':'unapproved development additive proposal','source':str(S),'source_sha256':sha(S),'font':str(font),'font_sha256':sha(font),'font_size':14,'font_license_basis':'Existing Windows licensed font, already used by project previews; no font redistributed','caption_bounds_half_open':bbox,'caption_color':110,'source_text_soft_bottom':432,'gap_pixels':bbox[1]-432,'all_characters_present':True,'opacity_method':'Mean core-text contrast relative to clear frame132; frames124..131 measured, then1 until frame193; zero from194','frames':rows})
save('verification.json',{'output':str(M),'sha256':sha(M),'bytes':M.stat().st_size,'dimensions':[640,480],'decoded_frames':len(decoded),'source_timestamps_exact':True,'decoded_rgb_exact_to_composite':True,'outside_caption_mask_rgb_identical_to_source_all_frames':True,'caption_interval_seconds':[4.133,7.033],'last_caption_frame193_hold_seconds':0.600,'audio':{'codec':'AAC 192k lossy','source_samples':sa.shape[1],'preview_samples':aa.shape[1],'leading_alignment_samples':lag,'coverage_all_source_samples':True,'correlation_channels':corr,'rms_ratio_channels':[float(np.sqrt(np.mean(aligned[ch]**2)/np.mean(sa[ch]**2))) for ch in range(2)],'sample_boundary_timing':timing,'max_boundary_delta_ms':max(abs(x['delta_ms']) for x in timing),'source_audio_sha256':hashlib.sha256(sa.tobytes()).hexdigest()},'prior_files_unchanged':True,'prior_pins':frozen,'limitations':['No normal-speed viewing, listening, ASR, native WMV, game insertion, Xbox runtime, or human layout approval.','RGB lossless H.264 4:4:4 may not play in all hardware MP4 players.','Final black source picture held naturally by player while remaining audio finishes.','AAC is lossy, not source compressed audio or decoded PCM identity.']})
print(json.dumps({'output':str(M),'sha256':sha(M),'bbox':bbox,'opacity':opacity,'audio_lag':lag,'corr':corr,'max_audio_delta_ms':max(abs(x['delta_ms']) for x in timing)},indent=2))

