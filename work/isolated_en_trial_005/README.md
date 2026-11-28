# Isolated EN acquisition trial 005

Status: **CODE_PREPARED_ASSETS_PENDING / NOT_AUTHORIZED.** File-only code. Nothing here is permission or a runtime observation.

## Why 005

Trial 004 (consumed, `OUTCOME.json` `43a02927…1add`) confirmed the TXD-phase design on the real instance:

- 11 TXD stops;
- the EN TXD selected at job 10 with name, hash and length all matching;
- 30 reader stops, all inside the EN TXD.

It then stopped with ZERO_PROGRESS_RUN_LIMIT on the 9th zero-progress result. That was 9 of 48 step attempts, about 19%. Each one was a single occurrence with a byte-identical register file, and each of the first 8 was followed by a correct step on the first re-send. The full path needs up to about 112 steps.

## Changes from 004

| File | Change |
|---|---|
| `probe.py` | `MAX_ZERO_PROGRESS_PER_RUN` 8 → 48, so `MAX_EVENTS` becomes 274 by formula. Each control-stop event now records `elapsed_s` from the probe's own monotonic clock. The record is diagnostic only: no new command or read, and no behaviour change. The per-site consecutive limit of 3 and every other rule are unchanged. |
| `windows_owned_transport.py` | Event guard 234 → 274. Nothing else changes. |
| `activate.py` | TRIAL 005. The SCOPE token now reads `…max3_per_site_max48_per_run`. The trial 004 approval ID is rejected along with the earlier ones. |
| `owner_controller.py`, `prepare_fresh_assets.py` | Trial ID and folder only. |
| Tests | Trial and scope updates. Run-limit tests now use 48/49. One new test checks that `elapsed_s` is present and monotonic. |

The other 12 files are byte-identical to 004. The diff is in `INTEGRATION_DIFF.patch`.

`input_pins.json` keeps the 151 pins from 004 plus 3 new ones: 004 OUTCOME.json, OUTCOME.md and PACKAGE_FREEZE.

## Budget note

The inbound wire budget stays at 262,144 bytes. Trial 004 used about 0.8 KB per event. The expected full path is about 200 events, roughly 160 KB. A worst case near 274 events could reach the wire budget first, and it would then fail closed.

## Tests

`CODE_TEST_RESULTS.txt`, offline on Linux: **108 of 110 pass.** The 2 errors are the known asset- and Windows-dependent tests.

## Remaining before any run

The same procedure as 004:

1. code review;
2. on Windows: prepare assets, **finalize READINESS before the Windows tests**, run the Windows tests, then freeze and get the binding review;
3. fresh user permission, then one run.
