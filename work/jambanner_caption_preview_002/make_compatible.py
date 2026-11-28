exec(compile((__import__('pathlib').Path(__file__).parent/'build_preview.py').read_text('utf-8-sig').split('V=O/')[0],'setup','exec'))
# Setup does no encode; frozen prior artifacts are read again. Final deliverable uses common 4:2:0 H.264.
source=O/'jambanner_korean_caption_review.mp4'; final=O/'jambanner_korean_caption_review_compatible.mp4'
F=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg']
cmd=[F,'-hide_banner','-nostdin','-n','-threads','2','-i',str(source),'-map','0:v:0','-map','0:a:0','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-threads','2','-fps_mode','passthrough','-enc_time_base','1:1000','-video_track_timescale','16000','-c:a','copy','-movflags','+faststart',str(final)]
r=subprocess.run(cmd,capture_output=True,creationflags=0x08004000);(O/'compatible_encode.log').write_bytes(r.stderr);assert r.returncode==0
c=av.open(str(source)); sf=list(c.decode(video=0));c.close();c=av.open(str(final));ff=list(c.decode(video=0));c.close();assert len(ff)==len(sf)==209
rows=[];thumbs=[]
for i,(a,b) in enumerate(zip(sf,ff)):
 assert a.pts*a.time_base==b.pts*b.time_base
 x=a.to_ndarray(format='rgb24').astype(float);y=b.to_ndarray(format='rgb24').astype(float);mse=float(((x-y)**2).mean());rows.append({'frame':i,'pts_seconds':float(b.pts*b.time_base),'rgb_mse':mse,'psnr':float(10*np.log10(255**2/mse)) if mse else None})
 if i in {123,124,126,129,132,135,138,180,193,194,195,208}:
  name=f'compatible_{i:03d}_{float(b.pts*b.time_base):.3f}s.png';b.to_image().save(O/name);thumbs.append((name,b.to_image()))
def apackets(p):
 c=av.open(str(p));z=[(p.pts,p.dts,p.duration,str(p.time_base),hashlib.sha256(bytes(p)).hexdigest()) for p in c.demux(audio=0) if p.size];c.close();return z
assert apackets(source)==apackets(final)
sheet=Image.new('RGB',(1280,510*((len(thumbs)+1)//2)),(230,230,230));d=ImageDraw.Draw(sheet)
for i,(name,im) in enumerate(thumbs):
 x=(i%2)*640;y=(i//2)*510;sheet.paste(im,(x,y));d.text((x+8,y+483),name,fill='black')
sheet.save(O/'compatible_decoded_contact_sheet.png')
r=subprocess.run([F,'-hide_banner','-nostdin','-threads','2','-i',str(final),'-f','null','-'],capture_output=True,creationflags=0x08004000);(O/'compatible_full_decode.log').write_bytes(r.stderr);assert r.returncode==0
v=json.loads((O/'verification.json').read_text('utf8'));v['compatible_preview']={'output':str(final),'bytes':final.stat().st_size,'sha256':sha(final),'codec':'H.264 yuv420p CRF16, AAC 192k','source_picture_timestamps_exact':True,'source_picture_count':209,'aac_packets_and_timestamps_identical_to_rgb_master':True,'full_decode_exit':r.returncode,'video_comparison_to_lossless_master':rows,'minimum_rgb_psnr':min(x['psnr'] for x in rows if x['psnr'] is not None),'limits':'Video is lossy and does not claim protected-pixel byte identity; lossless RGB master proves composite changed only caption mask.'};save('verification.json',v)
print(json.dumps(v['compatible_preview'],indent=2)[:750])
