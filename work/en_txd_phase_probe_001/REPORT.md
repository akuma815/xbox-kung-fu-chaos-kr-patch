# EN TXD-phase probe candidate 001

2026-11-11 · **FILE_ONLY_CANDIDATE.** No xemu, socket or process was used. This is not permission to run.

## Why

Trial 003 stopped with READER_HIT_BUDGET after 64 per-texture reader stops, all from other groups. `../en_resource_load_order_001` shows the reader site stops once per texture. Reaching `fe_font_simple` (texture #69 of 73 in ISO017 `global_en.txd`) would take about 280 stops, so the 64-stop budget could never reach it.

## Change, against the trial 003 probe (`01d379c6…be92`)

**Phase A: TXD selection.** The only initial trap is `TXD=0x1947BF`. This site is inside the group loader's type-4 (TXD) branch and runs once per texture dictionary.

- At each stop the probe reads only:
  - the job count (4 bytes) and the job name (16 bytes at EBP−0x40), after checking the EBP cursor alignment and index;
  - the descriptor hash (4 bytes at EBX), and only when the name matches.
- The probe accepts a TXD only if all three hold:
  - the name is `global_en.group\0`;
  - the hash is `0x5EF60DA1`;
  - EAX is 3,607,720. EAX was already loaded from descriptor+0xC at `0x1947BC`, so this needs no extra read.
- Any other TXD is stepped over and the trap is re-armed. The step goes through the existing `rearm` logic, with the site expectation `8D 4C 24 10`, ESP+0, and EAX/EBX/EBP/ESI/EDI unchanged.
- An EN name with a wrong hash or a wrong length stops the run.

**Phase B: EN TXD only.** When the EN TXD is selected, the probe removes the TXD trap and installs the reader trap. The existing reader/dictionary logic is unchanged, plus one new guard: every reader stop must have the selected TXD's EBX and EBP, otherwise the run stops with READER_OUTSIDE_SELECTED_TXD.

**Budgets:**

| Budget | Value |
|---|---|
| MAX_HITS (reader) | 64 → 80 (the EN TXD has 73 textures) |
| MAX_TXD_HITS | 32 (new) |
| MAX_EVENTS | 2·80 + 2·32 + 8 + 2 = 234 |

Memory and wire budgets are unchanged.

**Unchanged:**

- the zero-progress re-step;
- every existing guard, all stack offsets and the command whitelist rules, apart from the new TXD trap commands.

## Tests

`TEST_RESULTS.txt`: **56 pass.**

- 42 existing tests, adapted. The `.diff` files show the changes:
  - the Fake now emits TXD stops before reader stops;
  - trap dicts include TXD;
  - the hit-budget test uses 81 hits;
  - "other group" reader cases became TXD rejections or `other_texture` cases.
- 14 new tests in `test_txd_phase.py`:
  - selection after 8 other TXDs;
  - read minimality at non-EN TXDs;
  - wrong hash, wrong length and bad cursor;
  - TXD budget at 32/33;
  - TXD step register preservation;
  - changed site code;
  - a reader outside the selected TXD;
  - the full ISO017 shape (8 character TXDs + `global_common` + EN with `fe_font_simple` at #69 of 73);
  - worst-case budgets;
  - TXD zero-progress re-step;
  - constants.

All of these are synthetic. They are not a runtime result.
