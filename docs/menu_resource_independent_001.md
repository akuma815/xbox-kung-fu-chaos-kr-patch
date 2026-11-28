# Independent menu resource audit 001

## Verdict and scope

PASS for static integrity of the exact engineering resource candidate below. No structural or preservation defect was found within the audited scope. This is not loader, rendering, gameplay, release, or human design approval.

The audit was file-only. It did not operate an emulator, UI, window, focus, or input; change any game resource, source ISO, or existing PoC; or generate an ISO. It added its own checker, report, and logs only. Relevant build/reinsertion and Expected Write conventions were reviewed. Existing project builders were not imported by the independent artifact checker.

## Frozen artifact

- Source group: 2,115,584 bytes; SHA-256 `eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8`.
- Candidate: `work/menu_resource_candidate_001/global_en.group`, 4,466,688 bytes; SHA-256 `e31b4df94f76a67ce9a8171af00573086124dca92cbc613537316fb4bfc7d681`.
- Growth: 2,351,104 bytes. Original member storage remains present; the four current directory entries point to appended replacements.
- Original ISO: 3,478,323,200 bytes; SHA-256 `3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2`.

## Independent checks against written bytes

`workspace/scripts/verify_menu_resource_candidate.py` performs its own JAM directory and RenderWare chunk walks rather than importing the resource builder or accepting its success flags. Its result is `qa/logs/menu_resource_independent_001.json`.

1. Full ISO hash matches the declared source. The original group matches its extraction-manifest hash and direct ISO slice. All 58 original member payloads match both their direct ISO slices and separately extracted files.
2. Both directories contain the same ordered 58 identities, with unique names, bounded nonoverlapping member extents, valid sector coordinates, and exact declared container extents.
3. Exactly four members differ: strings.inf, fe_font_ornate.abc, fe_font_simple.abc, and global_en.txd. All other 54 payloads remain byte-identical.
4. The entire original prefix is reconstructed independently by permitting only payload length at +8 and the four directory sector/size pairs. These five ranges cover 36 bytes, of which 17 actually change. Every other original byte, including unknown fields, names, historical member data, and padding, is identical. The producer's write manifest matches these exact ranges and before/after bytes without overlap.
5. Appended members are contiguous in the prescribed sorted order and sector-aligned. All padding is zero and the final file has no unexplained tail. Observed offset/size/padding: ornate ABC 2,115,584 / 7,756 / 436; simple ABC 2,123,776 / 8,884 / 1,356; TXD 2,134,016 / 2,165,928 / 856; INF 4,300,800 / 165,584 / 304. The producer append manifest also matches the observed full tail.
6. Complete TXD parsing finds 73 textures in unchanged order. Only the ornate and simple native chunks differ. All 71 other native chunks and all dictionary/extension metadata are byte-identical. Root identity/version remain unchanged and the new root length is exact. Both changed native chunks have bounded nested chunks, matching ABC/native geometry, exact struct/native/pixel lengths, Xbox platform/BC3 format, and preserved extension bytes.
7. Exactly 63 unique wording identities come from the hash-pinned 21 title/menu, 14 battle-flow, and 28 settings drafts. Draft contents match the pinned demand entries. The source baseline is pinned and every source record is bound to its raw source bytes. Independent whole-INF reconstruction reproduces the written output exactly: 63 expected text changes, 1,052 raw unselected records, original ordering, BOM, framing, prefixes, suffixes, and any inter-record bytes. This is stronger than a semantic text-only comparison.
8. Glyph demand is recomputed from actual selected wording and its declared physical font families. ORNATE contains 322 records, with all 99 required codepoints and 97 additions; SIMPLE contains 369 records, with all 153 required codepoints and 144 additions. Neither contains missing or extraneous added codepoints. Both retain the original 224 mapped codes plus fallback record. All UV rectangles are bounded; all 225 original records preserve their metrics/code/U coordinates and decoded pixel crops. Every added compressed glyph has nonempty alpha. Original BC3 atlas bytes remain unchanged. These checks establish static glyph supply, not legibility or live consumer reachability.
9. All input hashes recorded by the builder still match. Human approval remains not_received, selected_for_build remains false, and distribution eligibility remains false in the draft artifacts. The development-only selection has not silently promoted the drafts.

## Latest test snapshot

After the author declared completion, discovery over both `workspace/tests/test*.py` and `tests/test*.py` found and ran 104 tests: 104 passed, zero failures, zero errors, zero skips. This includes all 12 new resource checks. The resource rebuild test reproduced the exact group and verification report in memory. Other cases reject protected-byte mutations, corrupt appends/tails, overlapping writes/members, invalid extents, truncated TXD, and wording-contract tampering.

- Full output: `qa/logs/menu_resource_tests_001.txt`.
- Exact test-file SHA-256 snapshot and artifact binding: `qa/logs/menu_resource_tests_001.json`.
- The 104-test total is observed discovery, not extrapolated from earlier runs. Some tests verify current artifacts/reproducibility; their inclusion does not turn static evidence into runtime proof.

The final test log also records post-test full hashes of the original ISO and existing one-glyph PoC, confirming both still match their prior identities.

## Remaining gates and limits

The builder implements a coherent bounded development resource assembly, not a complete primary product/distribution build. Appending resources more than doubles group storage; static offsets do not establish that the game loader accepts relocation, larger file allocations, increased texture sizes, residency, or GPU uploads. Unknown JAM semantics were preserved, not proven irrelevant. The conditional SIMPLE lock-key-to-string join is still unresolved.

Actual Hangul rendering, font style, baseline, filtering, spacing, wrapping, clipping, menu transitions, and gameplay have not been observed for this candidate. The preservation of decoded old glyph crops cannot establish equal GPU filtering behavior. Wording and Galmuri engineering profiles still require human review. System-font candidate integration, six storage warnings, dynamic values, full translation coverage, final ISO packing, distributable patch construction, and runtime-success claims remain outside this result.

The next discriminating evidence is loader/renderer consumption of this exact scoped resource, followed by route-specific UI checks, only through an explicitly permitted runtime workflow that does not disturb the user's work. No runtime action was attempted here.
