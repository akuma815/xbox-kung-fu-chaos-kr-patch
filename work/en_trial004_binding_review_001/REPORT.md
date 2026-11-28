# Trial 004 preparation binding review

2026-11-11 · Independent review. The reviewer did not write the package and did not change it. The parent session saved this text from the reviewer's report because the reviewer could not write the file directly.

## Verdict

**PASS_EN_PREPARATION_BINDING** for exact `PACKAGE_FREEZE.json` sha256 `e6f1ddc6226f3e3dcde74b49a3ea2fadd5e8347b2d85c7ed426991fdb87fe10a`.

The package is **PREPARED_NOT_RUN / NOT_AUTHORIZED**. This binding grants no execution permission. A run still needs fresh current user permission for the exact 004 scope.

Everything was checked offline. No xemu, socket, process or Win32 call was made. `activate()` and `run_once()` were not called. Package scripts were not run as scripts. All checks used scratch copies outside the reviewed folders, and a before/after hash of all 277 tree files confirmed that the reviewed tree did not change.

## 1. Package freeze

- All 36 files listed in `PACKAGE_FREEZE.json` match their hashes.
- The package-root file set equals the freeze list exactly. `PACKAGE_FREEZE.json` itself is the only other file.
- The only subfolder is `instance/`. The empty `temp/` folder on the PC was not staged. `validate_preparation` does not enumerate extra root folders.
- The package and `instance/` contain none of these files: CURRENT_AUTHORIZATION, ATTEMPT_STARTED, CONTROLLER_ENTERED, CONSUMED, OUTCOME, or `runtime_*.json`.

## 2. Code unchanged since code review

All 25 `CODE_FREEZE.json` entries (`48eee723…3412`, reviewed PASS_WITH_NOTES in `isolated_en_trial_004_review_001`) equal the PACKAGE_FREEZE hashes.

The 11 files that appear only in PACKAGE_FREEZE are preparation records and runners:

- CODE_FREEZE, PREPARATION_FACTS, PREPARATION_REPORT, PREPARED_ASSETS and READINESS;
- PREPARE_RUN_001.log, WINDOWS_TEST_RESULTS and WINDOWS_TEST_RESULTS_002;
- the three `.cmd` runners.

Key hashes:

- `owner_controller.py`: `cdb6dad1…980f`. It differs from 003 only in the lease trial ID.
- `probe.py`: `66f0a281…5043`.
- `activate.py`: `f3b33a6b…2913`.

`run_authorized_once.py` and `verify_package.py` are byte-identical to 003.

## 3. Offline `validate_preparation` checks

The harness (sha256 `40b254ee…bd18`) passed 35 of 35 checks. It ran on a scratch copy of the tree, with `activate.py` and `owner_controller.py` each loaded from their exact bytes into a fresh module whose `ROOT` is the scratch copy.

**Freeze, pins and owner bytes**

- `unused()` passes, and it rejects every marker file in both the root and `instance/`.
- The freeze check passes for all 36 entries.
- All 151 `input_pins.json` entries resolve and match.
- The owner bytes equal the freeze hash.
- `dry_run()` reports `blockers == []`.

**Review gate.** It rejects a FAIL verdict, a wrong review sha, and a PASS review that names the 003 freeze sha.

**`check_scope`**

- It rejects `Sentinel_cb39…`, `Sentinel_42fd…` and the 003 approval `claude_session_…_20261111T1220KST`. The 003 approval ID equals the `message_id` in 003 `OUTCOME.json`.
- It rejects the wrong trial, the wrong freeze, a truncated scope and a 91 s budget.
- It accepts only the exact 9-item 004 SCOPE.

**`validate_files_before_launch`**, on a mapped copy with `st_file_attributes` stubbed:

- A sparse placeholder ISO of the correct size fails with "Prepared input changed". This shows the ISO really is rehashed.
- With only the ISO digest stubbed to the expected value, every other check passes. That covers the 6 real hashes and sizes, the QCOW2 gate, the config-path match and the absence of output files.
- A wrong-size ISO is rejected.
- Changing the ISO sha in PREPARED_ASSETS gives "Selected ISO017 launch binding missing".
- An existing `xemu.log`, a QCOW2 header with `nb_snapshots=1`, and a config path mismatch are each rejected.

These checks need Windows and are left to the real run: reparse/hardlink checks, `st_dev`/`st_ino`/readonly identity, the full ISO hash, the exact instance file set, and empty `games/` and `screenshots/` folders. `test_inputs_private_attributes_and_config` passed in both Windows runs.

