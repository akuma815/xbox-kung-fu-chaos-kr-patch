# attract_en: finite audio and visual classification

## Result
The exact video/attract_en.wmv is a licensed-song-backed action montage. Source waveform matching identifies the installed Kung Fu Fighting recording throughout all 32 tested consecutive four-second windows from decoded-audio 0 to 128 seconds. Fifteen source stills show fighting, multi-panel/replay-style visual treatment and an English ACTION graphic. This does not establish every sound, lyric, graphic or spoken overlay, and does not exclude any from localization scope.

One first-pass local English ASR produced 12 raw segments, all unreviewed. Two long repeated-token loops are unusable. Three short guesses at 59.96–60.96, 66.00–67.18 and 68.24–69.96 seconds are potential spoken-overlay candidates, not confirmed speech or words. Later guesses are lyric-like. No reliable dialogue transcript, Korean wording, subtitle approval or all-video completeness claim results.

No direct audio-listening capability was used or available in this tool workflow. There was no audio playback, UI, foreground window, focus change, xemu, HDD/EEPROM action, upload, install or title/mockup opening. Only this new work directory was written. All original and prior evidence files remain unchanged within the pinned checks.

## Source and reconciliation
The existing remaining_subtitle_scope_002 matrix and non_title_subtitle_plan_001 inventory agree on video/attract_en.wmv: original ISO offset 3312746496, length 35002159, SHA-256 9cee252aaf8822193849dbdbeb3c99b820e133f5519fd6095ac1d8ebf205d0a7. No preexisting attract_en media extract or ASR was found in the bounded work/extracted lookup. This pass extracted only that exact WMV extent into source_verified.wmv and checked its hash before decoding. The inherited full ISO identity is 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2; the whole ISO was not rehashed.

source_identity.json pins attractdemo.fes, whose VIDEO names video\attract at 640x480 with FILM_EFFECT_REPLAY_VIDEO. This establishes a declared consumer, not observed runtime playback. It is not kfc_logo. The initially adapted prepare script stopped on a stale intro consumer assertion after writing the new verified source copy; the assertion was corrected to attract and preparation completed before inference. No existing file was modified by this correction.

## Measured duration and timing
- Actual decoded audio: 5,777,408 samples at 44,100 Hz, 131.00698412698412 seconds, including 2,048 final flush samples without original packet PTS.
- Analysis WAV: 2,096,112 mono samples at 16 kHz, 131.007 seconds. SHA-256 a40dfb91f87a5bd1e83c033053e19d9a35280d832e77f36af42baaef78601bbd.
- Actual video: 3,817 decoded frames, 640x480, first PTS 0, last PTS 130.897 seconds with reported duration 0.033 seconds. Reported endpoint 130.930 seconds is not a runtime display-end measurement.
- Nominal ASF duration 133.971 seconds is not the measured decoded content length. Do not infer duration by frame count / nominal frame rate.
- packet_and_decoded_times.json retains packet coordinates and frame-to-packet provenance. ffmpeg_audio_sample_map.json maps native cumulative sample ranges to FFmpeg filter PTS; ffmpeg_video_frames.json retains video PTS. ASR and review-snippet seconds refer to cumulative decoded audio, not raw source PTS. Do not add one fixed offset without consulting the map.

## Music identity, not semantic listening
The only music candidates were the two licensed tracks already identified in the prior intro investigation. Both original ISO extents were read and their hashes matched the prior source identities. Credits and the finite source inventory are retained. No other music corpus was searched and intro_en was not retranscribed.

For each nonoverlapping 4-second attract audio window from 0 to 128 seconds, the script compares zero-mean normalized waveform correlation at 4 kHz mono against each complete source track using FFT cross-correlation. Exact command arrays, source coordinates, hashes and all results are saved in waveform_matches.json and decode_commands.json.

Kung Fu Fighting selects music position approximately attract time +11.912 seconds for every window. Absolute correlations range about 0.352 to 0.766. One window chooses a nearby inverse-polarity peak; the remaining positive peaks and coherent time alignment support the common recording identity, not sample-perfect synchronization. The Enter the Dragon candidate stays at absolute correlations about 0.040 to 0.084 with inconsistent positions. This result is much stronger than song naming based only on credits or guessed lyrics. Unlike intro_en's earlier edit change, these tested attract windows maintain one near-constant offset. The last 128–131.007 seconds were not song-matched by this fixed-window comparison.

The soundtrack is therefore not ordinary clean dialogue. Song recording presence cannot determine whether additional game voices or effects are mixed over it. Remaining residual audio was not perceptually classified, and no claim is made that music is the only signal.

## Visual content and graphic-text evidence
source_stills.json records exact source PTS, frame index and PNG hash for 15 nearest-frame samples requested at 0/5/15/25/35/45/55/65/75/85/95/105/115/125/130 seconds. The last request resolves to the final available frame at 130.897 seconds. contact_sheet.png arranges these in that order, row-major, three columns.

Opening/final samples are black. The 5.005-second frame has stylized partially obscured lettering; it is not fully transcribed here. At 15.015 seconds the word ACTION is legible over a set. Later samples show characters fighting on platforms, a grid of repeated character panels, scenic set changes, close-ups and transitions. These are sparse source-content observations, not a complete graphic-text inventory or proof of who makes any sound. None is a mockup or modified game visual.

## ASR limits and next discriminating review
Existing faster-whisper 1.2.1 / medium.en revision a29b04bd15381511a9af671baec01072039215e3 ran once, offline, CPU int8, two CPU threads, one worker, actual inference priority verified BELOW_NORMAL (16384), no GPU. Model hashes were checked before and after. English/transcribe, beam 5, temperature 0, no previous-text conditioning, word timestamps, no VAD, no prompt. Wall time 64.0914 seconds. inference_started.json prevents an automatic duplicate pass. Raw guesses and every token/word probability remain unchanged in asr_medium_raw.json; raw_transcript.txt is labeled machine-only. uncertainty_review.json is separate.

The 0–29.98 and 37.78–59.96 segments repeat tokens pathologically, with compression ratios 24.78 and 29.37. Their text is not evidence of actual dialogue. The three short 59.96–69.96 candidates share avg_logprob -0.8746 and no_speech_prob 0.7017. They could be overlays, song vocalizations, effects or hallucinations. Later lyric-like guesses also have substantial uncertainty. No ASR gap or untranscribed tail is confirmed silent or speech-free. Further equivalent ASR is not the missing evidence.

Smallest useful new review: 65.5–70.5 seconds of this exact attract clip, covering the two short 66.00–67.18 and 68.24–69.96 candidates. review_65.5-70.5_native_float.wav is a five-second stereo 44.1 kHz float32 PCM snippet trimmed by native decoded sample counts 2,888,550–3,109,050. It preserves those decoded float samples without additional lossy encoding; original WMV is already lossy. SHA-256 67d55f7b7fff67fa75364af315bb4f8b70968102d5b74b08e493c018e4ad7254. It was neither played nor uploaded. Human review, if separately permitted, should distinguish spoken character lines from song vocals/effects before attempting wording or Korean translation. This five-second review would not close the separate 59.96-second candidate or the rest of the montage. intro_en's existing 55.5–58.2-second question remains independent and was not repeated.

## Artifact boundaries
All files here are local investigation evidence, not approved translation/build inputs or redistributable game assets. final_integrity.json verifies pinned prior inputs, model files and target extent copy. artifact_hashes.json records final artifact sizes and SHA-256 hashes. No STATUS/README, originals, previous work, paused title movie/mockup, product image or emulator state was changed.
