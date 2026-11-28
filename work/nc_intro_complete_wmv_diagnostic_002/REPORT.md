# Complete intro file-only WMV diagnostic002



PASS for local persisted-file checks only. Eight source groups are covered by nine review cards, using the frozen002 draft and rendering manifest. This is a standalone640x368 WMV2/WMAv2 file, not native overlay code, game input, ISO patch, source-English verification, final whole-meaning/timing approval or Xbox compatibility evidence.

Candidate nine_card_q2.wmv: 12,248,429 bytes, SHA-256 0f33ed6c4d44a794e13cf6d83c3f217c6b950ee5fd85b3aec91dfbfaed400b39. One q=2 candidate only. No40px preview header, resizing, crop or source RGB conversion. Same local32px Malgun Gothic Bold and2px stroke. Original WMA copied, never AAC preview.



## Preservation and timing

All 65 source audio packets preserve payload, order, PTS/DTS/duration/timebase exactly. Audio codec/tag/bitrate/extradata/rate/channels/format match. All decoded PCM and available frame timing match, including untimestamped decoder flush output; 1,015,808 samples/channel. No trim/stretch/gain/resample/remix.

All546 original decoded pictures remain in order, one-to-one on the frozen nearest30000/1001 picture grid, with measured maximum1ms ASF timestamp rounding. This is not exact source picture PTS identity.147 final-black-background pictures are appended, first18.218s, final23.090s, beyond independently established source audio-clock end23.079954648526076s. The source143 late skip packets are not transplanted. Active late captions intentionally overlay held black; all captionless tail frames and entire uncaptioned control tail are exact uniform black.

Both candidate and reused control pass strict FFmpeg -xerror -err_detect explode full audio/video decoding and PyAV693-picture decoding. This does not establish normal-speed audibility, Xbox decoder acceptance, peak/buffer handling, clock/drain, natural end/transition, skip/re-entry or game route behavior.



## Nine cards and actual visual evidence

Existing seven strings, line breaks, source-space layout coordinates and cue intervals match frozen previous WMV inputs exactly, including the five user-observed sync intervals. New3a uses [8.08,11.0), frames243..329;3b uses [11.0,13.90), frames330..416. Latest 닌자 일족 wording is present. Every manifest-calculated frame range matches generation and actual decoded timestamps. The new timings remain review proposals, not user-approved frame-exact alignment.

Font cmap covers every character and masks fit source-space safe bounds x32..608,y18..342. Actual decoded output contact sheet was viewed: all nine cards are complete and unclipped;3a onset at243, switch329/330, and3b removal416/417 are visible. Group3 is no longer blank. Clean final black and late subtitles over held black are visible. No artificial1–3second marker is present.



## Reused control and allowed differences

Prior frozen control_q2.wmv was hash-verified and reused without re-encoding. Its exact source, tpad/grid filter, codec q2, pixel format, passthrough timing, audio copy, filter-thread setting, stream ordering and20,480-byte packetization match the current pipeline; only the intended subtitle overlay and diagnostic title differ. render_plan.json records equivalence checks and the reused file hash.

Recomputed source/control aggregate YUV PSNR is47.623561dB. Candidate/control differ in661 pictures and7,415,313 luma samples outside current subtitle alpha pixels. Entire video is lossy-reencoded; block/chroma quantization and temporal propagation are permitted and recorded. No caption-only changed-pixel or lossless-video claim.

Actual encoder warning lines (2): ['[wmv2 @ 000002b427d142c0] warning, clipping 1 dct coefficients to -255..255', '[wmv2 @ 000002b427d142c0] warning, clipping 1 dct coefficients to -255..255']



## Allocation and container gate

Original member5,448,871 bytes; original allocation5,449,728 bytes/2,661sectors. Candidate12,248,429 bytes/5,981sectors, exceeding member by6,799,558 bytes and allocation by6,798,701 bytes. It cannot use the prior in-place smaller-file plan. Any future insertion requires separately authorized and evidenced relocation/repacking. No quality lowering, relocation, repack or filetable edit occurred.

source: WMV2 extradata=eebfbc80; ASF preroll=6486ms; declared max_bitrate=1791734; nominal duration_us=26199000; ASF file properties={"file_size": 5448871, "creation_date": 41631376360000000, "data_packets": 266, "play_duration_100ns": 326850000, "send_duration_100ns": 261990000, "preroll_ms": 6486, "flags": 2, "min_packet_size": 20480, "max_packet_size": 20480, "max_bitrate": 1791734}.

candidate: WMV2 extradata=e8c3b480; ASF preroll=3100ms; declared max_bitrate=264024; nominal duration_us=23405000; ASF file properties={"file_size": 12248429, "creation_date": 116444736000000000, "data_packets": 598, "play_duration_100ns": 265050000, "send_duration_100ns": 234050000, "preroll_ms": 3100, "flags": 2, "min_packet_size": 20480, "max_packet_size": 20480, "max_bitrate": 264024}.

Changed extradata, ASF preroll, duration, packet count and generated metadata are explicit compatibility differences. Header declared bitrate is not measured peak, buffer demand or Xbox support. Full streams, packets, headers, metadata and per-frame mapping/hashes are retained in verification.json.



## Scope, integrity and reproduction

Only this new directory was written. Original source WMV, freshly read named ISO member extent, frozen draft/manifests, previous candidate/control and every pinned previous diagnostic artifact are unchanged. Full ISO hash was not recomputed. build.py/verify.py use installed tools only, one CPU codec/filter thread and hidden BELOW_NORMAL processes; no GPU. No UI/focus/input/emulator, HDD/EEPROM, ASR, title/crate work, download/install/upload, game-selection change or ISO construction occurred.

No failed encode, denied action or uncertain external action. This is producer verification, not a new independent audit. build.py preserves no-overwrite media output. All artifacts are pinned by artifact_manifest.json except the manifest itself.
