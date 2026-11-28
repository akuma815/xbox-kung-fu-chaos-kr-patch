# Adventure four-star alternatives: English working source

## Result and review status
These are two rotating alternatives, not consecutive lines. Exactly one medium.en pass per member was made, separately. No listening or speaker recognition was performed. All text remains machine-only, unreviewed and ineligible as final translated/subtitle source.

- `_01`: **That was amazing! Get it? AMAZING!**
- `_02`: **You took almost all the gold! Now give it back! It's mine!**

The best-supported machine words in `_01` are “was amazing! Get it?” (0.953–0.997). Opening “That” is 0.889; final “AMAZING!” is the weakest token group at 0.771. Review the final word, capitalization/emphasis, and intended joke before translation. Do not treat capitalization as acoustic evidence. In `_02`, “took almost all the gold! Now give it back! It's” is 0.967–1.000; “You” is 0.841 and “mine!” is 0.899. These are model probabilities, not calibrated correctness or human confirmation. There is no independently verified clear-word category.

Raw segments, token IDs, words, probabilities, average log probabilities, no-speech probabilities and ASR PCM-relative word times remain verbatim in `01_asr_raw.json` and `02_asr_raw.json`. Segment no-speech probabilities are 0.0039047 and 0.0076476; neither pass yielded an empty segment. VAD was disabled. Forced English language probability 1 is not independent language detection. ASR ends at 2.76 s / 3.04 s; the remaining PCM is not established silence, and these are not final caption boundaries.

## Source verification and role
Only the two assigned members were extracted from original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso. Its whole-image hash was not recomputed. The inventory disc directory entry was read back from the ISO and filename, sector and size checked. Archive extent 22917120 +391168 has SHA-256 99b4ce7b9ab9ffe9fc6e31ca6063e17424ca20ea7487c584b0eb362aa929cdb1. Each 28-byte member record was checked for exact relative name, full polynomial hash, type 8, sector and size before extraction. Both known member hashes match. Other archive members were not extracted or decoded.

- `_01`, ISO offset 22921216, 49416 bytes: 750a5e253aa33bd2494f3cec8c2193a73cdf0d2134c30da34c183e994e1d9f0a.
- `_02`, ISO offset 23265280, 41908 bytes: 241fe77e4c07889e1d85200ff212233ccae15a2b9b2022f93fba1b3119007402.

The existing frozen closing_speech_path_001 reports through ADDENDUM_003 establish the scene-specific grade-four selector at 0xB62D0..0xB62F5, two alternatives, one playback request, resident hashes 0x0B51C14B/0x0B51C14C, archive normalization and worker lifecycle. The path is conditional and alternates with the global-outro path; these are not claimed to be every ending or every completion. The filename/manager context supports a director-outro role; this pass makes no hearing-based personal/speaker identity claim. Native caption deployment remains independently unimplemented and unverified.

## Decoder and actual timing
Source tag 0x0069 is Xbox ADPCM, mono 22050 Hz, 36 bytes/block, 4 bits/sample, with fmt extension declaring 64 samples/block. Existing PyAV 19.0.2 / libavcodec 63.1.102 selects **adpcm_ima_xbox**. No header rewrite or PCM reinterpretation was used. Each 36-byte block yields 64 samples. `_01` data is 49248 bytes =1368 blocks; `_02` data is 41760 bytes =1160 blocks. Trailing spch chunks were retained in source copies but not treated as audio.

- `_01`: 87552 native samples, exactly 87552/22050 =3.9706122448979593 s. 16 kHz PCM: 63530 samples =3.970625 s. Last packet ends at native sample 87552; last native frame covers [87488,87552).
- `_02`: 74240 native samples, exactly 74240/22050 =3.3668934240362813 s. 16 kHz PCM: 53871 samples =3.3669375 s. Last packet ends at native sample 74240; last native frame covers [74176,74240).

The old approximately 4.03 s IMA-WAV decode cited by the prior plan is not the timing authority here. Ordinary IMA-WAV interpretation can produce 65 rather than 64 samples per block. Container stream-duration metadata is also not authoritative: `_01` reports 98496 timebase ticks, inconsistent with actual block/sample count. Use the frozen packet/frame maps and PCM samples, not this estimate.

`01_decode_map.json` and `02_decode_map.json` retain every packet position/hash/PTS/duration, every native frame's source packet, native PCM hash and cumulative sample range, and every resampled frame and output sample range. Many native block frames lack PTS; none were fabricated. The mapping uses cumulative native samples/22050 and ASR PCM samples/16000 from the same zero origin. Decoder flush packets yield zero samples. Resampler flush yields the final 16 /17 output samples; these are delayed output, not extra speech or a guessed silence tail. Resampled length includes integer rounding. This is offline PCM mapping, not audible-onset latency, game clock or runtime caption timing.

## Execution and resources
Existing pinned Systran/faster-whisper-medium.en revision a29b04bd15381511a9af671baec01072039215e3, verified all five local manifest files before loading. Model.bin SHA-256 11b220779aea4c6f3ce9d2549c8a95ea869ed84066864b999531ef53e594fe5b. No install, download or external audio transfer. CPU int8, two threads, one worker; model load 2.631 s, individual inference wall 4.649 /4.822 s; total load/inference wall 12.110 s and process CPU 22.906 s. Exact settings and versions are retained.

The hidden process self-set and verified Windows BELOW_NORMAL_PRIORITY_CLASS (16384) before imports/decoding/inference, and verified it again at completion. PID 13652 is the actual inference interpreter. The venv launcher PID 6568 was observed as Normal; that launcher did not execute model inference. Post-run external memory sampling missed the already-exited worker, so peak RAM is not measured. No claim of a sampled peak or measured system impact is made. Offline and telemetry-disable environment values are frozen. One-pass guard prevents rerunning inference in this directory. No expected wording prompt, alternative merging, playback or UI occurred.

## Smallest next review step and limits
Review these two short original alternatives locally, beginning with `_01`'s final word/joke and then the two low-probability boundary words in `_02`, or obtain an approved exact source transcript. Do not run another model automatically. After exact English review, translation can be prepared separately. Native caption hook/ABI/storage, independent text ownership, lifetime clear events, safe-area/font rendering and separately authorized runtime verification remain gates even if this text is accepted. This pass changes no Korean text, game assets, ISO, selection, overlay code, live HDD/EEPROM, emulator or other audio/title assets. All new files are under this work directory.

## Frozen artifacts
`source_identity.json`, input/model pins, package/decoder versions, raw ASR, source/PCM WAVs and decode maps preserve provenance. `inference_started.json` pins the exact run.py at inference start; `artifact_hashes.json` freezes every deliverable other than itself, and its hash is returned with this report. `verify_artifacts.py` checks those hashes and prior evidence inputs without rerunning inference. Source original archive and extracted member identities were checked again after processing. ASR/source copies are local review material, not distributable patch content.
