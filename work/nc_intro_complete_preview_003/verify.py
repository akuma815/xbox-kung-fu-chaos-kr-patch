exec(compile(open(__file__.replace('verify.py','render.py'),encoding='utf-8-sig').read().split('inputs={')[0],'setup','exec'))
fps=Fraction(30000,1001);plan=json.loads((O/'render_plan.json').read_text('utf-8'));V=O/'nc_intro_complete_review.mp4'
def audio(file):
 c=av.open(str(file)); packets=[hashlib.sha256(bytes(p)).hexdigest() for p in c.demux(audio=0) if p.size];c.close();c=av.open(str(file));fs=list(c.decode(audio=0)); arr=np.concatenate([f.to_ndarray() for f in fs],axis=1); c.close();return fs,arr,packets
sf,sa,sp=audio(S);of,oa,op=audio(V)
assert oa.shape[1]-sa.shape[1]==1024
aligned=oa[:,1024:];corr=[float(np.corrcoef(sa[ch],aligned[ch])[0,1]) for ch in range(2)]; rms_ratio=[float(np.sqrt(np.mean(aligned[ch]**2)/np.mean(sa[ch]**2))) for ch in range(2)]
# Compare identical sample-index segments without replacing or resampling input.
windows=[]
for sec in [0,1,5,10,15,18,20,22]:
 a=int(sec*44100);b=min(a+44100,sa.shape[1]);windows.append({'source_concat_start_s':sec,'correlation_channels':[float(np.corrcoef(sa[ch,a:b],aligned[ch,a:b])[0,1]) for ch in range(2)]})
assert min(corr)>.98
mapping=json.loads((P/'work/nc_intro_subtitles_001/pcm_media_pts_map.json').read_text())['frames']; ostarts=np.cumsum([0]+[f.samples for f in of]);timing=[]
for m in mapping:
 idx=round(m['pcm_start_seconds']*44100)+1024;j=np.searchsorted(ostarts,idx,side='right')-1
 t=float(of[j].pts*of[j].time_base)+(idx-ostarts[j])/44100;timing.append({'source_pts':m['media_pts_seconds'],'mapped_preview_pts':t,'delta_ms':1000*(t-m['media_pts_seconds'])})
source_end=mapping[-1]['media_pts_seconds']+mapping[-1]['samples']/44100
out_end=float(of[-1].pts*of[-1].time_base)+of[-1].samples/44100
c=av.open(str(V));c.streams.video[0].codec_context.thread_count=1; vr=[]; chosen={0,50,150,300,370,465,515,536,550,570,600,645,690,692};thumbs=[]
for i,f in enumerate(c.decode(video=0)):
 t=float(f.pts*f.time_base);assert abs(t-plan['frames'][i]['preview_pts'])<1e-8
 a=f.to_ndarray(format='rgb24'); row={'index':i,'pts':t,'subtitles':plan['frames'][i]['subtitle_ids']}
 if i in chosen:
  name=f'preview_frame_{i:03d}_{t:.3f}s.png';f.to_image().save(O/name);row['screenshot']=name;thumbs.append((name,f.to_image()))
 if t>=22.88:assert a[40:,:,:].max()<=3
 vr.append(row)
c.close();assert len(vr)==693
# Held intervals contain no authored subtitle, checked for every rendered frame.
heldchecks=[]
for h in plan['held']:
 a=h['start_media_pts_estimate'];b=h['end_media_pts_estimate'];rows=[r for r in vr if a<=r['pts']<b];assert rows and all(not r['subtitles'] for r in rows);heldchecks.append({'cue_id':h['cue_id'],'range':[a,b],'frames_without_subtitle':len(rows)})
cuechecks=[]
for cue in plan['cues']:
 rows=[r for r in vr if cue['cue_id'] in r['subtitles']];cuechecks.append({'cue_id':cue['cue_id'],'first_pts':rows[0]['pts'],'last_pts':rows[-1]['pts'],'clear_pts':rows[-1]['pts']+float(1/fps),'frames':len(rows)})
result=subprocess.run([F,'-hide_banner','-nostdin','-threads','1','-i',str(V),'-map','0:v:0','-map','0:a:0','-f','null','-'],capture_output=True,creationflags=0x08000000|0x00004000);(O/'full_decode.log').write_bytes(result.stderr);assert result.returncode==0
sf2,sa2,sp2=audio(S);assert sp2==sp and np.array_equal(sa,sa2)
assert all(sha(pathlib.Path(k))==v for k,v in plan['inputs'].items())
report={'video':{'path':str(V),'mime':'video/mp4','bytes':V.stat().st_size,'sha256':sha(V),'dimensions':[640,408],'source_region':[0,40,640,408],'frames':693,'first_pts':vr[0]['pts'],'last_pts':vr[-1]['pts'],'end':23.1231,'max_original_picture_grid_delta_ms':max(abs(r['preview_pts']-r['source_picture_pts'])*1000 for r in plan['frames'] if r['original_picture'])},'audio':{'source_codec':'wmav2','preview_codec':'aac LC 192k','rate':44100,'channels':2,'source_samples_per_channel':sa.shape[1],'preview_samples_per_channel':oa.shape[1],'aac_leading_delay_samples':1024,'comparison':'Concatenated decoded source samples compared with AAC decoded samples after 1024-sample encoder priming. Lossy, NOT packet or PCM identity. No intentional gain, resampling, trimming, speed change or channel remix. Source PTS irregularities mapped into AAC packets; see sample-boundary timing.','correlation_channels':corr,'rms_ratio_channels':rms_ratio,'windows':windows,'source_valid_end':source_end,'preview_decoded_end':out_end,'source_pcm_float_planar_sha256_before_and_after':hashlib.sha256(sa.tobytes()).hexdigest(),'source_packet_payload_hashes_before_and_after':sp,'source_unchanged':True,'sample_boundary_timing':timing,'max_sample_boundary_delta_ms':max(abs(r['delta_ms']) for r in timing)},'cues':cuechecks,'held':heldchecks,'full_decode_exit':result.returncode,'source_and_pins_unchanged':True,'visual_samples':vr,'limits':['No listening or normal-speed playback performed; no transcription, translation, final sync or Xbox runtime approval.','Original 546 pictures retained one-to-one on 29.97fps grid; black tail explicitly held to preserve all late audio in a standard review proxy.','Eight source groups covered by nine provisional cards; no final wording or new synchronization approval.']}
(O/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf-8')
# Contact sheet from actual decoded final MP4, not source composites.
sheet=Image.new('RGB',(1280,448*math.ceil(len(thumbs)/2)),(235,235,235));dr=ImageDraw.Draw(sheet)
for i,(name,im) in enumerate(thumbs):
 x=(i%2)*640;y=(i//2)*448;sheet.paste(im,(x,y));dr.text((x+8,y+412),name,font=ImageFont.truetype(str(font),17),fill='black')
sheet.save(O/'actual_preview_contact_sheet.jpg',quality=90)
print(json.dumps({k:v for k,v in report.items() if k not in ['visual_samples','audio']},ensure_ascii=False,indent=2));print('audio',corr,rms_ratio,'end',out_end,'maxdelta',report['audio']['max_sample_boundary_delta_ms'])
