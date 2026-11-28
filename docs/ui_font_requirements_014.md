# Font requirements014: current668 plus separate biographies

Frozen catalog013 contains668 current drafts.667 have exact static/conditional family joins;PLAY remains unresolved.9 biographies/119 logical units are separate. No human approval, game integration or runtime verification is implied.

## Exact current supply

- SIMPLE003:409 primary records plus119 biography units require744 codepoints/710 Hangul. Missing20: 궁균껏꼴넓놔눕뉴렇렵릭밍붉뺏솜싱쓸충춰칙
- Retaining692 SIMPLE append cells and adding the complete missing20 would require712/1600 cells, leaving888 geometric cells. No glyph was added.
- ORNATE003:252 primary records require341 codepoints/328 Hangul. Missing41: 강검광괴네닦덩데든락란람롱름매묵민벼불빛뺏뻑슬심싹쓸양엉입적젊젓첩칼판팔폭품홍휘흔
- Retaining287 ORNATE cells and adding41 would require328/756 cells, leaving428 geometric cells.
- Across families: 61 missing font/glyph pairs and59 distinct codepoints. A glyph supplied by SIMPLE cannot fill an ORNATE slot.
- SYSTEM remains6 records with no missing glyph. NUMBER has no primary record in this scope.
- The signed-decimal rounds object requires -0123456789, already present in SIMPLE demand and supply. Valid gameplay value range is still conditional.

## Consumer joins

- Combat16: three rounds labels plus13 combat rules. Initial styles25/24 and pause26 are separate; level instructions retain style23.
- Training58:33 initial/fail/win instruction records,13 HUD subtitles(style4,0.9),8 NC descriptions/locks(style3,0.8),4 independently joined unlock-success subtitles(style3,0.8). Only the10 failure-table strings also have the pause26 model; initial/win-only strings retain23.
- The four NC success keys are exact reward records92..95,field+16. UNLOCK factory sets screen+0x1BC and registers the object in the+0x10 list. CHAIN dispatch at0x14F773/77B/781 calls its virtual+0x24 ->getter0x145FC0 ->subtitle factory0x140B50. The generic screen+0x74 branch quoted in the first supplement is not used. Fresh list, successful allocations, rating>=3/still-locked producer conditions and no later overrides remain required.
- Character21: three labels(style34,0.55) and18 details(style36,0.6 with protected0.9 multiplier). Existing full names use style35,0.8 in each complete six-object unit.
- Twelve formerly unknown short labels now join ORNATE styles11/13: seven speeds,three difficulty labels,TAKES and SUDDEN_DEATH. Difficulty0.8 is parsed, nominal0.56 effective scale. Loaded tables, exact descriptor, accepted state, no later overwrite and visibility remain conditions.
- PLAY remains unresolved. PLAY_FILM passes a different complete key and cannot close this route.

## Actual metrics and composed screens

All667 joined primary records have initial-style models across874 profiles. Complete primary records:609; incomplete:58. Unknown PLAY has null metrics. Missing glyphs never get fallback advances.
0 complete style profiles exceed nominal640 width. All six glyph sets are available for0/9 character units. These are only metric diagnostics, not safe-area or whole-screen passes.
Round label and decimal share W0+15+W1. Normal composed instruction height is H0+H2+H3+30; mode3 closing skips the decimal and combat rule and uses H0+H3+15. No accepted cross-product, wrapping or post-assembly fit guard is inferred. Training stages are alternatives, not simultaneous stacked text.
Character placement uses six fixed anchors, not an independent512px text panel. Neighbor portraits, shadows, animation, lock/manager gating, overscan, rasterization and transitions remain open. HUD and selection subtitle rectangles extend near or beyond the480-high canvas.

## Source and asset integrity

Every old573 catalog record stays exact. Old561 audit entries are verbatim; only12 unresolved entries are refined. New95 join exact executable pointer tables/key calls, reviewed source records and immutable draft text. The taunt erratum is mandatory and bound.
SIMPLE003 independent review applies to335 primary records plus119 biography units in frozen audit013, not enlarged668 coverage. Actual ABC has917 records and height23. All878 inherited records preserve W*U,H*V through V/2. New endpoint denominators remain historical profile choices. BC3 alpha is lossy; source support tests do not prove2048 GPU acceptance or peak residency.
Input hashes, bounded byte-range checks, catalog loader reproduction, separate biographies and candidate payload identities are recorded in JSON. Full source-ISO rehash is not claimed.

## Reproduce

python -B workspace/scripts/analyze_ui_font_requirements_014.py --check
python -B -m unittest discover -s tests -p test_ui_font_requirements_014.py

--write is exclusive first publication and refuses existing outputs. Changed pins, catalog, source bindings or assets fail closed.

## Unresolved records

- global_en:IDS_BUTTON_PLAY

## Limits

- 668 is the current independently reviewed draft catalog, not a human-approved or integrated product.667 records have at least one static/conditional family join;PLAY remains unknown.119 biography units remain separate.
- Old573 wording/catalog dictionaries are exact. Exactly12 previously unresolved audit entries gain conditional ORNATE routes; old561 audit entries remain unchanged. New95 derive from exact tables/calls, not key spelling.
- SIMPLE003 was independently reviewed only for frozen573 plus biographies. Current409 primary SIMPLE records plus119 biography units require744 codepoints/710 Hangul and still miss20. All retained cells plus20 would be712/1600; this is geometry, not runtime capacity.
- ORNATE003 requires341 codepoints/328 Hangul across252 primary records and misses41. Retaining287 cells plus41 would be328/756. Fonts are not modified; partial coverage is not accepted.
- Controls are consumed only on proven shared paths. Difficulty0.8 prefixes, character18 prefixes0.9, mapped action icons, authored line breaks and terminal blank rows are retained. Unknown consumers have no inferred parsing or allocation.
- Actual rows with any missing required glyph have null widths; incomplete objects have null width and actual height. Available rows are not a composed-screen, texture, readability, design or runtime pass.
- Source type loading, descriptor identity, accepted enum values, state/lock flags, later writers and visibility remain conditional. PLAY_FILM is not a PLAY producer. Four NC successes join exact reward records92..95 plus an independently verified UNLOCK registration branch; no suffix heuristic or borrowed title style is used.
- Sampling uses W*U and H*V. Historical endpoint denominators are storage choices, not a different sampling rule.2048 texture acceptance, transient allocation, residency and peak GPU memory remain unverified.
- No translation, canonical catalog, fonts, game assets, ISO, old report, README, STATUS, UI, emulator, process, window, focus or input state is changed.
