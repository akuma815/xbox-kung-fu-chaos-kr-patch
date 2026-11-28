# Native ASF delivery investigation

## Result
A concrete consumer/container incompatibility was found. The game packet-header parser preserves the previous padding byte count when a subsequent ASF packet omits its padding-length field. Its single-payload path subtracts that stale count from the current payload length. Original Microsoft ASF always supplies the field; both failed FFmpeg-muxed candidates frequently omit it.

This is static executable and exact-file evidence, not a runtime trace or confirmation that every visual defect is resolved. The indirect file-read callback is not emulated. Independent reviewer confirms the bounded control-flow analysis.

## Exact boundary
- Source default.xbe SHA256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
- Packet header parser 0x28E51B..0x28E90C. It resets state+0 and +4, not state+0x2E. Padding-type0 follows 0x28E7B4..0x28E7C5 to 0x28E84E, bypassing the write at0x28E84B.
- Single-payload parser0x28E4C7..0x28E4DC unconditionally subtracts saved state+0x2E from packet length before header offsets.
- Video packet loop0x28A839 passes persistent video+0x9F8 state to0x28E51B. The complete aligned loop is frozen; intervening transitions do not reset video+0xA26 (the padding field). Broad linear disassembly state_references.json is exploratory only because instruction alignment is not guaranteed; do not use it as an absence proof.
- Resulting fragment length feeds video+0x68 at0x28A7D1..D8; accumulated byte count feeds comparison with next fragment offset at0x28A7AA..B6. Short delivery therefore also causes the following valid continuation offset to mismatch.
- 20KiB is ASF packet size, not frame capacity. The implicated lengths are fragment-delivery lengths. Video object sizes can span multiple packets.

## Exact input and packet evidence
Original SHA2564584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91;015 SHA2560f33ed6c4d44a794e13cf6d83c3f217c6b950ee5fd85b3aec91dfbfaed400b39;016 SHA25668dc6e83cf45b153542a999aaac4f7f2f5d10f81884364a4929adb5ef471d36d.

Original266 ASF packets;015598;016208. All use property0x5D, one-byte stream/object numbers, four-byte fragment offsets, one-byte replicated-data length, no packet sequence, and20480-byte packets. Every packet's computed bytes plus padding equal20480. Original normal and compressed payloads were independently reconstructed into754 objects (689video+65audio);015758;016627. Every reconstructed object length/hash matches PyAV per-stream demux order. All normal fragment offsets are contiguous; metadata sizes/PTS remain consistent throughout every object. Thus these are not malformed media objects under standard ASF semantics.

Original uses8 compressed-payload groups (replicated data length1), candidates none. Native parser explicitly supports both length1 and length>=8; absence of grouping is not itself a failure.

Stale-padding negative model: original0 affected single-payload packets,015218,0168. Full records are stale_padding_model.json.016:
- Packets13/14, object61/I-picture60, PTS2.002s: correct20454bytes becomes20438 due16bytes retained frompacket8.
- Packet30, object116, PTS3.837s:20454 becomes19056 (1398 retained frompacket22).
- Packet34, object121/I-picture120, PTS4.004s: same1398 loss.
- Packets64/92/115, I-pictures180/240/300, PTS6.006/8.008/10.010s: same1398 loss.
- Packet182, I-picture480, PTS16.016s:20454 becomes19932 (522 retained frompacket144).
All times subtract016's3100ms preroll. Model describes full sequential packet visitation, not actual observed playback scheduling.

Parent's independent screenshot match is picture179/PTS5.973s, P-frame/object180 inpacket63. Its most recent keyframe is picture120/4.004s, damaged under this model atpacket34. Next keyframe180/6.006s is also affected atpacket64. This is causal proximity consistent with reference-frame corruption, not proof from screenshots alone. For I-picture120, packet34 begins at object offset9348; native delivery ends at28404 rather than29802. Exact missing object byte interval is[28404,29802),1398bytes, and the following fragment advertises29802 rather than the accumulated28404. For I-picture60 the first shortened fragment misses[26121,26137),16bytes, then the next advertised offset26137 mismatches26121. These offsets are compressed-object positions, not image row coordinates.

