# Sunscreen label alternative assessment002

**Useful result: a compact individually proposed wording is geometrically feasible; no replacement has been made.** Galmuri7 at its intended8 px em renders complete `지수 15` at27×7 ink pixels, `지수` alone15×7, and `선크림`22×7. This is a better native-size letterform candidate than fractionally tiny antialiased Malgun. It does not establish runtime legibility or BC3 feasibility.

All001 files remain byte-identical, with their hashes recorded in assessment.json. This report refines001's overly broad motif wording: **there is no demonstrated unavoidable overlap of the replacement text with the sun silhouette or rays.** The present obstruction is reconstructing unknown orange/cream gradient and compressed edge mixtures underneath the original letters, not a necessary redraw of the sun motif.

## Individually reviewed alternative wording

Existing reviewed authored input remains exactly `선크림` / `차단지수 15`. It has not been rewritten, selected differently or adopted as human-approved. Here `지수 15` is a new, separately assessed draft only.

Meaning review: on a bottle already labeled `선크림`, `지수 15` naturally abbreviates the protection-factor wording while preserving the exact numeral and avoiding an invented SPF/PA certification. It is less explicit than `차단지수 15` and would be vague out of sunscreen context. That contextual dependency is the actual semantic tradeoff. No brand, ingredient, duration, effect or new rating is added. It is a reasonable alternative to present for separate wording approval, not a mechanically authorized replacement of the frozen phrase.

## Native glyph measurements and direct inspection

Verified local Galmuri7.ttf SHA2563882bd35066c26b0392cd4963ff9b3c151041dec34adc9d5633d137d1d9b9855 against the prior EXIT proposal pin. Embedded license identifies SIL OFL1.1. No font copied, installed or downloaded. Pillow mode1, 8 px em, no scaling, stroke deletion, added outlines or glyph reshaping.

- 선크림:22×7 ink,24 px advance;65 ink pixels.
- 차단지수 15:43×7 ink,44 px advance;99 ink pixels.
- 지수 15:27×7 ink,28 px advance;56 ink pixels.
- 지수:15×7 ink,16 px advance;34 ink pixels.

The required cmap entries exist and complete glyphs were rasterized and viewed both at native size and4× nearest-neighbor diagnostic scale. These are authentic existing pixel-font shapes rather than arbitrarily squeezed outline glyphs. The long phrase exceeds the previously measured39 px total lower envelope by4 px. This is a limit for this layout, not proof that every wider re-layout is impossible. The short draft fits without expanding the texture or entering the sun motif. Larger font trials are unnecessary at this point: this font already gives the intended full7 px pixel glyphs, and the remaining blocker is mask/background approval.

## Source geometry, numeral and cleanup evidence

All coordinates below are zero-based and half-open. The actual source crop is provided unchanged, alongside diagnostic boundaries:
- SUN CREAM visible lettering/fringe envelope [13,75,48,85).
- FACTOR-only envelope [18,86,48,98).
- Existing15 protection region [49,88,57,98); conservatively retain **every pixel x≥48** throughout the lower row.
- Sun/rays context above y75 is protected. The sun's visible disk bottom is above the lettering. This context boundary is not a claim that every upper pixel is a sun pixel.

The drawn envelopes are only spatial evidence, not safe edit masks. `source_regions_crop_12x.png` colors top lettering magenta, FACTOR red, numeral green, and upper protected context cyan. It shows that the original15 is a distinct cluster to the right of FACTOR, and the main sun disk is above both rows.

A possible unadopted placement is complete `선크림` ink [21,77,43,84) and complete `지수` ink [31,89,46,96), leaving original15 at its original pixels and a gap before x49. This would represent the wording `지수 15` without redrawing the digits. No such lettering has been composited onto the bottle. At mip0, staying left of x48 also avoids the digit's BC3 block columns12–14; FACTOR's rightmost envelope column is11. Lower-mip mixed blocks still require independent verification.

`bright_core_NOT_SAFE_CLEANUP.png` identifies cream cores using R≥230,G≥215,B≥165 only within the two old-letter envelopes. The matching overlay demonstrates its limitation: orange/pale compressed edges remain outside the cores, and some similar-colored background can fall inside. A threshold therefore cannot recover exact historical letter ownership. The shortest bright-core-only deletion would leave visible English fragments/fringes; using the full rectangular envelopes would discard some unknown smooth background. No threshold mask is adopted, no deletion performed, and no synthetic clean background asserted.

The obstruction is narrow and concrete: there is no layered precompression source or uniquely recoverable letter-free gradient in these pixels. A plausible local gradient interpolation is possible, but would be a synthetic redraw with a small explicit background-loss budget, not exact restoration. The source does not prove that such a redraw would damage the sun shape; it would change pixels in the two text envelopes. This distinction supersedes any implication in001 that motif overlap alone makes the short alternative impossible.

## What a human actually needs to choose

1. Wording: keep the more explicit `차단지수 15`, or accept the separately proposed `지수 15` specifically in the `선크림` bottle context.
2. Cleanup scope: permit a visibly reviewed synthetic reconstruction of the smooth background within the two precisely bounded old-letter envelopes, while keeping sun silhouette/rays, bottle geometry, alpha and original15 exact; or supply a clean source/reference. Exact original background recovery is not presently established.

If wording and bounded cleanup are approved, the next technical step is one synthetic clean-reference and text-only proposal for review, then exact protected-pixel BC3 experiments. A human decision to inspect a proposed cleanup is not approval of the result or a wider block mask. If the synthetic redraw is unacceptable, retain the source label. Do not keep cycling fonts or silently expand into the motif.

## Files and reproduction

- font_native_assessment.png and font_assessment_4x.png: full rendered phrase samples, plain diagnostic background, not a bottle replacement.
- phrase_0_native_mask.png through phrase_3_native_mask.png: exact complete glyph masks for the four phrases listed above.
- unannotated_source_crop_12x.png: source pixels only.
- source_regions_crop_12x.png: envelope/protection evidence.
- source_bc3_grid_16x.png: original source with4×4 block boundaries.
- removal_envelopes_NOT_APPROVED.png, bright_core_NOT_SAFE_CLEANUP.png, bright_core_overlay_12x.png: explicit unapproved mask diagnostics.
- assessment.json: measurements, font pin/license, source RGBA hash, full001 file pins.
- assess.py: deterministic local reproduction; run python -B work/sunscreen_label_proposal_002/assess.py.

Source/current014 container equality and seven-mip identities are inherited from001's freshly verified evidence, not repeated as a new ISO hash claim. Current014 remains unchanged. Consumer unknown. No replacement, clean reference, native encoding, integration, runtime, foreground UI, upload or release claim. All writes only in002.
