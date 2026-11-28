# Independent code review: isolated_en_trial_004

2026-11-11 · **Verdict: PASS_WITH_NOTES** (code package only).

This is a **code review only. It is not runtime authorization.** No xemu, socket, process or Win32 call was made. `activate.py`, `run_authorized_once.py`, `prepare_fresh_assets.py` and `verify_package.py` were not executed as scripts. All tests ran offline with fakes, on scratch copies outside the reviewed folders. Nothing in `isolated_en_trial_004/`, `en_txd_phase_probe_001/` or any other reviewed folder was modified.

**Reviewed:** `CODE_FREEZE.json` sha256 `48eee723d93e60eaa0a9a8aef751add308c0e822dd46577ca05042bd58543412`. All 25 listed file hashes match, and the folder has no unlisted files. `probe.py` (`66f0a281…5043`) is byte-identical to `en_txd_phase_probe_001/probe.py`, and the 4 adapted test files are identical too. `INTEGRATION_DIFF.patch`, applied to a copy of 003, reproduces all 21 `.py` files of 004 byte-for-byte.

## 1. Source claims (own disassembly of the ISO017 XBE slice, sha256 `1cea620c…f4ce`, base 0x10000)

| Claim | Result |
|---|---|
| Dispatcher `0x1750F0`: `mov ebp,0x3824C0` at 0x175118; `add ebp,0x54` at 0x175245; loop while `edi < [0x382478]`; `ebx = [group+0x224] + idx*0x1C` (0x1751D0/0x1751DB); `call 0x1947A0` at 0x175205, return 0x17520A | Confirmed |
| `0x175205` is the only caller of `0x1947A0` (rel32 scan of all of .text) | Confirmed |
| `0x1947A0` before 0x1947BF: `sub esp,0x10; push esi; mov esi,eax; movsx eax,[ebx+0x14]; dec eax; cmp eax,6; push edi; ja; jmp [eax*4+0x194914]`. No write to EBX or EBP. | Confirmed |
| Jump table `0x194914`: type 4 → 0x1947BC. Types 3 and 7 → 0x1948BD; 1→0x194824, 2→0x194875, 5→0x1948CB, 6→0x1948FD. The only absolute reference to 0x1947BC is that table entry, and no direct jump or call targets 0x1947BC or 0x1947BF. | Confirmed |
| Bytes at 0x1947BC are `8b430c 8d4c2410`; reader site `83c40c`; dictionary site `8d542430` | Confirmed |
| Job create `0x1944F0` copies the formatted name to `0x382480 + count*0x54` (0x19455C/0x1945BB). The cursor is `0x3824C0 + i*0x54`, so the name is at EBP−0x40. The builder zeroes 0xFC0 dwords = 192 records, which matches the probe's `count<=192`. | Confirmed |
| `0x1F54B0` calls `[0x393730]` at 0x1F558C, returns at 0x1F5592, and loops once per chunk 0x15. It never writes EBX or EBP. The only call to it is at 0x1947E4. Stack offsets `[p+0x2C]=0x1947E9`, `[p+0x68]=0x17520A` and dictionary ESP `p+0x30` re-derived. | Confirmed |
| Builder `0x1487C0`: 8 character jobs from 0x35FD04/0x35FD24, then `"global"` with formats `%s_common.group`, `%s.level`, `%s_%s.group`, `%s_common.streams`, `%s_%s.streams` (0x34F924), then `front_end` | Confirmed. The language token comes from `[0x382240]` at runtime. |

**0x1947BF exactly once per type-4 descriptor.** Yes, for each dispatcher pass over a descriptor:

- `[ebx+0x10]` is cleared at 0x1751FE before the call.
- The job's descriptor cursor `[ebp+0xC]` is incremented after the call (0x175217).
- 0x1947BC is reached only through table index 3 (type 4).

The dispatcher interleaves jobs (`je 0x17523B` when data is not yet present), so the global order is not strictly job order. Trial 003's 2,2,2,0,1,… order shows this. Phase A filters by name, so the order does not matter.

**Can EAX at 0x1947BF differ from [descriptor+0xC]?** Not on the only control path, because `mov eax,[ebx+0xC]` immediately precedes it. The residual assumption is that the runtime descriptor's +0xC still equals the file record length (3,607,720) at that moment. It is overwritten only later, at 0x19480F. 003's reader check made the same assumption, and it fails closed (`EN_TXD_LENGTH`).

**Stepping `lea ecx,[esp+0x10]`.** This writes only ECX and changes no flags. EAX, EBX, EBP, ESI, EDI and ESP are unchanged, and EIP becomes +4 (0x1947C3). The probe checks EAX/EBX/EBP/ESI/EDI, ESP+0 and EIP+4, with zero-progress handled by full-packet identity. This is correct.

The reader's EBX and EBP equal the TXD-stop EBX and EBP. 003's OUTCOME confirms the reader's EBP is the job cursor: for example, 0x382568 is job 2.

