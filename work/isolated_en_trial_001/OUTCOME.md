# EN acquisition one-shot runtime outcome

Status: RUN_CONSUMED_UNRESOLVED. This is an actual owned-instance observation, not a synthetic test. No retry or new execution was performed.

Authorization: Sentinel_42fd867e35648191b96a095006056c7d, exact prior question and user reply in CURRENT_AUTHORIZATION.json. Frozen preparation e7e36d8821241e645dcf630d844f3233692e38075157bf48bbfa684a6c454ee6 and independently bound review05b8399780333a01d60a5a2720a4bc6966fa9586b75312d9471786c61229ab16 were validated before the single run.

Actual launch2e344af9458f4318a9877d53767da2b7, owned PID8052. Total launch-to-cleanup18.750seconds. Startup owned-listener ready1.781seconds. Cleanup used only the original retained process handle; process exit and handle close observed. Exit code1 is recorded after owned termination, not inferred to prove an independent crash. No budget overrun, record-write failure or uncertain cleanup was reported.

## Observed

- Exact entry EIP0x001D8CB0, seven identity reads96bytes matched; entry trap removal and24-byte entry reread succeeded on the same channel.
- Three reader stops at0x001F5592 were classified other_group by the exact EN job-name prefilter. No EN wrapper/raster/native object was selected.
- The first two verified single-instruction steps reached0x001F5595. The third step returned a stop but its PC did not match that expected address: Stop: STEP_WRONG_PC. The observer stopped immediately, without rearming or retry.
- EN-stage metadata/code reads totaled136bytes; incoming wire bytes5417. Both EN trap ledger entries were absent. Transport close was acknowledged, and original owned-process cleanup completed.

## Limits and raw-record labels

The failing third-step actual PC was not retained by this frozen probe. Do not invent its value or infer a specific interrupt, exception, race or guest defect from STEP_WRONG_PC alone. The raw entry result retains the library status SYNTHETIC_ENTRY_SEQUENCE_PASS and nested synthetic-validator label; the outer entry provenance is runtime and the result is bound to this actual owned lifecycle. Those historical library labels were not edited. The overall EN result provenance is runtime_owned_same_channel and status UNRESOLVED.

EN acquisition, native texture metadata, dictionary completion, texel identity, rendering, natural Release, Hangul appearance, ending subtitles and whole-game behavior remain unproven by this run. The sample is diagnostic evidence, not a product validation success.

## Consumption and preservation

Root and physical-instance ATTEMPT_STARTED/CONSUMED records and instance CONTROLLER_ENTERED record exist. This instance and this one-shot permission are consumed and must not be reused. Original/current/historical/USED HDD, EEPROM and installed configuration were not read or adopted; only this trial's prepared private inputs were used. All frozen preparation files still match their hashes. Any next trial requires separate preparation and newly scoped permission. Only file-only analysis of this outcome is pending.
