# EN acquisition trial 004 outcome

Status: **RUN_CONSUMED_UNRESOLVED (ZERO_PROGRESS_RUN_LIMIT).** This was an actual owned-instance observation, run once under current user approval. The user double-clicked `RUN_TRIAL004_ONCE.cmd`, which ended at 2026-11-11 14:01:42 KST. There was no retry.

## Identity and cleanup

| Item | Value |
|---|---|
| `OUTCOME.json` = `runtime_21318eebcc81478d9f275ab0dadba79f.json` | SHA-256 `43a029270bd1f8c1c1138d8391263c13687e9bdecdd2d13001d8d011c8641add` |
| Authorization | `44a90fe5…ca35` |
| Binding | `e8171fd8…0855` |
| Freeze | `e6f1ddc6…e10a` |

- Listener ready after 1.281 s. The run took 21.671 s from launch to owned cleanup.
- The original retained handle was terminated, then exit was observed and the handle closed. Exit code 1 follows that intentional termination.
- The channel close was acknowledged. All traps are absent, and no record-write failures occurred.
- The package and instance are consumed.

## Entry

ENTRY_IDENTITY_REMOVAL_OBSERVED.

## Phase A: TXD selection. Worked as designed

There were 11 TXD stops at `0x1947BF`.

| Stops | Job index | EAX | Result |
|---|---|---|---|
| 1 | 2 | 0x311A8 | rejected (other_group_txd) |
| 2–9 | 0–7 (character groups) | 0x10A8 | rejected (other_group_txd) |
| 10 | 8 (`global_common`) | 0x280980 = 2,623,872 | rejected (other_group_txd) |
| 11 | 10 | 0x370CA8 = 3,607,720 | **selected** |

- The selected stop passed every check: job name `global_en.group`, descriptor hash `0x5EF60DA1`, and EAX equal to the ISO017 TXD length.
- This confirms the static load order and the once-per-TXD site on the real instance.
- None of the 200 `global_common` textures caused a stop.

## Phase B: EN TXD only

- There were 30 reader stops, all `other_texture`, and all inside the selected TXD (the EBX/EBP guard passed).
- `fe_font_simple` is texture #69, so it was not reached.

## Stop reason

- There were 48 step attempts. 9 of them were zero-progress results: 2 at the TXD site and 7 at the reader site.
- Every zero-progress result had a byte-identical 344-byte register file and a consecutive count of 1.
- The first 8 were each followed by a correct step on the first re-send. The 9th exceeded the run limit of 8 and stopped the run before its re-send.
- The zero-progress rate was about 19%, against about 9% in trial 003. The per-run limit of 8 was too low for the roughly 110 steps the full path needs.

Reads totalled 2,618 bytes and inbound wire 72,076 bytes, so the budgets are not a concern.

## Not established

- `fe_font_simple` selection, its metadata, and dictionary completion.
- Rendering, lifetime, Hangul and ending subtitles.

## Implication (proposal only)

Keep the per-site consecutive limit of 3. That is the safeguard against a real stall.

Raise the per-run limit so that it is proportionate to the step budget. The full path needs up to 32 + 80 = 112 steps. At the observed rate of up to about 20%, roughly 22 or more zero-progress results are expected, so a limit of 48 or more is appropriate. The event budget and the transport guard must be raised to match.

Optionally, record a per-event clock so the next outcome can separate boot time from round-trip time.

Any next run needs a new package, review, preparation and approval.
