# Independent compact sunscreen-label review 001

## Result

**Conditional technical pass for a bounded synthetic-reference experiment; hold for exact cleanup, wording/presentation adoption, native output and release.** The new individually authored `지수 15` is a plausible contextual abbreviation under `선크림`, not a human-approved replacement for `차단지수 15`. The original unit identity and numeric value survive. There is no demonstrated necessary overlap with the sun motif. Exact historical background hidden by compressed letters cannot be recovered from this texture alone.

This review wrote only this directory. No clean plate, modified source image, native texture, ISO, UI action, emulator input, installation or upload was produced. All earlier proposal files, authored wording, compact draft and package freeze inputs passed before/after SHA256 equality checks. The complete ISO hashes were not recomputed; native structure and all seven source/current014 mip payloads were independently read and matched. Current014 remains the recorded `0be0e23a3783a11c7baa636680d16bee37fe45bca0017ab57d5f5892b18be307` baseline, not a newly built artifact.

## Independent meaning and glyph review

I inspected the unmodified 64×128 source and the source-only enlarged crop, rather than relying on the draft's rationale. The source shows SUN CREAM above FACTOR 15 on the same orange bottle texture. FACTOR has a sunscreen protection-factor meaning in this pairing. `지수` preserves the factor/index concept while omitting explicit `차단`; without the same-bottle sunscreen header it would be too generic. It introduces no duration, ingredient, brand, PA grade, gameplay statistic or invented rating. The numeral is 15, not 1.5 or a percentage. Source pixel resolution limits individual Roman-letter recognition, so the review also cross-checks the frozen source-unit transcription and texture identity rather than claiming an independently legible high-resolution original.

Recommendation: retain this as an individually reviewed development option, restricted to `graphics-env-001:suncream_factor` paired with `graphics-env-001:suncream_label`. Do not apply a prose rule elsewhere or overwrite the frozen longer wording. Human choice is still required for the brevity/explicitness tradeoff and eventual presentation.

Actual Galmuri7 cmap coverage and unscaled Pillow mode-1 rendering were independently recalculated at 8 px em. Complete syllables, including the final consonants in 선/림, are present; no strokes were removed or horizontally squeezed. The viewed 002 font sheet agrees with the recalculated ink masks:

- `선크림`: ink bbox [0,1,22,8), 22×7, advance 24, 65 lit pixels.
- `차단지수 15`: [0,1,43,8), 43×7, advance 44, 99 lit pixels.
- `지수 15`: [0,1,27,8), 27×7, advance 28, 56 lit pixels.
- `지수`: [0,1,15,8), 15×7, advance 16, 34 lit pixels.

The 27×7 measurement includes newly rendered font digits. It is NOT the width of a mixed layout retaining source digits. In the latter test layout, Korean ink [31,89,46,96) plus original numeral region [49,88,57,98) spans approximately 26×10 and has a visible gap. Preserve every source pixel x≥48, not just the numeral's bright core. A header test placement [21,77,43,84) fits within the old-header envelope. These are explicit test coordinates, not adopted layout. Both avoid y<75. The earlier 39 px lower observed envelope is not an established maximum renderer capacity. Runtime readability, filtering and smaller-mip readability are untested.

Font SHA256: `3882bd35066c26b0392cd4963ff9b3c151041dec34adc9d5633d137d1d9b9855`. Existing font metadata identifies SIL OFL 1.1; no font was redistributed. Full cmap names and metrics are in evidence.json.

## Source identity and protection

Source: island.level / island.txd member 0, texture isl_suncream ordinal 40, native structure offset 3207636 within the member, length 11060. Native SHA256 `d8f755fa747a69227bfe6e8800686a3013c0083bd5a4611e1c1748291c3f00a0`. Original decoded PNG SHA256 `7c091367d86e9ada019a518d7130151ec369e89ec38cf03f08dae86addeef8f6`; RGBA SHA256 `85914a3f30199badbc2f8ed771fa956acc5a61a66d868bf02ec050f4d8408deb`. Seven mip dimensions: 64×128, 32×64, 16×32, 8×16, 4×8, 2×4, 1×2. Read-only source/current checks and all payload hashes are in evidence.json.

Half-open mip0 experiment boundaries, inherited from source inspection and deliberately not expanded:

- Header uncertainty envelope H = [13,75,48,85), 350 pixels.
- FACTOR uncertainty envelope F = [18,86,48,98), 360 pixels.
- Total uncertainty budget H∪F = 710 pixels. These are mixed text/background domains, NOT exact letter-ownership masks.
- Protect all pixels outside H∪F, all source alpha, all y<75, and all x≥48. This protects the sun/rays, bottle geometry, surrounding material and original 15, including its compressed fringes at the left boundary.

