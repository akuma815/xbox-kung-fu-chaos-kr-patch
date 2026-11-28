# ORNATE007 technical development supply

This isolated extension consumes accepted006 and adds only U+B41C and U+C600, derived from the two reviewed style28 stat labels. All seven authored strings remain unchanged. Four unjoined consumers retain null profiles. SIMPLE006 is read for metrics only and is not rebuilt.

## Reproduction
From the project root: `python work/font_delta_candidates_007/build.py --replay` and `python work/font_delta_candidates_007/test_contracts.py`.
For a fresh output directory, retain the frozen scripts/configuration, run `--plan` before `--build`, then `--replay`. Existing plans and assets are refused by plan/build; do not overwrite them. Inputs include pinned accepted006 and its upstream005 assets, source wording, independent review, style audit, metric implementation, and the exact Galmuri11.ttf SHA256 in input_binding.json. The external font path is a declared local input, not downloaded or replaced. SIL OFL1.1 license metadata is verified from the pinned font; inherited provenance remains intact.

## Static contracts
The pre-build write_plan.json declares exact source/final byte runs, disjoint BC3 row writers and source hashes. Every final difference, including48-byte ABC growth, is audited before assets are emitted. Original ABC header metadata through byte21, every inherited24-byte record, native header/trailer and one-mip payload dimensions remain unchanged. The sole additions are two records and their safely allocated cell pixels. All inherited sampling supports are compared in full RGBA, including transparent RGB, with independent BC3 decoding. All BC3 bytes outside the two allocated cells remain exact. The original font region and every other inherited path therefore remain protected.

Negative contracts reject bad hashes, overlapping/missing/protected writers, capacity overflow, invalid slots, source/final write-plan mutations, unexplained final differences, missing/empty/clipped glyphs, invalid UVs and truncated ABCs. Full uint16 lookup is checked without fallback.

## Result and limits
609 inherited records preserved;611 final records. New slots385/386; reserved sampling guard287;369 safe future cells. Metrics are ABC advance calculations under the established float32 style model, not actual screen-fit, readability or runtime evidence. Human approval, build selection, runtime verification, distribution readiness and whole-game coverage remain false. No dictionary, TXD, JAM, ISO, XBE, installation, UI or emulator change was made. This is not a playable product or release patch.
