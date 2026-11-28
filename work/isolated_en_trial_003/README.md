# Isolated EN acquisition trial 003

Status: **CODE_PREPARED_ASSETS_PENDING / NOT_AUTHORIZED.** This folder holds file-only code. It is not permission and not a runtime observation. No instance folder, prepared assets, READINESS.json, PACKAGE_FREEZE.json, CURRENT_AUTHORIZATION, ATTEMPT_STARTED, CONTROLLER_ENTERED or CONSUMED record exists. The default runners are inert.

## What changed from consumed trial 002

Trial 002 stopped at STEP_WRONG_PC when a single step returned `T05` with no change to the PC or selected state. `work/en_step_zero_progress_review_001` traces this to an xemu `fc24584` path in which a single-step TB exits before its first instruction. This package changes only what is needed to tolerate that outcome:

| File | Change |
|---|---|
| `probe.py` | Exact bytes of the reviewed `work/en_zero_progress_probe_001/probe.py` (SHA-256 `01d379c6…11377be92`, independent review PASS_WITH_NOTES). A zero-progress step means the same EIP plus a byte-identical 344-byte `g` packet. On that outcome the probe re-sends the same `s` with the trap still removed: at most 3 consecutive re-sends per site and 8 per run. Every other outcome stays terminal. `MAX_EVENTS` rises from 130 to 138. |
| `windows_owned_transport.py` | The owned-channel event guard rises from 130 to 138 so it matches the probe budget. No other admission rule changes: commands, reads, wire budget, hit budget and deadlines are the same. |
| `activate.py` | `TRIAL=isolated_en_trial_003`. SCOPE gains `zero_progress_restep_same_s_only_full_344_byte_identical_max3_per_site_max8_per_run`, so an approval must name it. Both consumed approval message IDs remain rejected. |
| `owner_controller.py` | The lease trial ID is `isolated_en_trial_003`. |
| `prepare_fresh_assets.py` | Target folder is `work/isolated_en_trial_003`. The source assets and expected hashes are identical to 002. |
| `test_binding.py`, `test_owner_orchestration.py` | Trial ID updates. Two extra rejected cases: the 002 trial ID, and a scope without the zero-progress item. |
| `test_zero_progress.py`, `test_chain_zero_progress.py` | New tests. The second file runs zero-progress through the real owned-channel admission, a worst-case budget check and the transport/probe guard parity. |

`discovery_adapter.py`, `entry_probe.py`, `run_authorized_once.py`, `verify_package.py` and the other tests are byte-identical to 002. The full diff is in `INTEGRATION_DIFF.patch`.

`input_pins.json` keeps the 117 pins from 002, all re-verified against current bytes, and adds 17 more:

- the 002 outcome and freeze
- the 002 integration review binding
- the source review
- the zero-progress probe package
- the independent zero-progress review files

## Tests

`CODE_TEST_RESULTS.txt` was run offline on Linux with Python 3.13: **93 of 95 pass.** The 2 errors need the asset-preparation outputs (`PREPARED_ASSETS.json`, `READINESS.json`, instance files) and Windows file attributes. They failed the same way on the unchanged 002 code in this environment. They must pass on Windows after asset preparation.

## Event records

Zero-progress stops are recorded with `kind: zero_progress_step` plus `zero_progress_consecutive` and `zero_progress_total`. When a limit stops the run, the final event also carries that kind. Outcome readers must count this kind as well as `stop`. Every step event carries `full_register_packet_identical_to_stop`. The 344-byte packet itself is never written.

## Remaining steps before any run

1. Independent review of this code package.
2. On Windows: run `prepare_fresh_assets.py` once. It makes fresh ordinary copies of the pinned xemu/BIOS/MCPX/ISO017, the dashboard-free HDD base and the disposable EEPROM base, and authors a config from the pinned template. It never reads used or user HDD, EEPROM or config. Then finalize READINESS, write PACKAGE_FREEZE.json and complete an independent PASS_EN_PREPARATION_BINDING review. Re-run the 2 asset-dependent tests on Windows.
3. Get fresh user permission for the exact scope, the 90-second budget and the visible-window possibility. Only then may a CURRENT_AUTHORIZATION.json be created and `run_authorized_once.py --run-once …` be invoked once.

The scope and claim limits in 002's README still apply: no texel reads, no forced Release, no rendering/lifetime/Hangul/ending-subtitle claims, and ISO018 stays unselected.
