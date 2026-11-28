# Independent verification of exact JAM WMV development candidate

PASS: static/offline artifact verification. NOT native runtime verification; wording/layout unapproved; not game-selected or release-ready.

Candidate: jambanner_all_positions_explicit_padding.wmv, 1,188,953 bytes, SHA-256 245056af1178b703d84202bf885f7e1f295ee18792ea2b21652952397f119217.
Source SHA-256 4b76cfdbf9532ad10f112c8d4d708e05741c69135f29748c6a2e0f893bbad046.

New verification code reads source/candidate bytes directly, using a separately written ASF parser cross-checked against PyAV demux. No producer checker was executed/imported. Existing FFmpeg/PyAV/Capstone were reused, at most two decoder threads and below-normal priority. No encoding, installations, UI/audio output, game media, settings or uploads.

Verified all 232 video object PTS/durations, 209 picture PTS, 23 zero-picture slots, 22 compressed WMA objects including metadata/extradata, identical PCM hashes and 342,016 samples per channel. Source 6.433 to 7.033 hold retained. Original source has compressed ASF payload groups; parser explicitly handles these. Complete fragment extents are assembled without gaps/overlaps and independently match demux hashes. Candidate has 58 20,480-byte packets, all with explicit 2-byte padding. Index spans cover complete keyframe objects, all top-level extents end exactly at EOF. Header is actual 640x480 WMV2, 24bpp, biSizeImage921600, private f6e8ae00.

All209 actual compressed picture packets equal corrected encoder output. Decoding those alone produces identical full-frame YUV hashes and timestamps to final WMV with repeats. All209 corrected input frames equal fresh in-memory ITU601 limited-range conversion from exact proof master. White Y235 and final black Y16 verified. Final exit corners across pictures194..208 are 237,220,201,187,170,152,135,118,102,86,67,52,32,17,0. Fresh strict FFmpeg xerror/err_detect explode decode passes.

Every inserted repeat equals the derived q3/30-row payload8efffffffe50; q2 construction reproduces source terminal8afffffffe50. Actual payloads194..208 all have I-picture type bit0. Fresh immutable source XBE disassembly confirms I-header MOV [esi+0x144],1 at0x291085 and P-header XOR [esi+0x144],1 at0x291102. ROW branch consumes the full row count at codec+0x64 independently of slicing. This bounds the identified rounding-parity hazard because no real P-picture follows the middle repeats. It does NOT prove all native decoder state equivalence. No native compatibility is inherited from017.

Remaining gates: human wording/layout approval, then separately authorized exact-hash native 640x480 test covering caption onset/fade, uninterrupted6.433-7.033 hold, clearing7.033, fade black7.500, terminal repeats, full original audio drain and natural transition. Skip/re-entry are separate cases. Native EOF/lifetime is untested despite structural EOF pass.

Reproduce with Python312: verify.py; native_check.py; repeat_check.py. All writes are inside this new directory. hashes_before/after prove protected source/candidate/producer artifacts unchanged; native_state_independent records source XBE before/after equality. Producer final artifact manifest also verified. See result.json, asf_independent.json, media_details.json, strict_decode.log and supplemental native/repeat JSON for full denominators. An initial verifier run exposed unsupported compressed source ASF groups in the new parser, not a candidate defect; handling was added and full verification passed.
