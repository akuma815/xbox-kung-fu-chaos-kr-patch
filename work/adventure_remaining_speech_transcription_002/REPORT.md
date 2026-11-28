# Remaining adventure closing alternatives: bounded transcription 002

## Result
Exactly three new scene-specific alternatives were processed, one pass each. These rotate within their grade, not sequential dialogue or every ending. Grade-four originals and evidence are preserved. This completes machine hypotheses for the five enumerated scene-specific adventure grade 3/4/5 alternatives, not reviewed source text, global outros, scene intros, or all ending coverage. The original story intro has three unresolved uncertainties; nothing here resolves them.

Raw segment strings below are verbatim, including leading spaces, punctuation and capitalization (JSON quoting is presentation only). No listening, speaker identification, English correction, translation, SRT creation, timing adoption or runtime verification occurred. All results remain machine_only_unreviewed and translation_eligible=false.

### 3star_01
- " You're pretty quick, but those vampires almost sucked you dry!"
- " Whoops!"
Review: Does the main phrase really say "sucked you dry", and is the separate final interjection "Whoops"? Also check the opening contraction.
Word probabilities (not calibrated accuracy): " You're" 0.872209, " pretty" 0.996243, " quick," 0.997974, " but" 0.994832, " those" 0.992196, " vampires" 0.900683, " almost" 0.988015, " sucked" 0.779186, " you" 0.997092, " dry!" 0.968942, " Whoops!" 0.838557
Segment uncertainty: segment 1: avg_logprob -0.346889553, no_speech_prob 0.004607360; segment 2: avg_logprob -0.346889553, no_speech_prob 0.004607360.
Inference wall 5.046429 s; process CPU 9.968750 s.

### 3star_02
- " Run, run, run! Oh phew, you made it out there alive!"
- " Whoa!"
Review: Confirm the opening repetitions and "Oh phew"/"Whoa" interjections, then the exact wording "out there alive" without silently repairing the grammar.
Word probabilities (not calibrated accuracy): " Run," 0.711120, " run," 0.965961, " run!" 0.981681, " Oh" 0.828018, " phew," 0.743177, " you" 0.992837, " made" 0.985909, " it" 0.997792, " out" 0.996650, " there" 0.992300, " alive!" 0.971149, " Whoa!" 0.747457
Segment uncertainty: segment 1: avg_logprob -0.288447733, no_speech_prob 0.011825236; segment 2: avg_logprob -0.288447733, no_speech_prob 0.011825236.
Inference wall 5.604447 s; process CPU 10.718750 s.

### 5star_01
- " Fearless tomb robbing! Now I don't have to pay those stupid vampires anymore!"
Review: Confirm "Fearless tomb robbing" before adopting wording or punctuation; the comparatively high scores are not independent correctness.
Word probabilities (not calibrated accuracy): " Fearless" 0.981135, " tomb" 0.921515, " robbing!" 0.900877, " Now" 0.982846, " I" 0.951677, " don't" 0.993359, " have" 0.994752, " to" 0.998913, " pay" 0.993946, " those" 0.979689, " stupid" 0.987844, " vampires" 0.981346, " anymore!" 0.947998
Segment uncertainty: segment 1: avg_logprob -0.184351010, no_speech_prob 0.017490437.
Inference wall 5.002884 s; process CPU 10.000000 s.

Raw JSON preserves every segment, word probability, token and PCM-relative timestamp. English is forced (language_probability=1 is not detection). No VAD, temperature 0, beam 5, no previous-text conditioning or expected-word prompt. Segment gaps and tails are not established silence. In 3star_02 the second run has a zero-length 0.34..0.34 word interval, a concrete reason not to adopt these word times as caption timing.

## Source identity and scope
Source: original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso; recorded whole-image SHA-256 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2 was not recomputed. Archive offset 22917120, size 391168, SHA-256 99b4ce7b9ab9ffe9fc6e31ca6063e17424ca20ea7487c584b0eb362aa929cdb1 was verified before and after. Disc directory entry name/sector/size was independently read back.
The actual archive header count is seven. Every 28-byte directory record, relative name, full polynomial hash, member extent and member SHA-256 matched the frozen inventory before extraction. Exact grade counts are 2/2/1; two other members are intros and were not extracted. Each selected record also passed type-8 and ISO offset checks. archive_member_inventory.json records all names, exact extents, hashes and record positions. Only the following three source RIFFs were written:

