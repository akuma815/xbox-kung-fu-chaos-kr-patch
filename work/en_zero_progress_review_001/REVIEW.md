# Independent review: en_zero_progress_probe_001

Date: 2026-11-11. Reviewer did not write the change. File-only and offline. No xemu, socket or process was started. Input directories were not modified (`ls` metadata hashed before and after; no `__pycache__` written).

**Verdict: PASS_WITH_NOTES.** I found no logic defect in the candidate. The notes below are integration and documentation items. This review does not authorize any runtime execution.

## Reviewed bytes
| File | SHA-256 |
|---|---|
| candidate `en_zero_progress_probe_001/probe.py` | `01d379c625fe2f053045339bd9aa651a9d5e5b236861dabfb90d2ff11377be92` |
| baseline `base002/probe.py` | `d949be25cab3a38403b57574bec0c84d37d4bf1310518fefc30667cdec7d554b` |
| annex `isolated_xemu_launch_003/i386-32bit.xml` | `79cc5899…7e9a` (matches `ANNEX_SHA`) |

- I regenerated `probe.diff` from the two files and it matches. Both files use CRLF line endings.
- The `test_probe.py` and `test_diagnostics.py` copies in the candidate directory are byte-identical to the baseline copies.

## Contract check (code reading plus my own tests)
1. **Full packet kept in memory and never logged.**
   - `regs()` stores `last_register_packet` only after the 688-hex check passes.
   - `run()` captures it right after the `c` stop. `reader()` issues no `g`, so nothing can overwrite it before `rearm`.
   - `rearm` asserts `bytes` of length 344.
   - Results carry only the boolean field. My test uses non-zero filler in all 50 registers and searches the JSON and `repr` for every 8-byte window. Nothing leaked, on the success path or the error path.
2. **ZERO_PROGRESS rule.**
   - The rule is `after.eip==pc and packet==stop_packet`. The EIP term is implied by packet identity but harmless.
   - A re-step sends only `s`, with the trap still removed. There is no `c`, and `Z1` is not reinserted until every baseline check passes.
   - The rearm command slice is exactly `m1f5592,3, z1, (s,g)×(k+1), Z1`.
3. **Limits.**
   - Per site: 3 consecutive pass and the 4th gives `ZERO_PROGRESS_SITE_LIMIT`. The counter resets on each rearm.
   - Per run: 8 pass and the 9th gives `ZERO_PROGRESS_RUN_LIMIT`. Tested both with 3+3+3 and with 9 sites at 1 each.
   - When a limit stops the run, the last command is `g`, the READER trap is `absent` and the ledger ends with remove/OK. This is the same state baseline leaves after `STEP_WRONG_PC`.
4. **Other outcomes stay terminal.** Each of these was tested after 0, 1 and 3 prior zero-progress steps:
   - Same EIP with one byte changed in eflags, xmm7, fs, fop, cr2, mxcsr, st7 or ecx: `STEP_WRONG_PC`.
   - Handler entry: terminal.
   - ESP-only change: `STEP_WRONG_PC`.
   - Re-step reply `T02`, `W00`, `S05`, `thread:02` or `p1.01`: `UNEXPECTED_STOP` or `VCPU_CHANGED`, with no `g` sent afterwards.
   - Re-step send, timeout, noack, nack or checksum fault: no retry, and the last command is `s`.
   - Invalid re-step `g` (343 or 345 bytes, non-hex, empty, or `E01`): `REGISTER_PACKET`. No `selected_registers` and no new field are recorded, so no stale value is accepted.
   - Deadlines: the 65 s observation deadline and the launch−10 s deadline are both enforced before each re-step. 41 s with launch=50 stops the run; 39 s continues.
   - I also tested a stale-packet attack: hit 1's post-step packet set equal to hit 0's stop packet, at the same EIP. It is terminal, which shows `stop_packet` is taken per hit.
5. **No new commands, reads or logic changes.**
   - There are no new command types and the read list is identical. The selection, dictionary and semantic code, the whitelist and the wire and memory budgets are unchanged.
   - `MAX_EVENTS` = 130+8 = 138 is sufficient. The worst case is 64 hits × 2 + 8 zero-progress + 1 final `c` stop = 137, so `EVENT_BUDGET` still cannot be reached before `READER_HIT_BUDGET`.
   - At the maximum scenario (64 hits, 8 zero-progress steps): wire 113,790 / 262,144 bytes; memory 5,076 / 16,384 bytes (same as baseline). Per-event reads are unchanged, because re-steps read nothing.
