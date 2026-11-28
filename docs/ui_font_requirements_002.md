# UI font requirements 002

Static design input only. All 63 unapproved wordings are deduplicated by stable wording ID. No candidate/source edits or runtime/UI work.

## Proven additions

- SCREEN negativebuttontext: 0x14FA1D pushes style 2. Code name lookup 0x13818F–0x1381AC returns 2 for STYLE_ACTION_NEGATIVE, FONT_ORNATE.
- TOGGLE: tag dispatch 0x14DEA8 calls factory 0x150290; it calls constructor 0x153BF0. Constructor 0x153CB8 stores style 12 at +0x48. SOUNDTRACK constructor 0x153110 calls that same constructor at 0x15311B.
- Style 12 is STYLE_TOGGLE_TITLE_SELECT by code comparison 0x138277 and return 0x13828B, not TXT declaration order. Conditional state writes at 0x15509A/0x1550AD choose 10/12. Style 10 is STYLE_TOGGLE_TITLE (code 0x13823D/0x138251). Both use ORNATE.
- TOGGLE/SOUNDTRACK text parsers delegate to base 0x15D460. Initialization 0x1556F0 calls title creation 0x1555D0, which reads +0x48 at 0x15560F and passes it to factory 0x137FD0 at 0x155624. Value styles 11/13 are separate; no dynamic values are silently added to the 63-wording corpus.
- Their subtitle parser 0x154858 compares subtitle and stores at +0x9C via 0x194DB0. Both vtables have slot +0x24 = 0x1560C0. Getter returns explicit +0x9C when nonempty; lock branches and fallback 0x154BE0 are distinct. SCREEN selected-item update and style-3 renderer are proven in audit 001. Therefore explicit subtitles conditionally use SIMPLE.
- Previous SCREEN/OPTION/STATIC routes remain applicable. OPTION may use styles 6/7, both ORNATE. Lock key join is still unresolved and its SIMPLE demand is retained conservatively.

## Exact input identity

- workspace/text/translation/ui_title_menu_draft_001.json: 21 entries; SHA-256 7cc4181ae2601cc9f3ca75fa7e7426a83168f13566f73871026333ac7e192b5f
- workspace/text/translation/ui_battle_flow_draft_001.json: 14 entries; SHA-256 497ae3ff1083b69b576b8715facb9b0d857a3ed8e61c407589760782ed1463b3
- workspace/text/translation/ui_settings_draft_001.json: 28 entries; SHA-256 8fc43be0376999e912981dee9a8dcd95e9f0193ab1d0ff53be537b7af7868798

Unique wording IDs: 63. Deduplicated FES references: 176. Combined codepoints: 199; Hangul syllables: 188.

## Per-font demand and original geometry

- FONT_ORNATE: 41 wordings, 99 codepoints, 97 Hangul syllables.
  Original EN ABC metric height 31; atlas metadata 512×512; texture 512×512. Missing from own original: 97.
  Missing even by membership in existing system candidate: 40 codepoints (40 Hangul). Exact characters and U+ values are in JSON.
- FONT_NUMBER: 0 wordings, 0 codepoints, 0 Hangul syllables.
  Original EN ABC metric height 52; atlas metadata 256×128; texture 256×128. Missing from own original: 0.
  Missing even by membership in existing system candidate: 0 codepoints (0 Hangul). Exact characters and U+ values are in JSON.
- FONT_SIMPLE: 22 wordings, 153 codepoints, 142 Hangul syllables.
  Original EN ABC metric height 23; atlas metadata 512×256; texture 512×256. Missing from own original: 144.
  Missing even by membership in existing system candidate: 44 codepoints (44 Hangul). Exact characters and U+ values are in JSON.
- FONT_SYSTEM: 0 wordings, 0 codepoints, 0 Hangul syllables.
  Original EN ABC metric height 26; atlas metadata 512×256; texture 512×256. Missing from own original: 0.
  Missing even by membership in existing system candidate: 0 codepoints (0 Hangul). Exact characters and U+ values are in JSON.
- UNRESOLVED: 0 wordings, 0 codepoints, 0 Hangul syllables.
  Missing even by membership in existing system candidate: 0 codepoints (0 Hangul). Exact characters and U+ values are in JSON.

The system candidate is bound to SYSTEM, not ORNATE or SIMPLE. These set comparisons do not transfer its coverage across families. ABC +4 is geometry metric height; +8/+12 are atlas metadata, not interchangeable. Preserve per-family metrics as design inputs; no font choice, atlas change or shortening is approved here.

## Reproduction and limits

Run `python workspace/scripts/analyze_ui_font_requirements.py`. It verifies exact source/context hashes, deduplicates reused wording, decodes bounded instruction ranges fully, validates ABC record sizes/order and checks unchanged input bytes after writing only this report and its JSON. JSON contains exact per-wording text hashes, FES references, full per-font Unicode repertoires/missing sets, numeric style evidence, vtables and EN/DE/FR source metrics.

- 63 unapproved candidate wordings only; not final game corpus or active working set.
- Explicit TOGGLE/SOUNDTRACK text and subtitle fields only; runtime values, imported soundtrack names and implicit subtitles are outside this corpus.
- Four lock references (two unique wording IDs) have unresolved key joins; their full per-wording glyph requirements are retained in conditional_unresolved_requirements and conservatively included in SIMPLE. Empty UNRESOLVED family bucket means no unknown font family, not complete key reachability.
- All state writers and overrides are not exhaustively excluded.
- English asset residency, actual language selection, upload, glyph ink, layout and runtime rendering remain unverified.
- No prose changes, source changes, candidate changes, UI, emulator, focus, input, or window operations.
