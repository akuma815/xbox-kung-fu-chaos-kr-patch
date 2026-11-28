# Microsoft WMV8 final-tail-only development candidate002

## Artifact and status
nc_intro_microsoft_wmv8_tail7.wmv
Bytes:4261025
SHA256:68dc6e83cf45b153542a999aaac4f7f2f5d10f81884364a4929adb5ef471d36d

Offline construction and verification PASS. Native Xbox/emulator playback, sample-hold timing, decoder drain, natural transition, skip and re-entry NOT_RUN. This is one development diagnostic candidate, not a confirmed repair or release.

Exactly562 video packets, comprising555 unchanged real Microsoft packets plus7 terminal all-skip packets. FFmpeg/PyAV decode555 pictures. The approved timeline contains693 input positions; neither physical packet count nor decoded picture count is693.

## Narrow construction
The entire existing555-packet WMV is demuxed, retaining every real video payload,PTS,DTS,duration,keyframe flag,timebase and original WMA packet. It is remuxed into ASF with the same20480-byte packet size, audio/video order, WMV2 extradataeee8be00,24bpp andbiSizeImage706560. Container stream type-data is independently reparsed and byte-identical to the555-packet input. Source media and existing555-packet output are preserved unchanged.

Only approved input positions686..692 receive newly synthesized terminal ROW-all-skip packets. Full producer packet metadata proves the last actual encoded input is685, and no real packet follows the dummy tail. Their millisecond timestamps are22890,22923,22956,22990,23023,23056,23090. This corresponds to the approved nearest-millisecond30000/1001 timeline. Re-extracted dummy durations are33ms and keyframe flags are false.

All693 raw353280-byte I420 inputs were freshly read. Every omitted input equals the most recent actual encoded input byte-for-byte. Positions685..692 are exact black,Y16,U/V128. Therefore the7terminal repeats cannot erase or delay a changed caption or scene. The complete input-to-sample-hold schedule and raw input hashes are retained in verification.json.

The131 omitted intermediate positions remain represented by sample-hold, not synthesized packets. Their raw inputs are equal to the latest real input, and their approved cue identities are retained in the schedule. Native display/update behavior over those gaps remains a runtime check. The proposal to fill all138 gaps was explicitly rejected because native P-picture state differs from FFmpeg's whole-frame-skip shortcut.

## Why the7 terminal packets are repeats
Each5-byte payload is constructed from declared fields, not copied blindly:
- P-picture bit1.
- qscale00011, value3.
- skip mode10, ROW.
-23 row-skip bits, all1, for368px/23macroblock rows.
- cbp-table selector10, mspel0, ABT fixed-mode1 withtype0, per-MB-RL1,DC-table0,MV-table0,zero padding.

This construction yields8effffff28, equal to the independently observed original143 terminal repeat packets. All macroblocks are skipped, with no coefficients or motion-vector residuals. Same640x368 geometry and same6feature flags preserve the syntax interpretation. Slice4 versus source slice1 changes slice-height calculation, not the23-row skip bitmap. Existing native traces0x2904D7..0x290510 and0x290373..0x2904AF show the skip-mode and row-bitmap path. Existing native0x290E6D reads slice code through division, not a special slice1-only path.

FFmpeg's wmv2_decode_picture_header recognizes the complete row skip and returns FRAME_SKIPPED before secondary parsing; it therefore legitimately emits no picture for each added packet. Native P-header processing may toggle rounding state at0x291102. Restricting these packets to the terminal tail guarantees that no later real predicted picture can be altered by that state change. This does not prove EOF/audio drain or native rendering acceptance.

## Actual persisted-file verification
After writing, the result is reopened and fully demuxed/decoded. Assertions establish:
- Exactly562video packets; first555 records identical to the baseline in payload SHA256,PTS,DTS,duration,timebase,size andkeyframe flag.
- Only the7terminal additions, each5bytes8effffff28 and expected timestamp; no subsequent real packet.
- Exactly555decoded YUV420P pictures; every pixel hash,shape,dtype,PTS andtimebase matches the baseline.
- All65original WMA packets are identical in payload/order/timing to both baseline and immutable source_verified.wmv.
- Every decoded audio frame,including flush,has identical PCM hash,shape,dtype,PTS andtimebase to both baseline and original source.
- Both stream codec/extradata/timebase records match baseline. Independent ASF type-data check confirms24bpp/706560 and actualeee8be00 unchanged.
- Strict FFmpeg -xerror -err_detect explode full audio/video decode exits0; log retained.
- All pinned source media,producer packets/results,render plan,raw inputs and authoritative approval record hashes still match after testing.

The final video packet PTS is23.090s. The previously established original valid audio-clock end is23.079954648526076s, so the last packet timestamp is10.045351ms later. This proves timeline coverage, not physical native audio-drain or transition correctness. No video-pixel change, audio change or clock shift was introduced for the unchanged content.

## Reproduction and evidence
build_verify.py uses exclusive no-overwrite output, installed PyAV/FFmpeg,one codec thread and below-normal priority. It creates the candidate and verification.json. check_container.py independently parses ASF stream objects and produces container_type_data_verification.json. strict_decode.log records the strict decode. artifact_manifest.json seals the directory files except itself.

The initial run stopped on a cp949 read of the Korean render-plan JSON before creating output; reads were corrected to explicitUTF-8 and the succeeding run passed. No denied operation or uncertain external side effect occurred.

Only this new directory was written. No existing media/report/ISO,HDD,EEPROM,save,emulator,UI or configuration was modified. No new ISO was created. No playback/audio output,installation or upload occurred.

## Consumer references
FFmpeg primary decoder: https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/libavcodec/wmv2dec.c
Microsoft duplicate-frame property: https://learn.microsoft.com/en-us/windows/win32/medfound/mfpkey-producedummyframesproperty
The observed DMO S_FALSE/zero-byte outputs are not themselves5-byte compressed packets. This candidate explicitly synthesizes only the proven terminal skip syntax; it does not claim ASF writer automatically converted zero-byte outputs.

Existing native trace evidence is in nc_intro_runtime_corruption_001 and nc_intro_bitrate_metadata_probe_001; those files were preserved. No actual Xbox success is inferred from software decoder success.

