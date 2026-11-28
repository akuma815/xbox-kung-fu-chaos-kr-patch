# GLOBAL five-star speech: bounded transcription 001

## Result
Five additional GLOBAL five-star alternatives 01–05, 19.362539683 encoded seconds, each received exactly one local ASR pass. These are rotating alternatives, not consecutive dialogue. No older scene-specific clip was retranscribed. This closes only machine hypothesis generation for this five-member family, not hearing review, all GLOBAL endings, all ending speech, or whole-game coverage.
All results are machine_only_unreviewed and translation_eligible=false. No direct hearing, speaker identification, English correction, Korean drafting, SRT creation, product adoption, audio playback, or runtime verification occurred. Exact raw model strings, tokens, word scores and PCM-relative times are preserved in *_asr_raw.json. ASR timestamps below are not subtitle timing or runtime onset.

## Full English hypotheses and finite review questions

### 5star_01
- 0.000–1.560 s: " My movie is gonna be a masterpiece!"
- 1.960–3.520 s: " You must be very proud of my work!"
Review: Confirm "gonna" rather than silently expanding it, and whether the second phrase is exactly "very proud of my work".
Word probabilities (not calibrated accuracy): " My" 0.874358, " movie" 0.994278, " is" 0.986560, " gonna" 0.720350, " be" 0.988047, " a" 0.997180, " masterpiece!" 0.991178, " You" 0.992789, " must" 0.998247, " be" 0.997481, " very" 0.937962, " proud" 0.999708, " of" 0.999246, " my" 0.997590, " work!" 0.999640
Segment uncertainty: 1: avg_logprob -0.267275118, no_speech_prob 0.007878768; 2: avg_logprob -0.267275118, no_speech_prob 0.007878768
Inference wall 5.024148 s; CPU 10.140625 s.
Native 83968 samples / 22050 = 3.808072562358 s. Resampled 60930 samples / 16000 = 3.808125000000 s. Decoder flush 0; resampler flush 17 samples.

### 5star_02
- 0.000–3.400 s: " Did you see what I told you to do? If you were any better, you would be me!"
Review: Check the entire opening "Did you see what I told you to do?" against the original audio. Do not repair its wording from context; also confirm "If you were any better".
Word probabilities (not calibrated accuracy): " Did" 0.895704, " you" 0.964680, " see" 0.997561, " what" 0.996759, " I" 0.968847, " told" 0.994946, " you" 0.996599, " to" 0.996296, " do?" 0.998537, " If" 0.969199, " you" 0.998337, " were" 0.765145, " any" 0.994481, " better," 0.994524, " you" 0.985767, " would" 0.988362, " be" 0.998216, " me!" 0.957999
Segment uncertainty: 1: avg_logprob -0.169653176, no_speech_prob 0.003726630
Inference wall 5.188066 s; CPU 10.359375 s.
Native 81920 samples / 22050 = 3.715192743764 s. Resampled 59444 samples / 16000 = 3.715250000000 s. Decoder flush 0; resampler flush 17 samples.

### 5star_03
- 0.000–3.600 s: " I liking your styling! You make this very great director a very proud man!"
Review: Confirm the unusual exact wording "I liking your styling" and "this very great director" rather than normalizing grammar.
Word probabilities (not calibrated accuracy): " I" 0.927768, " liking" 0.684830, " your" 0.984734, " styling!" 0.991733, " You" 0.980146, " make" 0.988927, " this" 0.993660, " very" 0.980729, " great" 0.989915, " director" 0.949985, " a" 0.975382, " very" 0.978783, " proud" 0.997480, " man!" 0.981413
Segment uncertainty: 1: avg_logprob -0.204088013, no_speech_prob 0.003051929
Inference wall 4.980147 s; CPU 9.968750 s.
Native 85504 samples / 22050 = 3.877732426304 s. Resampled 62043 samples / 16000 = 3.877687500000 s. Decoder flush 0; resampler flush 15 samples.

### 5star_04
- 0.000–3.560 s: " If Hollywood dogs come barking at your door, tell them Shao Ting is my master!"
- 3.840–3.980 s: " Woof!"
Review: Confirm the proper-name hearing/spelling represented as "Shao Ting", the possessive wording "Hollywood dogs", and the final "Woof!" interjection.
Word probabilities (not calibrated accuracy): " If" 0.902337, " Hollywood" 0.801082, " dogs" 0.881738, " come" 0.988818, " barking" 0.976068, " at" 0.991268, " your" 0.990090, " door," 0.998661, " tell" 0.955883, " them" 0.993831, " Shao" 0.525046, " Ting" 0.964061, " is" 0.993579, " my" 0.982256, " master!" 0.972623, " Woof!" 0.751117
Segment uncertainty: 1: avg_logprob -0.269310647, no_speech_prob 0.001608466; 2: avg_logprob -0.269310647, no_speech_prob 0.001608466
Inference wall 5.239579 s; CPU 10.453125 s.
Native 88256 samples / 22050 = 4.002539682540 s. Resampled 64041 samples / 16000 = 4.002562500000 s. Decoder flush 0; resampler flush 17 samples.

### 5star_05
- 0.000–3.760 s: " Oh joy! This is making my bank manager, I mean me, so happy!"
Review: Confirm the self-correction "my bank manager, I mean me" and the opening "Oh joy!" with the original audio.
Word probabilities (not calibrated accuracy): " Oh" 0.854120, " joy!" 0.820921, " This" 0.969571, " is" 0.996085, " making" 0.997868, " my" 0.993747, " bank" 0.958535, " manager," 0.935710, " I" 0.958652, " mean" 0.990724, " me," 0.873261, " so" 0.924951, " happy!" 0.987939
Segment uncertainty: 1: avg_logprob -0.229409844, no_speech_prob 0.001845878
Inference wall 4.995082 s; CPU 10.000000 s.
Native 87296 samples / 22050 = 3.959002267574 s. Resampled 63345 samples / 16000 = 3.959062500000 s. Decoder flush 0; resampler flush 17 samples.

