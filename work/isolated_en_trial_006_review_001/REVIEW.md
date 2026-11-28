# Isolated EN trial 006 code review 001

**Verdict: FAIL** for CODE_FREEZE `142bfc10dadffc5e814aabdff21a8f4e89a5ea1777c380a5769b753db2e031bb`. The review found one defect (D1). The fix is one line, and the code must be frozen again afterwards. Everything else checked passes, apart from the notes below.

This is an offline review only. No xemu, socket, process or package runner was executed. Tests ran only on scratch copies. The reviewed tree was verified unchanged against `review006_tree_before.sha` (346 files).

## Defect

**D1 — `probe.py:443` / `probe.py:466`.** `dictionary_done=False` is bound inside `try`, after the setup steps. With `frame_trace=True`, which is how the 006 owner always constructs the probe, any failure at lines 423–442 causes the same problem. Those lines cover the deadline, annex/layout, `qqemu.PhyMemMode`, `qqemu.sstep`, the entry PC, the initial code checks and the `Z1,1947bf,1` insert.

When such a failure happens, the `except` clause reads the unbound local. `UnboundLocalError` escapes `run()` after `finally`, so no result dict is returned. The owner keeps only `record['error']`; traps, ledger, events and last control are lost.

Example: a NACKed or uncertain TXD insert leaves `traps[0x1947BF]='insert_uncertain'`, and that state is never reported. This is a regression from 005. Operationally the run still fails closed (the channel is closed and the owned process is terminated), but it breaks the rule that no trap state may go unreported.

**Fix:** move `dictionary_done=False` before `try`. Verified on a scratch copy: review tests 12/12 and phase tests 83/83 pass. No candidate test covers this path.

## Verified

1. **CODE_FREEZE and diff.**
   - The CODE_FREEZE hashes match all 28 files, and the file set matches the directory exactly.
   - 13 code and test files are byte-identical to 005.
   - After CRLF normalisation, `INTEGRATION_DIFF.patch` applies cleanly and reproduces all 10 changed files exactly. The new `test_frame_trace.py` is listed as "Only in".
   - Nothing else changed. README, pins and `CODE_*` are excluded from the patch by its `-x` flags.
2. **XBE, re-verified with an independent capstone script.**
   - Site bytes: `0x1A163E e88d060000`, `0x1A1643 f6460c06`, `0x1833FD e81e70ebff`, `0x1F28D5 e8f6830c00`.
   - Call targets: `0x1A1CD0`, `0x3A420`, `0x2BACD0`.
   - `mov eax,esi` comes just before the frame call. Render saves and restores ESI and ends with a plain `ret`.
   - `0x1A1643` is not the target of any branch.
   - Drain arguments: `push idx; push [0x38DA10]`. Jump-table entries 9/10/11 dispatch indexes 0/1/2.
   - The drain reads buffer `[Q+4+4i]` and count `[Q+0x10+4i]` (index 1: `[Q+8]` / `[Q+0x14]`) and returns with `ret 8`.
   - Teardown: `mov eax,[edi]; push eax; call`.
   - Path to the drain: `0x1A1D46` (taken only when `[obj+0xC]&0x66`) → `0x15EA80`. That function has no `ret`, so every path reaches `jmp 0x183310` at `0x15ECE0`. These are the only references, and no absolute pointers to either function exist.
3. **probe.py phase C.**
   - Trap ownership checks, successor/ESP/register checks and the pushed-return check are correct.
   - Zero-progress handling works at CALL sites (review test).
   - Teardown truncation (`reinsert=False`) leaves the trap state consistent: `traps` shows absent, no extra `z1` is sent, and final removal skips it.
   - Final trap removal and the final code checks run.
   - Status semantics are correct: the dictionary result is kept, with `phase_c_error`.
   - A deadline expiry during phase C fails closed and records `last_control`.
   - No write commands are sent, and no command falls outside the whitelist.
   - `MAX_EVENTS=578` arithmetic is correct. The true worst case fits exactly: 578 events, 445,937 wire bytes (with the real `T05thread:01;` token), 10,256 memory bytes and 3,695 commands.
4. **Transport.**
   - 8 new `Z1`/`z1` entries; the `frame_calls`, `drain_hits` and `teardown_hits` attributes all exist.
   - Caps are 578 events / 32768 memory / 524288 inbound bytes.
   - The transport guard can never fire before the probe's own budget, and the 12000-command cursor cap is far above the worst case (3,695).
5. **owner_controller.** `frame_trace=True` is set. The `OBSERVED_STATUS` mapping and the cleanup downgrade are correct, and the trial ID is 006. Nothing else changed.
6. **activate / finalize / cmd / prepare.**
   - TRIAL is 006, and SCOPE has 10 items including the new phase C item.
   - The 1220KST, 1357KST and 1442KST approvals are rejected.
   - `finalize_readiness.py`, `PREPARE_AND_TEST_ONCE.cmd` (which now runs `test_frame_trace`) and `prepare_fresh_assets.py` changed only the folder and the delta text.
7. **input_pins.** 157 entries = the 154 from 005 + 005 `OUTCOME.json`, `OUTCOME.md` and `PACKAGE_FREEZE.json`. All resolve and match.

## Notes

- **N1:** `test_frame_trace.test_worst_case_budgets` is not really a worst case: it reaches only 51 drains and has no zero-progress steps. The review supplies the real worst case.
- **N2:** FRAME_RET stops without an open frame have no counter of their own; only the global event budget limits them. Statically at most one is expected.
- **N3:** When a frame has several index-1 drains, `frame_log` keeps only the last count. The per-drain events keep all of them.
- **N4:** The legacy result keys `frame_observed` and `release_observed` stay False even on frame-trace success.
- **N5:** The number of drains per frame is not statically bounded (24 scheduler entries). A frame with many drain items, or early frames without the `&0x66` flags, could exhaust the 72-drain or 24-frame budget. Either way the run fails closed.
- **N6:** The time from dictionary success to the first frame is unknown. About 53 s remain at that point. At 005 rates the worst-case command count needs about 27 s plus guest time.
- **N7:** `in_frame` and teardown observations are temporal only, not thread identity. Once teardown stops are truncated, `selected_native_releases` is only a lower bound.
- **N8:** The candidate suite misses two mutations: removing the `PHASE_C_FINAL_CODE` check and removing the `UNOWNED_STOP` check. Review tests kill both. `test_same_owned_channel_complete_sequence_and_cleanup` flakes under parallel load and passes when run serially.

## Tests

- **Candidate suite:** 131 run, 2 expected pre-preparation errors.
- **Review suite (`scripts/test_review_006.py`):** 12 tests. 3 subtests fail on the candidate because of D1; with the D1 fix all 12 pass.
- **Mutations:** 28 tried (`scripts/mutation_driver.py`, `MUTATION_RESULTS.json`). The candidate suite kills 26; both survivors were confirmed by serial reruns, and the review tests kill them.
