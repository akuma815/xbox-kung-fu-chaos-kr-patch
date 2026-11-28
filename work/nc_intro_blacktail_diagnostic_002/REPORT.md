# nc_intro explicit black-tail timing diagnostic 002

## Result: one bounded diagnostic completed, comparison stopped
candidate_blacktail.wmv deliberately adds 147 uniform-black pictures after the 546 pictures in frozen 001's source-like-bitrate candidate. Its final picture is scheduled at 23.090 seconds, 10.045 ms after the measured valid original audio endpoint 23.079954649 seconds. The final packet advertises 33 ms duration, ending at 23.123 seconds. No video is extended to the original nominal 26.199 seconds.

This closes the narrow offline condition that the last scheduled picture was approximately five seconds before the valid audio endpoint. It does NOT prove Xbox decoder completion waits for that timestamp, that queued sound drains before exit, or that end/skip/re-entry behavior is correct. Runtime compatibility and human quality approval remain gates. This is a standalone development WMV, not a product selection or ISO patch.

## Exact retained content and measurements
- Frozen 001's entire 76-file artifact manifest is verified unchanged before and after work.
- Original video/nc_intro_en.wmv extent: ISO offset 3,472,615,424; length 5,448,871; SHA-256 4584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91. Re-read from the original ISO and compared byte-for-byte with source_verified.wmv before and after. Full ISO hash was not recomputed.
- All first 546 encoded video packet payloads and PTS/DTS/durations/time bases are identical to candidate_bitrate.wmv in 001. All corresponding decoded YUV pixels and picture timestamps are also identical. The earlier video was neither retimed nor re-encoded differently relative to that diagnostic.
- All 65 original WMAv2 packet payloads and their timestamps/durations are identical. Original audio extradata, all decoded frames and 1,015,808 samples per channel are identical, including the PCM SHA-256. No audio encoding, trimming, resampling, time stretching, gain change or silence insertion.
- Only the artificial 라이트! at [1,3) seconds remains. No new Korean prose, transcript claim or alignment claim. Its glyphs and layout are unchanged from 001.
- Source original last decoded picture: 18.184 s. Frozen 001 final picture: 18.185 s. New first added picture (index 546): 18.218 s. New final picture (index 692): 23.090 s. Total decoded pictures: 693, of which exactly 147 are explicitly added uniform Y=16/U=128/V=128 black pictures.
- Source 143 five-byte late skip packets were NOT transplanted, emulated as opaque byte strings, or claimed as new pictures. Original skipped packets end at PTS 22.954 s; this new tail is a newly encoded hold with a declared duration.
- Measured audio endpoint comes from the existing final decoded audio frame: PTS 23.033514739229027 + 2048/44100 seconds. The final original audio packet remains PTS 23.034 s with advertised duration 371 ms; that packet extent 23.405 s is not the valid-sample endpoint.

All packet hashes, timestamps, PCM hashes, source/baseline/new metadata and 693 picture records are in verification.json. The reproduction command, endpoint calculation and added-frame count are in encode_plan.json.

## Geometry, settings, metadata and container end
Same single source-like setting as frozen 001: WMV2 video target 1,727,710 bit/s, 30000/1001 fps, 640x368 yuv420p, original WMAv2 audio copied, audio/video stream order, 20,480-byte ASF packets. Source/baseline unspecified SAR and color tags remain unspecified, with no invented color conversion. The game still declares a 640x360 display. WMV2 extradata remains ee97b480, identical to 001's bitrate candidate, and differs from original eebfbc80. Xbox acceptance is not inferred from FourCC.

Explicit tail PTS construction plus an explicit FPS filter preserves the baseline encoder frame rate. All pre-tail packet and decoded-picture identity assertions pass, so this did not hide duplicated/dropped/retimed earlier pictures. Last required frame index is ceil(valid_audio_end * 30000/1001) = 692. This deliberately places an actual scheduled black picture just after the valid endpoint instead of relying only on its preceding frame's advertised duration.

Original ASF nominal duration/preroll: 26.199 / 6.486 s. Frozen 001 and this diagnostic: 23.405 / 3.100 s. New raw ASF play duration 26.505 s, send duration 23.405 s. Audio packet extent still determines the longer container end; the new video packet extent is 23.123 s. These values were not patched to resemble the original. Header max bitrate is 1,791,734 bit/s, a configured field, not proof of actual peak/buffer conformance.