## 2. Data claims

| Claim | Result |
|---|---|
| ISO017 `global_en.group` (sha256 `f4e1aaf9…ff15`): `global_en.txd` | hash 0x5EF60DA1, type 4, sector 2, length 3,607,720, 73 textures, `fe_font_simple` at index 68 (#69). It is the group's only type-4 descriptor (57 others are type 7). Confirmed. |
| `global_common.group` (`75c5c59b…`): `global_common.txd` | hash 0xE5020657, length 2,623,872, 200 textures. Only one TXD. Confirmed. |
| Original disc `global_en.txd` length | 1,772,712, which would be rejected with `EN_TXD_LENGTH`. Selection is ISO017-specific by design. |

## 3. Code review (`probe.py` diff vs 003, transport, activate, owner, prepare)

**Phase ordering and trap ownership: correct.**

- The initial reads check the reader, dictionary and TXD bytes (7 bytes at 0x1947BC). Only `Z1,1947bf` is inserted (probe.py:334-337).
- A rejected TXD runs through `rearm`: read 4 bytes, `z`, `s` (re-stepped on zero progress), verify, then `Z`.
- Selection is `z1,1947bf` then `Z1,1f5592` (probe.py:347). Removal comes before insertion, and continuing from 0x1947BF with no trap there is valid.
- An uncertain trap control is terminal and never retried (tested here; see the test-gap note).

**Stops in the wrong phase are terminal:**

| Case | Result |
|---|---|
| Reader stop before selection | UNOWNED_STOP, because the reader trap is absent (probe.py:340; tested) |
| TXD stop after selection | Unreachable because the trap is removed. `txd()` still rejects it with TXD_AFTER_SELECTION (probe.py:207); a direct unit test shows no read happens. |
| Reader stop with the wrong EBX or EBP | READER_OUTSIDE_SELECTED_TXD before any read (probe.py:226-227) |
| Dictionary stop | Only possible after font selection inserts the DICT trap. It then removes READER and DICT and checks 3 final code sites (TXD trap already absent; probe.py:307-310). |

**Budgets.**

- `txd_hits` and `hits` are counted separately. TXD stops never touch `hits`.
- MAX_EVENTS = 2·80 + 2·32 + 8 + 2 = 234. The worst case actually reached is 31·2 + 1 + 80·2 + 8 + 1 = 232, which was reproduced.
- The probe always fails before the transport would (`txd_hits` 33 or `hits` 81 raises before the next command).

**Reads.**

- At a non-EN TXD: count (4), name (16) and step instruction (4) only.
- At the EN TXD: plus the hash (4). Descriptor+0xC is never read in Phase A; EAX is used instead.
- All reads are 1–16 bytes and stay within the event and total memory budgets. No new command types are introduced; the only new ones are `Z1/z1,1947bf,1`.

**Transport (windows_owned_transport.py:415-416, 426).** It adds exactly `Z1,1947bf,1` and `z1,1947bf,1`. The guards are `events>234`, `hits>80` and `txd_hits>32`, matching the probe. Nothing else in the file changed.

**activate.py / owner / prepare.**

- `TRIAL` is 004.
- SCOPE inserts `once_per_txd_stop_0x1947BF_job_name_16_hash_4_max32_then_en_txd_reader_max80`.
- The trial 003 approval ID is rejected; it equals `ticket.message_id` in 003's OUTCOME.json.
- The owner lease requires `isolated_en_trial_004`.
- `prepare_fresh_assets.py` changes only the target folder; the source assets and hashes are unchanged.
- The other 9 files are byte-identical to 003.

**Notes (no defects found):**

- **N1 (LOW, test gap).** Three mutations survive the candidate's own suite and are caught only by this review's tests:
  - reader guard checking EBX only (M05b);
  - final TXD code check removed (M14);
  - TXD_AFTER_SELECTION check removed (M17).

  The candidate's `test_uncertain_controls_never_retried` also does not include `Z1/z1,1947bf,1`. Recommended: add these tests (`test_review.py` has templates).
- **N2 (INFO, efficiency).** In Phase B, every pre-font reader stop still reads the job count and the 16-byte name (probe.py:244-253). That is redundant after selection, because EBP is pinned to the verified EN cursor. It costs about 138 of 1,575 commands in the ISO017 shape. It is kept for 003 parity and is safe.
- **N3 (INFO, optional hardening).** Phase B could also require reader ESP = TXD-stop ESP − 0x50, which is derived statically. The existing `[p+0x68]` and `[p+0x2C]` return-address checks already bind the invocation.
- **N4 (INFO, wording).** The SCOPE token mentions `job_name_16_hash_4` but not the 4-byte job-count read or the 4-byte step-instruction read made at each TXD stop. Both are bounded and were present in 003.
- **N5 (INFO, runtime dependency).** Selection depends on the runtime language token producing `global_en.group`, and on descriptor+0xC equal to 3,607,720 at 0x1947BF. Either one failing gives a fail-closed UNRESOLVED result, not an unsafe one.

## 4. Tests

**Candidate suite (scratch copy):** 109 run, 107 pass, 2 errors. The errors are the expected environment ones: `test_inputs_private_attributes_and_config` (no PREPARED_ASSETS.json) and `test_controller_without_authority_never_launches` (no READINESS.json).

**Adapted tests (`*.diff`).** Meaningful assertions were not weakened:

- The hit-budget test went from 65 to 81 hits.
- The reader-level `other_group` cases moved to TXD-level rejection plus `other_texture`.
- `_other_groups()` now returns `{}`. This is consistent with Phase B, where reader stops come only from the EN TXD.

**Review suite** (`test_review.py`, using the independent program-model fake `guest_model.py`): 22 tests, all pass.

- **ISO017 shape.** 8 character TXDs (1–3 textures) + `global_common` (200) + EN (73, font #69), also with trial 003's interleaved order:
  - 166 events, 10 TXD stops, 73 reader stops;
  - no read of any non-EN wrapper;
  - reader trap first inserted immediately after `z1,1947bf`.
- **Minimal reads**, plus zero-progress on TXD and reader steps up to the run limit.
- **Phase-logic edge cases:** foreign reader after a missing font; a second EN TXD; exact name bytes; hash, length and count; TXD step register matrix; uncertain TXD trap controls; separate budget accounting at 32/80 exactly and one over.
- **Differential vs 003.** This is 003's `probe.py` with only MAX_HITS/MAX_EVENTS raised to 004's values, run against a guest containing only the EN TXD. Compared with 004 against the guest with 9 other TXDs first:
  - status, error, reader-phase events, commands, reads, selected record and wrapper reads are identical after the reader trap is inserted;
  - the one exception is 004's extra final `m1947bc,7`.

  This holds for 5 success shapes and 8 failure shapes: reader eax=0 before or at the font, eax=2, invocation changed, step EAX changed, zero progress, wrong raster width, wrong dictionary result, and a caller guard failing everywhere.
- **Full chain** through the real `_OwnedChannel` admission (`test_en_chain.chain`). ISO017 shape whole and fragmented, plus the worst case of 232 events. The transport guards are shown to be live backstops: with the probe's own limit loosened at runtime, the transport refuses the next command. The whitelist is checked to equal the probe trap set.

**Mutations:** 21 mutations, **21/21 caught** (see RESULTS.txt). Requested set:

- skip hash check; skip length check; keep the TXD trap after selection;
- reader trap from start (two variants); reader-outside guard removed, or EBX-only;
- TXD step allowing EAX change;
- transport guards left at 138/64; transport TXD guard dropped; `Z1/z1 1947bf` missing from the whitelist.

Plus: name check skipped, TXD budget off by one, TXD counted as reader hits, wrong TXD step size, initial and final TXD code checks removed, cursor check removed, dictionary trap inserted early, TXD_AFTER_SELECTION removed, event-budget formula.

## 5. Pins

`input_pins.json`: 151 entries, comprising the 134 pins from 003 (all unchanged, none dropped) and 17 new ones. All 151 resolve relative to `tree/` and match.

`en_txd_phase_probe_001/PACKAGE_FREEZE.json` (11 files) matches.

## 6. Runtime cost vs the 65 s window

Trial 003 made 916 EN commands (64 reader stops and steps, 6 zero-progress) in at most about 21.3 s. That is 22.547 s launch-to-cleanup minus 1.27 s listener startup, and it also includes the entry stage and the boot time to the first hit. So it is at most about 23 ms per command.

The simulated ISO017 shape needs 1,575 commands: 94 in Phase A, 1,481 in Phase B, 137 KB inbound wire, 5,952 bytes of memory reads.

| Case | Estimate |
|---|---|
| Upper bound (boot taken as 0) | 1,575 × 23 ms ≈ 36.6 s of round trips, plus boot, plus native load time from `global_common` to the EN TXD |
| More realistic | Boot is a material part of 003's 21 s, so about 20–30 s of round trips |

With an observation deadline of about 65 s, this fits unless boot and native loading of the remaining `global_common`, `global.level` and the start of `global_en` together exceed about 28 s while per-command cost is also at its upper bound.

**Risk: LOW–MEDIUM**, and failure is fail-closed (OBSERVATION_DEADLINE → UNRESOLVED, owner cleanup). Dropping the redundant Phase B name/count reads (N2) would save about 9%. The probe does not record per-event timestamps, so the next OUTCOME cannot split boot time from round-trip time. Optional: record clock values per event.

## Files

- `test_review.py`, `guest_model.py`: review tests and the fake.
- `run_mutations.py`: mutation harness.
- `mutation_results.json`, `RESULTS.txt`: outputs.
- `REVIEW_RESULT.json`: verdict and findings.
