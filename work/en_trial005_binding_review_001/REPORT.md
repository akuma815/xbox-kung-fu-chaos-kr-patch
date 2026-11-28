# Trial 005 preparation binding review

2026-11-11 · Independent review. The reviewer did not write the package and did not change it. The reviewer could not write `.md` files, so the parent session saved this text. It is a condensed copy of the reviewer's full report; the machine-readable result is `REVIEW_BINDING.json`.

## Verdict

**PASS_EN_PREPARATION_BINDING** for exact `PACKAGE_FREEZE.json` sha256 `df5b55e63df4980740e549998cb681e1f0910c5a9f08e868e825b35aaa469120`.

The package is **PREPARED_NOT_RUN / NOT_AUTHORIZED**. This binding grants no execution permission. A run still needs fresh current user permission for the exact 005 scope.

Everything was checked offline: no xemu, socket, process or Win32 call; `activate()`, `run_once()` and the runners were not called or spawned. All 324 tree files were unchanged before and after the review (`tree_before.sha`).

## Checks

1. **Package freeze.** 32 of 32 files match. The root file set equals the freeze list, `instance/` is the only subfolder, and there are no authorization, attempt, consumed, outcome or runtime files.
2. **Code.** `CODE_FREEZE.json` is `a61edd2e…1e97` (reviewed PASS_WITH_NOTES in `isolated_en_trial_005_review_001`), and all 25 of its entries equal the package hashes. The 7 extra files are preparation records and runners only. `finalize_readiness.py` reproduces the frozen READINESS byte for byte and refuses a second run or a foreign root. `PREPARE_AND_TEST_ONCE.cmd` does only what it claims.
3. **Offline gates.** `harness_005.py` passed 105 of 105 checks:
   - All 154 input pins match, and no instance file is pinned. `dry_run` reports no blockers.
   - The review gate rejects a FAIL verdict, PASS_WITH_NOTES, a wrong review sha, and the 003, 004 and code-freeze shas.
   - `check_scope` rejects the Sentinel, 003 and 004 approvals, a wrong trial or freeze, a truncated, reordered or `max8` scope, a 91 s budget and a transcript mismatch. It accepts only the exact 9-item 005 scope.
   - The pre-launch file check really rehashes the ISO and rejects the negative cases.
4. **Prepared inputs.** All 6 staged files match PREPARED_ASSETS and come from the original sources. The 7 file IDs are new and each has one hard link. The QCOW2 header is valid with 0 snapshots. `xemu.toml` (`3b042d5e…f50f`) is byte-equal to 004's and 003's after the folder-name swap. The ISO was not staged; its identity rests on the prepare-time hash assertions and the pre-launch rehash.
5. **READINESS.** PREPARED_NOT_RUN, no blockers, not authorized, not run, port 43217, budgets 90/65/10 s. The key set equals 003's and 004's.
6. **Windows log.** Prepare exit 0, READINESS finalized before the tests, then 110 of 110 tests OK with TEST_EXIT=0.
7. **Linux suite.** 109 of 110 passed. The one error is the Windows-only `st_file_attributes` test.
8. **Run command.** `run_authorized_once.py` is unchanged and accepts only `--run-once CURRENT_AUTH_SHA256 REVIEW_PATH REVIEW_SHA256`.

## Notes (no defects)

- **N1.** The README still states CODE_PREPARED_ASSETS_PENDING, as in 003 and 004.
- **N2.** `finalize_readiness.py` is not in CODE_FREEZE, so the reviewer verified it independently.
- **N3.** The `prepare_config.py` template is not pinned, as in 004. The output is fully verified.
- **N4.** The pinned 004 OUTCOME.md and PACKAGE_FREEZE.json are writable. Any edit makes the run fail closed.
- **N5.** The 65 s deadline is unproven at about twice 004's event count. The run fails closed if it is exceeded.
- **N6.** The log's date line is garbled by the CP949 locale. This is cosmetic.
- **N7.** The empty `temp/`, `games/` and `screenshots/` folders were not staged. The Windows checks run at launch time.
- **N8.** A visible window, focus changes or sounds remain possible.
