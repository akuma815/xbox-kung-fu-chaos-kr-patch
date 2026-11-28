import pathlib,json,hashlib
O=pathlib.Path(__file__).resolve().parent;P=O.parents[1];T=P/'work/intro_en_transcription_001'
a=json.loads((T/'asr_medium_raw.json').read_text());mp=json.loads((T/'ffmpeg_audio_sample_map.json').read_text())['frames'];rows=[]
for s in a['segments']:
 d={k:s[k] for k in ['id','start','end','no_speech_prob','avg_logprob','compression_ratio']};d['word_status']='Unverified machine guesses; not transcribed or translated in this classification';d['overlapping_native_sample_map_frames']=[f for f in mp if f['asr_end_seconds']>s['start'] and f['asr_start_seconds']<s['end']];rows.append(d)
(O/'asr_metadata_and_timing.json').write_text(json.dumps(rows,indent=2))
r=json.loads((O/'waveform_matches.json').read_text()); print(json.dumps(r[1]['windows'][:4],indent=2))
