# Trial 003 preparation binding review

2026-11-11 · Independent review. The reviewer did not write the package and did not change it. The parent session saved this text verbatim from the reviewer's report because the reviewer could not write the file directly.

## Verdict

**PASS_EN_PREPARATION_BINDING** for exact `PACKAGE_FREEZE.json` sha256 `36033c1e811653a3fed3abb6d1b2d1bae7451e547e1ae33ada5c52b93a8aa2ec`.

The package is **PREPARED_NOT_RUN / NOT_AUTHORIZED**. This binding grants no execution permission. A run still needs fresh current user permission for the exact 003 scope.

Everything was checked offline. No xemu, socket, process or Win32 call was made. `activate()` and `run_once()` were not called. Package scripts were not run as scripts. The review used scratch copies outside the reviewed folders.

## 1. Package freeze

- All 33 files listed in `PACKAGE_FREEZE.json` match their hashes.
- The package-root file set equals the freeze list exactly. `PACKAGE_FREEZE.json` itself is the only other file.
- The only subfolder is `instance/`. The empty `temp/` folder on the PC was not staged. `validate_preparation` does not enumerate extra root folders, so `temp/` does not affect it.
- The package and `instance/` contain none of these files: CURRENT_AUTHORIZATION, ATTEMPT_STARTED, CONTROLLER_ENTERED, CONSUMED, OUTCOME, or `runtime_*.json`.

## 2. Code unchanged since code review

All 24 `CODE_FREEZE.json` entries (`9e96770b…b6ad`) equal the PACKAGE_FREEZE hashes. The 9 files that appear only in PACKAGE_FREEZE are preparation records and runners: CODE_FREEZE, PREPARATION_FACTS, PREPARATION_REPORT, PREPARED_ASSETS, READINESS, PREPARE_RUN_001.log, WINDOWS_TEST_RESULTS and the two `.cmd` files.

- `owner_controller.py`: `0df27024…010f`
- `probe.py`: `01d379c6…be92`

## 3. Offline `validate_preparation` checks

The harness (sha256 `c7df1970…01f0`) ran on a scratch copy, with `activate.py` and `owner_controller.py` each loaded from their exact bytes into a fresh module.

- `unused()` passes. No attempt or consumed markers exist in the package or the instance.
- The freeze check passes for all 33 entries.
- All 134 `input_pins.json` entries resolve and match.
- The owner bytes equal the freeze hash.
- `dry_run()` reports `blockers == []`.
- The review gate rejects a FAIL verdict and a wrong review hash.

