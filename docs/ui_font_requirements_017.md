# Font requirements017: current1025 drafts

Conditional known routes: 1007; unresolved: 18. Known primary missing glyph pairs: 0.

## Actual fonts and bounds

- FONT_SIMPLE: 661 primary records, 729 codepoints, 0 missing. 772 occupied cells; 3 unoccupied guard cells; 825 sampling-safe future cells.
- FONT_ORNATE: 375 primary records, 411 codepoints, 0 missing. 384 occupied cells; 1 unoccupied guard cells; 371 sampling-safe future cells.
- FONT_SYSTEM: 16 primary records, 121 codepoints, 0 missing. 103 occupied cells; 25 unoccupied guard cells; 97 sampling-safe future cells.
- FONT_NUMBER: 0 primary records, 0 codepoints, 0 missing.

## New and short-team profiles

- global_en:IDS_SOUND_SUBTITLE_MUSIC: widths [158.40000915527344]; height 18.399999618530273. Exact text unchanged.
- global_en:IDS_SOUND_SUBTITLE_EFFECTS: widths [172.8000030517578]; height 18.399999618530273. Exact text unchanged.
- global_en:IDS_FINALCUT_SUBTITLE_MUSIC: widths [158.40000915527344]; height 18.399999618530273. Exact text unchanged.
- global_en:IDS_FINALCUT_SUBTITLE_EFFECTS: widths [172.8000030517578]; height 18.399999618530273. Exact text unchanged.
- global_en:FILM_EFFECT_50S_SUB: widths [206.40000915527344]; height 18.399999618530273. Exact text unchanged.
- global_en:IDS_MUSIC_KUNG_FU_CHAOS: widths [102.9000015258789, 102.9000015258789]; height 21.69999885559082. Exact text unchanged.
- global_en:IDS_MUSIC_ENTER_THE_DRAGON: widths [133.0, 133.0]; height 21.69999885559082. Exact text unchanged.
- global_en:IDS_MUSIC_KUNG_FU_FIGHTING: widths [102.9000015258789, 102.9000015258789]; height 21.69999885559082. Exact text unchanged.
- global_en:PLAYER_TEAM_ONE: widths [29.1200008392334, 29.1200008392334]; height 34.720001220703125. Exact text unchanged.
- global_en:PLAYER_TEAM_TWO: widths [29.1200008392334, 29.1200008392334]; height 34.720001220703125. Exact text unchanged.
- global_en:PLAYER_TEAM_THREE: widths [43.68000030517578, 43.68000030517578]; height 34.720001220703125. Exact text unchanged.
- global_en:PLAYER_TEAM_FOUR: widths [29.1200008392334, 29.1200008392334]; height 34.720001220703125. Exact text unchanged.

## Unknown routes

global_en:LOCK_COMBAT_KILLS, global_en:LOCK_COMBAT_MOJO, global_en:LOCK_COMBAT_WOODEN_MAN, global_en:LOCK_COMBAT_POINTS, global_en:LOCK_LEVELS_GENERAL, global_en:IDS_LOCK_TYPE_LEVEL, global_en:IDS_BUTTON_PLAY, global_en:IDS_PLAYER_TEAM_ONE_FULL, global_en:IDS_PLAYER_TEAM_TWO_FULL, global_en:IDS_PLAYER_TEAM_THREE_FULL, global_en:IDS_PLAYER_TEAM_FOUR_FULL, global_en:IDS_ATTRACT_CONTROLLER, global_en:IDS_CHAR_SUBTITLE_INSERT, global_en:IDS_PAUSE_BUTTON_RETIRE, global_en:IDS_PAUSE_SUBTITLE_RETIRE, global_en:IDS_SPECAIL_BUTTON_ONLINE, global_en:IDS_SPECIAL_SUBTITLE_ONLINE, global_en:LOCK_ONLINE

## Separate populations

119 biography units: 0 missing SIMPLE glyphs.80 credits rows: FONT_SIMPLE missing 0, FONT_ORNATE missing 0

## Reproduction

python -B workspace/scripts/analyze_ui_font_requirements_017.py --check
python -B -m unittest discover -s tests -p test_ui_font_requirements_017.py

## Limits

- 1025 working drafts; no human approval, release eligibility or game build.
- 1007 conditional routes do not prove screen fit, runtime residency or font loading.18 unknown routes remain unallocated; full team names are not short enum keys.
- All known primary profiles recomputed from actual006/SYSTEM003 ABC; no missing substitution, shortening, rewriting or inherited004 width cache.
- Exact12 strings/19 profiles include independently recomputed float32 widths and decoded alpha bounds; no GPU, shadow, Wonk or clipping claim.
- Sampling-safe future capacity is rederived from all current ABC supports. New placements require their own guard analysis.
- 119 biography units and80 credits rows remain separate proposal comparisons, not primary membership.
- Built-in raw soundtrack copy bound is31 UTF16 units plus NUL, not a general editor, user-media, persistence or layout limit.
- Frozen995 candidate resources and historical ISOs are unchanged; the8 additions are not built.
- Frozen inherited route evidence is rechecked, not mutable-glob historical procedure replay. No live administrative dependencies.
