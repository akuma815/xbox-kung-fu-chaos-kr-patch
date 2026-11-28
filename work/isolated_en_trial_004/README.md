# Isolated EN acquisition trial 004

Status: **CODE_PREPARED_ASSETS_PENDING / NOT_AUTHORIZED.** File-only code. Nothing here is permission or a runtime observation. There is no instance folder, prepared assets, READINESS, PACKAGE_FREEZE, authorization or attempt marker yet.

## Why 004

Trial 003 (consumed) fixed the zero-progress single-step stop. It then hit READER_HIT_BUDGET after 64 per-texture stops in other groups. `work/en_resource_load_order_001` shows why. The reader site fires once per texture, and `fe_font_simple` is texture #69 of 73 in ISO017 `global_en.txd`, behind about 211 textures from the character groups and `global_common`. Raising the budget alone would not be a principled fix.

## Changes from 003

| File | Change |
|---|---|
| `probe.py` | The exact bytes of `work/en_txd_phase_probe_001/probe.py` (`66f0a281…5043`). Phase A traps only `0x1947BF`, which runs once per TXD. It selects the TXD only when the job name is `global_en.group`, the hash is `0x5EF60DA1` and EAX is 3,607,720; any other TXD is stepped over and re-armed. Phase B then traps only the reader and dictionary, and only inside the selected TXD. Budgets: reader 80, TXD 32, events 234. |
| `windows_owned_transport.py` | Owned-channel admission adds `Z1,1947bf,1` and `z1,1947bf,1`. The guards are now: events >234, reader hits >80 and TXD hits >32. Nothing else changes. |
| `activate.py` | `TRIAL=isolated_en_trial_004`. SCOPE adds `once_per_txd_stop_0x1947BF_job_name_16_hash_4_max32_then_en_txd_reader_max80`. The trial 003 approval ID is rejected along with the earlier consumed approvals. |
| `owner_controller.py` | Lease trial ID 004. |
| `prepare_fresh_assets.py` | Target folder 004. Same source assets and hashes. |
| Tests | Trial ID and scope updates. The probe tests are adapted for TXD-first stops (see `../en_txd_phase_probe_001/*.diff`). `test_txd_phase.py` is new. `test_chain_zero_progress.py` now covers worst-case TXD + reader budgets through the real transport admission, and checks that the transport guards match the probe constants. |

The other 9 files are byte-identical to 003. The full diff is in `INTEGRATION_DIFF.patch`.

`input_pins.json` keeps all 134 pins from 003, re-verified, plus 17 new ones:

- trial 003 OUTCOME.json, OUTCOME.md and PACKAGE_FREEZE;
- the load-order report and its evidence;
- the TXD-phase probe package.

## Tests

`CODE_TEST_RESULTS.txt` was run offline on Linux: **107 of 109 pass.** The 2 errors are the known asset- and Windows-dependent tests, which need the instance preparation and Windows file attributes.

## Remaining before any run

1. Independent code review.
2. On Windows: `prepare_fresh_assets.py`, then the Windows test run, READINESS finalization and freeze, and an independent PASS_EN_PREPARATION_BINDING review.
3. Fresh user permission for the exact 004 scope, then one `run_authorized_once.py --run-once …`.

The claim limits are unchanged: metadata and dictionary completion only. Rendering, lifetime, Hangul and ending subtitles are not covered.
