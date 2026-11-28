# Independent addendum: seven terminal all-skip packets

## Disposition
**Offline-qualified controlled comparison diagnostic only. Not a release or confirmed Xbox corruption fix.** The new artifact improves the representation of the terminal video packet timeline; it does not independently prove native holding, drain or exact video endpoint semantics.

Exact artifact: `work/nc_intro_microsoft_tail_dummy_002/nc_intro_microsoft_wmv8_tail7.wmv`, 4,261,025 bytes, SHA-256 `68dc6e83cf45b153542a999aaac4f7f2f5d10f81884364a4929adb5ef471d36d`.

This addendum supplements, not replaces, the 555-picture baseline report. No file in either producer directory was changed, and no media was rewritten by this review.

## New independent findings
`verify_tail.py` directly reparsed the exact file and independently decoded its complete audio/video. It reused only this review's own parsing helpers, not producer verification code.

- 562 video packets: first 555 exactly match baseline payload hashes, sizes, PTS, DTS, durations, time bases and stream order. Exactly seven additional packets follow the final real sample at approved grid positions 686..692. There is no subsequent real P picture and no insertion among the original 555 real packets.
- The seven payloads are exactly `8effffff28`, matching all 143 original five-byte source packets. Direct bit parsing identifies P picture, qscale 3, ROW skip mode, all 23 macroblock rows skipped. This is supported by the official FFmpeg parser's row-skip and full-skip handling, not an inference from packet size alone.
- All 555 fully decoded frames are byte-identical in YUV420P pixels and match PTS, time base and dimensions against the independently reviewed baseline. FFmpeg skips output for these seven all-skip packets, so **562 packets still means 555 decoded pictures**, not 562 or 693 newly decoded pictures. The baseline's full visual review, raw reconstruction, nine captions and 693-position conditional hold proof therefore transfer by exact decoded identity.
- All 65 WMA packets match original source and baseline completely. Full PCM, including timestamp-less flush frame, matches original source in sample count, format, channel layout, timestamps and hashes.
- All ASF dimensions, buffer size, bit depth, private data and duration fields match the baseline. The six source feature flags match; slice code remains 4 versus original 1. Private-data bitrate remains 1,810,432 bps versus original 1,768,448; no private bytes were patched.
- Strict full FFmpeg decode exits 0. Baseline's 104 pins and the tail artifact's exact hash were rechecked after verification.

Last tail packet starts at ASF PTS **23.090 seconds**, after valid decoded audio ends. Computing audio end from last explicit decoded PTS 22.662 seconds plus its 16,384 samples and 2,048 flush samples at 44,100 Hz gives **23.079959184 seconds**. The frozen earlier plan says 23.079954649, a 4.535-microsecond clock-representation difference. We retain the calculation used here instead of claiming those numeric representations are identical; packet and PCM identity are exact.

## What this permits and does not prove
The exact file is suitable as an offline-qualified artifact for a separately authorized controlled comparison. Seven terminal packets are grounded in original syntax, have no later real P picture whose prediction state could be changed, and extend packet coverage beyond audio completion. This is narrower than asserting native success.

The last real black picture remains grid685 at 22.856166667 seconds. Last all-skip packet's timestamp and ASF's 23.405-second aggregate duration do not prove an exact 23.1231-second native video end. Native all-skip handling, middle-of-tail holding where packets remain omitted, audio drain, EOF exit, skip/re-entry and actual Xbox rendering remain untested. Native rounding-state behavior was reported by the separate parser investigation, not executed or independently re-derived from native machine code here. FFmpeg's early skip handling is not evidence that Xbox executes the same path.

The user's ISO015 corruption report remains unresolved. No ISO, emulator or game test was performed. No authorization for general dummy insertion is inferred from this seven-terminal-packet result.

## Evidence and references
`tail_independent_audit.json` stores exact tail packets, direct feature parse, all decoded hashes, complete PCM metadata and nine passing bounded checks. `tail_strict_decode.log` contains strict decode output. The baseline `REPORT.md` and its visual comparisons remain intact.

Official parser reviewed: https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/libavcodec/wmv2dec.c (accessed 2026-11-08), `decode_ext_header`, `parse_mb_skip`, `wmv2_decode_picture_header`, and secondary picture-header rounding handling. Source provenance supports the public-code syntax interpretation, not an untested native equivalence claim.

The first addendum-verifier run stopped when it assumed the final PCM flush frame had a PTS. The corrected verifier handles timestamp-less flush by continuing from the last timestamped frame. Final run passed all checks; no media adjustment was needed.
