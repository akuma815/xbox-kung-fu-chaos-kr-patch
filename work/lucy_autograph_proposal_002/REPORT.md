# Lucy material proposal 002

## Result
One additional PNG-only proposal isolates the ink/alpha material choice. Name, Gamja Flower glyph source, layout, rasterized shapes and nonzero-alpha support are exactly those of frozen proposal001: 루시 / 캐논. No selection, approval, faithful-equivalence or runtime claim is made.

Actually inspected source/flat001/material002 at native 256×256 scale on all three backgrounds. Material002 recovers the source's visibly dim upper line and brighter lower/right progression, which flat001 did not preserve. On dark and gray backgrounds this reads closer to the source's lighting hierarchy. The darker upper Korean line is correspondingly less immediately readable. On a light background the upper line becomes very faint, as with the source; this is a material-versus-legibility tradeoff, not a quality pass. Connected Latin cursive rhythm, source stroke-tone microvariation, source's relative line widths and individual hand pressure remain different. No source letter shapes were copied into the Korean strokes.

## Measured source-only material model
Samples are all nonzero-alpha original stroke pixels inside the maximum envelope. Source upper line y=[50,142), x=[32,138): 1383 samples. Source lower y=[142,198), x=[73,231): 1492 samples. Each line's x range is divided into three equal-width bins, and the alpha 90th percentile is measured using nearest rank ceil(0.9*N)-1. Alpha-zero hidden RGB never contributes to fitting.

- Upper bin alpha p90: 35,65,89. Least-squares straight ramp at normalized x u: 22.5+81*u, clamped to measured source line alpha range [23,91]. Alpha-weighted mean source RGB [221,220,221].
- Lower bin alpha p90: 154,198,232. Ramp: 136.1666666667+117*u, clamped to [116,235]. Alpha-weighted mean source RGB [221,221,221].

Destination upper y=[48,124), occupied x=[65,187); lower y=[124,200), occupied x=[80,214). Map each destination line's occupied x span to u=[0,1]. Its frozen001 alpha divided by 235 supplies font coverage, multiplied by the fitted material alpha. Round to nearest integer, retaining minimum alpha1 wherever frozen001 had nonzero alpha so support/layout stay exact. RGB is constant per line, as measured above. This is a low-complexity estimated material ramp, not recovery of exact per-stroke material. The 90th percentile estimates interior stroke opacity but does not uniquely separate source antialiasing from material; line mapping stretches source progression onto different Korean glyph geometry.

## Preservation and reproducibility
001 remains byte-for-byte frozen. verification.json records SHA-256 for every 001 file and checks them before/after rendering. Candidate nonzero-alpha support exactly matches001. Every source RGBA pixel outside [28,48,236,200), including RGB hidden under alpha zero, is unchanged. Exact mask, synthetic transparent reference, maximum envelope and final alpha PNG are included. Synthetic reference retains the same explicitly synthetic, unadopted status as001.

Run `python render.py` in this directory. Inputs are frozen001 candidate/source/reference, with its candidate SHA pinned; provenance/font/version remain in001/verification.json. Font is not re-rasterized, so shape remains fixed. Two renders produced identical candidate SHA-256 ee48f8ad15dd33dfa9933b4b3d56c6c0b7f47667b3d172e965076fd3d41a1568. No native/BC3, container, ISO, other signatures or current013 files were written. No UI, input, runtime, HDD/EEPROM, upload or download actions occurred.

## Files and next decision
- comparison_dark_native_scale.png
- comparison_gray_native_scale.png
- comparison_light_native_scale.png
- lucy_korean_material_proposal.png
- render.py and verification.json

All comparisons show source / flat001 / material002. All remain local-only because source-derived assets are included. Smallest next decision: choose whether preserving the dim-upper/bright-lower material behavior is preferable to001's uniform readability before spending effort on a separately authorized BC3 feasibility experiment. Neither option is adopted.