Unlike 001's inherited source ToolName/ToolVersion/VBR Peak/Buffer Average descriptions, this diagnostic removes all source descriptive metadata (-map_metadata -1). It records an explicit diagnostic title/comment and the true FFmpeg muxer encoder tag Lavf61.7.100. ASF creation_time remains muxer default 1970-01-01, not an asserted actual production date. Historical source metadata is retained only in verification evidence, not represented as the new encoder's provenance.

Output: 4,343,245 bytes (2,121 sectors at 2,048 bytes), 1,105,626 bytes smaller than original member, 82,256 bytes larger than frozen 001 candidate. SHA-256: 5e7f3c46b2d615fecb1654f898bbfb7bc0fc810388616a2a715921baea8bc7ba. It fits the original 2,661-sector allocation in size only; fit does not authorize insertion or prove loader compatibility.

## Checks and failures retained transparently
Full FFmpeg audio/video decode exits 0; PyAV decodes 693 pictures and identical audio. All added frames pass exact YUV uniform-black tests. Actual decoded PNGs at indices 45, 545, 546, 691 and 692 are saved; the artificial caption frame and final black frame were visually inspected. There was no playback/listening or Xbox test. Encoder retains the same two DCT coefficient-clipping warnings as 001; they are logged, not a new quality judgment.

One diagnostic design required timing-plumbing corrections, not quality-setting variations:
1. tpad alone repeated the source's last PTS and encoding stopped at picture 546. Incomplete output is failed_attempts/failed_duplicate_pts.wmv.
2. Assigning only added-picture PTS fixed that collision but setpts removed rate metadata, changing pre-tail encoding. The mandatory identity test rejected it. Rejected output is failed_attempts/failed_missing_rate.wmv.
3. An output -r with passthrough was rejected by FFmpeg before creating media. Log is retained.
4. Explicit added-tail timestamps plus the 30000/1001 FPS filter retained all first 546 packets/pictures exactly and passed. This is the ONLY accepted diagnostic. No third quality setting, alternate caption or product choice was introduced. Failed files must not be used as candidates.

## Source-first proposed write plan only
No ISO, original WMV, game executable, live HDD, EEPROM or title asset was modified.

If this exact media design is later adopted after runtime/quality decisions: start from immutable original; independently reparse and validate the named XDVDFS directory entry, original start sector/byte length and all relevant duplicate size/location references; preserve start sector if justified; write only the accepted new media prefix and the verified file-length field; preserve bytes outside the declared write set, including old unreferenced tail bytes. Reparse and extract by new length, verify exact candidate hash, then prove no unexplained differences and no overlap with adjacent files/protected ranges. Do not silently pad ASF to original length, alter timing headers, or copy into an existing cumulative image ad hoc. A real cumulative build must reproduce any accepted change source-first and verify all other adopted writes.

The size fit removes the need to investigate relocation for this diagnostic; it does not establish those XDVDFS write locations or complete an insertion design. Current source-first plan remains hypothetical. A later distribution would be a validated patch/tooling, never the re-encoded game movie or original image.

## Remaining runtime and decision gates
Observe the exact accepted integrated artifact's decoder support, initial clock/audio start, final late dialogue, video completion, audio drain, black hold, automatic transition, skip at early/middle/late points and immediate re-entry. Specifically distinguish final scheduled-picture time from decoder prefetch/EOF behavior: sufficient timestamps alone cannot guarantee delayed completion. Preroll difference and changed WMV2 encoder features remain unverified. Human approval is still needed for re-encoded quality and any real transcript/cue scope.

Burn-in keeps the previously measured quality loss and removes none of the native route's comparative advantages in preserving original media. This result only answers the bounded tail-timeline question. No additional settings, media variants or runtime actions are underway.

## Reproduction and boundaries
encode.py reads immutable source plus frozen 001's overlay, verifies its manifest, computes the measured endpoint and writes with -n. verify.py reuses only the prior read-only inspection function definitions, never its executable write section, compares packet/pixel/audio identities, checks source and frozen manifest again, and records complete evidence. Both scripts use existing local tools only. FFmpeg children are hidden, BELOW_NORMAL and two-thread CPU; overlay filter threads are also two. No GPU, installs, external data transfer, UI or playback. Failed-attempt artifacts are segregated and final accepted media is uniquely named candidate_blacktail.wmv. The bounded comparison is complete and stopped.
