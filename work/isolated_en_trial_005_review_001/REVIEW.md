# isolated_en_trial_005: independent code review 001

**Verdict: PASS_WITH_NOTES.** This is a code review only. It is not runtime authorization. It does not cover asset preparation, READINESS, the Windows tests or the binding review.

Reviewed: `isolated_en_trial_005/CODE_FREEZE.json`, sha256 `a61edd2e12ad7dc1b958cc1bab88a16bcc169243cf24b06aa1b79fef298a1e97`. All 25 file hashes in it match.

No defects were found. The notes below need no code change.

## 1. Scope of change

- Only these files differ from 004: `activate.py`, `owner_controller.py`, `prepare_fresh_assets.py`, `probe.py`, `windows_owned_transport.py`, 4 test files, `input_pins.json` and the docs. The other 12 code and test files are byte-identical.
- `INTEGRATION_DIFF.patch` applied to a copy of 004 reproduces all 21 `.py` files exactly.
- The patch does **not** cover `input_pins.json` (note N1). That file was checked separately (§5).

## 2. probe.py

- `MAX_ZERO_PROGRESS_PER_RUN` is now 48, so `MAX_EVENTS` = 160 + 64 + 48 + 2 = **274**. `MAX_ZERO_PROGRESS_PER_SITE` is still 3. No other constant changed.
- **`elapsed_s` (line 131) = `round(self.last - self.run_started, 3)`.**
  - `run_started` is set at line 319, in the same statement as `started = self.now()`. That is before `self.deadline` is set (line 322) and before any `request()`.
  - Every `request()` calls `remaining()`, which needs `self.deadline`. So no control event can be appended unless `run()` has already set `run_started`.
  - A `request(b'c', True)` outside `run()` raises AttributeError before anything is sent (tested).
  - The transport admits EN commands only for a probe that `arm_en` bound while `used` was False, and `_admit_en` requires `used` to be True. So the only driver is `run()`.
  - `self.last` is always the finite, non-reversed value from `now()` that was taken while the reply was received, so it is ≥ `run_started`. The field cannot raise.
  - It adds no clock call, command or read. Over 12 scenarios, the differential test against the 004 probe gave identical command streams, reads, wire/memory bytes, status, error, ledger, events (except `elapsed_s`) and clock-call counts.
  - The value is a float with `time.monotonic`. If the injected clock returns an int it is an int (note N2).
- **Behaviour.** Up to 8 zero-progress results, 005 and 004 behave identically. With 10, 004 stops on RUN_LIMIT and 005 issues the same commands up to that point and then continues. At the boundary, 47 and 48 pass; 49 stops with ZERO_PROGRESS_RUN_LIMIT and nothing is re-sent. The site limit still stops on the 4th consecutive result, even after 10 tolerated singles.

## 3. Is 48 justified and safe?

- **Evidence.**
  - 004: 9 of 48 step attempts (about 19%) were zero-progress. Every one had a byte-identical 344-byte register file and a consecutive count of 1, and each of the first 8 was followed by a verified step on the first re-send.
  - The full path needs up to 31 + 80 = 111 re-arm steps. At about 20%, roughly 22 are expected. A limit of 48 leaves about a 2× margin, and 8 was clearly too low.
- **A genuine stall is still caught.** A stall is a repeated identical result at one site, and the per-site consecutive limit of 3 is unchanged (mutation 3→4 is killed).
- **No adverse state can be accepted.**
  - A zero-progress result is accepted only at the same PC with a byte-identical full register file. It only re-sends the same `s` with the trap removed; `c` is never sent.
  - Every accepted step still has to pass the PC+size, ESP-delta and preserved-register checks.
  - Raising the run limit allows more harmless re-sends. It does not widen what is accepted.
  - Residual: an intermittent (non-consecutive) pathology is now tolerated up to 48 times before it stops the run. Each step is still verified, so this can cost time but cannot corrupt the observation.
