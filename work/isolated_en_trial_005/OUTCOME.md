# EN acquisition trial 005 outcome

Status: **EN_ACQUISITION_DICTIONARY_OBSERVED.** This was an actual owned-instance observation, run once under current user approval (message_id `…_20261111T1442KST`). The user double-clicked `RUN_TRIAL005_ONCE.cmd`; the console log spans 14:43:43–14:44:14 KST, with RUN_EXIT=0. There was no retry.

## Identity and cleanup

| Item | Value |
|---|---|
| `OUTCOME.json` = `runtime_ead3c6702ffc4b3cbc8579459c64599f.json` | SHA-256 `8ab712e9c5ca7d5d5f19bba74e04c5ae72c3375fd0e3116c82f03a1acede9cfc` |
| Authorization | `d4d89280…38fe` |
| Binding | `eda3e83b…c51f` (`en_trial005_binding_review_001`) |
| Freeze | `df5b55e6…9120` |

- xemu 0.8.136 (`fc24584c…`). The listener was ready after 1.265 s, and the run took 27.515 s from launch to owned cleanup, well inside the 90 s budget.
- The original handle was terminated, its exit observed and the handle closed. Exit code 1 follows that intentional termination.
- The channel close was acknowledged, all traps are absent, and the site ledger is `cleared_acknowledged`.
- Memory reads totalled 5,976 bytes and inbound wire traffic 143,653 bytes. There were 175 events (the cap is 274).
- The package and instance are consumed.

## Entry

ENTRY_IDENTITY_REMOVAL_OBSERVED (a 96-byte fingerprint match only).

## Phase A: TXD selection (identical to trial 004)

There were 11 stops at `0x1947BF`:
- job 2, then jobs 0–7 (the character groups), then job 8 (`global_common`), all rejected as `other_group_txd`;
- job 10 (`global_en.group`, hash `0x5EF60DA1`, length 3,607,720) **selected**, at probe elapsed 2.14 s.

## Phase B: EN TXD

- There were 73 reader stops, all inside the selected TXD: 72 `other_texture`, plus **`fe_font_simple` selected at ordinal 69 (index 68)**, at elapsed 10.875 s. This matches the static count (#69 of 73).
- **`dictionary_success`** occurred at `0x1947E9`, at elapsed 11.578 s.
- Selected metadata:
  - native header `0x01040001`, `format_raw` `0x0B910F29`, `word8_raw` 0, `size_raw` 0;
  - `native_shape_decoded=false`;
  - wrapper `0xA21044`, raster `0x81B870`, group `0xAD9E80`, descriptor index 0.

## Zero-progress steps

- There were 7 zero-progress steps, all at the reader site `0x1F5592`. Each had a byte-identical 344-byte register file and a consecutive count of 1, and each was resolved by the first re-send.
- Of all steps, 83 were verified and 7 were zero-progress, about 8%. The per-run limit of 48 was not approached.

## Timing

The probe needed only 11.6 s from the first event to dictionary completion. The 65 s window was not a constraint; boot plus entry took the rest of the 27.5 s.

## Established

On ISO017, in the owned runtime:
- `global_en.txd` is loaded as job 10;
- `fe_font_simple` is read as texture #69 of that TXD;
- the EN dictionary load completes.

## Not established

- Rendering of the font, texel identity, lifetime and release;
- Hangul glyph display;
- ending subtitles.
