# Six additional font/code pairs, static supply only

Adds SIMPLE 쁘 U+C058 and ORNATE 곤 U+ACE4, 더 U+B354, 래 U+B798, 엔 U+C5D4, 코 U+CF54 to independently accepted005 assets. All wording remains working proposals, unapproved and unselected. No full dictionary, TXD, JAM or ISO was produced. No UI, emulator, user-data or process-state work occurred.

## Results

SIMPLE 996 -> 997 records, slot774, 825 safe future cells. ORNATE604 ->609 records, slots380–384,371 safe future cells. Both512x2048 and1048576-byte BC3 payloads unchanged in size. All inherited record bytes, metrics, UV, glyph-map objects and actual W*U/H*V half-texel filtered sample supports are preserved, including transparent-pixel RGB. Original225 preservation is inherited transitively from independently accepted005. No demanded fallback is used. Full65536 lookups checked per font. BC3 alpha masks retained; error threshold64 is explicit.

## Evidence and replay

- input_binding.json pins accepted005 payloads, acceptance, accepted_pins, proposal sources, catalog015 and route017 evidence.
- code_freeze.json was finalized before write_plan.json and final assets. pre_output_note.txt records one pre-output legacy metadata decoder adjustment.
- write_plan.json contains exact immutable-source/final byte runs, hashes, lengths and BC3 row ownership before any final assets were emitted.
- demand_evidence.json re-derives the exact six missing pairs from four sound captions, Enter the Dragon proposal and PLAYER_TEAM_THREE. It makes no final wording or font-route adoption claim.
- assets/manifest.json and completion_summary.json contain totals and hashes. assets/six_new_glyphs_STATIC_ONLY.png is the only sheet: six glyphs, source above decoded BC3, exact codepoint and family labels,3x nearest-neighbor. Visually checked for unclipped labels/glyphs only, not design approval.
- Run python -B build.py --replay for byte-exact reproduction. All16 payloads reproduced.
- Run python -B test_contracts.py. Five grouped tests passed, covering full uint16 lookup, negative boundary/capacity, missing/empty/clipped glyphs, NaN UV, malformed ABC, source mismatch, missing/overlapping/protected writes, final mutation rejection and replay.

Derived helpers reuse the accepted005 implementation and separate BC3 decoder. Self-verification is not independent verification. Human approval, runtime verification, product selection and release readiness are all false. Screen layout, live rendering, texture acceptance, residency and memory fit remain unverified.