The 002 bright-core threshold identifies 219 header and 231 FACTOR pixels. It leaves 131 and 129 other pixels in the respective domains. Neither class equals background or text ownership: cream/orange antialias/compression mixtures and real material share colors. Core-only deletion is not sufficient; rectangular flat-color erasure discards the gradient. There is no exact safe cleanup mask established by these diagnostics. The sun's actual shape is above the text: 001's broader overlap concern is not evidence of unavoidable motif damage.

## One finite synthetic-reference plan

Yes, a candidate can be tested without *necessary structural* nontext loss, using the fixed 710-pixel uncertainty budget and source-only local donors. It cannot promise zero change to real background pixels within that budget. This distinction must remain in the candidate label.

Use one deterministic discrete harmonic RGB interpolation inside H∪F with fixed source boundary samples, no generative model, no external texture, no flat fill, and no changes outside the domain. Keep alpha source-exact. For each interior pixel/channel solve 4u(x,y) minus its four neighbor values = 0, placing source RGB values on immediately adjacent exterior neighbors. Quantize deterministically to uint8 using a recorded rounding rule. This uniquely defines a finite candidate when the fixed boundary is valid, preserves broad local light/color variation, and does not copy a sun shape into the edit by design. It does not recover original hidden detail. Boundary source colors may themselves contain motif lighting or compression effects; the output must be checked for an unnatural pale stripe or dip.

`boundary_donors.json` records the exact 144 unique immediate exterior sample coordinates and RGBA values, with no image synthesis. They are donor candidates, not an assertion that every sample is text-free. Before synthesis, view each boundary alongside the source crop and reject the fixed-domain plan if any residual English fringe crosses it or any protected motif/number would have to be removed. Do not silently enlarge the mask or fit more font variants. The current crop supports testing this boundary; color thresholds alone cannot certify it.

Finite validation of that single interpolation model:

1. Pin the draft, source, exact domains, donor set, solver/version/rounding and font. Keep a separate `UNAPPROVED_SYNTHETIC_REFERENCE` status. No product inputs change.
2. Validate donor cleanliness and envelope containment at native size and nearest-neighbor enlargement. If the boundary cannot be classified, stop with that exact ambiguous coordinate set. Do not claim an exact mask.
3. As a diagnostic of the chosen interpolation model, mask and reconstruct a small set of nearby visually text-free orange samples, using the same solver and source neighbors; report error and boundary discontinuity against withheld original pixels. Exclude sun, rays, border ribs and original 15. Use no synthetic sample as a donor. The control tests can reject smooth interpolation but cannot prove the unknown hidden background.
4. Generate at most one clean-reference candidate and one complete-glyph composite with the stated test positions. Require byte-exact RGBA equality outside H∪F and alpha equality everywhere. Require the original 15 and all x≥48 exact. Compare the clean reference against source for residual English, seams, flat patches, lost material lighting and motif distortion. Compare the Korean composite at native size and magnification for full strokes, contrast and spacing.
5. If unacceptable, stop this candidate and identify whether the failure is boundary, interpolation or typography. Do not grow the permitted region, reclassify the numeral, or keep cycling fonts. Present that finite failure and the need for an actual clean source or an explicit changed loss/scope decision.
6. Human wording/presentation/reference adoption follows evidence review. It is distinct from permission to inspect an explicitly non-distributable experiment. Freeze any adopted clean reference by hash before using it as the protected-pixel comparison baseline.

The exact next gate is therefore **fixed-domain donor/fringe review plus a pinned synthetic-reference experiment specification**, not a declaration that cleanup is solved. No new human wording decision is inferred from this independent technical review.

## Later encoding gate, not covered by this pass

Mip0 edits confined to x<48 leave the original numeral's BC3 block columns 12–14 untouched, but shared blocks at the other edit boundaries still contain protected pixels. Copying all untouched blocks is necessary, not sufficient. A later native experiment must preserve decoded protected pixels within changed BC3 blocks as well, retain original container metadata/sizes, and validate every mip independently. Coarse mip blocks merge text, material, sun and numeral; naive mip regeneration can violate protection even if mip0 passes. No claim that all seven mips can meet strict protection is made here. If the exact encoding constraint fails, do not relax pixel invariants without an explicit decision. Consumer links and normal-play runtime remain unresolved.

## Reproduction and pins

Run `python -B work/sunscreen_compact_review_001/review.py` from the project. It measures and reads evidence; it does not synthesize a reference or modify native assets. evidence.json contains input pins, seven-mip hashes, source/current read checks and full metrics. artifact_manifest.json pins this report, script and evidence. Draft reviewed: `workspace/graphics/translated/sunscreen_compact_wording_001.json`, SHA256 `4f40a551cb79d10698e53cc43145c5c24cac6bf964c3d09167c229a4be042e6d`.
