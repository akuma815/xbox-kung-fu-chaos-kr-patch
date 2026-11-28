# SIMPLE005 isolated development font candidate

Static glyph supply only. Not selected for game integration, runtime verified, visually approved, or distribution eligible.

## Frozen scope

- Catalog015: 1017 primary records, 995 known consumer routes, 22 unresolved routes. Unknown routes remain unassigned.
- This family: 656 routed primary records. SIMPLE separately includes nine biography profiles / 119 logical units.
- Credits80 is a separate supplementary population: 79 SIMPLE rows and one ORNATE row, never added to the 1017 primary denominator. Credits remain development proposals.
- Audit016 SHA256 94325f3a86a36542e7526d37fe505811ab1e2d251114ba47069ceefd292fac76.
- Catalog015 SHA256 aa098d702c0d0f424ca259fac2a3b7454d2dd084fb6db0e0ec8284a4a8f0390b.
- Input binding pins the reviewed credits draft, authored input, original review, fixed-input replay and independent replay addendum. Use the fixed-input replay command; the old serializer retains its historical directory-glob defect.

## Results

- 59 new Hangul glyphs; 996 total ABC records. Zero missing glyphs within this exact routed plus supplementary scope.
- SIMPLE59 = 44 primary deficits + 15 credits-only additions; credits originally miss17, of which two overlap primary. ORNATE51 = 51 primary deficits + zero credits-only additions.
- Every inherited004 ABC record, metric, UV, map object and full sampled RGBA support is identical, including transparent RGB. Baseline geometry stays 512x2048.
- Actual sampling uses W*U / H*V. Historical UV storage denominators are preserved and never confused with the sampling rule.
- Future-safe capacity recomputed against every final005 record: 826 cells; guard slots [692, 713, 773].
- 25 contract tests pass; all14 generated outputs reproduce byte-for-byte.
- New-source rasters are saved in new_codepoints order as tightly concatenated RGBA cells in assets/new_source_rasters.rgba. Full decoded atlas is assets/atlas_decoded.rgba, 512x2048 RGBA.
- BC3 new binary ink masks match source. Maximum alpha error is 51 (explicit tested ceiling64); this is a mechanical limit, not visual approval.

## Reproduce and inspect

python -B work/simple_expanded_candidate_005/build_candidate.py --check-existing

python -B work/simple_expanded_candidate_005/test_contracts.py

assets/new_glyphs_STATIC_NOT_RUNTIME.png is the decoded-BC3 contact sheet. assets/atlas_decoded.png is the atlas preview. Both are offline static evidence.

The builder refuses existing output paths and escaping output paths. Frozen code and inputs are rechecked before and after in-memory construction. Existing source files, earlier assets, canonical text, catalogs, full dictionaries, JAM and ISO were not modified. No UI, windows, application processes, input or emulator actions were used.

Independent verification and human visual review are separate. Layout, readability on real backgrounds, 2048 texture acceptance, GPU driver behavior, residency and peak memory remain unverified.
