# Independent final ISO008 verification

Status: PASS_INDEPENDENT_FINAL_STATIC. Runtime: NOT_RUN.

Final image: build/poc_integrated_1010_008/KungFuChaos_Integrated1010_Loading_Locked_HUD11_Dev_008.iso
Size: 3,482,644,480 bytes.
SHA256: 91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56

## Established on actual final bytes

- Independently parsed XDVDFS, the named global_en.group JAM archive (58 members), named global_en.txd, and its 73 native textures. All filesystem metadata and allocation geometry match ISO007.
- Exactly 11 final native structures/payloads match the two pinned selected candidates. Independent BC3 decode matches each selected native preview pixel-for-pixel. Current wording, artwork pins, source PNGs, original native ordinals/offsets, and source/review mappings were checked. The final lights asset is the corrected 라이트! candidate, not the superseded 조명! candidate.
- Five film literals: 라이트!, 카메라!, 액션!, 컷!, 촬영 끝!. Six rank/penalty literals: 1위, 2위, 3위, 4위, 벌칙 +3초, 벌칙 +6초.
- Exactly 4,757 disjoint BC3 blocks contain 65,976 differing bytes from ISO007. Full-image comparison permits only the selected final block bytes. Every other byte, including the other 62 native textures, fonts, strings, 잠김, JAM members, headers and padding, is ISO007-exact. Protected pixels outside every selected envelope decode identically.
- Whole-image inversion is byte-exact to ISO007 and hashes to 3b2942477e26db1e823bb66c27ae03c5323de7ab7bce6eaf38c1ec3b341d547f.
- Independently rehashed immutable original: 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2. All 400 files compared: 4 changed (default.xbe, front_end_en.group, global_en.group, loader_en.group), 396 unchanged; 23 directory entries.
- All 2,295 original-prefix writes match immutable source bytes, have disjoint ownership, and explain the complete final prefix. The declared protected intervals are the exact complement. Both named append extents match content hashes, filesystem placement and size; exact final EOF checked. Inherited prefix/locked plans remain ISO007-exact.
- All 1,579 producer-declared frozen input files were independently whole-hashed before and after verification. Manifest links, selected candidate/selection pins, and current wording-index pin passed.
- Actual-artifact rejection checks cover overlap, stale source, missing writes, wrong native identity, each selected native header/protected payload, JAM/TXD header, unrelated native, archive padding, length changes, and old 조명! substitution. Supplemental valid/invalid controlled writes exercise protected/unregistered writers, malformed length, unexpected bytes and EOF.

## Evidence and boundaries

verification.json contains per-file hashes, per-native payload/RGBA/preview hashes, whole-image hashes, exact counts and artifact negative outcomes. supplemental_crosscheck.json binds original source coordinates and actual-byte declarations. final_iso008_native_composites.png is decoded directly from the final ISO on black/dark/white backgrounds. frozen_hashes_verified.json records the whole-file preservation scope. report_hashes.json hashes all evidence and checker sources.

Producer mutation scripts and producer validators were not executed or used as independent evidence. Prior independent parsing/BC3 code was reused read-only with Python bytecode writes disabled. Only this new verification directory was written. No GUI, emulator, input/focus manipulation, upload, transfer or installation occurred.

This establishes static integrity, not runtime reachability, GPU sampling/blending/tint, actual display readability or playthrough behavior. Stored LINEAR/WRAP remains only static evidence. Prior translation/style reviews were not repeated because final native bytes match their selected candidates. Only the user's exact lights wording is approved; overall artwork/runtime/release approval remains absent. The image remains a non-distributable development artifact.
