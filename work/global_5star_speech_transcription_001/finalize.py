import pathlib,json,hashlib
O=pathlib.Path(__file__).resolve().parent
def load(n):return json.loads((O/n).read_text(encoding='utf-8-sig'))
questions=[
'Confirm "gonna" rather than silently expanding it, and whether the second phrase is exactly "very proud of my work".',
'Check the entire opening "Did you see what I told you to do?" against the original audio. Do not repair its wording from context; also confirm "If you were any better".',
'Confirm the unusual exact wording "I liking your styling" and "this very great director" rather than normalizing grammar.',
'Confirm the proper-name hearing/spelling represented as "Shao Ting", the possessive wording "Hollywood dogs", and the final "Woof!" interjection.',
'Confirm the self-correction "my bank manager, I mean me" and the opening "Oh joy!" with the original audio.'
]
report=['# GLOBAL five-star speech: bounded transcription 001','',
'## Result',
'Five additional GLOBAL five-star alternatives 01–05, 19.362539683 encoded seconds, each received exactly one local ASR pass. These are rotating alternatives, not consecutive dialogue. No older scene-specific clip was retranscribed. This closes only machine hypothesis generation for this five-member family, not hearing review, all GLOBAL endings, all ending speech, or whole-game coverage.',
'All results are machine_only_unreviewed and translation_eligible=false. No direct hearing, speaker identification, English correction, Korean drafting, SRT creation, product adoption, audio playback, or runtime verification occurred. Exact raw model strings, tokens, word scores and PCM-relative times are preserved in *_asr_raw.json. ASR timestamps below are not subtitle timing or runtime onset.',
'','## Full English hypotheses and finite review questions']
for i,m in enumerate(load('source_identity.json')['members']):
 n=m['suffix'];j=load(n+'_asr_raw.json');t=m['timing']
 report+=['','### '+n]
 for s in j['segments']:
  report += [f"- {s['start']:.3f}–{s['end']:.3f} s: "+json.dumps(s['text'],ensure_ascii=False)]
 report += ['Review: '+questions[i],
 'Word probabilities (not calibrated accuracy): '+', '.join(json.dumps(w['word'])+f" {w['probability']:.6f}" for s in j['segments'] for w in s['words']),
 'Segment uncertainty: '+'; '.join(f"{k+1}: avg_logprob {s['avg_logprob']:.9f}, no_speech_prob {s['no_speech_prob']:.9f}" for k,s in enumerate(j['segments'])),
 f"Inference wall {j['wall_seconds']:.6f} s; CPU {j['cpu_seconds']:.6f} s.",
 f"Native {t['native_samples']} samples / 22050 = {t['native_seconds']:.12f} s. Resampled {t['pcm_samples']} samples / 16000 = {t['pcm_seconds']:.12f} s. Decoder flush {t['decoder_flush_samples']}; resampler flush {t['resampler_flush_samples']} samples."]
report+=['','## Source identity and decoder provenance',
'Source original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso. Recorded whole-image SHA-256 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2 was not recomputed. Original GLOBAL archive at ISO offset 111947776, size 19644416, SHA-256 7f06bbe0d9ec6126ad10f5ccffa60d749a71bcea4b3eec4b4afcfc5fd1dee64c was independently reread and verified. Its disc directory record, archive count 485, five-star folder count/member indices, five exact type-8 records, record-name hashes, offsets/sizes, member hashes and all inventoried code ranges were checked before extraction.',
'Prior inventory.json and next_5star_batch.json define the selection. The folder record, not a name scan, supplies the five-member denominator. Existing code evidence connects the rotating generic selector, alternating scene/global branch and archive-backed stream lookup. Those static facts do not establish the next actual runtime variant or timing. Thirty additional GLOBAL 3/4-star alternatives remain outside this ASR batch.',
'Full RIFF files retain fmt/data/spch chunks byte-identically. Xbox ADPCM tag 0x69, mono 22050 Hz, 36-byte blocks, four bits and 64 samples/block are asserted. PyAV 19.0.2 selects adpcm_ima_xbox, and every native sample count equals data_bytes/36*64. Generic IMA-WAV 65-sample decoding is not used.',
'Decode maps preserve packet hashes, positions, PTS/durations, flush packets, native frame source packets and PCM hashes, cumulative native/resampled intervals and final resampler flush. Variant 03 produces 62043 output samples and a 15-sample final flush; the others flush 17. Actual decoder/resampler output is retained without padding or assuming a universal rounding/flush rule. These sub-sample duration differences and timestamp boundaries are not a clock synchronization result. spch is retained binary metadata, not an established transcript.']
for m in load('source_identity.json')['members']:
 s=m['source'];report+= [f"- {m['suffix']}: record {s['record_offset']}; archive +{s['offset']}; ISO {s['iso_offset']}; {s['size']} bytes; SHA-256 {s['sha256']}."]
