# JAM affiliation caption: development review only

## Result
One proposed additive layout is ready for local review: `G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\jambanner_caption_preview_002\jambanner_korean_caption_review_compatible.mp4`.
SHA-256: 3ff5f02b47560330857676d9073441ca8bca3aa3ffc5ba989fd2fdbbda4be928; 1014803 bytes. Standard H.264 yuv420p CRF16 + AAC192k MP4, 640x480. No native WMV, ISO, game input or user state was changed. The wording/layout is unapproved and not distribution eligible.

Caption: **Argonaut Games PLC 그룹 소속**. The original English sentence, Just Add Monsters logo, character and moving shadow remain. Source WMV SHA-256: 4b76cfdbf9532ad10f112c8d4d708e05741c69135f29748c6a2e0f893bbad046.

## Revision002 conservative layout choice
Caption shifted upward2px, with a24px(5%) bottom margin. This is a chosen preview safe-area design, not user approval or proven console capacity. Revision001 remains unchanged. Exact wording/font14px/frame timing/fade are unchanged.

## Layout and timing
- Existing project-preview Windows font Malgun Gothic Bold (`malgunbd.ttf`),14px, gray110/255, centered. Font SHA-256 a541834fb9cdde9bd6d2c3ff1565cb0bb5ccf7a15e4e9daf2cb58d9b1cf282aa. All characters verified in cmap; no replacement or missing glyph. Font file not redistributed.
- Half-open ink bounds x213..425,y442..456. The source English soft bounds end at y432:10px gap,24px bottom margin. Underlying source pixels within the caption bounds are at least249/255 across all active pictures; no source shadow or glyph is covered there.
- All209 pictures and exact source PTS retained. Caption visible on frames124..193, presentation interval[4.133,7.033)s. Frame193 at6.433s remains held for0.600s, matching the source gap. Caption is absent from frame194(7.033s), before the blurred exit, through final black frame208(7.500s). No added fade-out over the blur.
- Entrance opacity matches measured original-text core contrast: frames124..131 approximately12.15%,24.33%,36.70%,49.15%,61.39%,73.62%,85.95%,98.84%; full from132. Render plan records every frame and measurement. This is source media scheduling, not measured Xbox wall-clock/skip behavior.

## Preservation and verification
Lossless RGB H.264 proof master `jambanner_korean_caption_review.mp4` preserves every decoded source RGB pixel outside the exact caption mask on every picture; all inactive pictures are entirely identical. The compatible MP4 is deliberately a lossy video transcode for common playback, so it does not claim RGB identity. Its minimum full-frame RGB PSNR against the proof master is 41.179dB; picture count and exact timestamps match. Both master and compatible final files were fully decoded. Compatible representative decoded frames126,135,193,194 were visually inspected: complete caption, no clipping or overlap, English/logo/shadow intact, cleared exit.

Audio uses the original WMV stream as its input and was re-encoded as lossy AAC192k. No listening, speaker playback or ASR occurred; speech versus music/effects remains unresolved. All342,016 source samples/channel are covered after measured1024-sample encoder priming. Correlations are0.99986649/0.99986316, RMS ratios0.99825722/0.99840569. This is NOT compressed WMA or decoded PCM identity. Measured source-to-preview audio frame-boundary difference is at most22.6644ms at one irregular source timestamp; exact intended source audio PTS is not claimed. Most named source frame boundaries differ by less than1ms. Every measured boundary is retained in verification.json. Decoded preview audio ends at7.800793651s; player holds the source final black picture naturally during the audio tail. The compatible preview copies AAC packets and their timestamps exactly from the proof master. A future native candidate must separately preserve original compressed WMA.

## Files and limits
- render_plan.json: wording, source/font pins, glyph check, exact caption bounds, source PTS, per-frame opacity and background measurements.
- verification.json: RGB identity proof, full compatible decode, all timestamps, lossy video metrics, decoded PCM comparison and audio boundary map.
- compatible_decoded_contact_sheet.png and compatible_*.png: screenshots from the final compatible MP4, not just planned composites.
- build_preview.py, make_compatible.py: reproducible local-only build procedure using already installed project tools, two codec threads, below-normal priority.

All files in the previous two banner evidence directories and sealed preview001 were hashed before and after and remain unchanged. No paused title work, warning, crate label, emulator, UI/input, HDD, EEPROM, saves, settings, installation, upload or external transmission. No denied/pending/uncertain action. This is a proposed review artifact only: no human layout approval, normal-speed viewing, hearing, Xbox output/overscan, native video compatibility or integrated localization claim.
