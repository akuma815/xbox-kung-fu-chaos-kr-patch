# Expanded font independent verification 002: focused readback

## Result and scope

**PASS for the pinned 170-draft standalone candidate.** This is static artifact evidence only. Runtime verification, human wording/font approval, design adoption, ISO selection and distribution eligibility remain false. No emulator, game, window, input, focus, configuration or existing process was manipulated. Candidate payloads, historical artifacts and UI63 ISO003 were not changed.

This is an additional independent audit, not a replacement for `expanded_font_independent_002.md` or its checker. Those pre-existing files were left untouched. No aggregate regression suite was run because other workers were adding tests. No project-wide test total is claimed here.

Reproduce from any directory:

`python -B workspace/scripts/check_expanded_font_independent_002_focused.py`

The checker writes only its focused JSON and log under `qa/logs`. It neither imports nor runs a candidate builder. It implements ABC parsing, RenderWare chunk traversal, a BC3 decoder, byte allowlists, exact rational sampler checks and lookup oracles independently. Pillow is used for PNG reading, image regions and the shared FreeType rasterizer, not BC3 decoding. Hand-constructed vectors exercise both BC3 alpha modes and the mandatory four-color RGB mode even when endpoint0 <= endpoint1.

## Bound evidence

- Demand006 SHA-256: `490e21f9ea53b207dd894bfd86fccaa689b2cc1328f597be6711291e8fef2b74`.
- Candidate002 manifest SHA-256: `da3c7d9b178a80ca09abade265b2529ecfeb5a2ee42f1aad08b8d649dcaf5e79`.
- Focused checker SHA-256: `7cbd8e10b8f43218634dbed50764e459ffe116e64314de19e5d779a7463450f2`.
- Focused JSON SHA-256: `a98f1ef4ec5e95f845f6af9acc678b740e276acc432f4c382204635bb86b377f`.
- Focused log SHA-256: `90b89e25e276ac928620064d6247c07d13cb8fbf8f2bf05573e934a5c363ebe2`.
- UI63 ISO003 SHA-256: `e25feef6fb937cdfb460866197cf0ae94079c4f313190060edd7f38889fe9bcf`.

All manifest input, builder and dependency identities were checked, but builder verdicts were not accepted as proof. Candidate002 contains exactly the expected 16 files; all 15 payload hashes match. Previous001 manifest and all 15 payload hashes also match. The 170 unique entry IDs, draft files and text hashes are checked. Family demand is independently reconstructed from those entries' pinned rendered repertoires; every entry has explicit glyph coverage on each required family, not merely fallback availability. NUMBER and UNRESOLVED have zero declared demand. This validates the fixed demand contract, not the completeness of extraction or runtime consumer classification.

## Repertoire, records and capacity

- **ORNATE:** 368 records, including fallback and 224 original explicit codes. 143 added Hangul cells, 14 additional codepoints versus001. Atlas 512 x 1024; 252 appendix cells, 109 unused. ABC 8,860 bytes; native chunk 524,416 bytes.
- **SIMPLE:** 486 records, including fallback and 224 original explicit codes. 261 added cells: 259 Hangul plus U+2018 and U+2019. 16 additional Hangul versus001. Atlas 512 x 1024; 675 appendix cells, 414 unused. ABC 11,692 bytes; native chunk 524,416 bytes.
- **SYSTEM:** 303 records, including fallback and 224 original explicit codes. 78 added Hangul cells, no additional codepoint versus001. Atlas 512 x 512; 225 appendix cells, 147 unused. ABC 7,300 bytes; native chunk 262,272 bytes. All five SYSTEM payload files are byte-for-byte identical to001.

There are 482 added glyph cells across the families, comprising 480 family-specific Hangul cells and two quotation marks. The 14 + 16 family deltas share one syllable, so the union is **29 unique additional Hangul**. All previous001 explicit codepoints are retained. ORNATE and SIMPLE appendix placements are regenerated in sorted order; preservation claims for old game pixels refer to the original upper atlas, not byte-identical appendix placement versus001.