- **Wire budget.** I used the candidate fakes with the real reads and register-packet sizes. The model reproduces 004 closely: 91 events and 73,958 B, against 89 events and 72,076 B in the real run.

  | Scenario | Events | Inbound bytes |
  |---|---|---|
  | Expected path, 0 / 15 / 48 zero-progress | 160 / 175 / 208 | 132 KB / 143 KB / 166 KB |
  | Worst reachable: 32 TXD, 80 reader, 48 zero-progress | 272 | 215,845 B (82% of 262,144) |

  - At most 272 events are reachable: 32 + 31 + 80 + 80 + 1 + 48. That is below `MAX_EVENTS` = 274, so the event budget never binds first.
  - If the guest behaved unexpectedly, overflow fails closed. Both the probe (`INBOUND_WIRE_BUDGET`/`WIRE_BUDGET`) and the transport (`EN actual inbound byte budget`) raise. The probe then becomes terminal, closes the channel and leaves cleanup to the owner.
- **Time (N5).** The 65 s observation deadline has not been exercised at about 2× the 004 event count. 004 took 21.7 s from launch to cleanup, but its EN-phase share was not recorded. If the deadline is hit, the run fails closed with OBSERVATION_DEADLINE. The new `elapsed_s` field will measure this.

## 4. Transport

- Exactly one line differs from 004 (line 426): `>234` became `>274`. That equals `probe.MAX_EVENTS`.
- Tested on `_OwnedChannel._admit_en` with a stub: 274 events are admitted and 275 are rejected.
- The guard is a backstop, because the probe's own EVENT_BUDGET binds first (N6).
- Mutations that leave it at 234 or set it to 275 are killed by both suites.

## 5. activate / owner / prepare / pins

- `TRIAL` is now `isolated_en_trial_005`.
- In SCOPE, only the zero-progress token changed (`max8_per_run` → `max48_per_run`).
- The new rejected ID `claude_session_011A1V5tQWnkU1ycS8NGYz79_user_reply_20261111T1357KST` equals `ticket.message_id` in 004 OUTCOME.json.
- The owner lease marker now requires `isolated_en_trial_005`. `prepare_fresh_assets.py` targets `work/isolated_en_trial_005` only. No other 004 references remain in the code.
- `input_pins.json` has 154 pins: the 151 from 004, unchanged and in the same order, plus 004 OUTCOME.json (`43a02927…1add`), OUTCOME.md (`0d5c00a1…cc8d`) and PACKAGE_FREEZE.json (`e6f1ddc6…e10a`). All 154 resolve under `tree/` and match.

## 6. Tests

- **Candidate suite:** 108/110 pass. The 2 errors are the known environment errors, caused by missing PREPARED_ASSETS.json and READINESS.json.
- **Review suite** (`test_review_005.py`): 14/14 pass.
- **Mutations:** 11 tried. All are killed by the review suite, and 8 of them by the candidate suite. The 3 the candidate suite misses are all `elapsed_s` implementation mutations (N3). Details are in `RESULTS.txt`.

## Notes

- **N1.** `INTEGRATION_DIFF.patch` does not include `input_pins.json`, although the README implies the patch holds the diff. The pins were verified independently. Suggest a sentence in the README.
- **N2.** `elapsed_s` is an int if the injected clock returns ints. The production clock (`time.monotonic`) gives a float. This is informational only.
- **N3.** The candidate's `elapsed_s` test only checks that values are present and monotonic. It does not catch a wall-clock source or an extra clock call. Consider adopting the review's differential and clock-count test.
- **N4.** Two of the new pins point at writable files: 004 `OUTCOME.md` and `PACKAGE_FREEZE.json` are `-rw-r--r--`. Any later edit to them makes the 005 `revalidate()` fail closed during the run. Make them read-only, or do not touch them before the run.
- **N5.** The 65 s observation deadline is not proven at the higher event count. It fails closed.
- **N6.** The transport event guard can never trigger in normal flow, because the probe's EVENT_BUDGET binds first.

The procedure in the README must still be followed before any run: preparation, READINESS, the Windows tests, the freeze, the binding review and fresh user permission.
