# UI font requirements 004

Static extension of the unchanged 101-draft report 003 with 15 basic-combo training drafts. All 116 remain unapproved; ISO002 selection stays at 63. No game build, font asset changes, previews or UI operations.

## Training consumer and commands

HUD_SUBTITLE style 4 selects FONT_SIMPLE at base scale 0.9. Evidence: HUD receiver +0x230, queued key +0x14, style/context pushes at 0x1700ED/EF, key factory call 0x1700F3, style-manager slot +0x7C. Constructor control flag is zero. The fifteen source rows, token sequences and protected context hashes are checked against original INF bytes.

Training contributes 95 distinct glyph codepoints (91 Hangul). Its 17 a/f/b/h action-token occurrences are configuration-dependent icon commands, not slash or Latin-letter glyphs. Commas, spaces and punctuation remain glyph demand. Icons are not free layout space.

All 116 drafts require 298 distinct rendered codepoints, including 277 Hangul. Current family-gap union: 147 distinct codepoints. Exact per-family and per-entry sets are in the JSON.

## Demand versus existing assets

- FONT_ORNATE: 60 wordings; 133 codepoints / 129 Hangul; current missing 32.
- FONT_NUMBER: 0 wordings; 0 codepoints / 0 Hangul; current missing 0.
- FONT_SIMPLE: 50 wordings; 235 codepoints / 223 Hangul; current missing 81.
- FONT_SYSTEM: 6 wordings; 90 codepoints / 78 Hangul; current missing 78.
- UNRESOLVED: 0 wordings; 0 codepoints / 0 Hangul; current missing 0.

## Fixed-cell capacity, without changing wording

- ORNATE 512x1024: original top 512 rows preserved; 28x36 allocation; 18 columns x 14 rows = 252 appendix cells. Existing 97 + missing 32 = 129 required. Shortfall 0, remaining 123.
- SIMPLE 512x512: original top 256 rows preserved; 20x28 allocation; 25 columns x 9 rows = 225 appendix cells. Existing 144 + missing 81 = 225 required, comprising 223 Hangul plus two curly quotes. Shortfall 0, remaining 0. It fits geometrically exactly, but every subsequent new codepoint would require changed capacity. The 0.9 HUD scale does not reduce cell allocation.
- SYSTEM remains the original 512x256 asset with no designated additive-cell region. It lacks all 78 demanded Hangul. Under the preserve-all-original-regions policy its available additive capacity is 0 and its shortfall is 78. This does not assert that the original texture has no blank pixels; reclaiming any would require evidence.
- NUMBER has no demand in these 116 drafts. Decimal block counts and other runtime insertions remain outside this authored corpus; they are not silently assigned to NUMBER.

## Geometric alternatives, not implementation or approval

- FONT_SIMPLE 512x1024, 20x28 cells, preserve original top 256: 675 appendix cells, 450 spare after current demand. Base-level BC3 payload 524,288 bytes, delta 262,144 bytes. Optional headroom, not needed for current exact-fit SIMPLE demand.
- FONT_ORNATE 512x2048, 28x36 cells, preserve original top 512: 756 appendix cells, 627 spare after current demand. Base-level BC3 payload 1,048,576 bytes, delta 524,288 bytes. No expansion needed for current ORNATE demand.
- FONT_SYSTEM 512x512, 20x28 cells, preserve original top 256: 225 appendix cells, 147 spare after current demand. Base-level BC3 payload 262,144 bytes, delta 131,072 bytes. Hypothetical use of historical 20x28 SYSTEM allocation, not adoption of its incorrect UV profile or old repertoire.

Larger dimensions are alternatives for design review, not observed hardware support. Keep metric heights 31/23/26 separate from atlas heights. Recompute UVs and independently prove old texel/sample invariants for the chosen dimensions, including current new glyphs if they must remain unchanged. The existing builder only implements doubling original atlas height; SIMPLE 1024 would quadruple its original 256 and therefore requires deliberate implementation and tests. Do not reuse the historical SYSTEM endpoint-ratio UV transform. Actual ink, filtering, clipping, layout, memory and texture residency remain open.

## Reproduction

Run `python -B workspace/scripts/analyze_ui_font_requirements_004.py`. It verifies report003 and all inherited source hashes, training source slices and control order, training instruction bytes, and current candidate payload hashes. It writes only report004 JSON/Markdown. Report003, drafts, all font outputs and ISO stay unchanged.

- Authored draft demand only, not final full-game repertoire or simultaneous active working set.
- All 101 drafts remain human-unapproved. Only original 63 remain selected in existing ISO002; no build inputs changed.
- LOCK_GAME and LOCK_FINALCUTS key joins remain conditional. Subtitle demand depends on selected item and lock state; preserve every alternate branch.
- Original save-name/stage table, persisted recorded names, numeric counts and imported soundtrack/song values are additional runtime populations, not silently included in these 101 drafts.
- System warnings cannot be supplied by ornate/simple menu002 even where codepoints overlap. Original system remains unchanged.
- Initial scale/newline controls removed only where keyed factory escape-enable and shared token consumers are proven; no claim of all-runtime flag immutability.
- ABC exact membership is not glyph ink, texture residency, size capacity, layout, clipping, or runtime verification.
- No emulator, preview, foreground interaction, wording changes, source edits, test files, or product build.
- Training adds fifteen conditionally consumed WOOD1 subtitles, not all training text or exhaustive dynamic index domain.
- Seventeen action-token occurrences are rendered icons, excluded only from alphabetic glyph demand; icons still consume layout and runtime resources.
- SIMPLE exactly fills all 225 appendix cells with 223 Hangul plus two curly quotes; zero spare cells is not a safe full-game bound.
- Atlas calculations are exact for current fixed cells and preserved original regions, not proof of GPU size limits, memory availability, loading, allocation, timing or visual fit.
- Current font outputs still have missing codes. Geometric capacity does not generate glyphs or establish coverage.
- No wording shortening, glyph omission, smaller rasterization, automatic font selection, profile changes, or ISO expansion occurred.
- Original SYSTEM has no adopted free-cell allocation; historical standalone system candidate is not the current ISO asset and is not silently credited.
- Geometric expansion needs a new UV/sample-preservation proof. The menu002 builder explicitly accepts only doubled source heights, so a larger dimension is not a ready-to-run supported build.
- BC3/RGBA8 byte counts are nominal base-level payloads only, not measured total runtime memory; headers, mipmaps, staging and allocator overhead are excluded.
