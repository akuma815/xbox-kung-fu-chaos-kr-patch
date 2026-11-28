# UI font requirements009: current318

Catalog008: existing244 plus46 paired-title records and28 compact labels. Biographies excluded; current names002 supersession preserved.

- Known static/conditional family: **305**; unresolved family: **13**.
- Proven305 rendered union: **392 codepoints / 366 Hangul**. This is not a resolved318 rendered bound.
- Missing union against unchanged expanded170 candidate002: **107 codepoints**.
- Human approvals0; runtime NOT_RUN; font/product selection unchanged.

## Per-family actual conditional demand

- FONT_ORNATE: 192 records; 255 codepoints/244 Hangul; missing **101**.
  Missing: 각거것겨격결경구굴극근급긴길꾼난날넷노논뇌누는닉단독돌들디떨련론룡루륭르마막맨멋명모못물밤뱅복본부북분비빙쁜산상생샤손쇼쉬신안야용우원유의잡재접조좋주죽준짙촙촬최침캔캡콤큰탄턴톤튀틱틴팅평해형후훈훌훔히
  Codes: U+AC01, U+AC70, U+AC83, U+ACA8, U+ACA9, U+ACB0, U+ACBD, U+AD6C, U+AD74, U+ADF9, U+ADFC, U+AE09, U+AE34, U+AE38, U+AFBC, U+B09C, U+B0A0, U+B137, U+B178, U+B17C, U+B1CC, U+B204, U+B294, U+B2C9, U+B2E8, U+B3C5, U+B3CC, U+B4E4, U+B514, U+B5A8, U+B828, U+B860, U+B8E1, U+B8E8, U+B96D, U+B974, U+B9C8, U+B9C9, U+B9E8, U+BA4B, U+BA85, U+BAA8, U+BABB, U+BB3C, U+BC24, U+BC45, U+BCF5, U+BCF8, U+BD80, U+BD81, U+BD84, U+BE44, U+BE59, U+C05C, U+C0B0, U+C0C1, U+C0DD, U+C0E4, U+C190, U+C1FC, U+C26C, U+C2E0, U+C548, U+C57C, U+C6A9, U+C6B0, U+C6D0, U+C720, U+C758, U+C7A1, U+C7AC, U+C811, U+C870, U+C88B, U+C8FC, U+C8FD, U+C900, U+C9D9, U+CD19, U+CD2C, U+CD5C, U+CE68, U+CE94, U+CEA1, U+CF64, U+D070, U+D0C4, U+D134, U+D1A4, U+D280, U+D2F1, U+D2F4, U+D305, U+D3C9, U+D574, U+D615, U+D6C4, U+D6C8, U+D6CC, U+D6D4, U+D788
  Appendix cells 143/252 used, 109 free; adding proven missing set would leave 8. This is geometry only; unresolved13 are not allocated.
- FONT_NUMBER: 0 records; 0 codepoints/0 Hangul; missing **0**.
  Missing: (none)
  Codes: (none)
- FONT_SIMPLE: 107 records; 278 codepoints/266 Hangul; missing **7**.
  Missing: 걸것며불오풀피
  Codes: U+AC78, U+AC83, U+BA70, U+BD88, U+C624, U+D480, U+D53C
  Appendix cells 261/675 used, 414 free; adding proven missing set would leave 407. This is geometry only; unresolved13 are not allocated.
- FONT_SYSTEM: 6 records; 90 codepoints/78 Hangul; missing **0**.
  Missing: (none)
  Codes: (none)
  Appendix cells 78/225 used, 147 free; adding proven missing set would leave 147. This is geometry only; unresolved13 are not allocated.

## Exact new consumer routes

