# Isolated EN acquisition trial 006

**CODE_PREPARED_ASSETS_PENDING.** This README is not a permission to run. The package still needs, in order: an independent code review, the Windows preparation (`PREPARE_AND_TEST_ONCE.cmd`), PACKAGE_FREEZE, an independent binding review and fresh user approval for the exact 006 scope.

## Why 006

Trial 005 (consumed, `OUTCOME.json` `8ab712e9…9cfc`) reached `EN_ACQUISITION_DICTIONARY_OBSERVED`:
- `global_en.group` was job 10;
- `fe_font_simple` was texture #69 of 73;
- dictionary success came 11.6 s into the probe;
- the whole run took 27.5 s of the 90 s budget.

Packages 008/009 left the owner boundary open. The questions are:
- does the index-1 drain run inside a frame invocation;
- does the selected native survive across frames;
- does a raster teardown of it occur.

The static basis is `work/en_owner_boundary_static_001/REPORT.md`.

## Changes from 005

| File | Change |
|---|---|
| `probe.py` | Adds phase C, enabled only with `frame_trace=True`; phases A/B are unchanged. After `dictionary_success` it traps four sites: frame call `0x1A163E`, frame return `0x1A1643`, shared drain call `0x1833FD` and raster teardown `0x1F28D5`. CALL sites are stepped into their exact targets, and the pushed return address is verified. Success is 3 complete frames that each contain an index-1 drain. Budgets: 24 frame calls, 72 drains, 32 teardowns; the teardown budget only stops re-arming that trap. Events rise to 578, memory to 32768 and inbound wire to 524288. A phase C failure keeps the dictionary result and reports `phase_c_error`. |
| `windows_owned_transport.py` | Whitelists Z1/z1 for the 4 phase C sites. Adds frame, drain and teardown caps. Raises the event cap to 578, memory to 32768 and inbound bytes to 524288. |
| `owner_controller.py` | Constructs the probe with `frame_trace=True`. Maps the statuses `EN_FRAME_TRACE_OBSERVED` and `EN_DICTIONARY_OBSERVED_FRAME_UNRESOLVED`, which are downgraded if the owned exit is not observed. Trial ID is 006. |
| `activate.py` | TRIAL is 006. A new SCOPE item covers the frame trace. The 005 approval is rejected. |
| `prepare_fresh_assets.py`, `finalize_readiness.py`, `PREPARE_AND_TEST_ONCE.cmd` | The folder is 006 and the delta text is updated. The cmd also runs `test_frame_trace`. |
| Tests | New `test_frame_trace.py` (22 tests, including the transport chain). `test_owner_orchestration`, `test_binding` and `test_txd_phase` are updated. |

`input_pins.json` has 157 entries: the 154 from 005 plus 005 `OUTCOME.json`, `OUTCOME.md` and `PACKAGE_FREEZE.json`. The diff from 005 is in `INTEGRATION_DIFF.patch`.

## Expected cost

Phase C needs about 5 stops per frame (call, 3 drains, return), each followed by a verified step. Three frames take about 15 stop/step pairs, a few seconds at the rates seen in 005. The worst case is bounded by the event budget and the 65 s probe deadline.

## Not established, even on success

- guest thread identity (the RSP vCPU token is not a thread);
- pixels, GPU completion or texel identity;
- closing-scene behaviour (these are front-end frames);
- Hangul display;
- universal concurrency safety.
