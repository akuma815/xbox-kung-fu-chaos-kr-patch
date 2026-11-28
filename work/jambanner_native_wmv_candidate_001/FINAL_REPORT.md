# JAM Korean affiliation: offline-verified development candidate

## Current result
The current development candidate is `jambanner_all_positions_explicit_padding.wmv`.
- SHA-256: 245056af1178b703d84202bf885f7e1f295ee18792ea2b21652952397f119217
- Size: 1,188,953 bytes. Genuine Microsoft WMV8/WMV2, 640×480, original WMA2.
- Status: offline verified, native runtime NOT RUN, wording/layout UNAPPROVED, not game-selected and not a release candidate.

This final report and `final_disposition.json` identify the current result. Earlier `REPORT.md` and `candidate_disposition.json` remain immutable records of the rejected first encode. They are not assessments of these new bytes. The corrected terminal-only variant is also retained as an intermediate comparison; it is not the current candidate.

## Source and wording
Original WMV SHA-256: 4b76cfdbf9532ad10f112c8d4d708e05741c69135f29748c6a2e0f893bbad046.
Lossless proof master SHA-256: 180e3886df5c44e3bb65b2bba34a91fd7686dd1876e9087e1544d77e612205d4.
Proposed wording remains **Argonaut Games PLC 그룹 소속**, unchanged from review002. No human approval is inferred. The additive ink bounds remain x213..425, y442..456, active pictures124..193 and interval [4.133, 7.033) seconds. Original English, logo, character and shadow were preserved in the source composite. The lossy compatible MP4 and its AAC audio were never used as encoder inputs.

## Corrected color conversion
The first encode exposed a full-range RGB-to-YUV metadata carryover. It is retained as rejected evidence, hash b573792ac910fc977f2c0e9245505999b1e891243580a504608c5a8e3b5f67c9. A separate input conversion explicitly specifies ITU601/MPEG limited-range I420. All 209 input pictures have recorded hashes, luma extrema and RGB roundtrip measurements. White maps to Y235; black maps to Y16.

One corrected encode was then performed, not repeated speculative encodes. Its lowest full-frame RGB PSNR versus the lossless proof master is 41.1542 dB. The previously clipped exit was corrected: decoded picture194 corner is RGB237, picture207 is RGB17, final picture208 is RGB0, matching those source values. Complete final decode passes strict FFmpeg `-xerror -err_detect explode`. Corrected representative pictures135 and194 were visually inspected: complete Korean caption, preserved English/logo/character/shadow, clear caption exit and intact fade. Final-file decoded pictures have the same verified hashes as that inspected corrected encode.

## All original video object positions retained
The original has 232 video objects but only 209 decoded pictures. Seventeen no-picture objects occupy the hold at 6.466..6.994 seconds; six terminal objects occupy 7.533..7.698 seconds.

All 232 object PTS and durations now match original exactly. All 209 real picture PTS remain exact, including picture193 at6.433 held until picture194 at7.033. All 23 no-picture positions produce zero new pictures under software decode. The final file's 209 actual compressed picture packets exactly match the corrected Microsoft producer output. Full-frame hashes and PTS are identical with and without the added middle-hold objects.

No 368px skip bitmap was copied. A field-derived 30-row repeat at q2 reproduces this source's terminal payload 8afffffffe50 exactly; the tested q3 representation is 8efffffffe50. Source and candidate have the same six syntax feature bits101011. Their nominal bitrate and slice code differ; generated private data f6e8ae00 is retained truthfully. The017 reference instead has different geometry and feature bits101111.

Fresh immutable-source XBE disassembly establishes that ROW skip parsing consumes the complete macroblock row count independently of slice-height division. Native P-header processing toggles rounding at0x291102, so inserting 17 skips cannot be justified by unchanged software output alone. In this exact corrected bitstream, however, the next real picture at7.033 and all 14 remaining real pictures are I-pictures, verified from actual payload type bits. The native I-header resets that rounding field to1 at0x291085. Thus no later real P-picture consumes the altered rounding parity. This is bounded evidence for the specific prediction hazard, not a claim of complete native state equivalence. Final terminal skips follow black and have no subsequent real picture.

The all-position variant is preferred over the retained terminal-only variant because it preserves source video object scheduling without the17-object omission. See `middle_hold_insertion_test.json`, `synthetic_tail_test.json` and `native_repeat_ranges.json`.

## Original audio and ASF verification
- All 22 original compressed WMA objects match exact bytes, PTS/DTS, durations, order and extradata. Every decoded audio-frame PCM hash, timestamp and sample count, including decoder flush, is identical:342,016 samples per channel. No AAC or audio re-encode.
- There are254 media objects total, matching original object counts:232 video plus22 audio. Video payloads are intentionally newly encoded/derived; audio payloads are unchanged.
- All58 final ASF packets are20,480 bytes and explicitly contain a2-byte padding count. Source, intermediate and final object reassembly match independent demux. All original WMA objects remain whole, with no split audio continuations.
- All fragment offsets, lengths, object extents, stream metadata, File/Data sizes/counts, packet timing envelopes and monotonic send times pass. Simple Index entries preserve the intermediate keyframe selection and cover each complete keyframe span. The original source index is not copied onto a new keyframe structure.
- The corrected intermediate contains one packet affected by the known native stale-padding model; final explicit padding removes that modeled hazard. This remains static parser evidence, not a runtime observation.
- The final header is truthful:640×480,24bpp,biSizeImage921600,WMV2,private dataf6e8ae00. No original-header transplant.
- Preroll and declared presentation duration differ from original, while actual media object timing and exact audio are retained. Original's nominal10.859s duration is not treated as proof of actual picture/audio duration. Native lifetime remains a test requirement.

## Reproduction and audit trail
Use the scripts as a source-first dependency chain in a fresh output directory. They preserve source pins and fail their asserted boundaries:
1. `prepare.py` validates original, preview manifests and lossless composite pixels. Its first raw input is retained only as rejected evidence.
2. `prepare_corrected_input.py` produces explicit limited-range I420 and actual source no-picture scheduling evidence.
3. `encode_corrected.py` produces genuine Microsoft WMV8 packets with exact picture timestamps.
4. `test_synthetic_tail.py` and `test_middle_hold.py` record bounded repeat semantics and state-risk checks.
5. `mux_all_positions.py`, `audit_all_positions_mux.py`, `repack_all_positions.py`, `parse_all_positions_packets.py`, `verify_all_positions.py`, `audit_all_positions_final.py` produce and validate the final candidate.

Key final evidence: `final_audit.json`, `final_verification.json`, `all_positions_repack_manifest.json`, `all_positions_independent_packet_parse.json`, `all_positions_simple_index_mapping.json`, `final_strict_explode.log`, `final_decoded_contact_sheet.png`, `final_disposition.json` and `final_artifact_manifest.json`.

## Remaining decision and exact native test
Human wording/layout review is still outstanding. This is development-only preparation, not approval or game selection. No ISO or XBE was changed.

A separately authorized native comparison must use this exact final hash and check:640×480 geometry; caption onset/fade; uninterrupted6.433–7.033hold; caption clearing at7.033; fade to black at7.500; final no-picture scheduling; full original audio drain and natural transition. Skip and re-entry are separate follow-up cases.017 success cannot prove this new asset/profile, and offline checks do not establish native EOF or decoder lifetime behavior.

Only the new task work directory was written. All prior pinned artifacts and the first rejected candidate/evidence remain unchanged. No UI, input, speakers, xemu, HDD, EEPROM, saves/settings, installation, upload, cloud transfer or game-image writes. No denied, pending or uncertain external action.
