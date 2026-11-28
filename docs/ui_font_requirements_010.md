# UI font requirements010: current372

Current catalog009:318 prior candidates plus54 miniseries title/description drafts002. Biographies, new6 LAM instructions and the combo alternative are excluded. All wording is unapproved.

- **359** have proven conditional font families; **13** remain unresolved.
- Proven rendered union: **453 codepoints / 423 Hangul**.
- Missing union against unchanged expanded170 candidate002: **186**.

## Actual family demand

- FONT_ORNATE: 219 records, 300 codepoints/287 Hangul; missing **144**.
  Missing: 각거것겨격결경구굴극근금급긴길께꾼끼난날넷노논높뇌누는닉단달덤독돌들디떨려련령론룡루륭르른림마막맨맹멋명모못몽무물밤뱅병복본봉부북분비빙빠쁜산살상생샤손쇼술숭숲쉬신싸안야얼열와외용우움원유으의잡재접조좋주죽준중집짙창철촙총촬최축출침캔캡콤큰탄탐턴토톤튀틱틴팅팬평포픈함해험형황회후훈훌훔히
  Appendix 143/252 used; 109 free. After missing additions: -35; shortfall **35**.
- FONT_NUMBER: 0 records, 0 codepoints/0 Hangul; missing **0**.
  Missing: (none)
- FONT_SIMPLE: 134 records, 341 codepoints/325 Hangul; missing **66**.
  Missing: 갚걸것구깨꺾꾼끔낚녀높누달당덩돈딴떨뛰령롭롱림말며몰못몽병복불빙빚산선손솟안않앞엉역예오온입죽줘째차총춤칠침탐통티팀평풀피험혼회휴힘
  Appendix 261/675 used; 414 free. After missing additions: 348; shortfall **0**.
- FONT_SYSTEM: 6 records, 90 codepoints/78 Hangul; missing **0**.
  Missing: (none)
  Appendix 78/225 used; 147 free. After missing additions: 147; shortfall **0**.

## Separate supply and provisional capacity

- Standalone biography SIMPLE leaves **25 missing** for current372 SIMPLE demand. 528/675 cells used, 147 free; adding these gaps would leave 122. It is not integrated.
  Missing: 갚걸깨꾼끔낚높누떨뛰롱림몽빙빚솟엉줘째춤칠탐통팀휴
- ORNATE512×2048 proposal:756 appendix cells; current372 demand plus retained candidate002 uses 287, leaving 469. SourceV/4 preserves exact source endpoint sampling in the separate analysis. No original texture exceeded1024; allocation, GPU acceptance and peak budget remain unknown.

## Exact miniseries routes

- Mode1 calls0x156820, indexes0x35F520+60*(3*actor+episode), copies15 dwords, and appends each of three episodes as list-node payload+8. All27 exact source records and title/description pointers are joined.
- Title+8 reaches0x15999E with style14/ORNATE. Original literal backslash+n is interpreted by the initial enabled key factory; the27 source tokens remain unchanged in drafts.
- Constructor vtable0x2E99A0 has slot+0x24=0x15A950. Its last qualifying selection record(+0x1C=0) returns description+0x2C only with flag+0x0C=0; otherwise mode1 returns lock+0x30. The screen selected-object getter result flows to0x140B50, style3/SIMPLE.
- Actual screen entry, accepted actor state, single-selection invariant, map/font residency and later writers remain conditional.

## Bounded remaining13 investigation

- Exact objects.txt enum declarations and TOGGLE game/global property bindings were inspected alongside the generic32-byte value serializer→key-factory path. The dynamic type/serializer/value-domain joins remain open; enum labels are not promoted into actual font demand.
- PLAY remains distinct from PLAY_FILM. Negative exact-literal/FES searches do not establish unused text. The three difficulty<0.8> prefixes still have unresolved control state.
- Remaining: global_en:IDS_BUTTON_PLAY, global_en:COMBAT_RULE_TAKES, global_en:COMBAT_RULE_SUDDEN_DEATH, global_en:GAME_SPEED_VV_SLOW, global_en:GAME_SPEED_V_SLOW, global_en:GAME_SPEED_SLOW, global_en:GAME_SPEED_NORMAL, global_en:GAME_SPEED_FAST, global_en:GAME_SPEED_V_FAST, global_en:GAME_SPEED_VV_FAST, global_en:PLAYER_DIFFICULTY_EASY, global_en:PLAYER_DIFFICULTY_MEDIUM, global_en:PLAYER_DIFFICULTY_HARD

## Reproduce

- `python -B workspace/scripts/analyze_ui_font_requirements_010.py --check` recomputes009, constructs010 and compares published010 bytes without writing.
- `python -B tests/test_ui_font_requirements_010.py` runs focused tests. `--write` only creates missing010 outputs and refuses overwrite.
- 286 files plus the pinned objects.txt disc slice are rechecked. No fullISO rehash is claimed here.

## Limits

- Scope010 supersedes the009 count only: current372,359 known conditional-family records and13 unresolved. All318 previous row meanings remain unchanged.
- Miniseries descriptions are conditional on the getter returning this record: +0x1C=0 and +0x0C=0; nonzero flag selects lock text. Last qualifying getter record and first qualifying title record can differ if state is malformed or multiply selected.
- Old miniseries draft001 wording is explicitly superseded by002 and is not unioned into demand. All54 source lines and current draft rows are exact catalog009 joins.
- The bounded enum investigation did not close dynamic type/serializer/value-domain joins. All13 remain unknown and the three difficulty prefixes retain unresolved control interpretation.
- Standalone biography SIMPLE supply has matching code membership only in this comparison. No integration, runtime, visual adoption or new biography demand is implied.
- Current ORNATE geometric overflow is a real limit of the unchanged appendix. Proposed512x2048 capacity is conditional analysis, not a built font, supported GPU dimension or known available memory.
- No instructions6, combo alternative, biographies, shorter prose, font changes, product changes or UI/process actions are included.
