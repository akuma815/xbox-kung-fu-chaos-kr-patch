# Independent code review: isolated_en_trial_003

**Verdict: PASS_WITH_NOTES.** No defects found.

This is a code review only. It is not a PASS_EN_PREPARATION_BINDING and it does not authorize any runtime action. I reviewed CODE_FREEZE.json with SHA-256 `9e96770b622092ce6aad4e5073096e80810b1431a5aa541607bbe6f5072bb6ad`. I did not modify anything in `isolated_en_trial_002/` or `isolated_en_trial_003/`. Running the candidate suite created `isolated_en_trial_003/temp/`, and I removed it afterwards. I did not run xemu, open a socket, start a process other than `python -m unittest`, or call Win32. I did not execute `activate.py`, `run_authorized_once.py`, `prepare_fresh_assets.py` or `verify_package.py` as scripts.

## Claims checked

1. **Changed files match README; the patch is exact.**
   - These files differ from 002: activate.py, owner_controller.py, windows_owned_transport.py, prepare_fresh_assets.py, probe.py, test_binding.py, test_owner_orchestration.py, input_pins.json and README.md.
   - These files are new: test_zero_progress.py, test_chain_zero_progress.py, CODE_FREEZE.json, CODE_TEST_RESULTS.txt and INTEGRATION_DIFF.patch.
   - Every other shipped file is byte-identical to 002: discovery_adapter, entry_probe, run_authorized_once, verify_package and the 7 old tests. The 002-only files are run outputs and are absent from 003.
   - I applied `INTEGRATION_DIFF.patch` with `patch -p0` to a scratch copy of 002. All 13 hunks applied cleanly. The 7 resulting files are byte-identical to the 003 files.
   - `probe.py` is byte-identical to `en_zero_progress_probe_001/probe.py` (`01d379c6…77be92`).
2. **activate.py.**
   - `TRIAL='isolated_en_trial_003'`.
   - `SCOPE` equals 002's SCOPE with `zero_progress_restep_same_s_only_full_344_byte_identical_max3_per_site_max8_per_run` inserted at index 4. The other 7 entries keep their order.
   - Both consumed Sentinel IDs are still rejected. Only the rejection message text changed.
   - check_scope rejects:
     - trial 002, trial 001 and a missing trial
     - a scope without the new item, the 002 scope, the item moved to the end, and the item duplicated
     - the 002 freeze SHA
     - launch_total_seconds values of 89, 91, 120, 90.5 and None
   - The line diff against 002 is exactly 3 lines: TRIAL, SCOPE and the message text. Authorization, marker and consumption logic is unchanged.
3. **owner_controller.py.** Only the lease trial ID changed (line 110).
   - A lease marker with trial 002, a wrong message_id, or an existing CONSUMED.json is rejected before CONTROLLER_ENTERED.json is created.
   - A 003 marker passes the lease gate. It then stops on the missing PACKAGE_FREEZE.json. Popen is never reached.
4. **windows_owned_transport.py.** Only line 425 changed (`>130` to `>138`).
   - **Is 138 correct?** probe.py appends an event only after `need(len(events)<MAX_EVENTS)` with `MAX_EVENTS=138`, so the probe never holds more than 138 events. The transport check rejects only when there are more than 138, so it is exactly the probe's maximum.
   - **Worst case:** 64 `c` stops + 64 `s` stops + 8 tolerated re-steps + 1 final (dictionary or 65th `c`) = **137**. The terminal 9th zero-progress event gives at most 2k+8 ≤ 136. One slot of headroom remains.
   - **My scenario at the maximum:** 63 other-group hits plus the selected font, with all 8 zero-progress results, run through the real `_OwnedChannel` with fragmented sends. It succeeds with:

     | Budget | Used | Limit |
     |---|---|---|
     | events | 137 | 138 |
     | `_en_cursor` (commands) | 951 | 12000 |
     | inbound bytes | 107353 | 262144 |
     | memory bytes | 2871 | 16384 |

   - **Re-step budget cost:** each re-step adds 2 commands, about 720 inbound bytes and no reads.
   - **Repeated `s` admission:** `request()` appends the command and sets `control_uncertain` before sending, so `len(commands)==_en_cursor+1` holds and the control state matches.
   - **Replays are refused:** a second `s` frame without a new probe command is rejected ("Only next command"). A control-state mismatch is still rejected in both directions.
   - **Other limits unchanged:** hits 64 is admitted and 65 rejected; `_en_cursor` 11999 is admitted and 12000 rejected.
   - **Uncertain re-step is terminal.** I tested a send fault, nack, missing ack, missing reply, bad checksum, T02, a vCPU change and S05, each with and without fragmentation. Every case is terminal with exactly 2 `s` commands. The channel is closed (broker state `closed`), the owned-process cleanup is observed, any later send is refused, and `run()` cannot be replayed.
5. **prepare_fresh_assets.py.** Only the target folder changed.
   - The `assets` AST is identical to 002: the same 6 sources and SHA-256 values.
   - The path literals are exactly: the pinned xemu/BIOS/MCPX, ISO017, the dashboard-free HDD base, the disposable EEPROM base, the config template and the new target.
   - It does not reference any used or user HDD, EEPROM or config, or any 002 path.
