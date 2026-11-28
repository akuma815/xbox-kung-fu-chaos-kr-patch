# Title timing audit 002: source packet schedule, not null-output duration

Date: 2026-11-07. File-only analysis. No GUI, emulator, foreground window, input event, encoded replacement, or game-asset upload was used.

## Evidence baseline

Source: `extracted/disc/video/kfc_logo_en.wmv`, 2,786,393 bytes.
SHA-256 before and after: `0063e3c1594b0770d6a33b0c16b3a9ccc3702acb5480cfa69526759caf9e1e40`.
Tool: installed imageio-ffmpeg binary, FFmpeg 7.1 essentials, no installation. ffprobe was not found on PATH or under the project collection; equivalent demux timestamps were collected with FFmpeg `-debug_ts`, decoded video with `showinfo`, and audio with `ashowinfo`. Detailed raw fields, payload timestamps, commands and results: `work/analysis/title_timing_002.json`. Separate video/audio logs preserve decoded evidence.

## ASF header: 3200 ms hypothesis rejected

File Properties GUID is `8cabdca1-a947-11cf-8ee4-00c00c205365`, at absolute byte offset 30, object size 104. Little-endian values:

- Offset 94, uint64 Play Duration: 194560000 units of 100 ns = 19.456 s.
- Offset 102, uint64 Send Duration: 129700000 units of 100 ns = 12.970 s.
- Offset 110, uint64 Preroll: 6486 milliseconds = 6.486 s.
- Offset 86, uint64 packet count: 136. Packet size is fixed 20480 bytes.

19.456 - 6.486 = 12.970 seconds, exactly the reported duration. There is no 3200 ms preroll in this source. Subtracting another guessed preroll from 12.970 would be incorrect. This arithmetic establishes the container quantity; it does not establish the game's end-of-movie policy.

Data Object begins at byte 899; packet data starts at 949. All 136 packet headers and their payload boundaries were parsed, including compressed multi-object payloads. First packet send time is 0 ms; final packet send time is 12640 ms and its duration is 79 ms. Packet SEND times are delivery scheduling metadata, not video display PTS. Do not use them as frame timestamps.

## Video: 300 timed objects, only 224 newly decoded frames

ASF video stream 2 has 300 complete media objects. Raw presentation timestamps span 6486–16460 ms. Subtracting actual preroll gives 0–9974 ms. FFmpeg independently reports 300 demux packets with those normalized timestamps.

Only 224 decoded frames are emitted. Exactly 76 source objects without a corresponding decoded frame are six bytes long. These include a long interval between decoded PTS 2734 and 5044 ms, and seven final objects at 9776, 9809, 9842, 9875, 9908, 9941 and 9974 ms. The JSON retains the small payload bytes. These are consistent with WMV2 skipped/repeated-picture behavior; the demonstrated claim is that FFmpeg emits no new frame for them. Their precise Xbox renderer semantics have NOT been verified.

The final newly decoded frame is at 9743 ms and is uniform limited-range black (Y=16, U=V=128; zero standard deviation in showinfo). Its reported decoded duration is 33 ms. A null-output encoder uses time base 1001/30000: last output timestamp is 292*1001/30000 = 9.743066667 s and one nominal frame gives 293*1001/30000 = 9.776433333 s. This explains the previous 9.776433 progress value exactly. It is NOT the source's last timed video object or a safe movie cut point.

The source schedule is approximately ten seconds. 300 nominal 30000/1001 frames would be 10.010 s, but source millisecond PTS and compressed payload timestamp deltas are not a perfectly uniform CFR sequence. Last source object PTS 9.974 s plus one nominal frame is 10.007366667 s; this is a useful editing envelope, NOT an encoded explicit end timestamp. Preserve the actual source object schedule rather than claiming either rounded endpoint is a proven game duration.

## Audio: decoder delay and final flush, not proven removable padding

ASF audio stream 1 has 29 objects, raw PTS 6486–16213 ms, normalized 0–9727 ms. FFmpeg emits 30 audio frames totaling 442368 samples per channel at 44100 Hz. The first decoded frame begins at sample PTS 4101 (0.092993197 s), not at zero. The final normal frame starts at 428961/44100 (9.727006803 s) with 14336 samples. Decoder flush adds a final 2048-sample frame starting at 443297/44100 (10.052086168 s), ending at 445345/44100 = 10.098526077 s.

