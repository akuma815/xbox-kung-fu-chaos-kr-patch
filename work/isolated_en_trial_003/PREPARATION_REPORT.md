# Trial 003 preparation report

2026-11-11 · **PREPARED_NOT_RUN / NOT_AUTHORIZED.** This report is not permission. No xemu launch, socket, CURRENT_AUTHORIZATION, ATTEMPT_STARTED, CONTROLLER_ENTERED or CONSUMED record exists.

## Code

All 24 entries in `CODE_FREEZE.json` (SHA-256 `9e96770b…b6ad`) match the device bytes. The independent code review `work/isolated_en_trial_003_review_001` (PASS_WITH_NOTES) reviewed exactly these bytes.

## Fresh assets

The user double-clicked `PREPARE_ASSETS_ONCE.cmd` once, at 2026-11-11 12:08 KST. It ran `prepare_fresh_assets.py` with Python 3.12.10, exited 0 and printed "Fresh assets prepared and verified, no runtime." The full output is in `PREPARE_RUN_001.log`.

Source assets and expected hashes are identical to trial 002. The script asserts every hash before and after copying. I recomputed the following on staged copies and all match `PREPARED_ASSETS.json`:

- xemu.exe `7da53793…`
- bios.bin `3d5fae18…`
- mcpx.bin `e99e3a77…`
- hdd.qcow2 `032f72e6…`
- eeprom.bin `05afc9b0…`
- xemu.toml `befc36cb…`

ISO017 (3,486,926,848 bytes, expected `36322b61…`) exceeds the staging limit. It relies on the script's pre- and post-copy assertion here. `validate_files_before_launch()` hashes it again before any launch.

HDD header: QFI magic, no backing file, no snapshots, no encryption.

`xemu.toml` is identical to trial 002's authored config except for the folder name.

`PREPARATION_FACTS.json` records that no used instance, original save or original config was read.

## READINESS

The script wrote `READINESS.json` with three blockers. Following the 002 pattern, I finalized it as follows:

- status PREPARED_NOT_RUN
- `blockers=[]`
- the three requirements moved to `activation_requirements`
- `runtime_authorized=false` and `runtime_run=false` kept
- the 003 diagnostic delta added

Paths, port 43217, UI/audio/input notes and the 90/65/10-second budgets are unchanged from the script output.

## Windows tests

The user double-clicked `RUN_WINDOWS_TESTS_ONCE.cmd` once, at 12:11 KST. Python 3.12.10 ran **95 tests: all passed**, TEST_EXIT=0 (`WINDOWS_TEST_RESULTS.txt`). These include the two asset- and Windows-dependent tests that could not run on Linux:

- `test_inputs_private_attributes_and_config`
- `test_controller_without_authority_never_launches`

The run left an empty `temp/` folder in the package, which is not part of the freeze. The instance `games/` and `screenshots/` folders remain empty.

## Remaining before any run

1. An independent PASS_EN_PREPARATION_BINDING review bound to this exact `PACKAGE_FREEZE.json`.
2. Fresh user permission for the exact 003 scope, then `CURRENT_AUTHORIZATION.json` and one `run_authorized_once.py --run-once AUTH_SHA REVIEW_PATH REVIEW_SHA`.
3. That last command must also run on the user's computer.
