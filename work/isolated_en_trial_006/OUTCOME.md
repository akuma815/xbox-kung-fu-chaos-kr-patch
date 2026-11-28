# EN acquisition trial 006 outcome

Status: **EN_DICTIONARY_OBSERVED_FRAME_UNRESOLVED** (`phase_c_error: FRAME_CALL_BUDGET`).

This was an actual owned-instance observation, run once under current user approval (message_id `…_20261111T1605KST`). The user double-clicked `RUN_TRIAL006_ONCE.cmd`; the console log spans 16:14:22–16:14:59 KST, with RUN_EXIT=0. There was no retry.

## Identity and cleanup

| Item | Value |
|---|---|
| `OUTCOME.json` = `runtime_b2ccbfb960c8443993e11a6106ea9f46.json` | SHA-256 `43e972b3b386935fef81a0a0a25a220f2382d6fe1dd86e8f6d9a5a819ff3cd6c` |
| Authorization | `88a71c3b…973d` |
| Binding | `97f6fa13…85f9` |
| Freeze | `243c4014…440e` |

- The listener was ready after 1.266 s. The run took 33.656 s from launch to owned cleanup, inside the 90 s budget.
- The owned handle was terminated, its exit observed and the handle closed.
- The channel close was acknowledged.
- Memory reads totalled 6,638 bytes and inbound wire traffic 218,320 bytes. There were 276 events (the cap is 578).
- At the terminal stop, the four phase C traps were still recorded as `installed`. Every insert had been acknowledged `OK`, so none was uncertain. The process was then terminated.
- The package and instance are consumed.

## Phases A/B (repeat of 005)

- TXD selection: 11 stops, with job 10 selected.
- `fe_font_simple` was again reader ordinal 69 (index 68).
- `dictionary_success` came at probe elapsed 12.297 s.
- This run's selected native was `0x7CC2D0`, a different allocation address from 005's. The header was again `0x01040001`.

## Phase C (new)

- **Raster teardowns:** 3, at 13.2–13.4 s. All happened before the first frame and outside any frame, and none involved the selected native.
- **Frame calls `0x1A163E`:** 24 complete call/return pairs from 14.09 to 17.49 s, about 140 ms per frame under breakpoints.
  - Every frame had `scene_flags=1` and `loop_cursor=1`. The stack was the same each time (ESP `0xD0044D64`), and the return matched the call.
  - **No frame reached the drain call `0x1833FD`.** This matches the static condition: render reaches the scheduler only when `[obj+0xC] & 0x66` is nonzero, and the flags here were 1.
- **The selected native survived:** its header was `0x01040001` (regular type, low count 1) on all 24 frames.
- **Stop:** the 25th frame call exceeded `MAX_FRAME_CALLS=24`, which is fail-closed.
- **Zero-progress steps:** 5 (4 at the reader, 1 at the frame return), each resolved by its first re-send.

## Established

- After the EN dictionary loads, the scene run loop renders frames in a state with flags=1 that never invokes the index-1 drain path.
- `fe_font_simple`'s native stays resident with an unchanged header for at least about 5 s and 24 frames after loading.
- The early teardowns did not involve it.

## Not established

- Any frame with flags `& 0x66`, so the index-1 drain was never seen inside a frame.
- Whether a later scene state (title, menu or gameplay) sets those flags.
- Guest thread identity, pixels, Hangul display and ending scenes.

## Implication (proposal only)

The flags=1 state is probably the start-up or intro scene. Stopping on every frame wastes the budget there. A follow-up should trap only the drain call `0x1833FD` (plus teardown) and check frame membership through the render return address on the stack. It should also allow a longer wait. Whether a scene with flags `& 0x66` is reached without user input is unknown.
