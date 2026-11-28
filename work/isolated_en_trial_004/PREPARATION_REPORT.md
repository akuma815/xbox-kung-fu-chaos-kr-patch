# Trial 004 preparation report

2026-11-11 · **PREPARED_NOT_RUN / NOT_AUTHORIZED.** This report is not permission. No xemu launch, socket, CURRENT_AUTHORIZATION, ATTEMPT_STARTED, CONTROLLER_ENTERED or CONSUMED record exists.

## Code

All 25 entries in `CODE_FREEZE.json` (`48eee723…3412`) match the device bytes. They are the bytes reviewed in `work/isolated_en_trial_004_review_001` (PASS_WITH_NOTES).

## Fresh assets

The user double-clicked `PREPARE_ASSETS_ONCE.cmd` once, at 2026-11-11 13:32 KST. It ran `prepare_fresh_assets.py` with Python 3.12.10, exited 0 and printed "Fresh assets prepared and verified, no runtime." The full output is in `PREPARE_RUN_001.log`.

The source assets and expected hashes are identical to trial 003. I recomputed the following on staged copies, and all match `PREPARED_ASSETS.json`:

- xemu.exe `7da53793…`
- bios.bin `3d5fae18…`
- mcpx.bin `e99e3a77…`
- hdd.qcow2 `032f72e6…`
- eeprom.bin `05afc9b0…`
- xemu.toml `db6a6de7…`

The ISO017 copy relies on the script's pre- and post-copy hash assertion and on the pre-launch rehash.

`xemu.toml` is identical to trial 003's config except for the folder name.

## READINESS and Windows tests: order correction

The first Windows test run used `RUN_WINDOWS_TESTS_ONCE.cmd`, at 13:34 KST. It ran while READINESS still had the three blockers the script writes, because finalization was missed. The result was 108/109 (`WINDOWS_TEST_RESULTS.txt`, TEST_EXIT=1). The one failure was `test_controller_without_authority_never_launches`. It failed only because `run_once` refused first with "Preparation blockers remain" instead of the expected "Current scoped authorization" refusal.

READINESS was then finalized exactly as in trial 003:

- status PREPARED_NOT_RUN;
- `blockers=[]`;
- the three requirements moved to `activation_requirements`;
- the 004 diagnostic delta added;
- `runtime_authorized=false` and `runtime_run=false` kept.

Paths, port, UI/audio/input notes and the 90/65/10 s budgets are unchanged.

The second run used `RUN_WINDOWS_TESTS_002_ONCE.cmd`, at 13:37 KST: **109/109 passed**, TEST_EXIT=0 (`WINDOWS_TEST_RESULTS_002.txt`). Both logs are kept.

The tests left an empty `temp/` folder in the package; it is not part of the freeze. The instance `games/` and `screenshots/` folders are still empty.

## Remaining before any run

1. An independent PASS_EN_PREPARATION_BINDING review bound to this exact `PACKAGE_FREEZE.json`.
2. Fresh user permission for the exact 004 scope, then `CURRENT_AUTHORIZATION.json` and one `run_authorized_once.py --run-once AUTH_SHA REVIEW_PATH REVIEW_SHA`, run on the user's computer.
