# WMV2 bitrate-only diagnostic001

## Ready for a controlled native comparison, not a confirmed fix
Created nine_card_q2_bitrate1727_only.wmv without re-encoding. It differs from the existing approved nine_card_q2.wmv only in the WMV2 extension's11-bit nominal bitrate field. All picture pixels, audio PCM, packet payloads, packet timing, frame timing, approved text and visible cue timing are actually verified identical under PyAV. Strict FFmpeg full decode also passes. No ISO was created and no runtime activity occurred.

Variant length12,248,429 bytes; SHA25619193a35b3f043631701b7a524b60c560d9e7c8d82a9c3561cde473a7bbdd88f.
Input SHA2560f33ed6c4d44a794e13cf6d83c3f217c6b950ee5fd85b3aec91dfbfaed400b39, freshly verified unchanged after testing.

## Exact write and independent content checks
The ASF header is walked by GUID and declared object sizes, not by an arbitrary byte-pattern replacement. Exactly one video Stream Properties object is found: offset860,video stream2,type data55bytes,format size44,BITMAP biSize44,WMV2 tag. Its extension is at file offset989. The header-object walk ends exactly at the declared header size.

Four-byte big-endian extension e8c3b480 becomes eebfb480. Mask0x07ff0000 isolates the11bits following the5fps bits; old nominal bitrate195*1024=199680bps,new1727*1024=1768448bps. XOR outside this mask is zero. Only file bytes989 and990 change; all other bytes and file length are identical by complete byte comparison and persisted readback. Original eebfbc80 was NOT copied. In particular generated top-left predictor flag0 is preserved.

No ASF File Properties bitrate, Stream Bitrate Properties, preroll, timestamps, codec flags, frame payloads, audio data, metadata text, object size, index, or checksum field was otherwise rewritten. This deliberate one-factor diagnostic leaves other declarations unchanged.

Full PyAV comparisons:
- Every demuxed packet's stream/type,PTS,DTS,duration,timebase,size,keyframe flag and SHA256 matches. All65 WMA packets identical.
- All693 decoded video pictures have identical yuv420p array shapes,dtype,pixel SHA256,PTS and timebase.
- All65 decoded audio frames have identical array shape,dtype,PCM SHA256,PTS and timebase, including decoder flush results.
- Strict FFmpeg -xerror -err_detect explode audio/video decode returns0.

verification.json contains the complete packet/frame evidence and exact decode command; variant_full_decode.log contains the decode log. This verifies local decoder invariance, not native Xbox invariance.

## Bounded native bitrate usage
Source default.xbe freshly hashed to ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. native_bitrate_evidence.json records full bytes,coordinates,SHA256 and complete disassembly of four connected ranges.

1. Codec selection0x293BC2..0x293C41 maps WMV2 to internal version5. Extension dispatch0x28BBC6..0x28BBDC calls0x2902CF for that version.
2. At0x2902E2 the parser requests11bits;0x2902EC calls the bit reader. It stores the result at codec object+0x20 (0x2902F4), and mirrors it at global0x2B13BC (0x2902F7). Feature flags are read afterward into distinct fields. Thus our change affects exactly the native nominal bitrate input and does not change which subsequent bits are read.
3. In the complete captured picture-header function0x290EDC..0x2912A8, the one identified bitrate read is0x290FCF. It tests thresholds0x32(50) and0x80(128) to set mode fields. Crucially version5 takes0x290FC7 then jumps0x291004 at0x290FCD, bypassing0x290FCF..0x290FFE. Therefore the found bitrate-dependent syntax branch does not apply to WMV2. Also both195 and1727 are on the same side of both thresholds, even were this branch reached.
4. The bounded linear inspection0x28BB6F..0x293AAC found the above field write/read sites; another esi+0x20 access at0x29158B belongs to a separately initialized object and is not established as a codec-bitrate consumer. This scan cannot establish absence of aliases or indirect reads.
5. A whole-source literal-address scan finds only the two global0x2B13BC stores (the older-codec parser and WMV2 parser). This is supporting context, not proof that indirect reads do not exist. No direct global read was found.

No bitrate-dependent buffer size was established in this small trace. The prior corruption diagnostic separately traced stream biSizeImage706560 into a buffer allocation; that stream+0x20 belongs to a different object and must NOT be confused with codec+0x20 bitrate. This variant leaves biSizeImage unchanged.

## Interpreting a future native comparison
Keep comparison conditions fixed and preserve015 as the failing baseline. Observe the same early/middle scene and all late cues. If corruption changes with this two-byte variant, the nominal-bit-rate input is causally implicated, but buffer versus codec/emulator mechanisms remain to be traced. If corruption is unchanged, this nominal-bitrate-field-only hypothesis fails; it does not rule out ASF declarations, packetization, bitrate demand, or other encoder differences. A changed ISO would need its own authorized source-first build and independent final-write/member verification before any runtime claim.

The native trace weakens an obvious bitrate-controlled syntax explanation. The variant is useful as a minimal controlled exclusion test, not a promised repair. No blind re-encoding, source-extradata transplant, dimensions change, buffer patch, or disc-offset repair was attempted.

## Scope and reproduction
Only work/nc_intro_bitrate_metadata_probe_001 was written. Existing media/reports/ISOs, approved wording/timing, HDD/EEPROM, saves, configuration, emulator and UI were untouched. No installation, external upload, playback or sound was performed. All decode processes used one codec thread and below-normal priority.

create_verify.py parses/builds with exclusive creation and runs the full comparisons; it intentionally refuses to overwrite an existing variant. trace_bitrate.py is bounded exploratory inspection; freeze_evidence.py freezes exact instruction ranges. No denied action, uncertain side effect or failed build occurred.

Status: offline invariance PASS; native comparison NOT_RUN; runtime defect OPEN.
