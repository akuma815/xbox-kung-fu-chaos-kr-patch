import pathlib,json,hashlib,subprocess,re,struct
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');W=P/'work';O=W/'nc_intro_gap_review_002';S=W/'nc_intro_subtitles_001/source_verified.wmv'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,d):(O/n).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
assert sha(S)=='4584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91'
inputs=[S,W/'nc_intro_subtitles_001/audio_16k_mono.wav',W/'nc_intro_subtitles_001/pcm_media_pts_map.json',W/'nc_intro_transcript_comparison_004/asr_large_v3.json',W/'nc_intro_locale_dialogue_review_001/fr_asr_large_v3.json'];before={str(p):sha(p) for p in inputs};save('input_hashes_before.json',before)
ff=json.loads((W/'non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg'];full=O/'english_source_stereo_f32.wav'
cmd=[ff,'-hide_banner','-nostdin','-threads','2','-i',str(S),'-map','0:a:0','-vn','-af','ashowinfo','-c:a','pcm_f32le','-threads','2',str(full)]
r=subprocess.run(cmd,capture_output=True,creationflags=0x08004000);(O/'decode.log').write_bytes(r.stderr);assert r.returncode==0
b=full.read_bytes();pos=12;chunks={}
while pos+8<=len(b):
 tag=b[pos:pos+4];n=struct.unpack_from('<I',b,pos+4)[0];chunks[tag]=b[pos+8:pos+8+n];pos+=8+n+(n%2)
fmt=chunks[b'fmt '];code,ch,rate,br,align,bits=struct.unpack_from('<HHIIHH',fmt);assert(ch,rate,bits,align)==(2,44100,32,8)
# Native decoded float samples, no downmix, resampling or enhancement.
a,z=339570,586530 # PCM 7.70 to 13.30; expand start to retain large-v3's 7.92 first word.
pcm=chunks[b'data'][a*align:z*align];assert len(pcm)==(z-a)*align
parts=[]
for tag,data in [(b'fmt ',fmt),(b'fact',struct.pack('<I',z-a)),(b'data',pcm)]:parts.append(tag+struct.pack('<I',len(data))+data+(b'\0' if len(data)%2 else b''))
body=b'WAVE'+b''.join(parts);clip=O/'nc_intro_group3_original_stereo_7p70-13p30.wav';clip.write_bytes(b'RIFF'+struct.pack('<I',len(body))+body)
frames=[];cum=0;selected=[]
for line in r.stderr.decode(errors='replace').splitlines():
 m=re.search(r'pts_time:([\d.]+).*rate:(\d+) nb_samples:(\d+)',line)
 if m:
  pts,rate0,n=float(m[1]),int(m[2]),int(m[3]);assert rate0==rate;fr={'decode_sample_start':cum,'decode_sample_end':cum+n,'media_pts_seconds':pts};frames.append(fr)
  lo,hi=max(cum,a),min(cum+n,z)
  if lo<hi:selected.append({'clip_pcm_start':(lo-a)/rate,'clip_pcm_end':(hi-a)/rate,'source_pcm_start':lo/rate,'source_pcm_end':hi/rate,'media_start':pts+(lo-cum)/rate,'media_end':pts+(hi-cum)/rate})
  cum+=n
assert cum*align==len(chunks[b'data'])
save('provenance.json',{'source':str(S),'source_sha256':sha(S),'decode':str(full),'decode_sha256':sha(full),'decoded_pcm_sha256':hashlib.sha256(chunks[b'data']).hexdigest(),'command':cmd,'format':{'wav_format_code':code,'rate':rate,'channels':ch,'bits':bits,'sample_type':'IEEE float32 little-endian stereo (native decoded samples)'},'clip':str(clip),'clip_sha256':sha(clip),'clip_pcm_sha256':hashlib.sha256(pcm).hexdigest(),'sample_start_inclusive':a,'sample_end_exclusive':z,'duration':(z-a)/rate,'source_pcm_range':[a/rate,z/rate],'requested_range':[8.2,13.3],'adjustment_reason':'Existing large-v3 begins The star at PCM7.92; start extended to7.70 to avoid cutting that subject. No listening claim.','exact_decoded_sample_slice':True,'media_segments':selected,'all_decoded_frame_pts':frames,'source_media_envelope':[selected[0]['media_start'],selected[-1]['media_end']],'note':'Normal speed, no enhancement/downmix/resampling/time stretch. Original-audio excerpt from source decode, not WMA packet identity. Piecewise PTS mapping retained; not runtime synchronized.'})
save('input_integrity_after.json',{'all_unchanged':all(sha(pathlib.Path(p))==h for p,h in before.items())})
print(str(clip));print(selected[0]['media_start'],selected[-1]['media_end'])
