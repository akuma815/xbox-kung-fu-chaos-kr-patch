# Crate mask assessment003: no additional artwork variant

## Discriminating answer

Proposal002 already interpolates a source-bright letter/fringe mask, not the entire lower rectangle. This assessment directly viewed its mask and a new source/mask/overlay/clean-plate diagnostic. The removal shape follows HANDLE/WITH/CARE and FRAGILE; gaps and much wood between the letters remain original in the uncompressed clean plate. Therefore another proposal using the same threshold/fringe idea would not address a newly discovered broad-fill mistake. No003 artwork, threshold adjustment, native payload or alternative translation was made.

This is NOT a claim that002 has a precise pixel-minimal or semantically certain letter mask. Its fixed brightness thresholds and one-pixel dilation include ambiguous compressed edges and may select small light grain details. BC3 source pixels do not label themselves as wood versus glyph. A conservative reduction without a validated source-letter annotation could retain English halos; increasing the mask could erase grain. This pass has no reliable automatic discriminator resolving that ambiguity.

## Exact footprint

-001 reconstructs all1056 pixels of the upper allowed rectangle and all2944 pixels of the lower rectangle.
-002 selects645 upper pixels and1362 lower pixels. Before Korean ink,411 upper and1582 lower pixels remain source-exact by construction. Actual changed plate pixels are644 and1356 respectively; some interpolated values happen to match source.
-All plate pixels outside the fine removal mask, including those inside the broad allowed envelope, are RGBA-identical to source. Alpha is identical everywhere.
-In the lower repair,919 selected pixels use same-column donor gaps of at least10 pixels; the maximum gap is29 pixels. Upper gaps reach11 pixels. These extended vertical interpolations explain stretched/smeared wood and brightness transitions even though the mask itself is letter-shaped.

findings.json records per-row repair counts and exact metrics. donor_map.json in frozen002 identifies each individual repair. The new diagnostic has four native128×128 panels: original,002 removal mask, red mask overlay,002 synthetic plate. Its4× version is diagnostic only.

## Important codec distinction

The RGBA clean plate's fine-mask preservation does NOT extend to all those same pixels after002's BC3 encoding.002 re-encodes RGB for every fully enclosed block in the broad allowed envelope, not merely fine-mask texels. Outside both the old-letter removal mask and new Korean-ink mask,1805 pixels remain inside the allowed envelope;477 of these differ from source after BC3 decoding. In the lower rectangle,312 of1457 such pixels differ. These are codec collateral changes, not proof that the clean-plate algorithm interpolated those pixels.

The existing exact preservation claim outside the broad envelope remains valid, as does exact source alpha. No stronger fine-mask BC3 preservation claim should be made. A strict fine-mask implementation would need frozen endpoints/protected texel indices in partial blocks at mip0 too, or another constrained encoder that verifies protected decoded colors. Its limited palette might damage Korean contrast. The separately assigned mip protection investigation can use this distinction; this assessment did not modify or duplicate it.

## Residual English and ambiguity

At4× the coarse source words are no longer readable on the clean plate, but pale fragments/transitions remain and source-letter fringes cannot be conclusively separated from grain by this threshold classifier. No residual-English-free or authentic-background claim is supported. There is likewise no evidence that exact source wood hidden under painted lettering can be reconstructed uniquely. Bright transitions can result from donor choice as well as incomplete halo removal; lowering thresholds until the picture looks better would conflate those explanations.

## Next meaningful decision

Do not create another threshold-only plate variant. A discriminating next approach would require explicit source-letter/fringe annotation and constrained local patch donors that match adjacent grain on both sides of each hole, followed by independent visual review. That would be a different reconstruction method, not a stronger statement about002. If that investment is not chosen, keep the asset unadopted or choose an explicitly designed replacement-label treatment with human approval. No adoption is recommended on the present artwork evidence.

65 files comprising all top-level001/002 files were hashed before and after and remain unchanged. Source identity is inherited from002's complete ISO verification; no fresh whole-ISO rehash was needed or claimed for this image-only assessment. Outputs exist only in crate_label_mask_assessment_003. No prior file, product input, ISO, container, game or device state was written. No UI, installation or external transfer occurred. Artwork approval, complete native candidate, runtime verification and release remain false.
