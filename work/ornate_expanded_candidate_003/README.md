# ORNATE expanded candidate003

## Result and scope

This is an isolated **static-only, unapproved development font candidate**. It is not a game build, runtime compatibility result, approved font design or distributable patch.

The final audit010 binding is `work/analysis/ui_font_requirements_010.json`, SHA-256 `75f1b5bfcb8018eb3c34deccdc0f16329eec223a3f4a75e574783c98312a3900`. That audit covers 372 current primary draft records: 359 have static or conditional family evidence and 13 remain unresolved. This candidate handles only the 219 ORNATE records and their exact 300 required codepoints. It does not allocate the unresolved 13 records, future wording, runtime insertion values or the whole game's text.

- 144 missing Hangul glyphs added. Required glyphs missing afterward: zero. Required lookup never falls back.
- 225 original ABC records, including fallback, plus 143 inherited candidate002 glyphs and 144 additions: 512 total records, 511 searchable codes.
- Atlas: 512 x 2048 BC3, one mip. 287 of 756 appended cells occupied; 469 geometrical cells remain.
- New raster source: pinned Galmuri11, 24px, draw origin (2,5), 28 x 36 allocation, 28 x 33 sample, 31px font metric and 26px advance.
- All canonical prose, source files, previous candidates, INF, JAM and ISO files remain unchanged. No UI, emulator, process-state, window, focus or input operation was used.

## Exact preservation

The immutable source atlas is 512 x 512. All 262,144 original BC3 bytes are retained at their original offsets, as are every inherited candidate002 glyph cell's BC3 blocks. Added cells are written only into previously transparent space. Atlas extension begins with transparent zero BC3 blocks. The exact expected-write plan records 1,296 non-overlapping block-row writes, with before and after hashes. Of 9,072 permitted new-cell blocks, 5,260 differ from the template.

Original U, metrics and code bytes stay unchanged. Original V is calculated directly from the immutable source as V/4. Inherited candidate002 V is divided by two. The final records satisfy exact rational and binary32 dimension-times-UV equality. The independent verifier checks all 225 original and 368 inherited records, every original decoded RGBA pixel, complete inherited linear-filter support, and all 143 inherited appended cells. No H-minus-one crop is used as preservation evidence.

The original fallback remains the first record. All searchable records remain unique and Unicode-sorted. Existing slot order is unchanged; the 144 missing codes are sorted and appended in slots143 through286.

## New-glyph sampling limitation

New glyphs retain the historical endpoint-denominator profile: x/511, y/2047, (x+27)/511, (y+32)/2047. Inherited glyphs instead retain their exact previous sampling through V scaling. These two facts are explicit and must not be confused.

For each new glyph, verification uses actual W x U and H x V to compute linear-filter support. It confirms finite normalized coordinates, bounded support, all raster ink within the sample, no adjacent glyph ink in the support, nonempty BC3-decoded ink and exact binary masks. This is static geometric evidence, **not proof that the target GPU's sampling, glyph size, baseline, spacing or appearance is acceptable**.

BC3 is a lossy format. For these particular 144 raster tiles, the decoded alpha happens to be exact: maximum alpha error zero, changed alpha pixels zero, binary masks144/144 equal. This does not generalize to other glyph sources or imply runtime appearance approval. The full per-glyph measurements are in `assets/raster_decode_checks.json`.

## Files and byte costs

- `assets/fe_font_ornate.abc`: 12,316 bytes.
- `assets/atlas.bc3`: 1,048,576 bytes.
- `assets/fe_font_ornate.native_texture.bin`: 1,048,704 bytes.
- `assets/fe_font_ornate.txd`: 1,048,744 bytes, one texture only.
- `assets/glyph_map.json`: exact inherited and appended placement.
- `assets/atlas_decoded.png`: directly decoded BC3 atlas.
- `assets/new_144_glyphs_STATIC_NOT_RUNTIME.png`: diagnostic sheet of added glyphs.
- `assets/manifest.json`: complete input, dependency, output and claim bindings.

**The standalone TXD contains only ORNATE. It MUST NOT replace the full `global_en.txd` dictionary.** No integration was performed. Any later integration must merge the correct native texture into a full dictionary and separately validate sequential JAM offsets, sizes, padding and subsequent members.

The compressed payload grows by 524,288 bytes versus candidate002. Expansion analysis001 identifies a conditional 1MiB overlap increment from the larger TXD staging extent plus the larger texture allocation. That is not total peak process memory or a safe budget. The inspected source population has no texture axis above1024. Runtime2048 support, allocation success, filtering, active residency, transition lifetime and layout are **unverified**.

## Dense placement and later boundary evidence

The last real glyph uses slot286, allocation (448,1052,28,36), with sample ending at row1085 exclusive and allocation ending at1088. Seventeen cells begin below row1024; another eighteen straddle it. The current demand therefore reaches only the beginning of the lower half. It does not exercise the deep lower half or atlas bottom.

`future_boundary_probe_plan.json` is a plan, not a built artifact. It proposes a separately versioned candidate that copies existing, identified new glyph blocks to (0,1120), (224,1532) and (476,2012), remapping only those three new codes in that probe. The exact reference slots and codepoints are recorded. No artificial probe was inserted into the actual candidate.

The near-bottom cell would end at2048, but a glyph's natural ink and gutter do not consume every last texel. Seeing that glyph would not prove row2047 itself. The plan distinguishes a separate explicit edge-marker experiment if exact last-row consumption becomes necessary. Runtime observation requires renewed explicit permission and must cover allocation, real styles, Latin/accented preservation, memory-demanding transitions and resource lifetime, not just a title-screen screenshot.

## Reproduce and verify

From the project root:

    python -B work/ornate_expanded_candidate_003/build_candidate.py --check-existing
    python -B work/ornate_expanded_candidate_003/test_contracts.py
    python -B work/ornate_expanded_candidate_003/verify_independent.py

All10 generated outputs reproduce byte-for-byte. The builder refuses existing output folders and rejects outputs outside this new candidate folder. To generate a second local copy, choose a new child folder with `--output-dir`; do not delete or overwrite the current assets.

29 controlled tests cover format truncation, count and sort failures, exact missing-glyph rejection, malformed native chunks, source and inherited mutations, the incorrect H-minus-one transform, finite UV bounds, first/last/capacity overflow, all756 disjoint slots, writer overlap, protected source bytes, expected-byte mismatch, missing font cmap, empty and oversized raster, neighboring ink, output collisions and audit drift. One initial synthetic H-minus-one counterexample used rounding values that coincided; the fixture was corrected to values that actually discriminate the wrong model. No candidate data or generator correction was needed.

The separate `verify_independent.py` does not import the builder. It independently parses the original and generated ABC/native/TXD structures, derives demand from audit rows, verifies exact declared diffs, checks all65,536 codepoint lookups, and decodes the BC3 alpha stream with its own implementation for all1,048,576 texels. Input hashes are checked before and after. `independent_verification.json`, `test_contracts.log` and `reproducibility.log` hold the resulting evidence.

Frozen manifest SHA-256: `26755845fd093fbfb5d959c23a7becf74e7a9f2f798d238c726b6e878a627c14`.

Frozen builder SHA-256: `7e7094b3c39097859e481e33f615bd8db324779c0be066cd4764adc11c3e0f2e`.

Font SHA-256: `2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f`. The manifest preserves font version/license metadata, the SIL OFL link, Python/Pillow/FreeType/fontTools versions and exact dependency file hashes. Source-derived game assets are local engineering artifacts, not authorized distribution files.
