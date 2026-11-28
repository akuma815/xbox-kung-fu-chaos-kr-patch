# UI font requirements 008: current primary244

Current catalog007 only: historical240 minus14 superseded names plus18 current names =244 records. Separate biographies are excluded. All wording remains unapproved.

- Required rendered union: **351 codepoints / 328 Hangul syllables**.
- Known static or conditional font family:244 records. Unresolved family within this scope:0. This is not unconditional visibility or exhaustive consumer coverage.
- Missing-codepoint union against unchanged candidate002: **39**. Per-family requirements overlap and must not be added as unique-record or unique-glyph totals.
- Existing font candidate scope170 and development catalog selection63 remain unchanged. Human approvals0; runtime NOT_RUN.

## Actual consumer font demand

- FONT_ORNATE: 135 records, 183 codepoints / 177 Hangul; missing **34**.
  Missing: 격결경급길논독디련루마본부샤손쇼쉬신야우원유의촙캔캡콤탄톤틱틴팅훈히
  Missing codepoints: U+ACA9, U+ACB0, U+ACBD, U+AE09, U+AE38, U+B17C, U+B3C5, U+B514, U+B828, U+B8E8, U+B9C8, U+BCF8, U+BD80, U+C0E4, U+C190, U+C1FC, U+C26C, U+C2E0, U+C57C, U+C6B0, U+C6D0, U+C720, U+C758, U+CD19, U+CE94, U+CEA1, U+CF64, U+D0C4, U+D1A4, U+D2F1, U+D2F4, U+D305, U+D6C8, U+D788
  Appendix geometry: 143/252 cells used; 109 free; current244 gaps would leave 75. No cells were added; this is not layout or residency proof.
- FONT_NUMBER: 0 records, 0 codepoints / 0 Hangul; missing **0**.
  Missing: (none)
  Missing codepoints: (none)
- FONT_SIMPLE: 103 records, 276 codepoints / 264 Hangul; missing **5**.
  Missing: 걸것며오피
  Missing codepoints: U+AC78, U+AC83, U+BA70, U+C624, U+D53C
  Appendix geometry: 261/675 cells used; 414 free; current244 gaps would leave 409. No cells were added; this is not layout or residency proof.
- FONT_SYSTEM: 6 records, 90 codepoints / 78 Hangul; missing **0**.
  Missing: (none)
  Missing codepoints: (none)
  Appendix geometry: 78/225 cells used; 147 free; current244 gaps would leave 147. No cells were added; this is not layout or residency proof.

## Consumer and token evidence

- The four IDS_NC_TRAIN_*_TITLE records now have eight exact conditional routes: style39 STYLE_UNLOCK_LARGE and style14 STYLE_LEVEL_NAME, both FONT_ORNATE. The exact report SHA-256 is 5f0f65b90f58783dca877a12dfe9424617f6872e640e1ffcae2a39fe98550e6c.
- Unlock record indices for TRAIN1/2/3/4 are92/95/94/93. Level-list record indices are1/5/9/14. Queue payload, English map residency, mode0, special-record flag1 and selected-record +0x1C==0 remain prerequisites.
- Initial factory control-disable flag0 is evidenced on both routes. <0.9> multiplies source style scale (nominal0.81 at style39 and0.63 at style14); literal backslash-n pairs are newline commands. Neither command produces literal glyph demand. Later writers are not exhausted.
- Four added Captain/Xui Tan full/short IDs use2 exact SCREEN.title references (style0) and40 conditional OPTION.cursortext references (style8). Their40 gamevalue references are enum selectors, not font consumers. Total excluded name gamevalue references180.
- Existing controls, controller-action icons, styles and conditional limits from007 are preserved. Commands are checked occurrence-by-occurrence against source and previous evidence; tokens remain in original draft files.
- Repertoire counts include distinct spaces/punctuation/Latin characters when actually present. Raw command characters are reported separately and never unioned into demand.

## Reproduction and focused tests

- Read-only reconstruction and byte-for-byte published output comparison: `python -B workspace/scripts/analyze_ui_font_requirements_008.py --check`.
- Focused regression tests: `python -B tests/test_ui_font_requirements_008.py`.
- Initial publication only: `python -B workspace/scripts/analyze_ui_font_requirements_008.py --write`. It refuses to overwrite either existing008 output. No build command is invoked.
- 254 exact inputs are hashed and rechecked, including catalog/drafts, prior consumer reports, XBE, source text/styles/FES, all15 font payload hashes, this script and focused tests. Recorded machine bytes and exact new FES tags are checked again. All input hashes are in the JSON.

## Limits

- Only inspected static paths are covered; all incoming references, aliases and later writers are not exhausted.
- Selected subtitle, OPTION completed/locked states, cursor lock checks and training style15 remain conditional.
- Action icon tokens use controller-configuration-dependent resources; they are not text glyph codepoints.
- The original fallback record0 is not matching-glyph coverage.
- Historical JAM append-only001/002 was incompatible with the type0 sequential loader. This audit does not validate any JAM/ISO build.
- 244 current primary source records only, not the whole-game denominator1115. Separate biography logical units are excluded.
- Fourteen historical name wordings are explicitly superseded, not unioned with the eighteen current name wordings. Eight texts changed and four IDs were added.
- All244 have an inspected static or conditional font family. This does not mean every consumer is discovered or every route is unconditional.
- Unlock titles require the correct queued index; level titles require mode0, preserved special record and a selected record with +0x1C==0. User transitions and queue generation are outside the trace.
- Text manager, English string map, style templates, font bindings and textures must be resident and lookup must succeed. Runtime residency, all later writers and state transitions remain unverified.
- Source commands remain verbatim in the drafts. Glyph demand excludes only exact evidenced commands on initial enabled routes; raw text repertoire is not font demand.
- Coverage compares explicit ABC code membership in unchanged expanded170 candidate002. Geometric cell room does not prove glyph ink, RAM/GPU residency, Korean metrics, line fit, clipping or safe layout.
- No wording, visual design, product build, game-operation or release approval is implied. Human approval0, runtime NOT_RUN; the historical development selection63 is unchanged and ISO identity is not rehashed here.
- File-only analysis. No UI, emulator, input, focus or process inspection/control. No font, prose, INF, JAM, ISO or prior report changes.
