# Expanded font candidate 002: fixed 170-draft scope

## Status

Standalone, unapproved engineering candidate. The pinned demand006 repertoire is fully represented in the three requested font families. This is a static file result, not actual game loading, GPU rendering, layout approval, translation approval or release eligibility. No container/ISO integration or runtime action was performed.

The 170 authored drafts contain 329 rendered codepoints, including 308 distinct Hangul syllables. Relative to unchanged candidate001, ORNATE needs 14 more Hangul and SIMPLE needs 16; one syllable occurs in both, so the new unique union is 29. SYSTEM demand is unchanged. NUMBER and unresolved-family demand are zero. Leading `<0.7>` and `<0.8>` commands remain preserved in the drafts and are excluded only from rendered-glyph demand by the existing demand006 consumer contract.

## Candidate geometry

- ORNATE: 512 x 1024; 368 records (one original fallback, 224 original explicit records, 143 appended records). Appended Hangul: 143; additions beyond001: 14. Capacity 252, unused 109.
  Original metric height 31; sample height 33; allocation 28 x 36; raster size 24; draw origin (2,5); advance 26.
- SIMPLE: 512 x 1024; 486 records (one original fallback, 224 original explicit records, 261 appended records). Appended Hangul: 259; additions beyond001: 16. Capacity 675, unused 414.
  Original metric height 23; sample height 25; allocation 20 x 28; raster size 16; draw origin (2,5); advance 18.
- SYSTEM: 512 x 512; 303 records (one original fallback, 224 original explicit records, 78 appended records). Appended Hangul: 78; additions beyond001: 0. Capacity 225, unused 147.
  Original metric height 26; sample height 28; allocation 20 x 28; raster size 16; draw origin (2,5); advance 18.

SIMPLE retains U+2018/U+2019 in addition to its 259 appended Hangul. Across all three families, 482 appended records exist, comprising 480 Hangul records plus these two punctuation records. Family duplicates are not unique Unicode syllables. SYSTEM's ABC, native texture, BC3 atlas, PNG preview and glyph map are all byte-identical to001.

## Build invariants

- Build from immutable original ABCs and the original TXD native chunks, never by incrementally rescaling candidate001. Copy original BC3 upper blocks verbatim. Regenerate the lower region from the full sorted demand with pinned Galmuri11. Historical candidate001 is untouched; newly appended glyph positions in002 are allowed to differ from001 due to sorted full-demand packing.
- Original V coordinates use float32(originalV * oldH / newH), with exact real H*V and binary32 H*V checks. Original U, codepoints, metrics and line height are preserved. ORNATE/SYSTEM V divide by2; SIMPLE V divides by4.
- Only declared ABC height/max-code/count and original V bytes change. Only declared native chunk sizes, height and payload length change; source extension and all protected native header bytes remain identical.
- Verify every explicit uint16 lookup population and fallback behavior. No missing glyph is silently mapped to fallback. Require exact demanded additions with no omissions or extras.
- Rasterize each glyph on an oversized canvas before cutting the cell, to detect actual clipping. Require CMAP coverage, nonempty ink, strict cell/sample bounds and unchanged ink bounds after BC3 decode. PNG previews decode from the written BC3 payload.
- Sorted Unicode table and deterministic sorted packing are generated from the pinned demand, not hand-edited assignment files.
- Enforce fail-closed input hashes, original geometry, 170 unique entries, zero human approvals, family demand consistency, 14/16/0 delta, 29-codepoint union and unchanged SYSTEM payloads. Refuse output collisions and paths outside a child of work.

## Identities

- Demand006: `490e21f9ea53b207dd894bfd86fccaa689b2cc1328f597be6711291e8fef2b74`.
- Candidate001 verification (read-only comparison): `30df6f6191fb3eb41ccaec1853826fbf25b8935c4ce094120624b811f2ad9437`.
- Candidate002 verification: `da3c7d9b178a80ca09abade265b2529ecfeb5a2ee42f1aad08b8d649dcaf5e79`.
- Galmuri11: `2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f`; Version 2.403;hotconv 1.1.1;makeotfexe 2.6.0 DEVELOPMENT; SIL OFL1.1. Its license does not authorize distribution of retained game pixels.
- ornate/fe_font_ornate.abc: 8860 bytes; SHA-256 `33856f43feb1adb5cf6d968d3e5e66c999cc53237f1d4ba5691b7ca0352365c3`.
- ornate/fe_font_ornate.native_texture.bin: 524416 bytes; SHA-256 `7d8aef517934c4a2f764d59abb36f5c08c01c3112bf0a5dd7ec32cad2f9917b9`.
- simple/fe_font_simple.abc: 11692 bytes; SHA-256 `c6ad5b5450f1b49aba73ec159a6abec37ba672dd16cac69382f16deda97af590`.
- simple/fe_font_simple.native_texture.bin: 524416 bytes; SHA-256 `e86284ec9f4d301b31156c0cde5d5d86489a07b9917608de557c2a76377c29e7`.
- system/fe_font_system.abc: 7300 bytes; SHA-256 `5bd9d7e8209d4fa464c7f17060696b807e1b7d1c928fa98b9f61be3bb2efbede`.
- system/fe_font_system.native_texture.bin: 262272 bytes; SHA-256 `dbf7516d28a4007c45f5da30196ec751a7d9f7340f7b1fac5b865a36c340bbbd`.

All fifteen payload identities, dependency versions/hashes and builder identities are recorded in `work/font_expanded_candidates_002/verification.json`. Python3.12.10, Pillow12.3.0, FreeType2.14.3 and fontTools4.63.0 were used.

## Reproduction and tests

- Builder: `python -B workspace/scripts/build_expanded_font_candidates_002.py --output-dir work/font_expanded_candidates_002_rebuild`. Use a new directory; existing outputs are deliberately never overwritten.
- New regression suite: `python -B workspace/tests/test_expanded_font_candidates_002.py`. It has17 tests, including deterministic rebuild/disk comparison, full uint16 search, source/old-glyph preservation, metric checks, clipping, exact delta, unchanged SYSTEM and negative cases.
- Independent readback: `python -B workspace/scripts/check_expanded_font_independent_002.py`. It does not import a builder. It traverses the source RenderWare dictionary, parses final records, reconstructs byte allowlists, checks all old texel positions and support, rasterizes oversized glyphs and compares binary search against a separate lower-bound oracle. It also runs both regression discovery roots and verifies the saved pre-build protected inventory.
- Independent results and claim limits: [expanded_font_independent_002.md](expanded_font_independent_002.md).

## Remaining gates

The fixed170 authored corpus is not the whole game or all dynamic strings. Conditional consumer paths remain as recorded in demand006. Font design, translation meaning and appearance have no human approval. Original-glyph H*V preservation does not validate the retained endpoint-denominator profile for new-glyph GPU sampling, baseline, kerning/spacing, clipping on actual UI, or background contrast. Atlas capacity is geometric capacity, not measured RAM/VRAM residency. Separate integration must address sequential resource loading, upload, lifetime and routes before any runtime or release claim. ISO003 and its UI63 scope remain unchanged.
