import pathlib,json,hashlib,wave,numpy as np,collections
O=pathlib.Path(__file__).resolve().parent;P=O.parents[1];T=P/'work/local_asr_tooling_001'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(n,d): (O/n).write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf8')
a=json.loads((O/'asr_medium_raw.json').read_text());t=json.loads((O/'timing_summary.json').read_text());m=json.loads((O/'ffmpeg_audio_sample_map.json').read_text());v=json.loads((O/'ffmpeg_video_frames.json').read_text());s=json.loads((O/'source_stills.json').read_text());p=json.loads((O/'packet_and_decoded_times.json').read_text())
with wave.open(str(O/'audio_16k_mono.wav')) as w:x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)/32768
energy=[]
for i in range(0,len(x),8000):
 y=x[i:i+8000]; rms=float(np.sqrt(np.mean(y*y)));energy.append({'start':i/16000,'end':(i+len(y))/16000,'rms_dbfs':20*np.log10(max(rms,1e-12)),'peak':float(np.max(np.abs(y))),'exact_zero_fraction':float(np.mean(y==0))})
save('signal_energy_500ms.json',energy)
unc=[]
for z in a['segments']:
 reason='Unreviewed ASR; audio not listened to; no speaker identity or dialogue status established.'
 if z['id']==1:reason+=' Severe repeated-token loop, compression ratio 24.7778; possible music/non-speech hallucination. Entire span unintelligible/unresolved by this pass.'
 elif z['id']<=12:reason+=' Lyric-like wording and high no_speech_prob 0.7655; possible music/singing confusion or hallucination. All words disputed, not a verified song lyric or spoken line.'
 else:reason+=' Short interjection could be vocalization, sound effect interpretation or hallucination; needs human audio check.'
 unc.append({'raw_segment_id':z['id'],'start':z['start'],'end':z['end'],'review':'unresolved_machine_only','reason':reason,'low_probability_words':[w for w in z['words'] if w['probability']<0.5]})