## Correction construction and current audit
repack_explicit_padding.py constructs a no-reencode diagnostic from immutable016. It preserves all audio/video compressed objects, timestamps, keyflags, stream headers and codec data; every packet explicitly includes two-byte padding count. Data/File Properties sizes/counts are written consistently. Original Simple Index GUID/fileID/interval/28 keyframe selections remain; entries are mapped to exact keyframe object spans. Source FFmpeg count fields equal last-first and may be0; rebuilt counts cover all packets of the indexed keyframe. No new index keyframe selections are introduced.

Send-time/duration for a new packet use the time envelope of the source packets contributing its fragment bytes. Send times are monotonic. This metadata differs when packet grouping changes, although every media PTS/DTS/duration is exact.

All627 demux objects match exact bytes/PTS/DTS/duration/key/timebase and stream codec metadata. Offline decode yields identical555 video picture hashes+PTS and65 audio frame hashes+PTS. These are regression checks, not native runtime validation.

Interim unindexed fe14f2d... and indexed zero-duration c1123ff... were superseded in place and must not be used. The449d1edd... draft also was superseded to avoid10 newly split WMA objects. Final candidate SHA25604a0962b2f8f3140b26b32fb86de6f195a070863fcdcc5324a7e17511689e4fc,4281505bytes,209 fixed20480-byte ASF packets,65whole audio objects with0continuations. All627media objects unchanged;555video+65audio decoded frame hashes and PTS match. Full current artifact identity is in correction_manifest.json. Independent final audit PASS: work/nc_intro_asf_state_independent_001/FINAL_AUDIT.txt and final_* JSON/decoded_identity.json. Reviewer separately reconstructed627objects, checked timing/header/index fields and65whole WMA objects, and decoded555video+65audio frames with exact pixels/samples and PTS. Final artifact hash rechecked unchanged. This is suitable for controlled native comparison, not evidence of repaired gameplay. The parser behavior is statically established under normal callback operation; the native defect model has not been runtime-traced, and actual screenshot causation remains unproven.

## Microsoft writer option
Read-only local probe loaded official system wmvcore.dll and verified exports WMCreateWriter, WMCreateProfileManager, WMCreateSyncReader, WMCreateWriterFileSink. No installation or registration. A controlled alternative is Windows Media Format SDK IWMWriterAdvanced::WriteStreamSample using source profile/stream config and existing compressed samples; this needs COM/interface implementation, ASF packet-size/property setup, and the same output verification. Availability of exports does not prove usable profile or target-compatible output. Now that a specific parser defect exists, the bounded explicit-padding correction gives stronger isolation than replacing the entire writer blindly.

## Boundaries
Only this new work directory was written. No UI, xemu, settings, HDD, EEPROM, saves, ISO build, installation or upload. Source assets and approved subtitles unchanged. No release or full-game claim.

## Withdrawn internal drafts
- fe14f2d688ffed2bf9f7a86238840d1a7ffec5462782f32031a08c36976a43a3: lacked Simple Index; not selected.
- c1123ff71376f1074d37472fb7ba79cbbfd09fc6e9e23dc69f8a65ebc22b576e: packet duration incorrectly zero and index used broad packet coverage; not selected.
- 449d1edd836f950c0bdb58d9a74e1161416a5bf68cbf198ce36f51c2e68c4a16: correct timing/index but newly split10WMA objects; not selected.
These temporary bytes were superseded in the single diagnostic output path before final sealing. Only04a0962b2f8f3140b26b32fb86de6f195a070863fcdcc5324a7e17511689e4fc is present and selected. No ISO or native runtime test used any draft in this task.
