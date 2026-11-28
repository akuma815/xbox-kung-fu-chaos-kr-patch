# Five-cue partial layout study 001

## Result and claim boundary

All five unchanged working phrases fit the existing diagnostic safe rectangle [32,18,608,342] at 640×368 with Malgun Gothic Bold size 32, white fill and 2-pixel black outline. Exact raster alpha bounds, including the outline, were measured. The 41 distinct code points (including space) map to non-.notdef font glyphs; every nonspace character also produces raster ink. This is a static development study, not approved wording, adopted presentation, acoustically verified alignment, Xbox projection, or runtime evidence. Groups 2/3/8 remain null. No text was rewritten and no eligibility flag was promoted.

## Layout and visual review

Cue 1 breaks after the subject, “세계 최고의 감독이”, keeping the rest of the question intact on the second line. Cue 4 separates the negative and positive commands. These breaks replace one inter-word space with a newline; joining lines by a single space exactly reproduces each original phrase. Cues 5/6/7 remain single lines. Line-bottom spacing is 40 pixels, with the final line bottom at 321. The same diagnostic font, size, outline and bottom were retained from the earlier design; two-line placement is a new, unapproved study choice.

Actually inspected all five 640×368 PNGs and the cue-1 640×360 diagnostic. No clipped or missing characters were visible. The outline separates the letters from both lit set details and dark backgrounds. Cue 1 uses the most width (539 actual pixels) and two-line captions cover part of the actors/set or torso; mechanical fit is not a judgment that this occlusion or reading effort is acceptable. Cue 4 would also fit in one line, but the proposed two-line split makes its opposing commands explicit.

For each cue the separate *_scale_diagnostic_640x360.png is a vertical LANCZOS rescale of the composited 640×368 image, not a newly rendered font and not a proven Xbox display projection. Its actual resampled alpha bounds and transformed safe rectangle are recorded in JSON. No aspect ratio, overscan, filtering or display-safe claim is made for hardware.

## Timings and reading rates

All intervals below are half-open seconds. PCM and estimated media PTS remain distinct clocks. CPS counts the original Unicode characters including spaces and punctuation; the JSON also supplies nonspace CPS and Hangul counts. Line breaks do not change the counted wording. No universal Korean readability threshold is asserted. None of these timings was listened to or verified.

| Cue | Original PCM duration / CPS | Original estimated media PTS duration / CPS | Proposed extended media PTS interval | Proposed duration / CPS | Actual 640×368 bounds | Background actual PTS |
|---|---|---|---|---|---|---|
| NCINTRO-M-001 | 3.240 / 9.57 | 3.193 / 9.71 | [0.092993, 3.700000) | 3.607 / 8.59 | [51, 246, 590, 321] | 1.701 |
| NCINTRO-M-004 | 2.000 / 10.00 | 2.000 / 10.00 | [14.506009, 17.000000) | 2.494 / 8.02 | [176, 246, 464, 321] | 15.515 |
| NCINTRO-M-005 | 0.220 / 18.18 | 0.242 / 16.56 | [17.066122, 17.767664) | 0.702 / 5.70 | [268, 286, 372, 321] | 17.183 |
| NCINTRO-M-006 | 0.200 / 20.00 | 0.178 / 22.47 | [17.807664, 19.300000) | 1.492 / 2.68 | [266, 286, 372, 321] | 17.884 |
| NCINTRO-M-007 | 0.960 / 15.62 | 0.942 / 15.92 | [19.463764, 20.800000) | 1.336 / 11.23 | [158, 286, 480, 321] | 18.184 |

Each proposal retains its estimated media start and extends its end into the available gap. All were checked against the immediately preceding and following machine groups, including held groups 2/3/8, and against one another. No proposal overlaps another group. This check is against uncertain machine estimates, not proven audible boundaries.

The ~0.2-second Lights/Camera machine spans are not acceptable final timing by default. The proposal gives Lights 0.702 s and Camera 1.492 s. Lights ends 40 ms before the next machine Camera start; extending further while preserving that start would need another presentation choice. The short Lights duration still needs human review. Camera would remain visible through the transition to black; that is an explicit timing consequence requiring review, not assumed source intent. Cue 7 remains comparatively dense at 11.23 all-character CPS despite the extension, and must not silently intrude on held group 8. A later timing decision may require changed cue grouping, adjusted starts, or another approved layout, rather than silently stretching or rewriting.

## Source-picture provenance

Decoded the video stream only from the verified WMV into memory with existing PyAV, with 546 decoded pictures. The final actual picture is black at PTS 18184 with time base 1/1000 (18.184 seconds). No picture at 20 seconds was measured or invented. Cue 7 explicitly reuses that final black source frame as its review background; it is not a frame captured at the cue’s proposed display time. Other review backgrounds are decoded pictures nearest each original estimated media interval midpoint. Their exact PTS, index and RGB hashes are in JSON. No audio decode, playback, transcription or ASR was performed.

## Identity and output

Input identities were checked before work and again after output:
- draft_sha256: 9be5f25c81fdd2d75254d59a24bb50cf4e43ab6acce5dcb11f72fb24443f85b8
- source_sha256: 4584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91
- font_sha256: a541834fb9cdde9bd6d2c3ff1565cb0bb5ccf7a15e4e9daf2cb58d9b1cf282aa
- caption_design_sha256: e78cc28a9997973ac57082e4c5e94aad46604e4d6fa96491ba3845b676682903
- wording_review_sha256: 54efe29964d5f94319e30cedb9650640ad56f48efbaa4b3654c95ffed5adf8a9

Output consists only of ten review PNGs, layout_review.json, this report, and output_manifest.json in this new directory. No script, SRT, encoded video, source modification, ISO/XBE change, upload, UI interaction, emulator access, paused-title access or live HDD/EEPROM action occurred. No external action was blocked, denied, pending or uncertain.

## Remaining decision

Review the unchanged wording choices alongside the independent wording review, then choose whether these exact line breaks, occlusion and provisional holds are acceptable after actual source/timing verification. The diagnostic font has only been used locally; this does not establish font redistribution rights. This study establishes local static fit for five phrases only, not the entire corpus or an in-game subtitle path.
