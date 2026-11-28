# ISO015 intro runtime corruption: bounded diagnosis001

## Result
The user screenshot is a runtime failure of the new captioned payload. The closest candidate picture is frame266, PTS8.876s (upper235-row RGB comparison after crop/resize; approximate screen alignment). That exact offline candidate picture and original frame266 are clean on visual inspection. Thus the lower-image colored horizontal tearing is not baked into the candidate under FFmpeg decoding. This separates local file decoding from the actual game/emulator consumer, but does not yet identify the first incorrect runtime state.

No replacement WMV or ISO was made. No live emulator, UI, HDD, EEPROM, configuration or save was accessed. Existing source, ISO015, approved wording/timing and media remain unchanged. Only this diagnostic directory was written. The screenshot was read from the supplied local path. Historical deleted ISOs were neither opened nor recreated.

## Fixed evidence
Source WMV SHA2564584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91. Candidate SHA2560f33ed6c4d44a794e13cf6d83c3f217c6b950ee5fd85b3aec91dfbfaed400b39. ISO015 identity supplied by parent: bfeed4ff4f7acf905463fdff8aed68e83199d6967f85980d86bdb1413564f16c. This investigation rehashed the two media files, not the entire ISO. Existing integrated_image_independent_verify_015 evidence owns final insertion verification. Source XBE was freshly verified SHA256ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635; bounded disassembly applies directly to that immutable original. Runtime route reports establish prior code nonintersection, not a fresh full015 executable readback in this task.

## What changed and what did not
- Both streams are WMV2 640x368 yuv420p, audio stream0/video stream1, millisecond timebase. ASF audio type-data/error-correction bytes match exactly. Existing audit establishes all65 WMA packet payloads/timing and PCM are preserved.
- Entire51-byte video type-data prefix is identical: encoded width640,height368,reserved2,format-data length44,biSize44,biWidth640,biHeight368,planes1,24bpp,WMV2,biSizeImage706560,zero pixel-density/color-count values. Only four WMV2 extension bytes differ. There is no header geometry/stride change.
- Source eebfbc80 versus candidate e8c3b480: fps29 identical, bitrate1727 versus195 in1024bps units, top-left motion-vector flag1 versus0. mspel1,loop-filter0,ABT1,J-type1,per-MB-RL1,slice-code1 identical. Both imply23 macroblock rows per slice at368px.
- Source video689packets (546decoded pictures plus late skipped packets), candidate693pictures/packets. Source6keyframes; candidate58keyframes, generally12-frame interval. Total video compressed bytes4,964,933 versus12,001,488.
- Peak compressed frame source34,186,candidate78,011. Frames above40,960bytes:0 versus115; above65,535:0 versus8. Crucially candidate maximum up through screenshot frame266 is55,282, so64KiB frame overflow cannot explain earlier corruption by propagation from an earlier oversize frame. Nearest reference I264=46,052,P265=10,138,P266=10,617; source maximum up through266=8,837.
- Sliding-window peak video payload source/candidate:0.1s7.48/15.37Mb/s;0.5s7.02/13.90;1s6.70/13.47;3s6.15/12.56. These are packet PTS window demands, not decoder throughput measurements. Source already exceeds its nominal declared1.79Mb/s, so a mismatch alone is not malformed-stream evidence. WMV2 extension bitrate cannot exceed2047*1024bps.
- ASF fixed packet size20,480bytes matches. Preroll6486->3100ms; total declared bitrate1791734->264024; metadata ordering/contents, packet counts and durations differ. Full packet fragmentation and native fragment handling have not been independently emulated here.

## Native consumer checks
See native_decoder_ranges.json for exact source bytes and complete instruction spans.
- Native WMV2 codec tag is selected as internal version5. Extension parser0x2902CF reads5fps bits,11bitrate bits, six individual feature bits, then3slice bits, matching the known WMV2 header structure. It does not reject candidate flags at this point.
- Stream parsing0x28CAB5..0x28CB2F copies the BITMAP fields in order; biSizeImage is saved at stream+0x20. Initialization0x288D41..0x288D54 copies that value to+0x5C and allocates a buffer of that size. For both media the value is706,560, comfortably above78,011. This rejects a fixed64KiB capacity explanation at this identified buffer, not every possible downstream bound.
- Decoder byte supplier0x286DB7 uses chunks capped at0x200bytes. This is not a whole-video-frame64KiB reader. Existing loader evidence separately shows64KiB aligned file-prefetch blocks and dynamic current file size; a64KiB file cache block is not evidence of a64KiB compressed-frame limit.
- Existing filename/handle/current-size chain and screenshot's new Korean caption make stale-source selection or an unupdated old file-size constant poor lead explanations. They do not prove every runtime disc read byte.

## Hypotheses and smallest next decision
Still live: native codec handling of FFmpeg-produced bitstream, ASF fragment/packet delivery differences, native resource/timing behavior under higher bitrate/keyframe demand, or emulator-specific decoding/rendering. No single cause established.
Not supported as sole explanation: changed dimensions/stride, changed slice height, earlier >64KiB frame propagation, or fixed64KiB allocation in the identified video buffer. Do not change disc offsets or hard-code a larger buffer based on those guesses.
Do not transplant original extradata wholesale: top_left_mv_flag changes whether predictor selection bits are consumed, so mismatching it to the encoded P-frames may itself cause desynchronization.
A byte-minimal nominal-bitrate-only diagnostic could change candidate e8c3b480 to eebfb480 while preserving all syntax flags and every payload/timestamp. It is expected to preserve FFmpeg pixels, but should be tested by complete pixel/packet hashes if selected. It would isolate this header field only; ASF-declared bitrate should be a separate factor. Because the native WMV2 parser accepts both and the source itself is variable-rate, this is not presently a justified fix or a strong first candidate. No such variant was created.
A demand-reduced encode preserving approved images/cues/audio could test bitrate/keyframe pressure, but changes the bitstream and visual quality. The parent has a separate encoder-options researcher. Prefer an experiment with an explicit hypothesis and comparison against fixed015 rather than blindly choosing lower quality or copying headers.
If native runtime observation is next authorized, record corruption onset (before first Korean card or only later), whether each I-frame repairs it, and whether clipping persists through static late-black caption cards. Those observations distinguish decoder syntax/reference propagation from steady output geometry and frame-delivery pressure. Do not request redundant broad playback without discriminating criteria.

## Artifacts and reproduction
packet_audit.py -> packet_metrics.json: PyAV read-only demux and payload demand measurements. header_audit.py -> asf_headers.json: independent ASF object/type-data parsing. match_frame.py -> screenshot_match.json plus offline_candidate_nearest.png/offline_source_nearest.png. freeze_native.py -> native_decoder_ranges.json. find_buffer_field.py is exploratory read-only instruction search. All Python invocations use -B.
Initial script filename inspect.py shadowed Python's inspect module and terminated import without output; renamed packet_audit.py before successful run. No external denial or uncertain external side effect occurred.

## Primary-source codec references
https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/libavcodec/wmv2dec.c
https://ffmpeg.org/doxygen/trunk/wmv2enc_8c_source.html
https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/libavcodec/msmpeg4dec.c
https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/libavcodec/msmpeg4enc.c
FFmpeg native encoder deliberately sets top-left predictor flag0 and slice-code1. The top-left flag is real bit syntax, not cosmetic metadata. WMV2's active decoder branches use explicit RL flags; WMV1-only bitrate syntax branches must not be applied to WMV2. No primary-source blanket proof of FFmpeg WMV2 incompatibility with Xbox was found.

Status: runtime defect OPEN. No cause-confirmed repair or release claim.
