# Crate label proposal002: improved source-derived plate, still not adopted

## Bounded result

One meaningful mip0 improvement is prepared. The synthetic horizontal bands of001 have been replaced with a finite source-derived same-column interpolation affecting only a detected old-letter/halo mask. This better retains the wood's vertical grain and the positions of dark board grooves. Exact Korean wording, glyph layout, source canvas, allowed rectangles and protected artwork remain unchanged. The original source and all001 files are frozen.

Direct visual review of the final native comparison,4× diagnostic and clean plate confirms a substantial improvement over001's flat bands. However, repaired areas still show vertical smearing, uneven brightness and some pale residual/transition marks. Threshold-based separation cannot prove every pale source mark was text rather than grain, nor authenticate the texture behind it. This is a technical improvement suitable for independent comparison, NOT a satisfactory-artwork adoption claim. Korean letters crossing the darker grooves also need human visual judgment. No further stylistic variants were generated.

## Review artifacts

comparison_native_source_001_002rgba_002bc3.png shows four128×128 panels: original source,001 decoded BC3,002 RGBA,002 decoded BC3. comparison_diagnostic_4x.png is nearest-neighbor analysis enlargement only. synthetic_textured_plate.png, english_removal_mask.png and korean_ink_mask.png expose the reconstruction independently from the lettering. allowed_mask.png is pixel-identical to001's allowed mask.

The top label remains 파손 주의 at font size11. The lower label remains 취급 / 주의 at size15. No translation, glyph clipping, stroke omission, icon alteration or gameplay interpretation was introduced.001's font provenance, source binding and exact reviewed wording binding continue to apply and their files are pinned. No font was installed, copied or downloaded.

## Finite reconstruction, explicitly synthetic

An initial source mask selects pixels with R>=188, G>=177 and B>=143 inside the unchanged allowed rectangles [28,4,116,16] and [16,80,108,112]. A3×3 max filter expands the selected pixels by one pixel to include compressed-edge halos, then intersects the result with those exact rectangles. This detects2007 pixels;1993 of the4000 inside-mask source pixels remain unchanged in the clean plate before Korean lettering.

For each removed pixel, use the closest unmasked source donor above and below in the same x column. Search is bounded to the rectangle's vertical extent plus8 rows at each end. Linearly interpolate those two RGB values; when one side has no donor, use the other. The source image remains immutable throughout. donor_map.json records every target and donor pair, and prepare.py defines the thresholds and rounding exactly. Donors may be read outside the editable mask; no such pixel is written. Keeping the x coordinate preserves the approximate board/groove alignment better than horizontal fills. Some donor boundaries and stretched color transitions remain visible.

This is synthetic reconstruction based on source samples, not recovery of the authentic obscured wood. The thresholds are an investigative design choice, not a general text detector or proof of background identity. No border, nail, glass icon, arrow or external grain was deliberately redrawn. Outside-mask RGBA is exact in both uncompressed and BC3-decoded results. All source alpha is retained.

## BC3 and preservation checks

The mip0 isolated test uses the same bounded mechanism as001: encode the proposal locally, then copy only RGB bytes of250 fully contained4×4 blocks into an in-memory copy of the original mip0. Every original alpha byte and every outside block is preserved byte-for-byte. isolated_expected_rgb_writes.json contains source/target bytes and offsets. The supplied isolated_mip0_rgb_only.bc3 is a development payload, not a native-structure replacement or final product input. The source-native struct, TXD, containers and ISO were not rebuilt or modified.

input_pins_before.json and input_pins_after.json recheck all inherited1373 source/prior pins plus every001 file, including a fresh complete original-ISO SHA256 before and after. checks.json records the exact denominator. No prior artifact changed. No verification of unrelated current build files is implied.

## Eight-mip preservation plan, not implemented native output

Source mips remain the eight original mips documented in001. eight_mip_plan.json and planned_allowed_mip0.png through planned_allowed_mip7.png specify a conservative mask for each level: a texel may be edited only if its entire integer mip0 footprint is inside one unchanged candidate rectangle. Mixed-footprint pixels are protected. This never expands the original masks.

- Mip0,128²:4000 editable pixels,250 full BC3 blocks; isolated test implemented.
- Mip1,64²:1000 editable pixels,54 full blocks and18 partial blocks.
- Mip2,32²:250 editable pixels,10 full blocks and9 partial blocks.
- Mip3,16²:54 editable pixels,0 full blocks and11 partial blocks.
- Mip4,8²:10 editable pixels,0 full blocks and2 partial blocks. The top warning has no completely contained texel.
- Mips5/6/7,4²/2²/1²: zero editable pixels under this mask rule. Preserve all original bytes.

For later isolated experiments, proposed target RGB is a local average of the improved mip0 footprint only at eligible lower-mip texels, not a full-texture resize. This proposed filter is not claimed equivalent to the source mip-generation algorithm. Every lower-mip alpha byte must remain original.

For fully editable blocks, RGB endpoints and indices may be re-encoded while preserving alpha. For partially editable blocks, freeze the original RGB endpoints and protected texel indices, and change only the2-bit RGB indices of editable texels. This guarantees protected decoded pixels remain exact, but the original four-color palette may not represent the requested Korean contrast. The plan records each block's source-palette luminance range; no palette-fit or legibility acceptance has been claimed. Low residual error alone would not establish readable Hangul. Full-block encoding cannot be used for partial blocks merely to improve lettering.

Mips1–4 are unimplemented plans; mips5–7 would remain unchanged under the conservative contract. Keeping those tiny mips original avoids protected-pixel damage, but does not establish complete localized filtering or absence of source-language remnants. The top Korean ink would already shrink to roughly20.5×5 pixels at mip1; complete strokes and readable wording are not promised. Actual selected mip, screen size and consumer route remain unknown.

## Decision and next step

Independent review should decide whether002's remaining synthetic streaking is acceptable enough to continue, or requires a deliberate artwork treatment rather than more threshold tuning. A truly convincing hidden-wood reconstruction is not proven from this small source. Options are: carefully bounded manual/exemplar repair within the same masks with explicit visual approval, accept a deliberately styled synthetic label plate as a visual choice, or defer the asset. Do not silently expand masks or claim the clean plate is authentic source art.

If the mip0 treatment is approved for further investigation, test the finite partial-block method at mip1 first and compare its decoded pixels before attempting mips2–4. Investigate the actual din_crate model/material/load/selection route before selecting a mip strategy. Do not integrate a mip0-only texture, disable mipmaps or change dimensions to hide the problem.

Human approval, final artwork adoption, product selection, complete native encoding, runtime verification and release eligibility remain false. No UI, input, emulator, original/live HDD, EEPROM, title movie, upload, image transfer or installation was used. All writes are in crate_label_proposal_002.
