# Seven-cue standalone WMV diagnostic



PASS for bounded local file checks only. This is a development-only WMV2/WMAv2 ASF file, not native subtitle renderer code, an ISO/game patch, an adopted video quality, or target decoder compatibility approval. All seven captions remain provisional; group 3 remains blank. No private English corrections were used.



## Actual deliverable

seven_cue_q2.wmv: 11,613,541 bytes; SHA-256 e4b7bb3c954894b52559e918c171dc12ce0389cd39623295a7e985f8f955f678. Actual coded size640x368, yuv420p, WMV2 q=2. No40px preview header. Original WMA copied, never preview AAC.

Control is 10,405,165 bytes. This single q=2 quality setting was selected from the stronger already evidenced control profile, not a new quality sweep. Control/source aggregate planar YUV PSNR over546 original pictures is 47.623561dB. Neither this number nor screenshot inspection is human quality approval.



## Audio and picture timing

All 65 original encoded audio packets match exactly in payload, order, PTS, DTS, duration and time base. Audio codec/tag/bitrate/sample rate/channels/format/extradata match. All decoded PCM arrays, sample counts and available frame timestamps match, including the untimestamped PyAV flush frame: 1,015,808 samples/channel. No trim, resample, gain, remix or speed change.

Original546 decoded pictures remain one-to-one in source order on the same nearest30000/1001 grid used by frozen preview002. ASF millisecond rounding changes individual picture PTS by at most1ms; this is explicitly not exact source PTS identity. Source final picture18.184s maps to18.185s. Mapping for every output frame is in verification.json. Original143 late skip packets are not transplanted.

The final source black background is held for147 added pictures, beginning18.218s and ending23.090s. Captions6,7,8 intentionally appear over this black hold according to frozen preview timing. Uncaptioned control tail is uniformly black; candidate tail frames without active captions are uniformly black. End exceeds independently established source audio-clock endpoint23.079954648526076s by10.045ms, not nominal ASF duration. Original audio endpoint is reused from prior independently logged source-clock evidence, not invented from PyAV flush PTS.

Both persisted files pass FFmpeg strict -xerror -err_detect explode full audio/video decode, and PyAV decodes693 pictures. This does not prove normal-speed listening, wall-clock duration, Xbox decoder support, buffer drain, natural completion, transition, skipping or re-entry.



## Caption and pixel checks

Frozen preview002 supplies all seven exact strings, line breaks, draw coordinates, font SHA and timing. The external40px header offset is removed, leaving existing640x368 source-space coordinates unchanged. Font is the same locally installed Malgun Gothic Bold32px with2px black stroke. Font cmap covers every glyph; alpha masks stay within x32..608/y18..342. Existing five cue intervals and the two provisional new intervals exactly match their frozen records. Group3 has141 checked frames with no caption mask.

Actual decoded output contact sheet and all13 representative PNGs were viewed. They show every one of the seven complete Korean captions without clipping, the captionless group3 scene, captioned black hold, and clean final black. No artificial1–3s marker is present; actual group5 라이트! occurs at its frozen cue timing. The contact sheet labels are outside images, not in the WMV.

Whole-video lossy re-encoding is an explicit allowed change. Candidate and matching control differ in493 decoded frames; 4,950,733 luma samples outside the current alpha masks differ, reflecting block/chroma quantization and temporal prediction propagation. A caption-only changed-pixel guarantee is NOT made. No crop, scale, source reorder or RGB round-trip of the source is used; transparent RGBA masks are overlaid onto decoded source YUV.



## Container changes and size gate

Candidate exceeds original extent5,448,871 bytes by6,164,670 bytes and original allocation5,449,728 bytes by6,163,813 bytes. It needs5,671 sectors versus2,661 originally. It does not fit the old extent/allocation. Any future insertion requires separately designed relocation/repacking and updated reference/capacity/write-plan evidence. The earlier shorter-file in-place plan cannot be reused. Quality was not silently lowered.

All raw stream fields, packet records, nominal durations, ASF properties and hashes are in verification.json. Selected differences:

- source: WMV2 extradata=eebfbc80; ASF properties={"file_size": 5448871, "creation_date": 41631376360000000, "data_packets": 266, "play_duration_100ns": 326850000, "send_duration_100ns": 261990000, "preroll_ms": 6486, "flags": 2, "min_packet_size": 20480, "max_packet_size": 20480, "max_bitrate": 1791734}; nominal container duration_us=26199000; metadata={"ToolName": "Windows Media Encoding Utility", "ToolVersion": "8.00.00.0343", "VBR Peak": "2468158", "Buffer Average": "8740"}.

- candidate: WMV2 extradata=e8c3b480; ASF properties={"file_size": 11613541, "creation_date": 116444736000000000, "data_packets": 567, "play_duration_100ns": 265050000, "send_duration_100ns": 234050000, "preroll_ms": 3100, "flags": 2, "min_packet_size": 20480, "max_packet_size": 20480, "max_bitrate": 264024}; nominal container duration_us=23405000; metadata={"creation_time": "1970-01-01T00:00:00.000000Z", "title": "Development-only provisional seven-cue WMV diagnostic", "comment": "NOT APPLIED TO GAME; 147 added held pictures; no translation or runtime approval", "encoder": "Lavf61.7.100"}.

ASF packet size20,480 and audio-first stream ordering are retained. q=2 changes packet count, WMV2 features/extradata, preroll, metadata and other generated container fields. Header bitrate is not a measured peak or buffer guarantee. Unsupported-property preservation or target adoption is not asserted.



## Integrity and reproduction

build.py uses installed Python/PyAV/Pillow/fontTools/FFmpeg, one CPU codec/filter thread, hidden BELOW_NORMAL children, no GPU. It has no-overwrite media outputs. verify.py only imports the two read-only inspection functions from prior code via AST, with decoder thread count1; all other checks are local. Verification evidence is producer evidence, not an independent audit.

Source extracted copy, every pinned previous artifact, draft/layout/font inputs and freshly read original ISO member extent remain unchanged. The whole ISO hash was not recomputed. Only this new directory was written. No ISO construction, filesystem-table edits, UI/focus/input/emulator, live HDD/EEPROM, title movie, crate work, download/install/upload or game selection occurred.

Candidate encoding logged two occurrences of clipping1 DCT coefficient to -255..255; these warnings are retained in seven_cue_q2_encode.log, not suppressed. Strict persisted-file decode still passes. No denied action or uncertain external operation. No failed encode or substitute candidate. Native/game compatibility and meaning approval remain open. artifact_manifest.json pins all final files except itself.
