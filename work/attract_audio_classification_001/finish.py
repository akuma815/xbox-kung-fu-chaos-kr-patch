import pathlib,json,hashlib,subprocess
O=pathlib.Path(__file__).parent;P=O.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,d):(O/n).write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf8')
a=json.loads((O/'asr_medium_raw.json').read_text()); print([(s['id'],s['start'],s['end'],s['avg_logprob'],s['no_speech_prob'],s['compression_ratio']) for s in a['segments']])
unc=[]
for s in a['segments']:
 typ='possible_spoken_overlay_unverified' if 59.9<=s['start']<70 else ('repeated_token_loop_unusable' if s['start']<59 else 'lyric_like_machine_guess_unverified')
 unc.append({'raw_segment_id':s['id'],'start':s['start'],'end':s['end'],'classification_hypothesis':typ,'status':'needs_human_review','translation_eligible':False,'caution':'No direct listening. Could be song vocal, game vocalization, effect or hallucination. Music identity does not settle words or prove speech absence.'})
save('uncertainty_review.json',{'segments':unc,'untranscribed_intervals':'All gaps and the tail remain semantically unclassified; no-token output does not prove no speech.'})
(O/'raw_transcript.txt').write_text('MACHINE ONLY, UNREVIEWED; not translation or accepted dialogue. Cumulative decoded PCM seconds.\n\n'+'\n'.join(f"[{s['start']:.3f}-{s['end']:.3f}] {s['text']}" for s in a['segments'])+'\n',encoding='utf8')
ff=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg']
cmd=[ff,'-hide_banner','-nostdin','-n','-threads','1','-i',str(O/'source_verified.wmv'),'-map','0:a:0','-vn','-af','atrim=start_sample=2888550:end_sample=3109050,asetpts=PTS-STARTPTS','-c:a','pcm_f32le','-threads','1',str(O/'review_65.5-70.5_native_float.wav')]
r=subprocess.run(cmd,capture_output=True,creationflags=0x08004000); assert r.returncode==0;(O/'review_snippet_decode.log').write_bytes(r.stderr)
save('review_snippet.json',{'command':cmd,'pcm_start_s':65.5,'pcm_end_s':70.5,'native_rate':44100,'native_channels':2,'sample_start':2888550,'sample_end':3109050,'encoding':'float32 PCM, preserves decoded float samples without lossy encoding; original WMV audio is already lossy','sha256':sha(O/'review_65.5-70.5_native_float.wav'),'purpose':'Human distinction of two unverified short candidates from licensed song vocals/effects, only if playback separately permitted. Not played or uploaded.'})
pins={}
for n in ['input_pins.json','comparison_input_pins.json']:pins.update(json.loads((O/n).read_text()))
for n in ['work/remaining_subtitle_scope_002/matrix.json','work/remaining_subtitle_scope_002/REPORT.md','work/intro_en_audio_classification_001/REPORT.md']:
 pins[str(P/n)]=sha(P/n)
m=json.loads((O/'model_pins.json').read_text()); T=P/'work/local_asr_tooling_001'
checks={p:sha(pathlib.Path(p))==h for p,h in pins.items()}
checks.update({str(T/'models/medium.en'/m['revision']/f['file']):sha(T/'models/medium.en'/m['revision']/f['file'])==f['sha256'] for f in m['files']})
checks['target_extent_copy']=sha(O/'source_verified.wmv')=='9cee252aaf8822193849dbdbeb3c99b820e133f5519fd6095ac1d8ebf205d0a7'
save('final_integrity.json',{'all_unchanged':all(checks.values()),'checks':checks,'additional_evidence_hashes':pins});assert all(checks.values())
print('ASR execution',a['wall_seconds'],a['execution']);print('snippet',sha(O/'review_65.5-70.5_native_float.wav'))
