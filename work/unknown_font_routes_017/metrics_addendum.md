# Accepted ORNATE005 metrics addendum

The four joined short-team labels were measured against the actual work/ornate_expanded_candidate_005/assets/fe_font_ornate.abc, checked against its manifest. Both styles 11 and 13 use template scale 0.7, multiplied by each unchanged <0.8> prefix to effective float32 scale 0.5600000023841858. Literal backslash-n splits each label into two rows; it is not treated as two glyphs.

- PLAYER_TEAM_ONE: no missing glyphs; maximum row advance 29.1200008392334; modeled two-row height 34.720001220703125.
- PLAYER_TEAM_TWO: no missing glyphs; same dimensions.
- PLAYER_TEAM_FOUR: no missing glyphs; same dimensions.
- PLAYER_TEAM_THREE: missing 코 U+CF54 in actual ORNATE005. Complete width and height are intentionally null. No fallback, guessed metric or replacement glyph is supplied.

This adds one newly identified font/codepoint requirement to the four conditional routes, not a change to the accepted 995-entry candidate. Do not add these entries to a product build without font coverage and normal build checks. It does not establish widget fit, clipping, shadows, animation or actual runtime font residency.

Reproduce: python -B work/unknown_font_routes_017/measure_teams.py --check

The output team_metrics.json binds the metric implementation, audit, source route evidence, manifest and ABC hashes. Generation and exact-byte regeneration both passed. No font, candidate, translation or ISO was modified.
