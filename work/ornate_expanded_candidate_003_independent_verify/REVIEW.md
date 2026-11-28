# ORNATE003 independent frozen-artifact review

## Result

**PASS_STATIC_ONLY.** The actual frozen ORNATE003 files pass this independent readback. This is a standalone development font candidate, not an integrated game build or an approved font design. Runtime verification, GPU acceptance, memory feasibility, human wording/design approval and distribution eligibility remain false.

This reviewer wrote only in `work/ornate_expanded_candidate_003_independent_verify/`. No candidate, generator, canonical prose, original asset, full TXD, JAM group, ISO, project README or project status document was changed. No UI, emulator, window, focus, input or existing process was inspected or manipulated.

## Bound inputs and outputs

- Candidate manifest: `work/ornate_expanded_candidate_003/assets/manifest.json`, SHA-256 `26755845fd093fbfb5d959c23a7becf74e7a9f2f798d238c726b6e878a627c14`.
- Generator: `work/ornate_expanded_candidate_003/build_candidate.py`, SHA-256 `7e7094b3c39097859e481e33f615bd8db324779c0be066cd4764adc11c3e0f2e`.
- Audit: `work/analysis/ui_font_requirements_010.json`, SHA-256 `75f1b5bfcb8018eb3c34deccdc0f16329eec223a3f4a75e574783c98312a3900`.
- ABC: `49a99afaf4250de03315055a8f0f25b365284d10c824a3fe33b5dbadbc0b5e82`.
- BC3 atlas: `014cadf78039364120bfdc2c0432438baeb48d76ba8f5dfe359a4d8b4baf08a3`.
- Native texture: `2ff5c1812868a9312bb376f19ade94af7829e2fed50f277ca09dcae0e03ba9e4`.
- Standalone TXD: `ec463b429f00e428eb2e2e360c6e26b07c12d484e3f039921861e25cf40820d3`.
- Candidate002 manifest: `da3c7d9b178a80ca09abade265b2529ecfeb5a2ee42f1aad08b8d649dcaf5e79`.
- Original ABC: `93dad7d728b1546a0f93badbc83edbc1933e5a082414072907f86c012053ac1b`.
- Original full TXD: `07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194`.
- Original ISO: `3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2`.

Detailed results and every candidate/protected-file hash are in `independent_verification.json`. Separate in-memory generator reproduction and rejection tests are in `builder_contract_verification.json`. `review_manifest.json` hashes the reviewer-owned deliverables.

## Independent method

`verify_ornate003_independent.py` does not import or execute the generator. It independently parses ABC records and RenderWare chunks, decodes BC3 alpha and RGB, reconstructs byte-write regions, derives repertoire demand, computes exact rational normalized-sampler coordinates and exhaustive lookup results. Pillow reads the PNG and performs pixel-region operations and the declared FreeType rasterization, but is not the BC3 decoder.

Literal decoder fixtures test both alpha endpoint branches, RGB565 expansion and BC3's mandatory four-color RGB interpretation even when color endpoint0 is below endpoint1. Bad serialized lengths, duplicate records and overflow placement are rejected. A separate harness deliberately executes the frozen generator in memory and is clearly distinguished from the independent decoding oracle.

## Repertoire, lookup and placement

- Audit010 independently yields 219 conditional ORNATE records and 300 unique required codepoints. This is not the complete game's repertoire.
- The inherited ABC has 368 records: 225 original records including the separate fallback record, plus 143 added glyphs.
- Exactly the 144 codepoints missing from that inherited repertoire are appended. Final ABC: 512 records including fallback, 511 searchable mappings, strictly sorted and unique. Inherited glyph placement/order is unchanged. New slots use the sorted missing-code set.
- An exhaustive 65,536-value lower-bound lookup oracle finds all 511 declared mappings and rejects 65,025 absent codes. Every required codepoint resolves exactly, with zero missing and no silent required-glyph fallback.
- Append cells are 28x36, with 28x33 declared samples. Width 512 permits 18 columns. The appended 1,536 rows allow 42 complete rows, yielding 756 cells. Used 287; free 469.
- Last used slot286 is `[448,1052,28,36]`. Last geometrically legal slot755 is `[476,1988,28,36]`, ending at row2023 and leaving 24 bottom rows unused. Slot756 and negative slots are rejected. This is a geometric capacity, not a GPU/active-residency budget.

## Exact original and inherited preservation

The atlas grows from immutable-source 512x512 through inherited 512x1024 to 512x2048. Metric height remains 31.

For each of the original 225 records, including fallback, both vertical UV components are exactly source V/4. For all 368 inherited records, both are exactly inherited V/2. U components, metrics and codepoint bytes are unchanged. Exact rational `oldHeight*oldV == newHeight*newV` and corresponding binary32 products both pass. All four original endpoints (900) and inherited endpoints (1,472) retain their actual texel positions. These sets overlap; they must not be added as unique glyph counts.

This uses actual normalized texel-center addressing `t = dimension*UV - 0.5`. No `(H-1)` approximation or rounded endpoint crop is used as the preservation oracle. Continuous linear/clamp sample-support bounds are identical, and every decoded support pixel is unchanged for all 225 original and all 368 inherited records.

The 262,144 original compressed bytes are exact. Inherited glyph blocks are not rewritten. All final bytes outside the 144 explicitly allocated new cells equal the inherited atlas plus transparent extension. The 1,296 nonoverlapping block-row writes and all expected/final hashes were independently reconstructed; protected ranges, overlaps and out-of-range writes are also rejected by the separate generator fixtures.

