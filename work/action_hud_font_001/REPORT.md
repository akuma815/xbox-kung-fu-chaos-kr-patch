# Action/score HUD font candidates 001

## Result and decision boundary

28 new transparent glyph candidates cover the exact14 authored phrases in Galmuri11 Bold and GamjaFlower; a29th candidate retains24px Galmuri Trip with offset shadow removed. All14 originals were individually viewed before rendering. New glyphs only: none of the original English letterforms were painted, transformed or reused as Korean. No wording, source PNG, native texture, group, executable, ISO, installation, GUI, process or live storage was changed. Only this directory was written.

All artwork and wider masks remain proposals. Clean references are accepted only as technical diagnostic baselines for this experiment, not adopted product edit masks. Their RGBA hashes match the native plan exactly: RGBA zero inside the proposed rectangle, exact original RGBA including hidden RGB outside. Final human art/wording choice, BC3 encode/decode quality, runtime and distribution eligibility remain NOT_DONE.

## Readability result

Start with comparison_normal.png, comparison_smallest.png and comparison_diagnostic75.png; comparison_native.png shows actual native pixels. Columns are original / Galmuri / Gamja, each on dark, gray and light. These are diagnostic boards, not gameplay captures. All four boards and the Trip24 smallest alternative were visually reviewed.

Galmuri is the stronger candidate for compact HUD reading. The regular square construction keeps the five syllables of 넘어뜨리기, the spaces in 강한 공격 and 빠른 공격, and the punctuation in 달리기 공격!!! more consistent after reduction. At approximately70x18, the Trip string is distinguishable but compact; at53x13, its counters are small and strokes soften. This is not a fast-moving, tinted gameplay readability pass. Gamja is more handwritten but has rounded, uneven heights and softened internal marks; it is less consistent at75%, especially dense syllables. Neither recreates the source's sharp brush cuts or large asymmetrical English silhouette. Short Korean labels remain short rather than stretching to fill the original width.

Trip is tested first, at native128x32 within proposal[4,0,124,32]. Standard Galmuri24px plus1px outline and1px shadow produces119px effects width. This fits the raw120px region but cannot leave the deliberate1px margin on both sides. The bounded fit therefore records a rejection and chooses23px, with alpha bounds[7,3,121,28] (114x25). This reduction is explicit, not a wording or aspect-ratio change. Gamja29px yields[6,2,121,30] (115x28), with1px fill reinforcement,1px outline and1px shadow.

Trip24_no_shadow preserves the24px Galmuri core and1px black outline while removing only the offset shadow. It is a serious alternative to reducing core size. The precise bounds and margins are in verification.json. At70x18, it retains distinct syllables and slightly more regular strokes than23px, but losing depth is a visual tradeoff. At53x13, core density remains a limit, so neither version is approved as universally readable.

Other Galmuri labels use24px. Gamja uses measured25..29px because its nominal em size is not comparable to Galmuri's ink height; all rejected larger candidates are logged. No horizontal condensation, manual letter-spacing override, phrase rewrite, crop of visible pixels or multiline substitution was used. Font sizes follow a bounded fit search with minimum1px effect margin, rather than indefinite shrinking.

## Palette and geometry

Source white/cream treatment is reflected by RGBA fill gradient stops(255,255,255),(255,255,239),(255,255,198),(255,255,222), black outline and black shadow. No compensation for guessed runtime tint was applied. Galmuri renders directly at native pixel size. Gamja uses4x font rasterization, isotropic BOX downsampling, and1px fill reinforcement. This creates new glyph layers, not artistic alteration of the source bitmap. Subtle top-edge highlights and deterministic gradient are decorative transforms of the font masks.

Ordinary action descriptor dimensions are89.6x22.4 /80x20 /70.4x17.6 for128px natives and179.2x22.4 /160x20 /140.8x17.6 for256px natives. PNG views round each axis to integer pixels: normal90x22 or179x22; repeat1 80x20 or160x20; smallest70x18 or141x18. The75% diagnostic uses53x13 or106x13. Rounding is an approximation to descriptors, not GPU pixel-center simulation. Per-label BILINEAR and NEAREST versions are retained. Bilinear RGBA resize is alpha-aware Pillow behavior, not proof of Xbox sampling/blending.

DOUBLE/TRIPLE/COMBO boards at ordinary-action scales are size stress comparisons only. Their proven bonus composition uses style3. TAUNT/COUNTER use conservative provisional stress views; their exact caller styles/minimum dimensions remain unresolved and are not assigned ordinary-action styles.

## Neighbor composition tests

Exact recipes d k / D k / d K / D K / dw / Dw and numbered2/10 k C and2/10 K C preserve unchanged KO, KILL, number textures and space advances. All first-match token widths are consumed from the verified alphabet table. Source advances remain0.8 times descriptor width, regardless of actual Korean ink width. Space has no texture and retains its width advance. No protected token artwork was changed.

120 diagnostic cases comprise10 recipes x3 source/font choices x4 views. No pair has overlapping alpha>=32 pixels before global animation fade. This is a pixel-collision result for these specimens, not exhaustive numeric population, faint-edge, subpixel or viewport proof. Composition images are individually retained at full resolution, with boards for Source/Galmuri/Gamja. Wider Korean alpha is generally narrower than the original silhouettes, yielding conspicuous word gaps in some recipes. No natural-language spacing changes were silently applied.

Views: initial style3 unit scale25.6x25.6; middle trough19.2x19.2; terminal t=.95 unit32x19.2, alpha multiplier0.5; terminal t=.99 unit62.9248x14.08, alpha multiplier0.1. The first-line factor0.8 is already included. Exact source derivation is pinned in STYLE3_TERMINAL_ADDENDUM_001.md: q=(t-.9)*10, x=(32+64*q^3)*.8, y=(32-16*q)*.8. These late views deliberately squash and stretch the whole sprite as the existing consumer does; this is not condensation of the new font artwork. Last samples are faint and flattened; they are animation/collision diagnostics, not full-readability gates. Alpha0 endpoint is not tested as readable. Helper rounding, floating-point phase, packed tint, final blend and real display remain unresolved.

## Verification and reproduction

Run python render.py, then python verify.py from this directory. verification.json pins authored text, plans, source PNGs, supporting token population, exact fonts, embedded Windows Unicode name/version/OFL metadata and per-character cmap glyph IDs. Both font licenses are copied from their embedded OFL records; prior movie_grade_font_001 pins match. Missing cmap or empty non-space glyph fails rendering. Literal UTF-8 hashes bind every phrase including spaces/punctuation. Python/Pillow/FreeType/fontTools versions and renderer hash are recorded.

All28 core candidates and Trip24 are independently rendered twice and compared byte-for-byte. Two complete runs also reproduced identical verification.json and every PNG hash (repeat_run.json). verify.py rechecks every input/font/output hash and all core alpha bounds, spill and protected RGBA.26 hidden-RGB protected-pixel negative controls are checked in memory. DOUBLE has zero protected payload pixels, so native header/sibling checks remain mandatory in a future native writer; this PNG-only task does not pretend to exercise a native/container write. No BC3 encoding was done; compressed-readability and protected-block checks belong to the next explicitly authorized step.

Human selection should compare Galmuri23+shadow versus Trip24 no-offset-shadow while retaining all exact wording. Whichever design is selected still needs fixed mask/art approval, native BC3 decoded comparison, real consumer tint/background and normal-play observation. No candidate here is declared adopted or ready to install.
