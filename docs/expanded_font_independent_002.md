# Expanded font independent static verification 002

## Result

Static readback passes for the pinned170-draft scope. This report records the producer task's independent parser/checker, which does not import a builder. It is distinct from any separately authored focused002 checker and from later project-wide regression runs. No emulator, UI, input, process control, container or ISO work was performed.

- Candidate verification SHA-256: `da3c7d9b178a80ca09abade265b2529ecfeb5a2ee42f1aad08b8d649dcaf5e79`.
- Demand006 SHA-256: `490e21f9ea53b207dd894bfd86fccaa689b2cc1328f597be6711291e8fef2b74`.
- This audit JSON SHA-256: `f3f60b95574e34a593705d04d17bd2bc6e93f6a988906d58ce5b032621659e90`.
- Checker SHA-256: `1fcde9dd0a73efd96720babb05ce940d9c352257423e656648b725e622d59a19`.
- Status: STATIC_PASS_WITH_LIMITS. Runtime not run; design approval and distribution eligibility remain false.

## Coverage and geometry

- ORNATE: 512 x 1024, 368 total records, 143 appended records (143 Hangul), 14 additions beyond001. ABC 8860 bytes, native chunk 524416 bytes. Required missing codepoints:0. Explicit lookups 367; fallback inputs 65169 out of65,536.
- SIMPLE: 512 x 1024, 486 total records, 261 appended records (259 Hangul), 16 additions beyond001. ABC 11692 bytes, native chunk 524416 bytes. Required missing codepoints:0. Explicit lookups 485; fallback inputs 65051 out of65,536.
- SYSTEM: 512 x 512, 303 total records, 78 appended records (78 Hangul), 0 additions beyond001. ABC 7300 bytes, native chunk 262272 bytes. Required missing codepoints:0. Explicit lookups 302; fallback inputs 65234 out of65,536.

The new delta is30 family records but29 unique Hangul syllables. The entire final explicit set equals U+0020..U+00FF plus that family's exact demand additions. Fallback record0 remains untouched except source-derived V scaling and is never counted as matching-glyph support. SYSTEM's five payloads match001 byte for byte. NUMBER requires no addition and has no002 output.

## Original pixels, coordinates and metrics

- Independent traversal identifies the three source native chunks by texture name. Source BC3 upper blocks, decoded original upper rows, native extension and protected native header bytes match. ABC header modifications match the declared height/max-code/count changes exactly.
- All675 original records retain U, metrics and codepoint bytes. All1,350 old V endpoints preserve exact real H*V and binary32 H*V. All22,275 sampled affine interpolation positions match. Old linear support stays wholly within preserved rows; maximum support rows are366/228/220 for ORNATE/SIMPLE/SYSTEM.
- SIMPLE retains47 rounded H-minus-one crop differences. These are diagnostic rounding effects, not old normalized-sampling failures; no V coordinate was altered to force that unrelated crop oracle to agree.
- New records match declared metrics/advance and deterministic Unicode-sorted allocation. All482 appended glyph records have real CMAP coverage, nonempty decoded ink, and oversized-raster bounds strictly inside their cell/sample. Decoded bounds equal the uncut raster bounds, with no ink below sample limits. Previews match decoded final BC3.

## Regression snapshot and preservation

At this run's test-file snapshot: workspace/tests 232 passed; tests 11 passed. Total 243 passed,0 failures,0 errors,0 skips. The new candidate002 suite contributes17 tests, including two identical builds and exact on-disk payload/manifest comparison.
The audit records identities and before/after modification times for 24 test files. Other project work may add tests later, so 243 is this execution's snapshot, not the final evolving project count.
The saved pre-build inventory and post-test readback match for all1193 protected existing files (17,497,606,915 bytes). These include immutable media/extracted assets, all historical builds,001/prior fonts, existing docs/reports/scripts/tests and text artifacts. STATUS.md was intentionally excluded so the coordinator can update it. This establishes this audit interval, not past no-write provenance.

- Original ISO SHA-256: `3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2`.
- UI63 ISO003 SHA-256 remains `e25feef6fb937cdfb460866197cf0ae94079c4f313190060edd7f38889fe9bcf`.
- Candidate001 verification and all15 payload identities remain unchanged. All inherited demand006 source identities and all checked dependencies/build scripts match.

## Reproduction and outputs

- `python -B workspace/scripts/check_expanded_font_independent_002.py`
- Detailed proof: `qa/logs/expanded_font_independent_002.json`
- Full logs: `qa/logs/expanded_font_independent_002_workspace_tests.log` and `qa/logs/expanded_font_independent_002_root_tests.log`
- Pre-build inventory: `qa/logs/expanded_font_candidates_002_preservation_before.json`
- Builder, exact payload hashes and profiles: [expanded_font_candidates_002.md](expanded_font_candidates_002.md)

The pinned pre-build inventory includes existing report files. If a legitimate future change alters one, this historical audit is expected to fail its preservation guard; produce a new versioned audit instead of replacing the evidence or weakening the hash.

## Claim limits

The checker shares Pillow BC3 decoding and FreeType rasterization dependencies with the producer; it is not an independent BC3 decoder or GPU observation. Exact preservation of old glyph sampling is conditional on the documented normalized sampler model and does not validate the retained new-glyph endpoint-denominator profile. Font design, wording, full-corpus/dynamic coverage, layout, contrast, control/icon providers, runtime memory, loading, upload, residency and transitions remain outside this result. Existing ISO003 was not changed or supplied with these fonts.
