# UI font requirements 006

170 authored drafts, compared with fixed expanded132 standalone font candidates. New pause/confirmation batch:38 drafts,21 English/shared FES files,155 exact references. Independent review exists but human judgments remain open; approvals0. No fonts, prose, ISO, prior reports, tests or UI were changed.

## Pause-specific consumer audit

The screentype attribute dispatch 0x14F8D5..0x14F8F7 calls 0x14FA90. SCREEN_TYPE_PAUSE comparison at 0x14FB5A uses string 0x2EB2C4 and writes screen+4=5 at 0x14FB6E. Title factory 0x14FA2F..0x14FA5E unconditionally passes style0/ORNATE. OPTION constructor sets6 at 0x14975D; initialization 0x149E00..0x149E26 optionally selects7 based on option+0x19C, not pause type (both ORNATE). Subtitle update 0x14F6F0..0x14F834 special-cases only types6/7/8, so pause5 uses selected-item getter+0x24 and 0x140B50, whose style3 at 0x140B92 is SIMPLE. Title fitting 0x14F4B0..0x14F583 can call 0x136EC0, which multiplies base scale and resizes existing glyph quads rather than choosing another family; pause5 skips the type0-only branch. Dynamic title helper 0x15D2F0 forwards style0. No pause-specific family override occurs on these inspected construction/initialization/update paths. This is not an exhaustive exclusion of all later aliases or writers.

## Commands

IDS_PAUSE_BUTTON_CONTROL begins <0.8>; IDS_PAUSE_BUTTON_QUIT begins <0.7>. These are the original five-unit leading scale commands. OPTION base setup reaches keyed factory whose constructor flag is zero; shared prefix handler consumes the command. The report retains raw text/control metadata but excludes those units from rendered glyph demand. Spaces and punctuation are still counted.

## Coverage against fixed expanded132 assets

Rendered union: 329 codepoints/308 Hangul. Current missing-codepoint union: 29. Every original132 requested codepoint is present in its own expanded font; new batch gaps remain missing, not fallback coverage.

- FONT_ORNATE: 81 wordings; 147 codepoints/143 Hangul; missing from current 14.
  252 appendix cells; 129 currently occupied, 123 currently free. Adding the missing codes would leave 109; shortage 0. No glyphs were actually added.
- FONT_NUMBER: 0 wordings; 0 codepoints/0 Hangul; missing from current 0.
- FONT_SIMPLE: 83 wordings; 271 codepoints/259 Hangul; missing from current 16.
  675 appendix cells; 245 currently occupied, 430 currently free. Adding the missing codes would leave 414; shortage 0. No glyphs were actually added.
- FONT_SYSTEM: 6 wordings; 90 codepoints/78 Hangul; missing from current 0.
  225 appendix cells; 78 currently occupied, 147 currently free. Adding the missing codes would leave 147; shortage 0. No glyphs were actually added.
- UNRESOLVED: 0 wordings; 0 codepoints/0 Hangul; missing from current 0.

## Loader status is separate

The known append-only001/002 JAM placement conflicts with the identified normal/type0 sequential loader (docs/jam_loading_constraints_001.md). A sequential003 repair is outside this audit. Do not infer game operation PASS, successful live loading, actual language, GPU residency, rendering, memory or layout from these codepoint/cell comparisons.

## Reproduction

Run `python -B workspace/scripts/analyze_ui_font_requirements_006.py`. The script verifies inherited source identities, new draft/context/review/source slices,155 references, prior and new machine-code evidence, and every fixed expanded font payload hash; writes only006 JSON/Markdown and rechecks unchanged inputs.

- Only static paths inspected, not exhaustive alias/writer exclusion or runtime observation.
- Selected subtitle, OPTION completed/locked states and training index15 remain conditional.
- Scale prefixes0.7/0.8 are preserved raw commands, not removed from drafts; glyph demand excludes them only on verified enabled initial factory paths.
- The fixed expanded132 fonts were not changed. Missing glyphs remain missing despite geometric room.
- JAM append-only001/002 layout is incompatible with the identified type0 sequential loader. This font audit does not certify game operation, repaired003, memory feasibility or runtime acceptance.
- Original fallback record0 is not matching-glyph support.
- No source/prose/font/ISO/previous report/test/UI/emulator modifications.