- adventure_closing_scene\ang_outro_3star_advcs_01.wav: record 668; archive +253952; ISO 23171072; 44064 bytes; SHA-256 3a6090da1bf853d2ca22747c4d31db8324c40819082c516fdb815d85a49d4a4b.
  data 43920 bytes = 1220 blocks = 78080 native samples /22050 = 3.541043083900 s. PCM 56657 samples /16000 = 3.541062500 s. spch 88 bytes retained. Decoder flush 0 samples; resampler flush 17 output samples.

- adventure_closing_scene\ang_outro_3star_advcs_02.wav: record 612; archive +120832; ISO 23037952; 46212 bytes; SHA-256 7111a01b3b555e82c70f8b8ebb1a37d533b63f4a3077ada5742cbbec1c6809a3.
  data 46080 bytes = 1280 blocks = 81920 native samples /22050 = 3.715192743764 s. PCM 59444 samples /16000 = 3.715250000 s. spch 76 bytes retained. Decoder flush 0 samples; resampler flush 17 output samples.

- adventure_closing_scene\ang_outro_5star_advcs_01.wav: record 696; archive +299008; ISO 23216128; 47668 bytes; SHA-256 49f94ad82b0a3a25b3f747918ea69212e11b62691d76bdc422923a978f03791b.
  data 47520 bytes = 1320 blocks = 84480 native samples /22050 = 3.831292517007 s. PCM 61301 samples /16000 = 3.831312500 s. spch 92 bytes retained. Decoder flush 0 samples; resampler flush 17 output samples.

closing_speech_path_001 REPORT through ADDENDUM_003 provides selector/normalization/ownership context: adventure row (2,1), counts 2/2/1, ang_outro_%dstar_%s_%02d, rotating per-grade counters. The scene-specific path alternates with a separate global path and has earlier special branches. This batch neither modifies nor validates the grade-four-only proposed caption design. spch is preserved binary metadata, not an established transcript; the prior metadata scope found fixed records in the grade-four pair only.

## Decoder and reproducibility
The complete RIFFs, including spch, are byte-identical to original members. fmt is Xbox ADPCM 0x0069, mono 22050 Hz, 36-byte blocks, 4 bits, extension 64 samples/block. Existing PyAV selects adpcm_ima_xbox and the actual native counts equal data_bytes/36*64 for every member. Generic IMA-WAV 65-sample decoding is not used.
Decode maps retain packet hashes/positions/PTS/durations and explicit flush packets, native frame source packet/PCM hashes/cumulative sample ranges, and resampled frame cumulative ranges with separate flush. ASR uses that exact 16 kHz mono PCM; rounding and final 17-sample resampler delayed output are retained, not guessed speech. Container duration is not timing authority. None of this establishes audible-onset latency or game clock alignment.

## Execution
Pinned existing official Systran/faster-whisper-medium.en revision a29b04bd15381511a9af671baec01072039215e3; all five manifest file hashes checked before model load. Model.bin SHA-256 11b220779aea4c6f3ce9d2549c8a95ea869ed84066864b999531ef53e594fe5b. Exact package and decoder versions are frozen. No installs, downloads, external transmission or GPU use.
CPU int8, two threads, one worker. Model load 2.641963 s; model load/inference wall 18.297730 s; process CPU 34.546875 s. The actual inference PID was 25380, self-verified Windows priority 16384 before imports and at completion, independently sampled as BelowNormal in all 35 samples.
Approximately 0.5-second process sampling observed maximum working set 1501904896 bytes and private bytes 1539371008 bytes. Windows PeakWorkingSet64 maximum observed 1821130752 bytes is the OS-reported process high-water mark at the last sample, not a measured whole-system impact or necessarily final lifetime peak. Raw sample timestamps/values are retained.
inference_started.json is a one-pass guard at the inference entry and pins run.py. All three outputs plus execution.json and DONE confirm finished inference; do not rerun it. stderr contains only API deprecation warnings.
All writes were within this new work directory. Previous grade-four artifacts and prior evidence are hash-pinned and rechecked. Game/ISO, model pins, product code, UI/input/audio playback, emulator, HDD/EEPROM and titlemovie were untouched.

## Verification and next decision
Run the existing local tooling Python with -B work/adventure_remaining_speech_transcription_002/verify_artifacts.py. This verifier only rereads frozen hashes, original archive/member records and model files; it never imports or runs ASR or decoding. finalize.py freezes this output, and integrity_after.json records the successful post-run source/input check.
Smallest next step is review of these exact original phrases, especially the flagged interjections and wording, or an authoritative exact source transcript. Do not automatically rerun models, produce Korean or adopt subtitle timing. Caption implementation and separately authorized runtime checks remain independent gates.
