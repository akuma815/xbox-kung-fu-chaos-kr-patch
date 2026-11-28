# EN owner boundary, static 001

2026-11-11 · **STATIC_ANALYSIS_ONLY.** The input was the actual017 XBE slice (`1cea620c…f4ce`). No xemu, socket or process was used. `analyze.py` reproduces `evidence.json`, which holds 8 bounded ranges, each fully decoded, plus direct-reference scans.

## Starting point

Trial 005 (`EN_ACQUISITION_DICTIONARY_OBSERVED`) closed these 009 observation gates on the real instance:
- the exact job name `global_en.group`;
- the descriptor hash, sector, length and type;
- both caller-stack guards;
- the `fe_font_simple` wrapper, raster and native;
- dictionary success at `0x1947E9`.

Still open from 008/009:
- whether the index-1 drain runs inside a frame invocation;
- the relation between the render owner and the loader (stack/thread);
- whether a raster teardown of the selected native occurs or re-enters.

## Call structure

1. **Scene setup.** The function around `0x176397` builds the job list (`call 0x1487C0` at `0x1763B0`), then calls the scene run loop `0x1A1620` at `0x1763DC`. That is the only direct caller.
2. **Run loop `0x1A1620`.** It loops while `[obj+8]==[obj+0xC]`. Each pass calls `0x1A1C10`, then **frame render `0x1A1CD0` at `0x1A163E`** (bytes `E8 8D 06 00 00`), returning to `0x1A1643` (`F6 46 0C 06`). EAX is the scene object and equals ESI. `0x1A163E` is the only direct caller of render.
3. **Render.** When `[obj+0xC] & 0x66` is set, render calls `0x15EA80` at `0x1A1D46`. That function tail-jumps (`E9`, at `0x15ECE0`) into **scheduler `0x183310`**. This is the scheduler's only direct reference; it has no direct CALL.
4. **Scheduler.** It walks the table at `0x34FED0` (stride 0x10, up to `0x350050`) and dispatches index 0, 1 or 2 through **one shared CALL at `0x1833FD`** (`E8 1E 70 EB FF`) to the drain `0x3A420`, with `push idx; push [0x38DA10]`. At that CALL, `[ESP]` is the queue and `[ESP+4]` is the index.
5. **Drain `0x3A420`.** For queue Q and index i it takes buffer `[Q+4+4i]` and count `[Q+0x10+4i]`, calls each item's vtable `+8`, zeroes the count, then `RET 8`. For index 1 that is buffer `[Q+8]` and count `[Q+0x14]`, the same layout the 008 wrapper uses.
6. **Raster teardown.** At `0x1F28D5` (`E8 F6 83 0C 00`) the primary native Release is called, with `call 0x2BACD0` and `[ESP]` = native pointer. `0x2BACD0` is the generic Release, with hundreds of callers, so only the teardown site `0x1F28D5` is specific to rasters.

So, statically, the index-1 drain is reached **inside** the frame render call `0x1A163E`, but only on frames with `[obj+0xC] & 0x66`. The render body also resets render-state globals and ends with x87 `FLD/FSTP`, as 009 noted.

## Proposed observation (trial 006, phase C)

Phase C keeps the 005 phases A/B unchanged. After `dictionary_success` it remains on the same channel:

| Site | Successor after verified step | ESP delta | Reads |
|---|---|---|---|
| `0x1A163E` frame call | `0x1A1CD0` | −4 | `[obj+8]`, `[obj+0xC]`, selected native header |
| `0x1833FD` drain call | `0x3A420` | −4 | `[ESP]`, `[ESP+4]`, `[0x38DA10]`; for index 1, `[Q+8]` and `[Q+0x14]` |
| `0x1A1643` frame return | `+4` | 0 | none (ESI must equal the frame object) |
| `0x1F28D5` raster teardown | `0x2BACD0` | −4 | `[ESP]` native pointer (only compared with the selected native) |

The run stops successfully after **3 complete frames that each contain an index-1 drain**. Budgets: 24 frame calls, 72 drain stops, 32 teardown stops. Exceeding the teardown budget only removes that trap and marks it truncated. If phase C fails after the dictionary succeeded, the result keeps that success with a separate phase C error.

Stack values are recorded as an owner proxy. The RSP vCPU token is not a guest thread, and FS/KPCR offsets are not guessed.

## Limits

- These are front-end frames, not a closing scene. Reaching an ending needs gameplay input, which is outside the scope.
- A short quiet sample does not prove universal exclusion or concurrency safety.
- No texel, pixel, GPU completion or Hangul glyph claim is made.
