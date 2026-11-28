# nc_intro localized dialogue review 001

## Result
French dubbed-audio machine transcription adds bounded support for a lead actor fighting ninja opponents, followed by a separate prediction that many will perish in cinematic agony. It does not establish English wording, clan versus plan, singular/plural ninja, or which participants die. Keep English group 3 unresolved and Korean translation/distribution ineligible. No Korean subtitle was written.

The French machine hypothesis is verbatim:
- PCM 8.38–11.00: ` Acteur principal combattre mysterieux clowns ninja.`
- PCM 11.42–13.92: ` Beaucoup periront au cours de cette agonie cinematographique.`

A cautious reading is “lead actor [to] fight mysterious ... ninja,” then “many will perish during this cinematic agony.” The raw output says `clowns`, not `clan`; do not silently correct it. Its word probability is 0.5084432810544968, and `ninja.` is 0.4439304769039154. These are uncalibrated model probabilities, not acoustic confirmation. The second sentence has an indefinite plural subject, not an explicit reference identifying the dying people. Its separate syntax weakens the need to force both actions onto one subject, but localized adaptation and recognition error remain possible. It does not verify the English “graphic death” formulation.

## Source and language applicability
The original disc inventory has three nc_intro members. Each bounded ISO member was re-read and matched the prior manifest SHA-256, including English. The three XDVDFS directory entries were independently checked for name, sector and size. No whole-ISO rehash was needed or performed. Existing source-profile ISO size/hash identity remains the baseline, not a newly computed whole-disc assertion.

French and German source WMV bytes and decoded 16 kHz mono signed-16 PCM are preserved here. Their PCM hashes differ from each other and the English baseline. Filenames initially suggested languages; the coherent French full output and German partial output support the dubbing interpretation without a listening claim. No audio was played.

French/German PCM duration is 23.498625 seconds, versus English 23.0341875. Do not apply the English 8.386–13.106 media window directly. The French target was located semantically in the full one-pass output, not by assuming shared timings. extraction_provenance.json preserves per-locale commands and 66 decoded-frame PTS mapping entries; those are presentation-time estimates, not runtime verification. Complete source videos and audio were retained, without title-movie access or cropping that could lose context.

## Inference and failure
Pinned Systran/faster-whisper-large-v3 revision edaa852ec7e145841d8ffdb056a99866b5f0a478, model SHA-256 69f74147e3334731bc3a76048724833325d2ec74642fb52620eda87352e3d4f1. All model-manifest files were checked before each process. Existing faster-whisper tooling only; no download or installation. CPU int8, two threads, one worker, local-only/offline, beam 5, temperature 0, no prompt, VAD disabled, prior-text conditioning disabled. Actual worker priority 0x4000 (BelowNormal), checked by ctypes and process observation. The idle venv launcher was Normal. Available RAM before inference was 17,212,744 KiB of 33,138,152 KiB; preceding CPU sample was 0%. Sampled first worker working set was 2,850,344,960 bytes, not a peak assertion.

German was attempted once and failed during fourth-segment console printing because cp949 could not encode U+00E4. No complete German inference JSON exists. The first three printed segments and error are explicitly recovered from tool output in de_stdout_recovered.log and de_stderr_recovered.log, and de_failure.json records the failure. No text for its target clause was invented or recovered. The corrected French-only script persists segments before printing and uses UTF-8; it completed once. No German retry was needed because French supplied new bounded relation evidence. No repeated English inference or hypothesis search occurred. Guards record both starts; the original failed script remains unchanged, alongside the corrected French-only script. French stderr contains deprecation warnings, not a failed run.

## Integrity and limitations
input_integrity_after.json confirms all 34 previous source/context pins and additional manifests unchanged. Source WMV, PCM, machine hypotheses, tokens, word alignments and settings remain separate from interpretations. No draft owned by another worker was modified. All new writes were limited to this review folder. No UI, focus/input, emulator, live HDD/EEPROM, title movie, crate, game/ISO mutation, external transfer, credentials or installation/download was used. This work is local analysis only and not a release or English transcription approval.