## 4. Prepared inputs

| file | sha256 (matches PREPARED_ASSETS and prepare script) | size |
|---|---|---|
| xemu.exe | 7da53793…18b7 | 22,258,780 |
| bios.bin | 3d5fae18…362c | 1,048,576 |
| mcpx.bin | e99e3a77…0335 | 512 |
| hdd.qcow2 | 032f72e6…032d | 4,521,984 |
| eeprom.bin | 05afc9b0…4f62 | 256 |
| xemu.toml | db6a6de7…c155 | 1,476 |
| selected017.iso | not staged; expected 36322b61…42e4 | 3,486,926,848 |

- **Prepare script.** `prepare_fresh_assets.py` is byte-identical to the 003 script except that the folder reads 004. The sources and expected hashes are the same.
- **File identity.** All 7 destination file IDs are new. Every record has `hardlinks == 1`, and the readonly flags are as expected.
- **HDD header.** Magic is `QFI\xfb`, version 3. Backing offset and backing size are 0, encryption is 0, and `nb_snapshots` is 0.
- **xemu.toml.** Its paths equal the READINESS paths. Settings:
  - network, update check and shader cache are off;
  - `auto_bind` and `background_input_capture` are off;
  - `volume_limit` is 0.0;
  - all bindings are empty.
- **Comparison with 003.** Swapping 004 for 003 in the config reproduces the 003 `xemu.toml` byte for byte (`befc36cb…c967`).
- **ISO.** The reviewer did not hash the ISO. Its identity rests on three things:
  - the script's pre- and post-copy assertions, with `PREPARE_EXIT=0` in the log;
  - the Windows binding test, which passed in both runs;
  - the pre-launch rehash and size check.

## 5. READINESS.json

Compared with the dict that `prepare_fresh_assets.py` writes, only the finalization fields differ: status, blockers, `runtime_integrated`, `activation_requirements`, `internal_timestamps_are_permission_expiry`, `diagnostic_delta` and `provenance_delta`.

The key set is identical to 003's finalized READINESS.

These are unchanged: port 43217, the ui/audio/input text, the 90/65/10 s budgets, `runtime_authorized=false` and `runtime_run=false`.

## 6. Windows records and runners

- **PREPARE_RUN_001.log.** Python 3.12.10, the success line and exit 0.
- **WINDOWS_TEST_RESULTS.txt** (13:35:30–13:35:45). 108 tests passed and 1 failed: `test_controller_without_authority_never_launches`.
  - Its traceback shows `run_once` raising "Preparation blockers remain" with exactly the three pre-finalization blockers, in place of the expected "Current scoped authorization" error.
  - This confirms the PREPARATION_REPORT explanation.
  - The run never called `Popen`, so nothing launched.
- **WINDOWS_TEST_RESULTS_002.txt** (13:37:30–13:37:45). All 109 tests passed, with `TEST_EXIT=0`.
- **Runners.** The three `.cmd` runners do only what they claim.

## 7. Candidate suite on Linux (scratch copy)

109 tests ran: 108 passed and 1 errored. The error is `test_inputs_private_attributes_and_config`, because Linux has no `st_file_attributes`, as expected.

## 8. No reuse of 002/003, and the run command

- **Paths and sources.** All paths lie under the 004 instance. The asset sources are the original files.
- **History pins.** The only earlier-trial pins are read-only history files. No instance file is pinned.
- **Old approvals.** The two Sentinel approvals and the 003 approval are all rejected.
- **Run command.** `run_authorized_once.py` is unchanged and accepts only `--run-once CURRENT_AUTH_SHA256 REVIEW_PATH REVIEW_SHA256`. This REVIEW_BINDING.json carries both required fields.

## Notes (no defects)

- **N1.** PREPARATION_REPORT gives the first test run as 13:34 KST, but its log starts at 13:35:30. This is cosmetic.
- **N2.** The `provenance_delta` wording differs from 003's. It is a finalization-only field and is not consumed by code.
- **N3.** The frozen README still states CODE_PREPARED_ASSETS_PENDING, as 003's did. READINESS and PACKAGE_FREEZE are authoritative.
- **N4.** `temp/` and the empty `games/` and `screenshots/` folders were not staged. The run-time checks enforce that they are empty.
- **N5.** The code-review notes still apply, and the Windows-only and ISO checks remain the run-time gates.
- **N6.** Known boundaries are unchanged: a visible window, focus changes or dialogs are possible, and device or system sounds may play despite volume 0.
