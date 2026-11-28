# First-video discriminating ASR comparison 004

## Result
One unprompted large-v3 full-context pass adds limited discriminating machine evidence, not acoustic verification. It gives `combat`, `clan of ninja`, and `turn on the lights`. `on` receives strong within-model support; `clan` remains weak. The comeback/combat and ninja/ninjas alternatives persist across models. No candidate has been selected as source truth. All source-review and Korean eligibility gates remain unchanged, including the three null Korean cues. No audio listening was possible or claimed.

## Focused alternatives (PCM seconds, exact token probability)
- comeback/combat: small.en `combat` 5.84–6.22, .614928; medium.en `comeback` 5.86–6.26, .465357; large-v3 `combat` 5.76–6.10, .908235. Large-v3 agrees with small, but this does not disprove comeback. Keep unresolved.
- clan/plan: small.en `plan` 9.86–10.26, .399488; medium.en `clan` 9.92–10.26, .779246; large-v3 `clan` 9.74–10.12, .512522. Limited corroboration for clan, still unresolved.
- ninja/ninjas: small.en `ninja,` 10.40–10.70, .876387; medium.en `ninjas,` 10.48–10.82, .648179; large-v3 `ninja.` 10.34–10.62, .930264. Number/surface-form conflict remains. Do not silently regularize grammar.
- in: small.en .622334, medium.en .581925, large-v3 .974345 at 11.88–12.10. All output `in`; large-v3 adds stronger within-model support but no human/source verification.
- on/all: small.en `all` 21.50–21.92, .416118; medium.en `on` 21.52–21.94, .525664; large-v3 `on` 21.32–21.60, .991993. Useful additional candidate support for on, not proof. Keep unresolved pending direct source review.

Probabilities are not calibrated correctness and are not directly comparable across models. These are related Whisper models, not independent listeners. No majority voting or source-text promotion was performed. Full exact segment text, token IDs, average log probabilities, no-speech probabilities, word timestamps and probabilities are in asr_large_v3.json. Exact three-model word windows are in focused_comparison.json. Window selection includes any overlapping word, so the first large-v3 window also includes the next phrase's `The`; this is a boundary-overlap artifact, not an added phrase.

## Timing
Frozen input is 23.0341875 seconds, 16 kHz mono signed 16-bit PCM. It was decoded directly into float32 samples without trimming, stretching or rewriting the WAV. All new timestamps are PCM-relative. The pre-existing piecewise map in ../nc_intro_subtitles_001/pcm_media_pts_map.json remains authoritative as an estimate only and was hash-verified unchanged; no new presentation timing was adopted. Large-v3 word/segment alignment is often earlier than medium.en, including final segment start 20.32 versus 20.80. Those are model alignment differences, not proof of changed source timing. No subtitle display timings or SRTs were produced.

## Provenance and reproduction
Official source: https://huggingface.co/Systran/faster-whisper-large-v3
Pinned revision: edaa852ec7e145841d8ffdb056a99866b5f0a478
Model cache: ../local_asr_tooling_001/models/large-v3_comparison_004/edaa852ec7e145841d8ffdb056a99866b5f0a478
Model weights: 3,087,284,237 bytes; SHA-256 69f74147e3334731bc3a76048724833325d2ec74642fb52620eda87352e3d4f1, verified against the repository LFS hash.
The repository API snapshot and per-file URLs, sizes and hashes are model_api.json and model_manifest.json. All non-.gitattributes repository files were downloaded at this revision. License is MIT per pinned README/API card; copied existing official OpenAI Whisper and faster-whisper license texts and their provenance are included. No new packages were installed; existing faster-whisper 1.2.1 venv and its lock/installation records were reused.

Run `run_comparison.py prepare`, `download`, then `infer` with the existing tooling venv. This is documentation, not authorization for another pass. The download refuses an existing cache directory; inference refuses an existing inference_started.json so accidental repetition is prevented. build_comparison.py compares the frozen small/medium files with the new output without inference. Run through hidden Start-Process with stdout/stderr redirected to the supplied logs. One infer invocation occurred, with no expected-word prompt, no hotwords, English transcription, beam 5, temperature 0, VAD off and previous-text conditioning off. Offline/local-only flags and telemetry suppression were set before import. CTranslate2 CPU int8, two threads, one worker; no GPU use or configuration. Loading/inference elapsed 21.1083 seconds. Warnings in infer.stderr.log are deprecation warnings only.

## Resource and priority observations
Preflight: 18,697,388 KiB free physical memory, 33,138,152 KiB total visible memory, 718,408,200,192 bytes free on G:. Large model fit this budget. Observed inference working set 2,298,638,336 bytes, observed process PeakWorkingSet64 3,424,489,472 bytes, CPU time 34.30 seconds at a mid-run sample. These are sampled observations, not final peak/total measurements. No sustained monitoring overhead or extra passes were added.
The old ctypes priority pattern initially failed silently for the download child, which was observed Normal and corrected to BelowNormal with PowerShell while downloading. The reproducible script was then fixed with explicit Windows HANDLE signatures and checked return values. The inference child was verified BelowNormal; its venv launcher remained Normal and idle. Both processes ran hidden/no UI. No security settings or permissions were changed.

## Integrity and scope
PCM SHA-256: 0661afe1651e23b31313fafb200d2c95154142cf9d0fdac4b3da88dc53306b03
Frozen video SHA-256: 4584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91
input_hashes_before.json covers the complete existing first-video subtitle and context-review directories; input_integrity_after.json confirms they remain unchanged. All writes were limited to this new comparison directory and its newly named model cache. The frozen small/medium model directories were never opened for writing. Only public model files were downloaded; no audio, frames, game data or transcripts were transmitted externally. No audio playback, UI, focus, emulator, ISO, XBE, live HDD/EEPROM, other video, account, new package stack or title-material operations occurred.

## Smallest next source-review action
Stop automated full-clip comparisons here. A person capable of listening should review only the existing source spans 5.40–8.10, 8.20–13.20 and 20.70–23.0341875 PCM seconds (about 10 seconds total), prioritizing comeback/combat, clan/plan, ninja/ninjas and on/all. Use the unchanged piecewise map if listening to the video instead of PCM. Record the heard words and reviewer confidence, then decide whether any ambiguity still needs another independent source. This task did not create crops or play audio. Keep unresolved if the source itself remains unclear; do not fill null Korean cues on model confidence alone.
