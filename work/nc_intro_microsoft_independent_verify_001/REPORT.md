# Independent review: Microsoft WMV8 first-intro diagnostic

## Decision
**DIAGNOSTIC INTERMEDIATE ONLY. Offline verification passes the bounded checks below. Not ready for packaging; not a release or proof that ISO015's observed Xbox block corruption is fixed.**

Reviewed candidate: `work/nc_intro_microsoft_wmv_candidate_001/nc_intro_microsoft_wmv8.wmv`, 4,261,025 bytes, SHA-256 `b2745afd0c85d8ff0afe8dcfb68f0ba589327d51161d00e2342241365abbb926`.

Final real sample is input 685 at exact presentation grid 22.8561666667 seconds (ASF rounded PTS 22.856 seconds). Pinned encoder record gives genuine DMO timestamp 228561667 and duration **333666** 100-ns ticks, ending at 22.8895333 seconds. Approved video endpoint is 23.1231 seconds. The candidate does not establish exact end-of-video holding through that endpoint. Direct ASF file properties give play duration 26.505 seconds minus 3.100 seconds preroll = 23.405 seconds, which is driven by audio packet duration and is not a video hold guarantee. Native EOF hold, audio drain, skip and re-entry remain untested.

## Independent procedure and reproducibility
`independent_verify.py` is newly written verification code; no producer verifier functions were imported or executed. The producer's final file was parsed directly and decoded through installed PyAV/FFmpeg. The source was independently demuxed and fully decoded. Same decoder implementation is used on both sides, so this is independent verification logic, not an independent codec implementation or Xbox compatibility test.

The pinned approved caption manifest supplies wording and intervals. Glyphs were rasterized afresh with the pinned Malgun Gothic Bold font at 32 px, two-pixel outline, and approved prior-render coordinates. Safe bounds, centering tolerance, glyph availability, and exact line geometry were checked. All nine new masks exactly equal the candidate's masks. Coordinates are taken from the frozen approved render plan, not newly rounded: legacy cards have differing rounding provenance, which must not change the approved rendering.

The original media and these fresh masks were fed into the established pinned FFmpeg pre-encode graph, producing `independently_rendered_i420.yuv`. Its entire 244,823,040-byte contents hash-identically match the producer's 693-frame raw input. This regenerates the complete input population, including every original motion frame 0..545 and the held tail, without relying on producer's claimed PASS.

Direct packet timestamps establish 555 nonempty candidate video packets and independent full decode yields exactly 555 frames. Each actual output timestamp maps to its expected 30000/1001 grid position within ASF millisecond rounding. All original positions 0..545 are present. Source timestamps themselves use millisecond truncation (up to 0.966667 ms below the ideal grid), whereas candidate times are rounded; neither is silently treated as an exactly identical timestamp representation.

Every one of the 138 omitted raw inputs was compared byte-for-byte with the most recent emitted raw input. All match. All 693 modeled sample-hold positions have the approved caption state, and all 17 changes of cue state occur at actual emitted samples. These include each card start/end and blank intervals; the two group-3 cards share one direct transition. This proves sample-hold content equivalence, conditional on a consumer actually holding the last picture. It does not prove consumer EOF behavior.

## Audio
All 65 WMA packets match the source in payload hash, size, PTS, DTS, duration, time base and order. Full PCM decode including flush matches in every decoded frame's sample count, format, layout, PTS, time base and hash, with 1,015,808 samples total.

Combined PCM SHA-256: `28dd1e7f5cd2dba805e663254c9c74f409050096af3593cd40e2b1cf8ef8b5e7`.

## Container and codec properties
Direct ASF parsing yields 640x368 WMV2, 24 bpp, biSizeImage 706560, bitmap size 44 including four private bytes. Source uses the same dimensions, bit depth and buffer size. Candidate private data is `eee8be00`; source is `eebfbc80`. The candidate bytes agree with the pinned DMO current-type and output records. This audit did not run the encoder again; Microsoft provenance is supported by those sealed producer records, not claimed as an independently witnessed encoder invocation. Matching the known native format's fields does not establish successful native decoding.

## Visual review
I personally inspected `comparison_1.jpg` through `comparison_4.jpg`, comparing freshly decoded representative output on the left against freshly reconstructed pre-encode input on the right. Every one of the nine cards is represented, including both group-3 cards and all late black-background captions. Korean lines are upright, readable and match the approved wording; no clipped glyphs, shifted lines, review header, or dimension change was observed. Lossy picture softness/block texture is visible, so this is not a claim of pixel equality or new human quality approval.

Caption-clearing samples 579, 624 and 685 look black with no readable retained caption. They are not mathematically black: luma ranges are respectively 15..18, 13..19 and 14..21, with means approximately 16.000013, 16.000068 and 16.000263; chroma is 128. This minor lossy residual is preserved in the audit rather than called exact clearing.

Strict complete FFmpeg audio/video decoding with `-xerror -err_detect explode` exited 0. No runtime game, UI, emulator, HDD, EEPROM, settings, installation, upload or ISO action was performed.

## Integrity and scope
104 fixed input/producer artifact pins were verified before and after the checks. The approved wording/timing record, nine-card manifest, original source and exact candidate hashes match the assignment. All new outputs are confined to this review directory. No pre-existing file was changed. No dummy packet was fabricated or transplanted, no compressed media was rewritten, and the separate tail-dummy experiment is outside this report's identity.

During verifier development, overly strict metadata-dictionary equality, a uniform caption-centering assumption, a rounded-source-PTS assumption and an assumed final duration of 333667 ticks stopped early executions. The verifier was corrected to compare relevant approved geometry, actual original millisecond-truncated timestamps and exact rational DMO durations. These were verifier assumptions, not observed candidate defects. The final complete run passed all 11 bounded automated checks.

## Evidence
- `independent_audit.json`: complete packet hashes/timing, decoded PCM metadata, frame geometry/errors, omitted-frame comparison, all 693 sample-hold positions, direct ASF headers.
- `pins_before.json`, `pins_after.json`: unchanged fixed inputs and producer files.
- `comparison_1.jpg` through `comparison_4.jpg`, individual `decoded_*.png`: fresh visual evidence.
- `strict_decode.log`, `rerender.log`, `rerender_command.json`: execution evidence.
- `artifact_manifest.json`: sealed output inventory; its hash is in `SEAL.txt`.

The known user-reported corruption stays open. Further genuine tail representation work and actual target playback evidence are separate requirements; neither follows from this offline result.

## Additional direct feature interpretation
Following direct review of official FFmpeg `wmv2dec.c`, `decode_ext_header` (https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/libavcodec/wmv2dec.c, accessed 2026-11-08), the four private bytes were parsed big-endian: five fps bits, eleven bitrate bits, six feature bits, then three slice bits. Source and candidate flags match exactly: mspel=1, loop_filter=0, abt=1, j_type=1, top_left_mv=1, per_mb_rl=1. Slice code is source 1 versus candidate 4. Private-data bitrate parses to 1,768,448 bps source and **1,810,432 bps candidate**, distinct from the producer's 1,768,448 bps requested/container bitrate. Genuine codec output was preserved; this discrepancy is not patched or hidden. The additional machine-readable feature audit is in `tail_independent_audit.json` under source/base/tail.
