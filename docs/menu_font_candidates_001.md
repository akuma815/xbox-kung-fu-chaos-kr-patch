# Menu font candidates 001

Status: static-only, unapproved engineering candidates. No original-style match, visual-quality, runtime success or release claim. No UI, input, emulator, focus, window, container or ISO operations were performed.

## Scope and identity

Inputs are the exact 63-wording contract in `work/analysis/ui_font_requirements_002.json` (SHA-256 `83a62694f72e5395aa652baf129bd074e1782f88d868ea8c9b17be236f4f6b2c`). The builder consumes the complete per-family codepoint lists, not just Hangul counts. It validates character-set equality, source identities, draft identities and unapproved status. Four conditional lock references remain included in SIMPLE; exact lock-key joins remain unresolved.

`work/font_menu_candidates_001/verification.json` contains input hashes, exact required/additional codepoints, dependencies, font identity/license metadata and every asset hash. Original EN ABC and TXD hashes are enforced. All source hashes recorded by the demand contract are checked before and after rasterization. Previous candidates, source assets and drafts remain unchanged.

## Structural result

- ORNATE family 0: original 225 records plus 97 Hangul = 322 records. All 99 required codepoints covered. Atlas 512x512 becomes 512x1024. ABC 7,756 bytes; standalone native chunk 524,416 bytes. 252 lower-half slots, 155 unused.
- SIMPLE family 2: original 225 records plus 142 Hangul and U+2018/U+2019 = 369 records. All 153 required codepoints covered. Atlas 512x256 becomes 512x512. ABC 8,884 bytes; standalone native chunk 262,272 bytes. 225 lower-half slots, 81 unused.
- Both exceed the old 6,144-byte ABC allocation. These are standalone assets, not drop-in container writes. Relocation/repacking and allocation enforcement remain future integration work.

Each family preserves all 225 original record U coordinates, three signed metrics and codepoints byte-for-byte. Original compressed BC3 bytes form the entire top half unchanged (262,144 ornate; 131,072 simple). Decoded top halves and all 225 glyph crops per family are equal. Vertical UVs are multiplied by 511/1023 or 255/511. ABC geometry heights remain 31 and 23; only atlas-height metadata, range/count and required new records change. Native texture height, payload length and chunk lengths are updated together.

## Observed original convention and candidate profile

Every one of the 225 records in each original family has rounded inclusive UV crop height equal to geometry height +2, and UV crop width equal to ABC width +2. This independently confirms crop heights 33/25. It does not prove GPU sampling equivalence. Stored UV values are consumed directly on the inspected path; see `docs/font_asset_loading_001.md`.

Engineering source: local Galmuri11, version 2.403, SHA-256 `2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f`; embedded SIL Open Font License metadata is validated and recorded. License reference: https://github.com/quiple/galmuri/blob/main/ofl.md . Font source is not modified or redistributed here.

- ORNATE: font size 24, draw origin (2,5), allocation 28x36, sample 28x33, ABC width/advance 26, left metric 0.
- SIMPLE: font size 16, draw origin (2,5), allocation 20x28, sample 20x25, ABC width/advance 18, left metric 0.

Rasterized ink stays strictly inside each sampled rectangle; maximum bottom-exclusive ink coordinate is 29 of 33 for ornate and 21 of 25 for simple. All new codepoints have explicit non-.notdef CMAP entries, nonempty precompression ink and nonempty decoded BC3 samples. U+2018/U+2019 use the same fixed-width candidate profile, not a claim of appropriate final punctuation spacing. Block-aligned allocation heights avoid sharing compressed blocks between rows.

## Verification and reproduction

Run `python workspace/scripts/build_menu_font_candidates.py --output-dir work/<new-name>`; an existing output directory is rejected before building. Default output is `work/font_menu_candidates_001` and therefore now intentionally collides. No existing artifact is overwritten.

Run `python workspace/tests/test_menu_font_candidates.py`. Five tests passed: complete rebuild/readback equality, output collision without modifications, geometry/exact repertoire and independent bisect comparison across all 65,536 uint16 inputs per family, independent native chunk-boundary walk, and wrong source hash rejection. Builder also exhaustively checks lookup/fallback, old crops/metrics, bounds, BC3 double-encoding determinism, exact demand coverage and output readback. Two complete build_data invocations reproduce every output byte including reports.

The builder reuses pure format/verification helpers from the unchanged `workspace/scripts/build_ui_font_candidate.py`; it never invokes that script's build or writes its outputs.

## Remaining gates

No visual adoption has occurred. Baseline alignment against original Latin, continuous-sentence legibility, filter behavior, actual GPU sampling, punctuation spacing, state colors, clipping and real backgrounds are unverified. Static preview PNGs are inspection artifacts, not runtime captures. Original integer crop preservation is not proof of equivalent normalized-coordinate sampling after texture resizing.

Actual English asset selection, dictionary residency/precedence, resource lifetime, texture loading/upload and device texture-size compatibility remain unverified. The 63 draft wordings do not establish the complete translation corpus or active working set; dynamic values, imported soundtrack names and implicit subtitles are outside scope. Distribution eligibility remains false and the user has not selected a final visual direction.
