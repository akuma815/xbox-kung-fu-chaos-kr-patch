# Rank and penalty native plan 001

Static preparation only. Exactly six English assets; fixed wording remains 1위, 2위, 3위, 4위, 벌칙 +3초, 벌칙 +6초. No artwork or game asset was edited. No runtime, build selection, human artwork approval or release claim.

## Native/source/current verification

All six are platform5 Xbox format15 BC3/DXT5, RW format1280, alpha flag1, depth32, type4, one mip, 92-byte header. Row-major 4x4 blocks contain16 bytes; no shared indexed palette. Rank payloads4096 bytes, penalties8192 bytes. Intermediate alpha is present; the apparent black canvas is transparent, not a black background. All18 known same-name natives across en/de/fr have native/TXD/JAM retained-block no-ops with zero differences. Only the six en assets are proposed edit targets. Independent BC3 decode agrees with Pillow within1 channel value; Pillow equals frozen PNG pixels. No lossy recompression no-op is claimed.

Original ISO container extents were directly read and matched extracted archives. Named JAM/TXD parsing confirmed original identities and all18 native hashes. Full source archive/TXD identities are in additional_identities.json; source native/payload identities and offsets are in source_and_noop.json. Original whole-ISO identity is inherited, not rehashed.

Current baseline is font_candidate_001 global_en.group SHA256 785fc82e09aa330107a692b35b8a5e2e66be9e67319d54f95683cd7b59f6afd8; TXD d854a6f6fc4a1ab5ec442953b0fd30111208756aa98421d3dac4ff203f827ec9. Named member0 at4096 has3607720 bytes. All six current natives are byte-identical to originals despite shifted offsets; all six current native/TXD/JAM no-ops pass. Reparse names rather than using historical coordinates.

ISO007 is the selected baseline, SHA256 3b2942477e26db1e823bb66c27ae03c5323de7ab7bce6eaf38c1ec3b341d547f from the independent final report. This task freshly parsed ISO007 filesystem and read only named global_en.group and default.xbe. Whole named-file hashes match that report, group equals current candidate, and49 saved source-consumer slices equal selected XBE bytes. Additional rank constants were bound too. Film-banner candidate is NOT selected and is not an input to this plan. Fonts and 잠김 therefore stay on ISO007.

## Finite full-text edit proposals

Rectangles are half-open and snapped outward from every nonzero-alpha pixel to BC3 boundaries. These are bounded proposals, not adopted masks or permission to erase numeral art. Exact editable/protected block lists are in source_and_noop.json.

| Asset | Canvas | Visible bounds | Proposed full-text envelope | Edit/protect blocks | Current payload TXD/JAM |
|---|---|---|---|---|---|
| hud_1st | 64x64 | [12, 11, 55, 53] | [12, 8, 56, 56] | 132/124 | 1175696/1179792 |
| hud_2nd | 64x64 | [2, 8, 64, 52] | [0, 8, 64, 52] | 176/80 | 144/4240 |
| hud_3rd | 64x64 | [0, 11, 64, 52] | [0, 8, 64, 52] | 176/80 | 3533584/3537680 |
| hud_4th | 64x64 | [0, 11, 64, 52] | [0, 8, 64, 52] | 176/80 | 1179920/1184016 |
| hud_time_penalty | 128x64 | [0, 4, 125, 60] | [0, 4, 128, 60] | 448/64 | 698768/702864 |
| hud_double_penalty | 128x64 | [0, 4, 125, 60] | [0, 4, 128, 60] | 448/64 | 875920/880016 |