6. **Identical to baseline when no zero-progress occurs.** I ran a differential over 151 scenarios with my own fake, plus 13 cases using the frozen baseline Fake. The scenarios covered:
   - name lists from 1 to 65 hits, including duplicates;
   - fragmented sends;
   - 11 wrong-step modes;
   - 5 fault modes on 9 command kinds, at the first and second occurrence;
   - reply and memory overrides;
   - deadline expiry partway through the run with a ticking clock;
   - launch 9 and 91;
   - uppercase hex.

   In every scenario the command sequences and channel violations are identical, and the results are identical once the new field is removed. The new field appears only on step stop events and is always `False`.

## Findings
| ID | Severity | Finding |
|---|---|---|
| F1 | info | No logic defect, off-by-one, stale-packet path, trap-left-installed path or silent acceptance found. Ten in-memory mutants (each limit off by one or loosened, EIP-only compare, partial-packet compare, stale first stop packet, reinsert before re-step, MAX_EVENTS 137, packet logged) are all killed by my tests. |
| F2 | low (integration) | Zero-progress events change `kind` from `stop` to `zero_progress_step` and add `zero_progress_consecutive` and `zero_progress_total`. The terminal 4th or 9th event also uses this kind. Any owner, outcome or summary tooling that counts `kind=='stop'` or expects baseline event shapes must be updated before integration. |
| F3 | low | `MAX_EVENTS` headroom is exactly one slot over the worst case. That is correct but tight. The formula is tied to `MAX_ZERO_PROGRESS_PER_RUN`, but not to `MAX_HITS`. |
| F4 | low | If the 4th consecutive zero-progress at a site is also the 9th in the run, only `ZERO_PROGRESS_SITE_LIMIT` is reported. This is harmless; both outcomes are terminal. |
| F5 | info | A byte-identical `g` packet does not cover hidden state such as segment caches, pending interrupts, TSC or the interrupt shadow. For `ADD ESP,12` (which always changes ESP and EIP), an identical packet still implies that the instruction did not retire. The rule fails safe: any difference is terminal. |
| F6 | info | There is no per-re-step time sub-budget. Each re-step can wait for the whole remaining observation window, as baseline `s` and `c` already do. |
| F7 | low (author tests) | The author's fake fills 337 of the 344 bytes with zeros. `test_register_packet_not_logged` only searches for `'00'*100`, which is weak, and only EFLAGS differences are exercised. My tests cover these gaps. |
| F8 | info | `REPORT.md` appeared in the candidate directory at 11:20:43, after the other files. It is outside the reviewed code. Its test counts (27 + 15 = 42) match my run. |

## Source citations (SOURCE_EVIDENCE.json vs xemu_src)
- All eight file SHA-256 values match.
- Correct as cited:
  - cpu-exec-common.c 49-50
  - translator.c 49-77 (the exit label is emitted at 101-103 as `TB_EXIT_REQUESTED`)
  - cpu-exec.c 330-332, 477-500, 503-510 (the condition is at 507), 774-788, 819, 852-855 and 966-1005
  - tcg-accel-ops.c 96-109
  - cpus.c 499-507
  - watchpoint.c 81 (the only raiser of `CPU_INTERRUPT_DEBUG` in the checkout)
  - gdbstub.c 75-77 and 1361
- **Range error:** `include/exec/cpu-interrupt.h` "61-67" should be **61-68**. `CPU_INTERRUPT_TGT_EXT_4` and the closing parenthesis are on line 68.
- **Clarification:** `cpu_handle_interrupt` clears `icount_decr.high` at 819, but it then returns early if `exit_request` is set (cpu-exec.c 898). The effective kick race window therefore starts after line 898, not at 819. The mechanism claim still holds.
- REPORT.md lists the mask as "HARD, POLL, SMI, NMI, MCE". That is the i386 mapping of `TGT_EXT_1..4` (target/i386/cpu.h 1423-1426); `TGT_EXT_0` is unused on i386. This is consistent with the JSON.
- The `TB_EXIT_*` numeric values are not in the partial checkout, so `TB_EXIT_REQUESTED > TB_EXIT_IDX1` was not verified locally.

## Test counts
- Baseline suites against the baseline probe: 27 tests, all passed.
- Candidate directory suites (the 27 baseline tests plus the author's 15) against the candidate probe: 42 tests, all passed.
- My suite (`test_review.py`): 20 tests, all passed. They include 151 differential subtests, 13 differential cases using the baseline Fake, and the 10-mutant sensitivity check.

Full output is in `RESULTS.txt`.

## Before integration into a future owner package
None of these block the candidate file itself:
1. Update any outcome or summary consumer for the new event kind and fields (F2).
2. Correct the cpu-interrupt.h citation to 61-68, and optionally note the 898 window refinement.
3. The owner package, launch, transport and pins still need their own review.

**This is not a runtime authorization.** It does not approve launching xemu, the game or any socket, and it does not change the consumed 002 package.