- All46 level-title records: ORNATE. Each IDS record has an exact non-special mode0 record join to table0x35DBD8 using3*level+variant, then style14. Unlike training, flag0 takes the +8 overwrite. Each TIT record independently joins table0x35DC78 consumed at0x14F3E9/0x14F3F8, then style0.
-22 of23 IDS titles additionally join unlock records at0x35E228 with stride20, title+8, then style39. SURVIVAL1 has only the proven level-list route in this inspection. Every table index, pointer, source key and record byte range is in JSON.
- Four compact SCREEN labels use exact FES title/style0 or positivebuttontext/style1. CPU title has a direct style0 factory at0x1521CD.
- COMBAT_RULE_SCORE/MOJO/WOODEN_MAN/POINTS have exact unlock-record title joins to style39. Their enum spelling alone is never consumer evidence.
- IDS_BOOL_TRUE/FALSE follow exact serialized TRUE/FALSE comparisons to keyed factory0x155FB4 with toggle+0xF4 style11/13, both ORNATE. The owner/vtable+0x44 join and initial style writes are recorded; later writers remain open.
- Four loading labels: exact LOAD factory stores object in screen+0x74; constructor assigns vtable0x2EEB20, slot+0x24 is getter0x13B770. Screen0x14F789/+0x24 passes the returned key to subtitle style3/SIMPLE. Exact +0xCC/+0xD0/+0xD1 predicates are preserved.
- New resolved scale/newline tokens are commands only on the proven initial enabled paths. Prefix0.9 multiplies source scale; no token text is changed or moved.

## Explicit unresolved13

- global_en:IDS_BUTTON_PLAY
- global_en:COMBAT_RULE_TAKES
- global_en:COMBAT_RULE_SUDDEN_DEATH
- global_en:GAME_SPEED_VV_SLOW
- global_en:GAME_SPEED_V_SLOW
- global_en:GAME_SPEED_SLOW
- global_en:GAME_SPEED_NORMAL
- global_en:GAME_SPEED_FAST
- global_en:GAME_SPEED_V_FAST
- global_en:GAME_SPEED_VV_FAST
- global_en:PLAYER_DIFFICULTY_EASY
- global_en:PLAYER_DIFFICULTY_MEDIUM
- global_en:PLAYER_DIFFICULTY_HARD

Unresolved raw set: 31 codepoints/25 Hangul. Hypothetical prose-only set: 26 codepoints. The three <0.8> initial control flags remain unknown; this is not rendered glyph evidence.

- If compared with FONT_ORNATE: raw absent15, prose-only absent15. No font assignment is implied.
- If compared with FONT_NUMBER: raw absent29, prose-only absent26. No font assignment is implied.
- If compared with FONT_SIMPLE: raw absent9, prose-only absent9. No font assignment is implied.
- If compared with FONT_SYSTEM: raw absent20, prose-only absent20. No font assignment is implied.

## Reproduce

- `python -B workspace/scripts/analyze_ui_font_requirements_009.py --check` recomputes and compares both output bytes read-only.
- `python -B tests/test_ui_font_requirements_009.py` runs focused regression tests.
- `--write` is initial publication only and refuses existing output paths.
- 274 input files are hashed and rechecked, including current catalog, all drafts/reviews, inherited evidence, XBE, English FES files and unchanged font payloads.

## Limits

- Current318 primary drafts only; 1115 total primary source records remain the denominator. No biography logical units are included.
- All wording remains unapproved. Existing font scope170, development selection63 and product files are unchanged.
- 305 records have at least one inspected static/conditional font route; 13 have unresolved family. This is not exhaustive consumer discovery or unconditional visibility.
- All244 previous entries, current names002 supersession, command meanings and prior route caveats are retained unchanged.
- For new formatted titles the level-list path uses non-special flag0 and computes a title-table overwrite. It is not the training special-flag1 preservation path.
- Unlock joins cover22 of23 new formatted titles and four combat-rule labels. SURVIVAL1 has no unlock join in the inspected126-record domain; its level-list join is independently proven.
- Plain titles require exact category/variant and screen/session gates. Other incoming references and later writers remain unknown.
- The key factory initially enables controls. Prefix0.9 multiplies style scale: nominal0.63 for style14,0.81 for39; literal backslash-n is a newline command, not literal glyph demand. Tokens remain in drafts.
- The three unresolved difficulty <0.8> prefixes are not removed from any proven rendered repertoire; speculative prose-only sets are labelled separately.
- Exact bool TRUE/FALSE and loading state predicates are retained. Runtime map/style/font residency, successful lookup, render reachability and later writers are not globally proved.
- Fallback record0 is not matching coverage. Missing glyphs remain missing; geometric cell headroom does not establish ink, metrics, clipping, RAM/GPU residency or layout.
- No wording shortening, font change, source/INF/JAM/ISO change, runtime operation, UI/emulator/input/window/process inspection or control occurred.
- Capstone ranges are gap-free bounded decoding, not an assertion of complete functions, whole-program CFGs or exhaustive reference/writer discovery.