Protection: retain all blocks outside each envelope byte-for-byte, including hidden RGB under alpha0. Protect92 header bytes, texture identity, dimensions, mips, chunk metadata/extensions, sibling textures, all JAM names/records/members/padding and every unrelated baseline delta. Block address = payload +16*((y//4)*(width//4)+x//4). Clean reference proposal is transparent RGBA0 inside envelope and exact source outside, not an already generated/adopted image. No region may silently expand if a glyph does not fit.

## Rank suffix-only finding

Suffix-only replacement while retaining every original numeral block/pixel is NOT established and is not ready to adopt. Exact PNG alpha analysis finds each entire rank word is a single4-connected nonzero-alpha component: 1ST1019 pixels, 2ND1703, 3RD1570, 4TH1395. Every component spans both numeral and suffix. Thus there is no transparent separating gap, let alone a proven empty4x4-block corridor. Actual originals show touching/interleaving bevel/shadow edges rather than independent glyph islands. Full alpha maps and occupied block lists are recorded in supplement.json.

This is deliberately NOT a claim that connected components mathematically prove every imaginable semantic partition impossible. They do prove that automatic background/component separation cannot supply an exact numeral mask. No original layered art or adopted numeral/suffix ownership mask exists in the reused evidence. A hand-drawn box or guessed vertical split would risk deleting numeral pixels; keeping those blocks could leave English remnants. No exact suffix-only editable set is authorized by this plan. To reopen this option, require a reviewed semantic mask including bevel/shadow, classify each native block as numeral/suffix/shared, and demonstrate zero shared blocks before accepting unchanged-numeral-block replacement. If shared blocks exist, lossless original-block retention and complete suffix removal conflict there. A full newly rendered1위..4위 texture remains provisional and needs explicit artwork review, especially because it replaces numeral styling.

## Consumer/state and size/tint implications

The two rank paths are distinct. Live170410 looks up table35D2C8 names via1EFEB0/callback19E7F0 and dictionary393670, keeps texture/material handles, and binds object+E4 according to one-based rank+DC. Updater16BFB0 sorts group mode values with state0x4A/timer tie-break, producing competition ranks. All-first ties and certain flags deliberately set rank0/clear bindings.170C90 queues only nonzero ranks. No fifth asset or player-number interpretation follows.

Live170820 uses rank-specific target sizes: first (sin(time*7.5)+1)*7.5+48, i.e.48..63; second48, third43, fourth38. Transition interpolation also changes geometry, so these are target values, not an assertion of constant actual screen pixel size. It writes square sprite dimensions and conditionally calls color vtable+0C with0x7FFFFFFF versus0xFFFFFFFF. Constructor has302/303 blend-like constants. Do not certify the final blend equation or final screen color without tracing renderer/runtime. Gold numeral/suffix source RGB is meaningful; a white mask or warm film-banner palette is not an equivalent replacement.

Grouped MULTISTAT path144BD0/162E50 ranks stored group+4C values, and144D90 uses separate table3601E8. Rank texture is a40x40 sprite once per contiguous group, with separate colored hoop decoration. Do not transfer hoop tint to the rank sprite. A64x64 texture is therefore reduced to40x40 here; tiny 위 strokes must survive this reduction and live fourth-place38 target. Results metric source meaning and live tie-break state name remain bounded unknowns; ordinary ordinal wording remains unchanged.

Penalty chain: registration22CFD0 -> state46/vtable2DA6B4 -> adapter1BBF00 -> entry1B40E0. In mode7, flag+7F1 false gives state+44=1 and timer6; true gives2/timer9. Ordinary comparison is3, with a separate4-second exception. HUD170820 maps state46/+44 to child+28; child+2C/+30 select separate128x64 textures;170C90 queues the chosen sprite. Update1B4230 decrements timer, has a2-second threshold and later positioning/reappearance conditions. Wording +3/+6 denotes extra waiting relative to3, not total respawn duration or match-clock deduction. Neither variant may be merged.

Penalty source brush lettering has a white upper time line and red PENALTY line. Keep numeral3/6, plus and unit clearly distinct in the approved Korean wording, while treating precise color allocation, brush font, layout, and clean reference as artwork decisions. Native128x64 is not proof of an on-screen128x64 rectangle. Exact final penalty sprite scale/tint and real background readability remain open; no extrapolation from film-banner consumers.

Language selector174AC0 and resource builder1944F0 establish locale-specific name construction/fallback; shared resident lookup is known. Actual chosen English mount -> resident dictionary provenance and transition lifetime remain unobserved. Static byte identity and queue consumers do not establish GPU display or normal-play access.

## Remaining acceptance gates

1. Adopt artwork direction and clean reference: original-numeral suffix preservation needs exact semantic/shared-block proof; full-new rank art needs human comparison. Penalties need their own brush/color layout review.
2. Render unchanged fixed Korean wording with a verified glyph repertoire and licenses; fail clipping/alpha spill at every exact envelope. Do not use hard-coded locked-label geometry as a generic encoder.
3. Independently decode candidate BC3, verify original protected blocks and decoded RGBA, headers/container invariants, named current no-ops and a complete final write plan. Never implicitly chain film candidate changes.
4. Once runtime is permitted, cross actual English loading, verify residency and all four ranks in live/results paths, hidden/tied rank behavior, both penalty states, transitions, scaling/tint and readability against gameplay. Results40x40 and live38 targets are mandatory small-size checks.
5. Select a product baseline explicitly only after its own checks. This plan does not select or build anything.

Only work/rank_penalty_native_plan_001 was written. No GUI/focus/input/emulator/transfers, art edits, native modifications, product builds, original changes or frozen-report rewrites occurred.