6. **input_pins.json.** It has 134 entries.
   - The 117 from 002 are unchanged: same keys, same hashes, same order.
   - 17 are new.
   - I recomputed all 134 against the tree: none missing, none mismatched.
7. **CODE_FREEZE.json.** All 24 listed hashes match. The only unlisted file is CODE_FREEZE.json itself.
8. **Tests.**
   - **Candidate suite in place:** 95 ran, 93 passed, and 2 errored because PREPARED_ASSETS.json and READINESS.json are missing:
     - test_inputs_private_attributes_and_config
     - test_controller_without_authority_never_launches
   - **Scratch copy of 002 with its consumed asset records moved aside:** 76 ran, 74 passed, and the same 2 tests errored with the same FileNotFoundError.
   - **Scratch copy of 002 as-is:** only the first test errors, with `st_file_attributes` missing on Linux.
   - Both tests must pass on Windows after asset preparation.
9. **Reviewer tests.**
   - **`review_inner_tests.py`: 17 tests, all pass.** They cover (a) through (c) and the claims about activation, lease, budgets and preparation.
   - **`test_review_003.py`: 6 tests, all pass.** This harness checks integrity and runs the full candidate and reviewer suites in a temporary mirror of `work/`: 112 ran, with only the 2 environment errors. It also runs the mutants.
   - **All 8 mutants were killed.**

     | Mutant | Killed by |
     |---|---|
     | guard 130 | 5 tests, including the 138/139 boundary, the max-success path and the candidate parity/worst-case tests |
     | guard 139 | the boundary test and the parity test |
     | SCOPE without the item | test_future_scope_bound, test_check_scope, test_trial_and_scope |
     | owner lease 002 | test_owner_lease and the candidate orchestration tests |
     | guard 137 (extra) | killed |
     | TRIAL 002 (extra) | killed |
     | probe MAX_EVENTS 130 (extra) | killed |
     | consumed 42fd ID dropped (extra) | killed |

10. **Stale reuse and budgets.**
    - **No stale 002 state can be reused.** The 002 run's approval was `Sentinel_42fd…`, the same ID as EN001 according to 002's OUTCOME ticket. It is rejected.
    - **A 002 review or freeze cannot bind 003.** `validate_preparation` and `run_authorized_once` check the review's freeze SHA against 003's own PACKAGE_FREEZE.json, then check activate.py and owner_controller.py against that freeze. The 002 freeze (`b6866a…`) names the 002 code bytes, and those differ in 003.
    - **Markers and instances are per folder.** Markers and CONSUMED records are checked in the 003 ROOT and in its instance folder, and the lease requires `trial_id` 003. `prepare_fresh_assets` uses an exclusive `mkdir` for the 003 instance. 002's OUTCOME and freeze appear only as read-only pins.
    - **Budgets are unchanged.** I compared the literals in owner, probe, activate and transport against 002: 90 s launch, 15 s startup, 10 s cleanup reserve, 65 s observation, 80 s cutoff, and a 65 s cap on control receives.

## Notes (none blocking)

- **N1 (low): the patch does not cover every changed file.** The README says "The full diff is in INTEGRATION_DIFF.patch", but the patch covers only the 7 code and test files. The README.md and input_pins.json changes and the 2 new test files are not in it. Those changes were verified separately (claims 1 and 6).
- **N2 (low): the guard is a duplicated literal.** The transport guard `138` repeats `probe.MAX_EVENTS` instead of deriving from it. Parity is enforced only by tests: the candidate's source-string test and my boundary test. Values of 137 or more behave the same in practice, because the reachable maximum is 137.
- **N3 (info): outcome readers must count the new event kind.** Readers of OUTCOME must count `kind: zero_progress_step` as well as `stop` (same as F2 of the earlier zero-progress review). owner_controller does not inspect event kinds, so no code change is needed.
- **N4 (info): a test leaves a `temp/` folder.** Each run of `test_owner_orchestration` creates `<package>/temp/`; this behavior is inherited from 002. It is not in CODE_FREEZE, and the activation checks look only for unexpected files in `instance/`. Delete it before writing PACKAGE_FREEZE.json, or exclude it explicitly.
- **N5 (info): re-steps have no separate time budget.** A re-step can use whatever remains of the 65 s observation window (same as F6 of the earlier review). The deadline is checked before every command.
- **N6 (info): some package files are writable.** README.md, CODE_TEST_RESULTS.txt, INTEGRATION_DIFF.patch, CODE_FREEZE.json and the 2 new test files are writable (`rw-r--r--`), while the 002-derived code is read-only. This is cosmetic, and the hashes are pinned in CODE_FREEZE.

## Remaining before any run (unchanged)

1. Asset preparation on Windows.
2. PACKAGE_FREEZE.json covering these exact code bytes.
3. An independent PASS_EN_PREPARATION_BINDING review.
4. The 2 environment-dependent tests passing on Windows.
5. Fresh user approval of the exact scope, including the new item, the 90-second budget and the possibility of a visible window.