e=load('execution.json');ss=load('resource_samples.json')
report+=['','## Execution and resource limits',
'Existing pinned Python 3.12.10 / faster-whisper 1.2.1 / PyAV 19.0.2 only. Systran/faster-whisper-medium.en revision a29b04bd15381511a9af671baec01072039215e3; all manifest files verified before load. model.bin SHA-256 11b220779aea4c6f3ce9d2549c8a95ea869ed84066864b999531ef53e594fe5b. Offline/local-files-only, no downloads or external transmission.',
'CPU int8, two threads, one worker. English forced, temperature 0, beam 5, word timestamps on, VAD off, previous-text conditioning off, no prompt. language_probability=1 is forced language, not detection. Scores are not independent correctness. No repeat/alternate model passes.',
f"Model load {e['model_load_wall_seconds']:.6f} s; load+inference wall {e['total_wall_seconds']:.6f} s; CPU {e['cpu_seconds']:.6f} s. Actual process self-checks priority 16384 before imports and after inference, with all {len(ss)} independent approximately 0.5-second samples reporting BelowNormal.",
f"Maximum sampled working set {max(s['working_set'] for s in ss)} bytes; private bytes {max(s['private_bytes'] for s in ss)}; OS-reported peak working set high-water value {max(s['peak_working_set'] for s in ss)}. The sampled peak is not a measured whole-system impact or guaranteed final-lifetime peak. Preflight resource record shows no other Python process and over 15 GB available RAM. Per-clip time and sampled memory are comparable to the prior bounded batch, so no escalation was needed.",
'inference_started.json guards against a second pass and binds run.py. Five raw outputs, execution.json and DONE confirm completion. stderr has only deprecation warnings. An initial preparation-only version assertion incorrectly expected PyAV 19.0.0; the existing prior pin was checked as 19.0.2 and the assertion corrected before successful extraction and any ASR. No install or environment change occurred.',
'','## Integrity and reproduction',
'Run the existing work/local_asr_tooling_001/venv/Scripts/python.exe with -B work/global_5star_speech_transcription_001/verify_artifacts.py. It checks source archive/directory/selected members/code, prior input hashes, every frozen output, decode accounting, model files and one-pass evidence without importing ASR or decoding. Do not rerun run.py infer; its guard intentionally refuses.',
'Input pins freeze every file in the two prior transcription directories and GLOBAL inventory directory, plus dependencies and tooling manifests. All were rechecked after processing. Only this new work directory was written; game/ISO, prior work, titlemovie, crates, UI/focus/input, emulator, HDD and EEPROM were untouched.',
'Next gate is hearing review or an authoritative exact transcript for the finite questions above. No automatic Korean drafting or caption timing adoption. Runtime selected-variant, audible onset/end, pause/stop and caption-clearance checks require separately authorized runtime work.']
(O/'REPORT.md').write_text('\n'.join(report)+'\n',encoding='utf8')
# Freeze deliverables. This finalizer and verifier are included; the manifest excludes itself.
def hp(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
pins=load('input_pins.json');assert all(hp(pathlib.Path(p))==h for p,h in pins.items())
(O/'integrity_after.json').write_text(json.dumps({'all_prior_inputs_unchanged':True,'file_count':len(pins)},indent=2),encoding='utf8')
(O/'artifact_hashes.json').write_text(json.dumps({p.name:hp(p) for p in sorted(O.iterdir()) if p.is_file() and p.name!='artifact_hashes.json'},indent=2),encoding='utf8')