Thus 10.098526 is a decoded audio timestamp endpoint, not an ASF duration. Total sample count alone is 10.031020408 s and must not be mistaken for timestamp span: decoder delay and timestamp rounding/discontinuities matter. Raw PCM-to-pipe inspection independently counted 442368 sample frames. At 16-bit quantization the first nonzero sample frame is index 3 and the last is 442361; only the last six sample frames are exactly zero. This does NOT prove the tail is perceptually audible, but it disproves treating the full ~0.32 s after the last newly decoded video frame as known digital-silence padding. No codec skip-sample/discard-padding side-data inspection was performed. Do not trim it on that assumption.

## Constraints for a later Korean title edit

1. Build visual timing from the original normalized PTS schedule through 9974 ms, retaining hold/repeat intervals and the final black-frame behavior. Do not retime 224 extracted images as 224 consecutive 29.97 fps frames and do not truncate at 9.776433 s.
2. Keep original audio packets and their timing where practical; otherwise preserve the measured decoded endpoint 10.098526077 s until a deliberate, tested audio replacement is selected. Do not synthesize a 12.970-second logo merely to match the container's advertised duration.
3. A conservative candidate keeps the source's approximately ten-second visual sequence and trailing black hold through retained audio completion. Any change to duration, hold behavior, ASF header fields, preroll, codec framing, buffering or packet layout remains a compatibility hypothesis requiring testing. Copying misleading duration fields blindly is not itself validation.
4. No loop marker or loop/end policy was established. Game runtime may act on packet exhaustion, decoder completion, presentation clock, reported duration, or application state. These alternatives remain open. Do not promise a seamless loop, immediate menu transition or correct START overlay from this evidence.
5. Later runtime checks must cover first entry, full uninterrupted title playback, repeated attract cycles, START during motion/hold/tail, audio tail, black-screen duration and menu transition against the unmodified baseline. This audit does not launch those tests and does not authorize foreground interruption.

## Reproduction and integrity

From the project root, run:

`python workspace/scripts/analyze_title_timing.py work/analysis/title_timing_002_recheck.json`

Choose a new output filename: the script refuses to overwrite the JSON. Video/audio diagnostic logs are reproducible analysis outputs and are refreshed. The script checks the expected source hash before parsing and after decoding, parses ASF primitives directly from source bytes, validates packet bounds, decodes only to the null muxer or an in-memory PCM pipe, asserts 224 video frames, and reads its written JSON back to verify equivalence. No modified movie or replacement title image is produced. Exact FFmpeg commands and local binary path are embedded in the JSON.

`title_timing_002_ffmpeg.log` is an earlier combined-stream exploratory trace; separate `_video.log` and `_audio.log` avoid multi-threaded interleaving and are the evidence used by the reproducible script.

Outcome: the prior duration discrepancy is explained without inventing 3.2 seconds of preroll. Container timing, timed media objects, emitted picture frames and decoded audio completion are distinct. Korean-title playback remains unverified and no game asset has been changed.

## Follow-up: six-byte objects are recognized skip-picture signals

Cross-checked the actual local payloads against official FFmpeg n7.1 sources, without sending any game bytes or asset to a website:

- `https://raw.githubusercontent.com/FFmpeg/FFmpeg/n7.1/libavcodec/wmv2dec.c`, `ff_wmv2_decode_picture_header`, lines 192–216.
- `https://raw.githubusercontent.com/FFmpeg/FFmpeg/n7.1/libavcodec/wmv2.h`, skip-type definitions.
- `https://raw.githubusercontent.com/FFmpeg/FFmpeg/n7.1/libavcodec/h263dec.c`, lines 448–473.

There are only two local six-byte patterns: `8efffffffe18` occurs 69 times, and `8efffffffe50` occurs seven times. Both decode in MSB-first bit order as P-picture bit 1, qscale 3, skip type 2 (row skip), followed by 30 set row-skip bits for the 480/16 macroblock rows. This exactly satisfies the official decoder's FRAME_SKIPPED test. The caller consumes that packet without producing a new frame, distinct from the damaged-header error path. A separate debug-level run reported 300 packets, 224 decoded frames, and zero decode errors.

The reproducible script now verifies the bit test for every observed small-payload pattern and saves results in `skip_picture_checks`. These are supported intentional skipped-picture signals, not evidence of 76 corrupt or lost frames. Holding the previous displayed image across their PTS intervals is the appropriate reconstruction model; whether the Xbox renderer implements the final hold and completion identically still requires runtime verification. This strengthens the earlier qualified explanation without changing the no-runtime-verification limit.
