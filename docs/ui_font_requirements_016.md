# Font requirements016: frozen1017

Known conditional routes: 995; unknown: 22. Nine biographies/119 units are separate. No human approval or runtime claim.

## Exact missing font/codepoint sets

- FONT_SIMPLE: 656 records; 722 codepoints; missing 44: 곧곱괜굶긋꼼능덜돕됐듀듯딱떻랄랬량룬맛밈벗붓섬송싹쏟옳옷웠웨익좀짜짝챔캠쿨큼탓톡환횃횟훗
- FONT_ORNATE: 368 records; 406 codepoints; missing 51: 간감걸교끄낸냐넘년눌담던두득때뜨뜻망박밖반받벌새섬성숨실앞없연점존종줌직참처체초친태패편핀행환활획횟흥
- FONT_SYSTEM: 16 records; 121 codepoints; missing 25: 가거결겼끊나디럽롤무문사손스시아었연의인중컨크트포
- FONT_NUMBER: 0 records; 0 codepoints; missing 0: 

SIMPLE plus biographies: 790 codepoints; missing 44. Biographies alone missing 0.
Missing primary font/codepoint pairs: 120. Full exact U+ pairs and per-record profiles are in the JSON.

## Unknown routes

global_en:LOCK_COMBAT_KILLS, global_en:LOCK_COMBAT_MOJO, global_en:LOCK_COMBAT_WOODEN_MAN, global_en:LOCK_COMBAT_POINTS, global_en:LOCK_LEVELS_GENERAL, global_en:IDS_LOCK_TYPE_LEVEL, global_en:IDS_BUTTON_PLAY, global_en:IDS_PLAYER_TEAM_ONE_FULL, global_en:IDS_PLAYER_TEAM_TWO_FULL, global_en:IDS_PLAYER_TEAM_THREE_FULL, global_en:IDS_PLAYER_TEAM_FOUR_FULL, global_en:PLAYER_TEAM_ONE, global_en:PLAYER_TEAM_TWO, global_en:PLAYER_TEAM_THREE, global_en:PLAYER_TEAM_FOUR, global_en:IDS_ATTRACT_CONTROLLER, global_en:IDS_CHAR_SUBTITLE_INSERT, global_en:IDS_PAUSE_BUTTON_RETIRE, global_en:IDS_PAUSE_SUBTITLE_RETIRE, global_en:IDS_SPECAIL_BUTTON_ONLINE, global_en:IDS_SPECIAL_SUBTITLE_ONLINE, global_en:LOCK_ONLINE

## Capacity

SIMPLE safe future cells886; after all known combined additions at most842. ORNATE safe future cells427; after additions at most376. New placements still need guard analysis. SYSTEM safe future122 of147 unoccupied cells;25 guards excluded. After25 additions at most97, before new guards. Coverage is measured against accepted002, not inferred from SIMPLE.

## Reproduction

python -B workspace/scripts/analyze_ui_font_requirements_016.py --check
python -B -m unittest discover -s tests -p test_ui_font_requirements_016.py

## Limits

- 1017 working drafts are not human approval, completed localization, runtime fit or release eligibility.
- Unknown routes are not allocated to any family. Generic PLAYER_TEAM toggle paths do not prove exact enum descriptor joins. Fullnames, PLAY and other unjoined keys remain explicit.
- FES routes are conditional on exact loaded screen, object acceptance, retained style, visibility and state. Demo/online/retire consumer gaps and warning-disc thisscreen mismatch remain.
- SINGLESTAT label28/value30 are ORNATE. MULTISTAT label29/value27 are SIMPLE. ADD_PLAYER/ADD_CPU cursor text is ORNATE9 at0.65, not SIMPLE subtitle.
- Missing glyphs have no substituted width or height. Original text and controls are unchanged. No automatic shortening, reflow or shrink.
- W*U and H*V sampling convention. Current004 safe future cells SIMPLE886 and ORNATE427 already exclude guards. Each new placement needs rederived guards; no new fonts built.
- Inherited whole-screen diagnostics remain limited to their old unchanged objects; they do not prove new screen compositions or runtime. No texture acceptance, memory, residency or full-game coverage is claimed.
- Nine biographies/119 logical units are separate from1017. Existing proposal is not adopted. Separate80-row credits proposal comparison is preliminary and not added to1017 or adopted.
- No originals, canonical translations, prior catalogs/audits/fonts, ISO, live docs, UI, emulator, windows, input or process operations.

## Separate credits proposal comparison

- FONT_SIMPLE: 79 proposed rows; missing17; overlaps primary missing2; incremental15: 괄녹듬롬룹믹셉쇄젝쯔책첼펫폰폼. Proposed combined missing59.
- FONT_ORNATE: 1 proposed rows; missing0; overlaps primary missing0; incremental0: . Proposed combined missing51.

These80 proposed rows are separate from1017 and119 biography units. This comparison is not approval, build selection or whole-credits completion.
