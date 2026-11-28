# UI font requirements 005

132 authored drafts: existing UI101 + WOOD1 training15 + nonempty WOOD2 training16. Human approvals0; WOOD2 independent review pending at this exact input snapshot. Existing ISO002 selects63 only, unchanged. Reports003/004 are preserved.

## New input and conditional consumption

- Draft: `workspace/text/translation/training_wood2_draft_001.json`, SHA-256 `c960bda8ac1ee50cd892c85990d1a538bdc6f944dc0f5fdc238a46cfa83a138f`.
- Protected context SHA-256: `ed96b349be48d5f0fb47f022f01a396adb93d93c39cf1a1c0e989cde9d06d957`.
- WOOD2 uses the same dynamic training formatter and STYLE_HUD_SUBTITLE4/FONT_SIMPLE consumer, base scale0.9. Indices0..14 are conditional on the existing mode/mystic/spawn evidence, not runtime observations. Index15 is outside that conditional domain and exposure remains unresolved. It is included as an authored draft demand, not asserted unused or reachable.
- Empty source indices16..26:11 unchanged rows, zero authored translations, zero glyph demand. Their original INF bytes are verified.
- WOOD2 has no action commands to strip. WOOD1 still has17 configuration-dependent icon commands, separated from literal glyph demand.

Rendered union: 311 codepoints, 290 Hangul. Current family-gap union: 163 codepoints.

## Per-font demand and exact shortage

- FONT_ORNATE: 60 drafts; 133 codepoints/129 Hangul; current missing 32.
- FONT_NUMBER: 0 drafts; 0 codepoints/0 Hangul; current missing 0.
- FONT_SIMPLE: 66 drafts; 255 codepoints/243 Hangul; current missing 101.
- FONT_SYSTEM: 6 drafts; 90 codepoints/78 Hangul; current missing 78.
- UNRESOLVED: 0 drafts; 0 codepoints/0 Hangul; current missing 0.

SIMPLE needs243 Hangul plus two curly quotes =245 appendix cells. Its current225-cell appendix contains144 glyphs and has81 unfilled cells, but101 additional glyphs are needed: exact shortage20. ORNATE needs129 of252 cells, leaving123. Original SYSTEM has no designated additive region and is missing78 Hangul; no blank-pixel or old-glyph reclaim is assumed.

Even excluding unresolved WOOD2 index15 for sensitivity only, SIMPLE requires 240 appendix cells and exceeds the current region by 15. Index15 contributes 5 unique codepoints beyond the other131 drafts. This calculation does not authorize scope reduction.

## Minimum power-of-two heights, fixed width512

- FONT_ORNATE: cell28x36, preserve original top512; 8 rows for129 required cells. Minimum geometric height800; minimum nonshrinking power-of-two height1024. BC3 base-level 524,288 -> 524,288 bytes; increase 0 bytes. Resulting spare cells123.
- FONT_SIMPLE: cell20x28, preserve original top256; 10 rows for245 required cells. Minimum geometric height536; minimum nonshrinking power-of-two height1024. BC3 base-level 262,144 -> 524,288 bytes; increase 262,144 bytes. Resulting spare cells430.
- FONT_SYSTEM: cell20x28, preserve original top256; 4 rows for78 required cells. Minimum geometric height368; minimum nonshrinking power-of-two height512. BC3 base-level 131,072 -> 262,144 bytes; increase 131,072 bytes. Resulting spare cells147.

SYSTEM calculation is explicitly hypothetical20x28 allocation based only on the historical candidate geometry; no SYSTEM profile or historical UV transform is adopted. NUMBER requires no cells in this corpus and no height change is proposed.

SIMPLE geometric minimum536 follows 256 reserved rows +10x28 cell rows. A512-wide power-of-two atlas therefore needs height1024, not512. BC3 delta262,144 bytes is256KiB for the base level. Its675 appendix cells would leave430 after all245 demanded new glyphs. This is storage geometry, not proof of memory availability, texture-size support or runtime allocation.

Keep metric heights31/23/26 independent of atlas heights. New dimensions need regenerated UVs, exact original-sample preservation, glyph ink checks and resource/container verification. The current menu002 builder only implements doubling original height; SIMPLE1024 quadruples original256 and is not already supported simply by editing a dimension. No build was attempted.

## Reproduction

Run `python -B workspace/scripts/analyze_ui_font_requirements_005.py`. It verifies all inherited input hashes, new draft/context/evidence identities, source INF rows including the11 empty records, searchable ABC codes and exact fixed-cell arithmetic. Only report005 JSON/Markdown are written.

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
- Atlas calculations are exact for current fixed cells and preserved original regions, not proof of GPU size limits, memory availability, loading, allocation, timing or visual fit.
- Current font outputs still have missing codes. Geometric capacity does not generate glyphs or establish coverage.
- No wording shortening, glyph omission, smaller rasterization, automatic font selection, profile changes, or ISO expansion occurred.
- Original SYSTEM has no adopted free-cell allocation; historical standalone system candidate is not the current ISO asset and is not silently credited.
- Geometric expansion needs a new UV/sample-preservation proof. The menu002 builder explicitly accepts only doubled source heights, so a larger dimension is not a ready-to-run supported build.
- BC3/RGBA8 byte counts are nominal base-level payloads only, not measured total runtime memory; headers, mipmaps, staging and allocator overhead are excluded.
- WOOD2 adds sixteen authored nonempty drafts, including unresolved index15. Empty indices16..26 are unchanged and receive zero translation/glyph credit.
- WOOD2 independent semantic review remains pending in the hashed input snapshot; no human approval is granted.
- SIMPLE appendix demand245 exceeds225 current fixed cells by20; do not shorten prose, omit glyphs or silently change font profile to hide this.
- Minimum power-of-two heights assume fixed width512, stated cells, and preservation of original top region; SYSTEM uses an explicitly hypothetical cell proposal.
- No actual font, translation, ISO, image preview, emulator, UI or test-file change was made.
