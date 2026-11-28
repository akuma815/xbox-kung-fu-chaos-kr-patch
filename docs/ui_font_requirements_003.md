# UI font requirements 003

Static, background-only analysis of all 101 authored UI drafts. Human approvals: zero. Existing ISO002 selection: 63, unchanged. No build or preview.

## Scope and consumer joins

Only English front_end_en/global_en and shared global_common FES are counted. Other-language copies are not English gameplay paths. Wordings are deduplicated by ID; every discovered English/static occurrence remains recorded separately.

- Numeric styles come from machine-code name comparisons and returns, never fontstyle.txt declaration order. Styles 12 (STYLE_TOGGLE_TITLE_SELECT), 14 (STYLE_LEVEL_NAME), 21 (STYLE_FINAL_CUT_DETAILS), and 22 (STYLE_FINAL_CUT_BLOCKS) all select FONT_ORNATE. Style 20 (STYLE_FINAL_CUT_TITLE) is SIMPLE, but the three dynamic labels do not select it.
- SAVE dispatch 0x14DA50 calls constructor 0x13A390 at 0x14DA79; constructor installs vtable 0x2EEB7C. Prior Final Cut code evidence joins success text to 21 and block label/count to 22. The FES SCREEN title remains ordinary title style 0/ORNATE.
- FINALCUTLOAD dispatch 0x14DDB0 calls 0x15A9A0. It installs vtable 0x2E99E8. Slot +0x24 is 0x15C670: live-record/no-live alternatives IDS_FINALCUT_SUB_PICK and IDS_FINALCUT_SUB_NONE reach the selected-item SCREEN subtitle route, style 3/SIMPLE. Empty-list text uses 14/ORNATE and the delete action uses 12/ORNATE.
- SOUNDTRACKSONG dispatch 0x14DCD0 calls 0x1537D0; constructor calls TOGGLE constructor 0x153BF0. Vtable 0x2EAFA8 uses attribute delegate 0x153320 and subtitle getter 0x1560C0. Its title uses styles 10/12 ORNATE; explicit subtitle conditionally uses style 3 SIMPLE. Lock/fallback alternatives are not evidence that the explicit subtitle is always shown.
- Replay pause remains ordinary OPTION text styles 6/7 ORNATE and selected OPTION subtitle style 3 SIMPLE. Its distinct replay shell modes do not imply a different font.
- The six warnings override STATIC default 18 with STYLE_SYSTEM/31. They require SYSTEM, not the current ornate/simple candidates.
- Locks retain conditional SIMPLE demand; the precise lock-record-to-key join is not promoted to complete proof.

## Required glyphs and current gaps

Rendered union: 270 codepoints, 249 Hangul syllables. Union of current per-family gaps: 117 codepoints (117 Hangul). Family gaps must still be satisfied independently.

- FONT_ORNATE: 60 wordings, 133 glyph codepoints, 129 Hangul.
  Current gap: 32 codepoints (32 Hangul); original63 gap: 0. Asset: work/font_menu_candidates_002/ornate/fe_font_ornate.abc.
- FONT_NUMBER: 0 wordings, 0 glyph codepoints, 0 Hangul.
  Current gap: 0 codepoints (0 Hangul); original63 gap: 0. Asset: extracted/jam/global_en/fe_font_numbers.abc.
- FONT_SIMPLE: 35 wordings, 193 glyph codepoints, 181 Hangul.
  Current gap: 39 codepoints (39 Hangul); original63 gap: 0. Asset: work/font_menu_candidates_002/simple/fe_font_simple.abc.
- FONT_SYSTEM: 6 wordings, 90 glyph codepoints, 78 Hangul.
  Current gap: 78 codepoints (78 Hangul); original63 gap: 0. Asset: extracted/jam/global_en/fe_font_system.abc.
- UNRESOLVED: 0 wordings, 0 glyph codepoints, 0 Hangul.

Exact per-family demanded and missing Unicode sets, per-wording repertoires, file hashes, source references and instruction bytes are in `work/analysis/ui_font_requirements_003.json`.

## Commands versus glyphs

Six warning entries and IDS_FC_SAVED_AS use literal backslash+n newline commands. IDS_FINALCUT_NONE additionally begins with <0.9>. Their proven initial keyed factory sets escape-disable to zero; prefix and newline consumers in the existing escape audit consume these as controls. Their raw code units remain in drafts and raw_repertoire, but are not falsely charged as literal glyphs. No other syntax is stripped.

## Missing-code behavior

The original lookup at 0x136330 searches records 1 through count-1 by unsigned UTF-16 code at record+0x16. On miss, 0x136373 returns record zero, not a matching Hangul glyph. The report excludes fallback record zero from coverage. A visible fallback, successful lookup return, or matching code in a different font does not close a gap.

## Reproduction and limits

Run `python workspace/scripts/analyze_ui_font_requirements_003.py`. It reads immutable source and existing candidates, verifies prior instruction bytes and source FES container hashes, decodes new bounded ranges fully, validates ABC search ordering, and writes only its two new report files. No test files are installed.

- Authored draft demand only, not final full-game repertoire or simultaneous active working set.
- All 101 drafts remain human-unapproved. Only original 63 remain selected in existing ISO002; no build inputs changed.
- LOCK_GAME and LOCK_FINALCUTS key joins remain conditional. Subtitle demand depends on selected item and lock state; preserve every alternate branch.
- Original save-name/stage table, persisted recorded names, numeric counts and imported soundtrack/song values are additional runtime populations, not silently included in these 101 drafts.
- System warnings cannot be supplied by ornate/simple menu002 even where codepoints overlap. Original system remains unchanged.
- Initial scale/newline controls removed only where keyed factory escape-enable and shared token consumers are proven; no claim of all-runtime flag immutability.
- ABC exact membership is not glyph ink, texture residency, size capacity, layout, clipping, or runtime verification.
- No emulator, preview, foreground interaction, wording changes, source edits, test files, or product build.
