# EN acquisition trial 003 outcome

Status: **RUN_CONSUMED_UNRESOLVED (READER_HIT_BUDGET).** This was an actual owned-instance observation, run once under current user approval. The user double-clicked `RUN_TRIAL003_ONCE.cmd` at 2026-11-11 12:22:58 KST. There was no retry.

## Identity and cleanup

| Item | Value |
|---|---|
| `OUTCOME.json` = `runtime_0c5166139e084e67bc07fa938089d5df.json` | SHA-256 `d1ce8938c949b3304fc081e10224b06ad8595f00f2f49a2140f3d0087c99df5e` |
| Authorization | `CURRENT_AUTHORIZATION.json` `5d9b049c…25e2` |
| Binding | `../en_trial003_binding_review_001/REVIEW_BINDING.json` `589b63bf…492b` |
| Freeze | `36033c1e…a2ec` |
| xemu | 0.8.136, commit `fc24584…` (`instance/stderr.log`) |

- Listener ready after 1.266 s. The run took 22.547 s from launch to owned cleanup, inside the 90 s budget.
- The original retained handle was terminated, then exit was observed and the handle closed. Exit code 1 follows that intentional termination.
- The channel close was acknowledged. There were no record-write failures.
- All attempt, controller and consumed markers exist. The package and instance are consumed.

## Entry

ENTRY_IDENTITY_REMOVAL_OBSERVED, the same as 002.

## EN stage

- **Events and stop:** 135 events: 64 reader hits, 64 verified single-instruction steps, 6 zero-progress steps and 1 final stop. The probe stopped at the 65th reader hit with `READER_HIT_BUDGET`, before any EN selection. Reads totalled 2,759 bytes; inbound wire was 105,683 bytes.
- **Zero-progress steps:** there were 6, at events 7, 18, 29, 32, 65 and 114. Each one met the full-344-byte-identical rule, and each was followed by a correct step on the first re-send: EIP `0x1F5595` and ESP +12. None needed a second consecutive re-send. The run total was 6 of the allowed 8.
  - This is the 002 failure mode, observed again at about 9% of steps, and the bounded re-step resolved every occurrence.
  - It is consistent with the source-identified early-TB-exit path. The kick source is still not identified.
- **Reader hits:** all 64 were `other_group`, meaning the active job name was not `global_en.group`. 53 of the 64 came from a single invocation: job cursor `0x382760` (job index 8), descriptor `0x6D60FC`, ESI `0x750AF4`. One non-EN resource streamed in many chunks therefore consumed most of the hit budget. The remaining 11 hits came from 9 other invocations at job indices 0–8.
- **Not recorded:** the probe records only the match/no-match result, not the job names. Which group job 8 belongs to is unknown.

## Not established

- EN group selection
- `fe_font_simple` wrapper/raster/native metadata
- dictionary completion
- whether `global_en.group` is loaded within the observed window at all
- texel identity, rendering, lifetime/Release, Hangul and ending subtitles

The final reader trap was still installed when the probe stopped. The terminated owned process held it. No user storage or config was used.

## Implication for the next design (proposal only)

The budget of 64 hits is spent on repeated chunk reads of a non-EN job. Any next trial needs a new design, freeze, review and approval. Candidate directions:

- **(a)** Skip repeated hits from an already-rejected invocation more cheaply. This still costs one stop per chunk.
- **(b)** Trap a site that runs once per job or once per texture rather than once per chunk.
- **(c)** Raise the hit budget, with source-based evidence of how many chunks precede the EN job.