## BC3 and new-glyph support

- The independent decoder processes all 1,048,576 atlas texels. Every RGBA channel exactly matches the frozen decoded PNG: maximum difference 0, differing channels 0.
- All 144 additions are present in the pinned Galmuri11 cmap. Its source SHA-256 is `2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f`.
- Oversized raster canvases independently check for clipping hidden by cell cropping. Every new decoded alpha mask exactly equals the declared font24/draw-origin `[2,5]` raster, with maximum alpha error 0 and no empty glyphs or ink outside the 33-row sample.
- Actual W*U/H*V support includes all new ink and no neighboring cell's ink for every addition.

**The new UV construction remains historical and runtime-unverified:** `x/511, y/2047, (x+27)/511, (y+32)/2047`. Verifying these bytes and their static ink support does not approve their GPU fragment coverage, filtering, spacing, baselines, readability or appearance. It does not turn the inherited-preservation proof into a new-glyph rendering proof.

For example, final slot286 has actual normalized texel endpoints `[448.876708984375,1052.513916015625,475.9295349121094,1084.529541015625]` and exclusive linear support `[448,1052,477,1086]`. The denominator profile is reported honestly rather than replaced with an assumed pixel-aligned interpretation.

## Serialized texture and container checks

The native texture retains Xbox platform5, the ORNATE name, BC3 format metadata, one mip level, depth32, width512 and all immutable header/extension bytes outside the declared size/height edits. Nested and top-level lengths close exactly and are checked against actual bytes and dimensions.

- BC3 payload: 1,048,576 bytes.
- Native texture: 1,048,704 bytes.
- ABC: 12,316 bytes.
- Standalone TXD: 1,048,744 bytes.

The full source `global_en.txd` contains **73 textures**. This standalone candidate contains **one**. **It must not directly replace the full TXD.** No full-dictionary integration, JAM rebuild or ISO build was performed by this work.

## Reproduction and fail-closed checks

The separate `verify_builder_contracts.py` harness performs two complete in-memory builds and compares all ten output files byte-for-byte with each other and with the frozen artifacts. All match, including manifest and previews. It writes only its own result JSON.

Its 21 tests cover repeated builds, last legal slot, negative/overflow slots, actual demanded287 cells against a reduced286 capacity, inconsistent atlas dimensions, overlapping writers, original protected writes, out-of-range writes, zero lengths, payload lengths, wrong expected-source hashes, missing lookup, truncated ABC, NaN/inverted UVs, a deliberately wrong H-minus-one preservation transform, missing source glyph and empty raster.

The independent readback completes 575 labeled checks, including per-source identity and per-demand-record checks. This count is not a count of independent runtime cases. The independent report and separate generator harness agree on the same frozen manifest.

The scripts are write-once with respect to their reports. For a fresh replay, copy them into a new sibling directory directly under this project's `work/` directory and run:

`python -B <new-sibling>/verify_ornate003_independent.py --manifest-sha256 26755845fd093fbfb5d959c23a7becf74e7a9f2f798d238c726b6e878a627c14`

`python -B <new-sibling>/verify_builder_contracts.py`

The project root is derived from that sibling location. Do not remove or overwrite these archived reports to replay them. The generator itself also supports read-only `--check-existing` against its frozen assets.

## Preserved source and artifact inventory

The independent checker hashes 358 protected files before and after inspection, including bound source/prose inputs, all present source and historical full TXDs and group containers, the original ISO and all four historical generated ISOs. Contents and inventory are unchanged across the inspection. Candidate assets are also reread unchanged.

The original ISO matches the historical survey hash; all four historical generated ISOs match their own prior verification hashes. Original `global_en.group` and existing sequential JAM003 match their prior manifests. These are current byte comparisons against prior records plus before/after observations, not a claim to have observed every earlier action by another process.

## Unclosed gates and limits

1. Dense allocations end at row1087 only. Seventeen cells start below row1024 and another row of cells straddles that boundary, but this does not exercise the deep lower half or atlas bottom. Rows1088..2047 are alpha-empty. No artificial bottom-boundary probe is present.
2. Native 2048-height acceptance, RenderWare/driver texture creation, GPU upload, actual sampler state and allocation failure behavior remain unverified. Serialized geometry cannot prove those properties.
3. The BC3 payload is 524,288 bytes larger than inherited002. A staging-plus-texture overlap might add 1,048,576 bytes, but peak residency, other simultaneous allocations and available headroom are unproven. No memory-budget pass is asserted.
4. The current conditional ORNATE demand does not close the 13 unresolved-family records, dynamic insertion values, future wording, other consumers or full-game coverage.
5. Integration must preserve the other72 source textures, join the correct resource/container/loading path, and pass a separately versioned build and later authorized runtime review. The user's file-only restriction remains in force.
6. Representative continuous Korean sentences, compound vowels/final consonants/dense glyphs, punctuation, Latin accents, real backgrounds, UI bounds, spacing, transitions and memory lifetime still require real consumer-path evidence and applicable human design approval.

The correct conclusion is that this frozen candidate is internally consistent, demand-complete for the pinned conditional ORNATE scope and statically preserves the inherited glyph samples. It is not ready to claim successful 512x2048 runtime rendering or to replace the current game build.
