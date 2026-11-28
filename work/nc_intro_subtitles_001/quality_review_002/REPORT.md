# First clip quality review 002

## Result and review files
One unprompted medium.en pass produces better candidate readings, not an acoustically verified transcript. No listening or human approval occurred. Raw output: asr_medium.json. Minimal eight-cue review: review_transcript.txt/json and English SRT files. Marked files bracket uncertain words; raw files preserve exact model spelling and punctuation. All cues remain machine_only_unreviewed, translation_eligible=false. These are not presentation-ready subtitles or Korean drafts.

## Competing readings (PCM-relative seconds)
- 5.86–6.26: medium “comeback”, probability .4654; small “combat”, .615. Review context 5.40–8.10. Neither high-confidence. Do not insert an article into “I make comeback”.
- 9.92–10.26: medium “clan”, .7792; small “plan”, .399. Medium “ninjas”, .6482, versus small “ninja”, .876. Review context 8.20–13.20.
- 12.00–12.26: medium “in”, .5819; small “in”, .622. Medium “picturesque”, .9320, versus small .666. Preposition remains uncertain.
- 21.52–21.94: medium “on”, .5257; small “all”, .416. Review context 20.70–23.0341875. Black-tail context supports “on”, but does not verify the sound.
- Both output singular “The star will fight”. Medium star .9569; small .718. Both omit an article before “mysterious”. Do not silently normalize grammar.
- Medium raw “kung-fu chaos” and small “Kung Fu Chaos” differ in orthography. Title capitalization is presentation normalization, not audio evidence.
- Word alignment is imperfect: medium “greatest” has zero duration; final “idiot” is only 22.76–22.80. Cue 4 starts 14.46 versus small 14.24. Phrase timings need review.

Probabilities are not calibrated correctness and cannot be compared across models to choose acoustic truth. Model-family agreement is not independent listening. No prompts or guessed words were supplied.

## Official model and local execution
Repository: https://huggingface.co/Systran/faster-whisper-medium.en
Pinned revision: a29b04bd15381511a9af671baec01072039215e3
License: MIT per model card.
Download: 1,530,459,085 bytes total; weights 1,527,904,330 bytes. Free drive space before download: 730,760,777,728 bytes.
Weights SHA-256: 11b220779aea4c6f3ce9d2549c8a95ea869ed84066864b999531ef53e594fe5b, matching maintainer LFS hash.
Manifest and API evidence: ../../local_asr_tooling_001/medium_model_manifest.json and medium_model_api.json. Existing faster-whisper 1.2.1 venv, dependency lock and official licenses reused; no new packages installed.
One full 23.0341875-second PCM pass: CPU int8, 2 threads, 1 worker, BELOW_NORMAL priority, beam 5, temperature 0, no VAD, no prompt, no previous-text conditioning. Offline/local_files_only and telemetry-disabled flags enabled. Loading plus inference: 12.3889 seconds. Script: ../../local_asr_tooling_001/transcribe_medium.py. All previous first-pass files hash-verified unchanged in prior_artifact_integrity.json.

## Bounded timing evidence
Source member SHA-256: 4584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91.
Existing PCM duration is 23.0341875 seconds. First decoded audio PTS is .0929932; final sample ends about 23.07995465. ASF nominal 26.199 seconds is not measured subtitle extent. Existing piecewise PCM/media timing map retained.
Existing ffmpeg 7.1 emitted 546 video frames, PTS 0 through 18.184. Last emitted picture is uniformly black: Y=16, U=128, V=128, zero standard deviation. This is decoder pixel-stat evidence, not playback observation.
PyAV 19 demux reports 689 video packets through PTS 22.954. All 143 packets after 18.184 contain exactly five bytes, hex 8effffff28. ffmpeg emits no new pictures for them. Last packet advertises 33 ms. This is consistent with holding black during late dialogue, but Xbox runtime behavior is not verified.
65 audio packets; last PTS is 23.034 with advertised 371 ms duration. Valid decoded samples end about 23.080, not 23.405. Do not equate packet duration with valid samples or stretch cues to nominal ASF duration. Remaining nominal-duration gap is unresolved container/runtime padding behavior.
Evidence: packet_times.json, video_frame_times.json, video_decode.log, video_tail_packets.json. Reproduction scripts are in the parent directory: inspect_video_timing.py and inspect_packets.py.

## Boundaries and next step
No uploads, external transcription, UI/audio playback, voice synthesis, firmware/EEPROM/emulator changes, other-clip ASR, Korean drafting or product builds. All generated media remains local. No more automatic whole-clip passes planned. Resolve flagged spans by listening or genuinely independent review when available, then author against a reviewed source transcript. External setup is not automatically necessary merely because hypotheses differ.