unc.append({'start':57.72,'end':t['wav']['duration'],'review':'untranscribed_not_confirmed_silent','reason':'No ASR segment. Absence of recognized words is not evidence of silence or absence of dialogue.'})
save('uncertainty_review.json',unc)
raw='MACHINE ONLY, UNREVIEWED. Verbatim model text; not accepted dialogue. Time is ASR PCM seconds.\n\n'+'\n'.join('[%s - %s] %s'%(z['start'],z['end'],z['text']) for z in a['segments'])+'\n';(O/'raw_transcript.txt').write_text(raw,encoding='utf8')
pins=json.loads((O/'input_pins.json').read_text());intg={n:sha(pathlib.Path(n))==h for n,h in pins.items()};manifest=json.loads((O/'model_pins.json').read_text());M=T/'models/medium.en'/manifest['revision'];intg.update({str(M/f['file']):sha(M/f['file'])==f['sha256'] for f in manifest['files']});intg['source_extent_copy']=sha(O/'source_verified.wmv')=='fe02dd0d864e4c26664ce82f70a07ea2228a88e474ec7103f54c6a394f2b40eb';save('input_integrity_after.json',{'all_unchanged':all(intg.values()),'checks':intg});assert all(intg.values())
report='''# intro_en: single offline transcription evidence

## Result
One requested medium.en English pass is complete. No reliable dialogue transcript was established. All 14 raw segments remain machine-only and ineligible for translation/caption builds. The first 0–29.98 seconds are a pathological repeated “Oh, ho...” loop (compression ratio 24.7778). Segments 2–12 (29.98–56.02 s) contain lyric-like, semantically unstable guesses with no-speech probability 0.7655. “Boom!” (56.02–56.32) and “Got it!” (57.08–57.72) are also unverified, not accepted spoken dialogue. The untranscribed tail is not confirmed silence. I did not listen to or play the audio. Music/singing/effects contamination and hallucination are possibilities, not confirmed soundtrack identification.

The small next step is human classification of one short original-audio span near ASR 30–35 s, distinguishing singing/music from character speech before any wording correction. Do not translate the machine guesses or run another ASR pass automatically. The earlier nc_intro clip's three uncertainties remain open. Full localized movie insertion remains unselected.

## Exact source and consumers
Only video/intro_en.wmv was read from immutable original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso, offset 3433689088, length 17388981. Extent SHA-256 fe02dd0d864e4c26664ce82f70a07ea2228a88e474ec7103f54c6a394f2b40eb matches the adopted inventory and prior source evidence. Recorded whole-ISO hash is 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2; full ISO was not rehashed. source_identity.json retains exact FES text and hashes. Both attractmovie.fes and specialtrailer.fes line 4 select video\\intro; specialtrailer returns to specialfeatures. attractmovie names the later title screen as a return target, but this does not make intro_en a kfc_logo asset. No kfc_logo/title asset was opened. Declared routes do not prove runtime execution.

## Timing and source geometry
Nominal ASF duration is 71.091 s (play duration 77.577 minus 6.486 s preroll). Actual decoded native audio is 3,010,560 samples at 44,100 Hz = 68.2666667 s, including a final 2,048-sample (46.4399 ms) decoder flush with no original PTS. The ASR WAV contains 1,092,267 mono signed 16-bit samples at 16 kHz = 68.2666875 s. Its SHA-256 is d7bc945d24b7c973f53b4693e193f954b6e0216295a71c2021156f479a462b93. No padding to nominal duration or flush truncation was performed.

Audio first packet-derived frame PTS is 93/1000 s. FFmpeg filter first PTS is 4101/44100 s; final flush filter PTS is 3010537/44100 s (a decoder/filter timeline value, not original packet PTS). Packet timebase, raw PTS/DTS, sizes, offsets, all audio/video frames and flush markers are retained in packet_and_decoded_times.json. ffmpeg_audio_sample_map.json maps every decoded sample range to FFmpeg filter PTS and ASR cumulative time. These timelines are not interchangeable: account for the actual frame map rather than blindly adding one constant or using nominal container duration. Final resampling rounding is retained.

Both PyAV and installed FFmpeg decode 1,544 video images, first PTS 0, last PTS 65.198 s, final reported frame duration 0.033 s (reported interval endpoint 65.231 s, not verified runtime display end). Frame timing is nonuniform; do not derive clip length by dividing frame count by nominal 29.97 fps. Encoded geometry is 640x368, while FES rectangle is 640x360. No scaling, invented/repeated frames or runtime end-time claim is made.

## Scene context only
Eight stills were decoded from the exact verified source, with nearest actual frame PTS to requested 0/5/15/25/35/45/55/65 s. source_stills.json records actual PTS/index, file names and hashes; ffmpeg_video_frames.json and video_decode_and_stills.log independently match their indices and PTS. These images are source stills, not game-output edits. Sampled visuals show an opening logo card, characters fighting in a courtyard, a red-backed character-eye panel, further fighting, and an almost-black late frame with a red strip. This is sparse visual context, not a full visual review or proof of who speaks/sings.

## Execution, resource use and preservation
Existing Systran/faster-whisper-medium.en revision a29b04bd15381511a9af671baec01072039215e3, pinned faster-whisper 1.2.1, local_files_only, CPU int8, two CPU threads, one worker. Existing model file hashes checked before and after. Single call guarded by inference_started.json; no second run. HF offline/telemetry-disable/DO_NOT_TRACK flags were set, no download or remote audio service used. Exact settings: English/transcribe, beam 5, temperature 0, condition_on_previous_text false, word timestamps true, VAD false, no initial prompt. asr_medium_raw.json retains every raw segment field, token, word, probability and no-speech value unchanged; uncertainty_review.json is separate.

Python's actual inference process PID 10284 verified BELOW_NORMAL (16384) before model loading and at completion. The venv launcher PID 29352 itself was Normal, but performs no inference. Started hidden, no visible window or UI/focus/input. Measured inference wall time 40.1427 s, process CPU 78.7656 s. Mid-run OS sample records working set 1,381,257,216 bytes and peak working set so far 1,821,863,936 bytes. This is sampled resource evidence, not a claimed final maximum. Decode/FFmpeg processes were created hidden with BELOW_NORMAL and two threads. Logs contain only harmless deprecated _asdict warnings from raw serialization, no ASR/decode failure.

input_pins.json, model_pins.json, package_versions.json, input_integrity_after.json, scripts, command arrays and logs freeze reproducibility inputs. Source, FES/inventory/tool files and model hashes checked unchanged. Only this work directory was created/written. No source/prior transcript/model modifications, Korean prose, final captions, encoded movie, ISO patch, upload, installation, GPU setup, account, emulator/live HDD/EEPROM, title edits or UI operation occurred. Artifact hash manifest excludes itself to avoid a self-reference. This directory contains local source media; it is not a distributable patch and must not be published as one.

## Verbatim raw transcript
See raw_transcript.txt and asr_medium_raw.json for full unmodified output including the long repeated first segment. All words remain unresolved. See uncertainty_review.json for per-segment flags and low-probability words. signal_energy_500ms.json is numeric signal evidence only and cannot classify speech/music/silence semantically.
'''
(O/'REPORT.md').write_text(report,encoding='utf8')
save('artifact_hashes.json',{p.name:{'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(O.iterdir()) if p.is_file() and p.name!='artifact_hashes.json'})
print('report sha256',sha(O/'REPORT.md'));print('raw asr sha256',sha(O/'asr_medium_raw.json'));print('manifest sha256',sha(O/'artifact_hashes.json'));print('packet counts',collections.Counter(z['stream'] for z in p['packets']) if False else 'see packet JSON')
