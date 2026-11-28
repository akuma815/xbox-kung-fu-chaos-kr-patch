# Independent review, pending frozen snapshot

Implementation review and synthetic testing are in progress. This is not certification of a live binding, not an EN runtime observation, and not a product test pass.

## Useful findings

The observer now supports normal multi-texture dictionaries and identifies an EN font-wrapper acquisition followed by the source-correlated dictionary return. It does not observe native texture header/shape/texels, residency, release, rendering, Korean text, or a guest thread.

The producer corrected three independently reproduced defects: callback identity now precedes fresh-wrapper reads, successful native EAX is exactly1, and a subsequent failed reader retires the selected transaction. A premature callback check at executable entry was removed because runtime initialization need not have occurred there.

The selected ordinary-program read model is appropriate for exact still-live stack slots and freshly constructed wrapper fields under unchanged hash-bound game code. Active job/group/descriptor reads still await their new source-linked report. No universal allocator oracle or guest-thread proof is required for this narrower correlation claim. No extra register-only run is necessary.

## Test layers

- test_semantics.py: independent byte maps and trap model exercise phase checks, source-known fields, EN identity guards, font-first/middle/last, failed return, duplicate font, pointer wrap and hit budget.
- test_wire.py: independent assertions over producer's fake byte channel exercise actual packet/controller code, register size, final removal/rearm uncertainty, no retry, deadline exhaustion, changed step instruction, no-font, and byte/event budgets.
- Producer test_probe.py will be rerun after freeze.

Initial semantic defects are recorded in INITIAL_TEST_RESULTS.txt. Those historical failures are not the final review result. Final evidence will bind snapshot hashes and rerun output.

## Existing live foundation versus this work

work/isolated_entry_trial_003/OUTCOME.json documents actual entry identity, removal and owned-process exit. That instance is consumed. This review did not launch or attach to an emulator, open a network connection, touch input/audio/UI, read or modify HDD/EEPROM/save/config, modify producer files, or build a product. Only source/review files were read and this new review directory written.

## Mandatory later live prerequisites

A separate authorized fresh isolated instance; source/image/emulator pins; actual negotiated XML from the same channel; the reviewed003 entry identity and removal path; same stopped-channel transfer; original90-second owner deadline with10-second cleanup reserve; verified bounded channel behavior; and retained owned-process cleanup on every outcome. Current library has no such binding and always labels its result UNATTESTED. Fresh storage/binding work must not be inferred as completed.
