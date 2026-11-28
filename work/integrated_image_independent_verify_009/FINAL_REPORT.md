# Independent final ISO009 verification

Status: PASS_INDEPENDENT_FINAL_STATIC. Runtime: NOT_RUN.

Final image: build/poc_integrated_1010_009/KungFuChaos_Integrated1010_Loading_Locked_HUD11_MovieGrades5_Dev_009.iso
Size: 3,482,644,480 bytes.
SHA256: d7d2cc44d9f6d719e1ddcdd00f7297d286ed9d9c6cc3030da30f75bbcbc122cd

## Established on actual final bytes

- Independently parsed the actual final XDVDFS tree: 400 files and 23 directory entries. Metadata and allocation geometry are ISO008-exact. Parsed global_en.group by member names (58 JAM members) and global_en.txd by native names (73 textures).
- Exactly five selected native images match the pinned selected candidate and previously independently reviewed decoded pixels: hud_colossal_hit = 초대박; hud_sleeper_hit = 뜻밖의 흥행작; hud_breakeven = 본전; hud_turkey = 망작; hud_straight_to_video = 비디오 직행.
- Independently reconstructed the five block masks from their aligned rectangles, verified their complete editable/protected partition, source native/PNG mappings, clean references, artwork composition, exact alpha, preserved outside pixels, headers, native dimensions and BC3 metadata. The standards-correct decoder always uses four color entries, including c0 <= c1. It does not use texture2ddecoder 1.0.6.
- The independent final-write plan contains 3,070 disjoint changed BC3 blocks and 42,553 differing bytes. All remaining group/TXD/native headers, archive members and padding are byte-exact to ISO008. All other 68 native textures are unchanged. Straight-to-video has no protected payload blocks; its native header and sibling protection are tested instead.
- Every byte outside those selected changes is ISO008-exact across the entire image, including filesystem metadata, padding, slack and EOF. Whole-image inversion reproduces ISO008 exactly, SHA256 91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56.
- Original source was independently whole-hashed: 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2, 3,478,323,200 bytes. Every final file was compared with both original and ISO008. Only global_en.group differs from ISO008. Versus original, four files differ (default.xbe, front_end_en.group, global_en.group, loader_en.group), and 396 are unchanged.
- All 2,295 inherited original-prefix writes were checked against immutable original bytes, disjoint ownership and complete prefix coverage. Both appended extents were checked for named filesystem placement, length, full content and final EOF. The declared prefix complement is exact after excluding zero-length intervals. This confirms preservation of fonts, strings, loading, 잠김 and inherited edits, not merely the five new payloads.
- The previous eleven HUD native structures were separately matched to their selected film-banner and rank/penalty candidates, including the corrected 라이트! selection. The unchanged XBE hashes to 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce.
- All 1,871 frozen inputs were independently whole-hashed before and after. This includes producer pin scope plus independently selected source-plan, font, native, component-review and previous-final-review files. Source and reference ISO identities are recorded separately in whole-image hashes.
- Producer declarations were compared only after actual-byte proof: all 3,070 absolute movie-grade writes match the independently derived plan after order normalization; inherited prefix/locked/HUD11 declarations and manifest links match.

## Fault tests and visual inspection

31 rejection controls cover stale/wrong artifacts, old expected bytes, overlap, missing/unexplained/wrong-owner writers, every selected native header, available protected payloads, unrelated native data, JAM/TXD metadata, archive padding, final lengths, wrong literal selection and original-language payload substitution. Actual-image byte windows additionally test volume metadata, directory metadata, prefix slack, archive padding and EOF padding. Faults are in-memory only; source and final images are never modified.

final_consumer.png and final_consumer75.png were decoded directly from final ISO009 bytes and visually inspected at the modeled consumer sizes and 75% scale against dark, midgray and light backgrounds. All five fixed Korean literals are visible without clipping or old English residue in these static views. These are explicitly labeled STATIC DECODE / NOT GAMEPLAY. The design remains provisional pixel lettering; this inspection is not final human style approval or proof of runtime readability.

## Evidence and reproduction

- verify.py: read-only artifact verification; writes evidence only in this directory. Run with Python -B.
- supplemental.py: independent source-coordinate, inherited-native, declared-complement, manifest and actual-byte fault cross-checks. Run after verify.py with Python -B.
- independent_expected_writes.json: own block-level source-to-final plan, derived from actual named geometry and candidate bytes rather than producer offsets.
- verification.json: complete hashes, per-file comparison, per-native hashes and mappings, alpha/protection results and rejection outcomes.
- supplemental_crosscheck.json: source coordinates, preserved eleven HUD natives, declaration cross-checks and additional fault results.
- frozen_before.json / frozen_after.json: whole-file preservation evidence.
- report_hashes.json: hashes of evidence, rendered previews and verifier sources.

Reviewed independent XDVDFS/container parser and BC3 functions were reused read-only. No producer mutation main or validator was executed as verification evidence. No GUI, emulator, input/focus operations, process management, upload, transfer or installation occurred. Only work/integrated_image_independent_verify_009 was written.

## Boundaries

ISO009 has NOT RUN. ISO008's separately observed Korean menu/warning and user-confirmed title/loading are prior-baseline observations, not runtime proof for ISO009. Normal gameplay remained blocked by the controller warning. Static LINEAR/WRAP, exact pixels and consumer-scale previews do not establish real load/reachability, GPU sampling/blending/tint or playthrough behavior. A later authorized run must use a verified clean HDD baseline, not reuse the 002 HDD carrying ISO008 caches.

This is a non-distributable development image, with no final human art/prose or release approval. Component review establishes source meaning/style checks for exact selected bytes; it is not silently promoted to final consumer/runtime approval.