Each family exhaustively passes all 65,536 uint16 binary-search inputs against both lower-bound and dictionary oracles. Explicit hits are 367 / 485 / 302; fallback inputs are 65,169 / 65,051 / 65,234. Fallback does not count as coverage.

## Original data and sampling preservation

Every original record is read directly from the immutable extracted ABC. Only the old V float bytes change: /2 for ORNATE and SYSTEM, /4 for SIMPLE. U, codepoints, metrics, fallback and line height are unchanged. Header changes are confined to atlas height, maximum codepoint and record count. Native changes are confined to the declared outer size, struct size, height and payload size; Xbox platform, name, format, mip count, all protected header bytes and extension bytes match source.

All original compressed upper blocks are byte-identical. The independent BC3 decoder verifies every decoded original pixel and each entire final PNG preview. All **1,350 old V endpoints** preserve exact rational H*V and binary32 H*V bytes. A further **22,275 exact affine interpolation checks** pass. Every two-tap vertical linear support lies inside unchanged original rows, with maximum rows 366 / 228 / 220. Full pixel rows covering that support are identical.

SIMPLE retains 47 differing rounded H-1 crop diagnostics; ORNATE and SYSTEM have zero. These diagnostics are not sampler invariants. They are consistent with the exact normalized-sampling preservation described in `font_sampling_review_001.md` and are not repaired by disturbing V. Actual GPU behavior remains unobserved.

## Added glyphs and compression limits

All 482 added cells map to real, non-`.notdef` glyphs in pinned Galmuri11, SHA-256 `2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f`. Embedded license metadata matches the manifest. Font licensing does not authorize distributing retained game assets.

Oversized independent rasterization checks complete glyph ink before cropping. All source ink stays strictly inside both cell and sample bounds. Allocation, codepoint, UV bytes, advance and metrics match the declared profile. All independently decoded samples are nonempty, have exactly the source ink bounds, and have no ink below their sample. Across every appendix pixel, zero/nonzero alpha support matches the full source raster, including unused space: no missing or stray ink.

**New glyph alpha is not uniformly lossless.** Compared with the uncompressed FreeType raster:

- ORNATE: exact alpha across all 262,144 appendix pixels; maximum error 0.
- SIMPLE: 16,955 of 393,216 appendix alpha values differ; maximum absolute error 48 on the 0..255 scale.
- SYSTEM: 5,014 of 131,072 appendix alpha values differ; maximum absolute error 45. SYSTEM remains byte-identical to001.

The JSON retains complete error histograms. These measurements characterize existing BC3 quantization; they are neither a new visual approval nor proof of visible failure. Bounds and ink support equality do not establish perceived stroke quality. The written compressed pixels match their PNG previews exactly.

## Preservation and remaining gates

The audit records before/after SHA-256, size and modification time for **261 fixed protected paths**, all unchanged. **244** also match the prior pre-build inventory. This scope includes fixed demand inputs, candidate001, candidate002, all four historical PoC build directories and the selected draft files. UI63 ISO003 matches its fixed hash and build manifest. Concurrently created unrelated drafts, reports and tests are deliberately outside the inventory; no full-tree immutability claim is made. Observed equality does not prove the historical absence of transient writes.

Remaining gates are unchanged:

1. Human adoption of wording and font design.
2. Full corpus, dynamic values and unresolved consumer-path closure.
3. Separate controller-icon/control resources and rendering evidence.
4. Container integration, loader acceptance, texture upload, memory/residency/lifetime and transitions.
5. Actual new-glyph sampling, guard behavior, readability, baseline, spacing, clipping and contrast on game backgrounds. Added records retain endpoint-denominator UVs; the old-glyph proof does not validate this new-glyph convention.
6. Authorized runtime observations and interaction checks. No launch, rebuild, integration, distribution or release approval follows from this audit.
