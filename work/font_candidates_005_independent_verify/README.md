# Independent expanded font acceptance

Result: PASS for static SIMPLE005, ORNATE005 and SYSTEM003 font assets only.

- `acceptance.json` is the report index and immutable hash binding.
- `run001/acceptance.json` contains independent parser, BC3 decoder, fullRGBA support, all uint16 lookup, guarded allocation, raster/ink and binary reconstruction evidence.
- `run001/mutation_tests.json` contains 12 executed rejection tests, including guard-cell transparent RGB changes with synchronized decoded images. These are not just assertions that a checker exists.
- `source_and_replay_acceptance.json` additionally proves all225 original records per family retain metrics/codes and exact actual sampling positions, validates published source rasters, pins external rasterizer libraries, and records three complete producer replays and the fixed-input credits replay.
- `reviewed004.py` is a verbatim reviewed prior independent verifier. `verify005.py` reuses its parser/decoder contracts but replaces current-demand and candidate logic. No producer code is imported by independent verification.

Re-run `python -B work/font_candidates_005_independent_verify/verify005.py` to create a new numbered verification run. The supplementary verifier intentionally refuses overwriting its existing report.

No UI, emulator, windows, input, process-state, security, dictionary, JAM or ISO operation was performed. New source/code/report files only in this verification directory. Fonts remain unapproved development proposals. Static support does not prove real rendering or full-screen layout. Credits80 are independently reviewed development wording, not human-approved, and remain separate from primary1017 and biographies119.