## Source identity and decoder provenance
Source original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso. Recorded whole-image SHA-256 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2 was not recomputed. Original GLOBAL archive at ISO offset 111947776, size 19644416, SHA-256 7f06bbe0d9ec6126ad10f5ccffa60d749a71bcea4b3eec4b4afcfc5fd1dee64c was independently reread and verified. Its disc directory record, archive count 485, five-star folder count/member indices, five exact type-8 records, record-name hashes, offsets/sizes, member hashes and all inventoried code ranges were checked before extraction.
Prior inventory.json and next_5star_batch.json define the selection. The folder record, not a name scan, supplies the five-member denominator. Existing code evidence connects the rotating generic selector, alternating scene/global branch and archive-backed stream lookup. Those static facts do not establish the next actual runtime variant or timing. Thirty additional GLOBAL 3/4-star alternatives remain outside this ASR batch.
Full RIFF files retain fmt/data/spch chunks byte-identically. Xbox ADPCM tag 0x69, mono 22050 Hz, 36-byte blocks, four bits and 64 samples/block are asserted. PyAV 19.0.2 selects adpcm_ima_xbox, and every native sample count equals data_bytes/36*64. Generic IMA-WAV 65-sample decoding is not used.
Decode maps preserve packet hashes, positions, PTS/durations, flush packets, native frame source packets and PCM hashes, cumulative native/resampled intervals and final resampler flush. Variant 03 produces 62043 output samples and a 15-sample final flush; the others flush 17. Actual decoder/resampler output is retained without padding or assuming a universal rounding/flush rule. These sub-sample duration differences and timestamp boundaries are not a clock synchronization result. spch is retained binary metadata, not an established transcript.
- 5star_01: record 11588; archive +16209920; ISO 128157696; 47388 bytes; SHA-256 7678fdaf2dd9bf759ddeb87268618699eccb7b5acb0ad6b66fda72fcf76fae53.
- 5star_02: record 9292; archive +12888064; ISO 124835840; 46232 bytes; SHA-256 6afd1810cbfbcac1120d29bb3f7f06f44e926470e9b8e8874a673a23e55f4455.
- 5star_03: record 6772; archive +9177088; ISO 121124864; 48264 bytes; SHA-256 b830d0e93b592aa8f0feaca923b0c1b0788fa5410282a129a98dc4bd5aeabda4.
- 5star_04: record 4252; archive +5681152; ISO 117628928; 49804 bytes; SHA-256 c7e81142ddb3651dad786745e2c5228721b2b2ebd5e78440e9b646e3f3854ac6.
- 5star_05: record 1844; archive +1929216; ISO 113876992; 49256 bytes; SHA-256 e9c36e0531e5be4b42d53f747c56dd9f5a2381402f70bb63e4d824b1caa6ab36.

## Execution and resource limits
Existing pinned Python 3.12.10 / faster-whisper 1.2.1 / PyAV 19.0.2 only. Systran/faster-whisper-medium.en revision a29b04bd15381511a9af671baec01072039215e3; all manifest files verified before load. model.bin SHA-256 11b220779aea4c6f3ce9d2549c8a95ea869ed84066864b999531ef53e594fe5b. Offline/local-files-only, no downloads or external transmission.
CPU int8, two threads, one worker. English forced, temperature 0, beam 5, word timestamps on, VAD off, previous-text conditioning off, no prompt. language_probability=1 is forced language, not detection. Scores are not independent correctness. No repeat/alternate model passes.
Model load 2.534053 s; load+inference wall 27.967580 s; CPU 54.640625 s. Actual process self-checks priority 16384 before imports and after inference, with all 54 independent approximately 0.5-second samples reporting BelowNormal.
Maximum sampled working set 1497374720 bytes; private bytes 1534595072; OS-reported peak working set high-water value 1821392896. The sampled peak is not a measured whole-system impact or guaranteed final-lifetime peak. Preflight resource record shows no other Python process and over 15 GB available RAM. Per-clip time and sampled memory are comparable to the prior bounded batch, so no escalation was needed.
inference_started.json guards against a second pass and binds run.py. Five raw outputs, execution.json and DONE confirm completion. stderr has only deprecation warnings. An initial preparation-only version assertion incorrectly expected PyAV 19.0.0; the existing prior pin was checked as 19.0.2 and the assertion corrected before successful extraction and any ASR. No install or environment change occurred.

## Integrity and reproduction
Run the existing work/local_asr_tooling_001/venv/Scripts/python.exe with -B work/global_5star_speech_transcription_001/verify_artifacts.py. It checks source archive/directory/selected members/code, prior input hashes, every frozen output, decode accounting, model files and one-pass evidence without importing ASR or decoding. Do not rerun run.py infer; its guard intentionally refuses.
Input pins freeze every file in the two prior transcription directories and GLOBAL inventory directory, plus dependencies and tooling manifests. All were rechecked after processing. Only this new work directory was written; game/ISO, prior work, titlemovie, crates, UI/focus/input, emulator, HDD and EEPROM were untouched.
Next gate is hearing review or an authoritative exact transcript for the finite questions above. No automatic Korean drafting or caption timing adoption. Runtime selected-variant, audible onset/end, pause/stop and caption-clearance checks require separately authorized runtime work.