`validate_files_before_launch` is Windows-only because it reads `st_file_attributes` and uses `G:\` paths. To run it here, Windows paths were mapped to the scratch instance and the attribute was stubbed to 0. Results on the real staged bytes:

- With a sparse placeholder ISO, the check fails with "Prepared input changed: …selected017.iso". This shows the ISO really is rehashed.
- With only the ISO digest stubbed to the expected value, every other check passes. That covers the 6 real hashes and sizes, the QCOW2 gate, the config-path match and the absence of output files.
- A wrong-size ISO is rejected.
- Changing the ISO sha in PREPARED_ASSETS gives "Selected ISO017 launch binding missing". The constant is `36322b61…42e4`.
- An existing `xemu.log` is rejected as "already used".

These checks need Windows and are left to the real run: reparse/hardlink checks, `st_dev`/`st_ino`/readonly identity against PREPARED_ASSETS, the full ISO hash, the exact instance file set, and empty `games/` and `screenshots/` folders. `activate.validate_preparation` and `run_once` enforce them at run time. The Windows test `test_inputs_private_attributes_and_config` already passed on the PC.

## 4. Prepared inputs

| file | sha256 (matches PREPARED_ASSETS and prepare script) | size |
|---|---|---|
| xemu.exe | 7da53793…18b7 | 22,258,780 |
| bios.bin | 3d5fae18…362c | 1,048,576 |
| mcpx.bin | e99e3a77…0335 | 512 |
| hdd.qcow2 | 032f72e6…032d | 4,521,984 |
| eeprom.bin | 05afc9b0…4f62 | 256 |
| xemu.toml | befc36cb…c967 | 1,476 |
| selected017.iso | not staged; expected 36322b61…42e4 | 3,486,926,848 |

- **Prepare script.** `prepare_fresh_assets.py` is byte-identical to the 002 script except that the trial number reads 003. The expected hashes and sources are the same as 002.
- **HDD header.** Magic is `QFI\xfb`, version 3. Backing offset and backing size are 0, encryption is 0, and `nb_snapshots` at offset 60 is 0.
- **xemu.toml.** It parses. Its five `sys.files` paths equal the READINESS paths, and `games_dir`/`screenshot_dir` sit under the 003 instance. Settings:
  - network, update check and shader cache are off;
  - `auto_bind` and `background_input_capture` are off, and vibration is off;
  - `volume_limit` is 0.0;
  - all four port bindings and all F5–F8 snapshot shortcuts are empty.
- **Comparison with 002.** Replacing `isolated_en_trial_003` with `isolated_en_trial_002` in the 003 `xemu.toml` reproduces exactly the sha256 recorded in 002's `PREPARED_ASSETS.json` (`9c366d37…66a2`). The configs are therefore identical except for the folder name. PREPARATION_FACTS records the same template hash, `ca3d08bd…b59`, as 002.
- **ISO.** The reviewer did not hash the ISO. Its identity rests on three things:
  - the script asserts the expected hash on both the source and the destination, and the log shows `PREPARE_EXIT=0` and the success line;
  - the Windows binding test matched its recorded file id, link count of 1 and readonly flag;
  - the pre-launch rehash and size check in `validate_files_before_launch`, confirmed above.

## 5. READINESS.json

Compared with the dict that `prepare_fresh_assets.py` writes, only these fields differ: `status` (now PREPARED_NOT_RUN), `blockers` (now []), `runtime_integrated`, `activation_requirements`, `internal_timestamps_are_permission_expiry`, `diagnostic_delta` and `provenance_delta`. This follows the 002 precedent. The key set is identical to 002.

These are unchanged: paths, port 43217, the ui/audio/input text, the 90/65/10 s budgets, `runtime_authorized=false` and `runtime_run=false`.

## 6. Windows records and runners

- **WINDOWS_TEST_RESULTS.txt.** Python 3.12.10 ran 95 tests, all "... ok", ending with "OK" and TEST_EXIT=0. The run included `test_inputs_private_attributes_and_config` and `test_controller_without_authority_never_launches`.
- **PREPARE_RUN_001.log.** It shows Python 3.12.10, the success line and PREPARE_EXIT=0. The prepare ran at 12:08, before the tests at 12:11–12:12.
- **`PREPARE_ASSETS_ONCE.cmd`.** It changes to the 003 folder and finds Python ≥3.11. It refuses if `instance` already exists, then runs `prepare_fresh_assets.py` once and logs the output.
- **`RUN_WINDOWS_TESTS_ONCE.cmd`.** It refuses if the log already exists, then runs the 11 listed test modules with `-B` and logs the output.
- Neither runner does anything else. The only test side effect is the empty `temp/` folder, already known as note N4 of the code review.
- `test_controller_without_authority_never_launches` stubs the file check, and `run_once` raises before any marker is written.

## 7. Candidate suite on Linux (scratch copy)

95 tests ran: 94 passed and 1 errored. The error is `test_inputs_private_attributes_and_config`, because Linux has no `st_file_attributes`. `test_controller_without_authority_never_launches` now passes on Linux too, because PREPARED_ASSETS and READINESS exist.

## 8. No reuse of 002, and the run command

- **Paths.** Every READINESS path and every PREPARED_ASSETS destination lies under `work\isolated_en_trial_003\instance\`. The asset sources are the original source files, not 002 instance copies. The only 002 pins are read-only history files: 002 `OUTCOME.json` and `PACKAGE_FREEZE.json`.
- **Markers and lease.** `activate.unused()` checks only the 003 root and instance. The owner lease requires `trial_id == isolated_en_trial_003` and a matching `message_id`.
- **Old approvals.** `check_scope` rejects `Sentinel_cb39…` (consumed entry) and `Sentinel_42fd…`, the approval both EN001 and EN002 used. It also requires the 003 trial, this freeze sha, the exact 8-item 003 SCOPE and 90 s.
- **Run command.** `run_authorized_once.py` accepts only `--run-once CURRENT_AUTH_SHA256 REVIEW_PATH REVIEW_SHA256`. It reads only `preparation_freeze_sha256` from the review. `activate.validate_preparation` requires `verdict == "PASS_EN_PREPARATION_BINDING"`. This REVIEW_BINDING.json carries both fields.

## Notes (no defects)

- `temp/` (empty) and the empty instance `games/` and `screenshots/` folders exist only on the PC and were not staged. `validate_preparation` enforces that `games/` and `screenshots/` are empty at run time.
- The code-review notes N1–N6 still apply unchanged.
- The Windows-only and ISO checks above remain the run-time gates.
- Known boundaries are unchanged: a visible window, focus changes or dialogs are possible, and device or system sounds may play despite volume 0.
