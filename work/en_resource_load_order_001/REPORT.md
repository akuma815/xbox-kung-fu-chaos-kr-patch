# EN resource load order 001

2026-11-11 · **STATIC_ANALYSIS_ONLY.** No xemu, socket or process was used. Inputs: the ISO017 XBE slice, the ISO017 `global_en.group` build input, `global_common.group`, and the trial 003 OUTCOME. Hashes and listings are in `evidence.json`.

## Findings

1. **The reader site fires once per texture, not once per stream chunk.** `0x1F54B0` is the TXD reader. It finds chunk 0x16, then loops: find chunk 0x15 at `0x1F5557`, call the native reader through `[0x393730]` at `0x1F558C`, return at `0x1F5592`, then add the texture to the dictionary at `0x1F55BA`. Each texture in every loaded TXD therefore produces one stop at `0x1F5592`. The "53 chunks" reading in trial 003's OUTCOME.md is corrected here: those were 53 textures of one TXD.
2. **Job order** (`0x1487C0` builds the list; `0x1944F0` creates each job):
   - jobs 0–7: `global_<char>_online/offline.group`, from the tables at `0x35FD04` and `0x35FD24`;
   - then `"global"` expands through the format table at `0x34F924` into `global_common.group` (job 8), `global.level` (9), `global_en.group` (10), `global_common.streams` (11) and `global_en.streams` (12);
   - then the `front_end` jobs follow.

   Trial 003's observed job indices match this order exactly: 2,2,2, then 0–7, then 8 ×53.
3. **Texture counts.**
   - `global_common.txd` (descriptor `0xE5020657`) holds **200** textures. ISO017 uses the unchanged original file (sha256 `75c5c59b…`).
   - In ISO017's `global_en.txd` (descriptor `0x5EF60DA1`, length 3,607,720, group sha256 `f4e1aaf9…`, which is the build-selected input), **`fe_font_simple` is texture #69 of 73** (index 68).
4. **Consequence.** With a trap at the reader site, reaching `fe_font_simple` needs about 11 (character groups) + 200 (`global_common`) + 69 (`global_en`) ≈ **280 reader stops**. The trial 001–003 budget of 64 hits could never reach it, whatever the boot time or BIOS animation. Skipping the boot animation does not change this.
5. **A once-per-TXD site exists.** Group loader `0x1947A0` dispatches on descriptor type `[EBX+0x14]` through the table at `0x194914`; type 4 (TXD) goes to `0x1947BC`. At `0x1947BF` (`lea ecx,[esp+0x10]`, 4 bytes, successor `0x1947C3`):
   - EBX is the descriptor (hash at `[EBX]`);
   - EBP is still the dispatcher job cursor, so the job name is at EBP−0x40;
   - EAX = `[EBX+0xC]`.

   Stepping that instruction changes only ECX, so the 7 selected registers stay unchanged and the successor is +4. The dispatcher at `0x175205` is the only caller of `0x1947A0`.

## Proposed observation design (for the next trial, not yet built)

- **Phase A (TXD selection).** Trap only at `0x1947BF`. That gives about 10 stops: the 8 character TXDs, `global_common` and `global_en`.
  - At each stop, read 16 bytes at EBP−0x40 and 4 bytes at `[EBX]`.
  - If the name is not `global_en.group\0` or the hash is not `0x5EF60DA1`, step over (+4, registers unchanged) and re-arm.
  - On a match: remove this trap and install the reader and dictionary traps. Phase A then ends; no re-arm is needed.
- **Phase B (EN TXD only).** Keep the existing reader/dictionary logic, but the reader hits now come only from `global_en.txd`: 73 textures, with `fe_font_simple` at #69. The hit budget is about 80, the event budget is adjusted to match, and the same budgets change in the owned transport.
- **Kept unchanged:**
  - zero-progress re-step;
  - all guards, the stack offsets at the reader return, the 90/65/10 s budgets, no retry, and one connection.
- **Estimated cost:** about 10 Phase A stops plus about 73 reader stops and steps. That is comparable to trial 003, which made 64 stops in about 20 s, so it fits the 65 s window.
- **Optional:** `skip_boot_anim=true` only shortens startup. It needs a re-prepared config. It is not required.

## Limits

- Load order and texture counts are static facts from the exact files. The actual runtime timing of the `global_en` job is not observed.
- Whether job 9 (`global.level`) exists or loads was not checked. It has no TXD, so it does not matter for Phase A.
- Character-group TXD counts are not individually counted; trial 003 saw 1–3 hits each.
- No claim is made about rendering, lifetime, Hangul or ending subtitles.
