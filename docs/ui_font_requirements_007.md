# UI font requirements 007

240 authored source records: existing 170 + results 48 + character/training names 22. This static audit compares actual wording against fixed standalone expanded170 font candidate002. No wording, font or ISO was changed. Human approvals 0.

## Coverage

- Known consumer routes: 236 records. Unresolved formatted training titles: 4.
- Intended token-free union: 346 codepoints / 325 Hangul. The four unresolved titles have conditional control interpretation.
- Known-path missing-codepoint union: 33. Missing glyphs are not fallback coverage.
- Separate unresolved intended union: 21 codepoints / 19 Hangul. Conservative raw union including unresolved tokens: 28 codepoints. No font assigned.
- Known glyphs plus unresolved raw text: 351 codepoints / 325 Hangul. This is a conservative text union, not a verified render repertoire.
- Unresolved intended characters absent from the known union: 0. That overlap does not establish which font must provide them.

- FONT_ORNATE: 127 records, 175 codepoints / 171 Hangul; missing 28.
  Missing characters: 격결경급길넌독디련루마몽본부샤쇼신앤야유의찹캔콤키틱팅훈
  Appendix: 143/252 cells used, 109 free; adding only known gaps would leave 81. Geometric count only; unresolved consumers excluded; no cells were added.
- FONT_NUMBER: 0 records, 0 codepoints / 0 Hangul; missing 0.
- FONT_SIMPLE: 103 records, 276 codepoints / 264 Hangul; missing 5.
  Missing characters: 걸것며오피
  Appendix: 261/675 cells used, 414 free; adding only known gaps would leave 409. Geometric count only; unresolved consumers excluded; no cells were added.
- FONT_SYSTEM: 6 records, 90 codepoints / 78 Hangul; missing 0.
  Appendix: 78/225 cells used, 147 free; adding only known gaps would leave 147. Geometric count only; unresolved consumers excluded; no cells were added.
- UNRESOLVED: 4 records, 21 codepoints / 19 Hangul; missing UNKNOWN.

## New consumer evidence

- OPTION cursortext: parser 0x149D24 compares the exact cursortext string and stores the key at option+0x15C. Cursor target assignment 0x13D340 stores the supplied object at cursor+0x8C and invokes 0x13E790. That routine reads target+0x15C, rejects locked/unavailable targets via 0x13B7F0, and calls 0x137FD0 with first argument 8 at 0x13E838. Loader 0x137BD1..0x137BEC stores STYLE_CURSOR_TITLE at manager+0x8C, which is +0x6C+8*4; name lookup 0x138203..0x138220 independently returns 8. Source STYLE_CURSOR_TITLE uses FONT_ORNATE. Seven short names/140 FES references have this conditional static binding.
- Plain TIT training titles: 0x14F3BE/0x14F3C5/0x14F3CC/0x14F3D3 explicitly select four exact TIT_NC_TRAIN_* keys and converge at 0x14F3FF. Push 0 at 0x14F407 selects STYLE_TITLE/FONT_ORNATE. The retained switch maps incoming values 1/2/7/10 to titles 1/2/3/4. Reachability is conditional on state branches, not executed.
- Formatted IDS training titles: the exact strings and pointer candidates in the fixed inventory are rechecked, but table membership does not establish a renderer. These four remain UNRESOLVED. No ORNATE, SIMPLE, or SYSTEM assignment is guessed.
- Seven full character labels use seven direct SCREEN.title references. Their 140 OPTION.gamevalue references are enum/state selectors and are excluded from displayed-text reference totals and font demand routing.
- Results 48 use 127 direct FES references in 23 files: SCREEN.title, OPTION.text and OPTION.subtitle reuse the byte-verified title/option/subtitle routes from 006. Selected subtitle and completed/locked states remain conditional.

## Next evidence for the four unresolved titles

Trace actual reads of the recorded IDS title pointer fields into a string-key resolver and style-bearing factory, including the initial command-enable flag and newline handler. A neighboring TIT title or generic table match is not a renderer binding.

Exact XBE string/pointer coordinates retained in each unresolved entry; training1 fields at VA0x35E960 and VA0x35EF0C are concrete initial trace points.

## Fixed inputs and reproduction

- Expanded170 candidate002 verification SHA-256: da3c7d9b178a80ca09abade265b2529ecfeb5a2ee42f1aad08b8d649dcaf5e79
- Name inventory SHA-256: 375c04c884ad0f69700b37f9e6454c74ce83563485e85029fdcc83ed22b6e291
- Run `python -B workspace/scripts/analyze_ui_font_requirements_007.py`.
- The script pins finalized drafts/context, original XBE/source slices and existing 006; checks all 15 font payload hashes; rechecks old/new machine bytes and exact FES tags; and checks all read inputs unchanged before and after writing. Concurrent review/test outputs are not dependencies.

## Limits

- 240 distinct source records are authored candidates, not 240 distinct strings and not the whole-game denominator.
- Known font demand covers 236 records; four formatted training titles retain unresolved consumer and control interpretation.
- Raw commands remain intact in drafts. Only verified known consumer paths exclude scale commands from glyph demand. For unresolved titles both intended token-free and conservative raw repertoires are reported.
- Matching glyph membership and geometric appendix capacity do not prove memory, GPU residency, rendering, clipping or layout.
- The compared font 002 assets are standalone and were not inserted into any ISO. Existing ISO003 selection is unchanged.
- Inherited conditional lock, training style 15 and other state/alias limits remain. This is not exhaustive discovery of every consumer.
- Wording, visual design and runtime are unapproved/unverified. No game-operation or release-readiness PASS.
- No source, wording, font, ISO, old report, test, window, emulator or input changes. Only new 007 report outputs are written.
