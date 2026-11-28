# New rank and penalty font comparisons 001

## Result and limits

Prepared 12 straight RGBA PNGs: six exact labels under two bounded font treatments. No original pixels were painted, masked, stretched, or used to create the new textures. Sources were read and hash-verified solely for diagnostic comparisons. ISO007 and all existing game/frozen assets remain untouched. No native encoder, native block replacement, TXD/JAM/ISO build, emulator, GUI, download or upload was used.

Human artwork approval, runtime verification, native protected-byte verification and release eligibility remain FALSE. These are full newly rendered rank labels, not preservation of original numeral art. The transparent new layer is not an adopted source-clean reference or a protected-pixel proof.

## Recommended provisional comparison

After viewing all six original images and both candidates on dark/light diagnostic canvases, bold_native is the cleaner provisional direction. Its 1, 2, 3 and 4 are distinct, with ordinary unscaled font proportions. The gold gradient and dark outline preserve gold-tone intent but not original bevel/numeral styling. The regular_plus1 alternative is visibly heavier and more crowded. Both are retained for human comparison, not broad font hunting.

rank_small_sizes.png was viewed at actual 38, 40 and 48 pixel canvas sizes, with bilinear and Lanczos filtering. rank_small_sizes_zoom2.png was also viewed for stroke inspection. Bold-native 위 retains a visible counter and the lower vowel strokes at 38; no visible clipping or counter closure was observed. Small output is naturally softer, and acceptance against gameplay backgrounds is still unproven. Neither filter is claimed to match the runtime sampler, tint or blend path.

Penalties use the unchanged literal string split at its existing space: 벌칙 on line one, +3초 or +6초 on line two. The line break is layout only; joining lines with one space reproduces the reviewed draft exactly. Red penalty wording and pale time emphasis preserve their visual roles in Korean reading order. At native size, +, 3/6 and 초 are separately readable. Pixel-font lettering intentionally differs from source brush lettering; human choice is pending. Final penalty on-screen scale is unknown.

## Reproduction and rights

Run python render.py in this directory. Pillow and fontTools versions, exact local font paths/hashes, embedded copyright/license/version records, every literal, and Unicode-to-glyph cmap coverage are in evidence.json. Both fonts report Galmuri version 2.403 and embedded SIL Open Font License 1.1. This provides a local OFL rights basis for these derived texture renders; no font binary was distributed. All required characters, including space and plus, exist in the cmap; no fallback font or substitute glyph is used. The regular font SHA matches the provided known SHA.

Rank size is 24px; penalty size is 22px. Glyph masks are rendered directly at native size, never stretched. Regular treatment applies a 1px square dilation to new glyph masks; bold uses the native bold outlines without dilation. Both get 1px dark edge, a (1,1) dark shadow and deterministic vertical color interpolation. Half-open nonzero-alpha bounds and exact per-side envelope margins are below and in evidence.json. Every envelope has at least 1px clear margin after effects. A first penalty 24px layout failed its envelope assertion before final output; using 22px resolved the fit without changing prose or expanding the mask.

All 12 native PNGs pass byte-identical in-memory repeated encoding. repeat_run.json additionally proves all 15 PNG files identical across two separate script invocations. Source PNG hashes are checked against the wording report before each run. This is PNG determinism, not a BC3 no-op.

## Exact bounds

Variant | Asset | Effects bbox | Envelope margins L/T/R/B
--- | --- | --- | ---
regular_plus1 | hud_1st | [16, 18, 51, 45] | [4, 10, 5, 11]
regular_plus1 | hud_2nd | [11, 16, 52, 43] | [11, 8, 12, 9]
regular_plus1 | hud_3rd | [11, 16, 52, 43] | [11, 8, 12, 9]
regular_plus1 | hud_4th | [11, 16, 52, 43] | [11, 8, 12, 9]
regular_plus1 | hud_time_penalty | [35, 5, 91, 58] | [35, 1, 37, 2]
regular_plus1 | hud_double_penalty | [35, 5, 91, 58] | [35, 1, 37, 2]
bold_native | hud_1st | [17, 19, 50, 44] | [5, 11, 6, 12]
bold_native | hud_2nd | [12, 17, 51, 42] | [12, 9, 13, 10]
bold_native | hud_3rd | [12, 17, 51, 42] | [12, 9, 13, 10]
bold_native | hud_4th | [12, 17, 51, 42] | [12, 9, 13, 10]
bold_native | hud_time_penalty | [35, 6, 91, 56] | [35, 2, 37, 4]
bold_native | hud_double_penalty | [35, 6, 91, 56] | [35, 2, 37, 4]

## Inputs and protection boundary

The exact plan and wording JSON hashes are recorded. The native plan defines rank envelopes [12,8,56,56] for first and [0,8,64,52] for others, penalty envelopes [0,4,128,60]. These are used only to constrain newly generated layers. Native protected blocks, hidden RGB, 92-byte headers, format, siblings and containers have not been modified or evaluated by a new encoder. A later authorized native phase must preserve all specified outside-envelope blocks and unrelated baseline changes and independently decode/check the candidate.

Review files: source_new_comparison.png, rank_small_sizes.png, rank_small_sizes_zoom2.png. Exact PNGs are under bold_native/ and regular_plus1/. No build input is selected.
