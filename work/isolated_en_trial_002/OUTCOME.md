# EN same-task diagnostic retry outcome002

Status: RUN_CONSUMED_UNRESOLVED. Actual owned-instance observation, not a synthetic test. One parent-directed corrective retry of the same approved task was performed. No additional retry or live inspection followed.

## Authorization and fixed inputs

Original user approval Sentinel_42fd867e35648191b96a095006056c7d applies to this narrow retry. The original transcript and separately attributed parent retry direction are in work/en_trial_retry_activation_001/RETRY_CONTEXT.json and its new CURRENT_AUTHORIZATION.json, not a reused old authorization file or fabricated user message. Retry activation freeze6ad630776b5e42a3ae26d0bbc2f22ea9a5a4179489d5d1d9edb5f3a71a57dcb5 was independently bound by review1b451d877d408ec22ac75ea848c5424d404e91715f98ab91657ca48710e6145d. Base002 preparation b6866a017ac9f8fcc8b73b0277eadf2bb959143920b2f56bffc446e27445332d was unchanged and used fresh ordinary-copy inputs. No old used storage/configuration was read or adopted.

## Actual observation and cleanup

Launch77df39ae867a4478ba06251e925d05ad, newly owned PID20168. Owned listener ready1.265seconds; total launch-to-owned-cleanup17.922seconds, below90seconds. Original retained-handle termination, process exit and handle close are recorded. Exit code1 followed intentional owned termination and is not independently interpreted as a crash. Transport close was acknowledged. Both EN traps are absent. No record-write failure, uncertain cleanup or timing overrun is reported.

Entry status is ENTRY_IDENTITY_REMOVAL_OBSERVED with runtime provenance. Its seven96-byte fingerprint samples matched, trap removal and24-byte reread succeeded. Detached fingerprint-validator provenance remains observed_unattested; it does not attest the whole image or guest-thread identity. Entry and EN cleanup_required fields are false after actual cleanup.

Sixteen reader hits were rejected as other_group before any EN wrapper/raster/native selection. The first fifteen single-instruction steps passed expected successor/state checks. At reader16, trap removal was acknowledged, plain s returned the checksum-validated T05thread:01; response, and g returned the existing seven selected registers. EIP remained0x001F5592 rather than expected0x001F5595. ESP remained0xD0044BC0 rather than its expected+12 successor. All seven selected registers exactly match the immediately preceding reader event. The probe stopped with Stop: STEP_WRONG_PC before later semantic checks; it did not rearm, recover, add reads or retry.

EN-stage reads totaled695bytes, incoming wire bytes25723. The diagnostic retained the already requested values and last validated control response. This identifies a same-PC/same-selected-state stop in this run. It does not establish why that stop occurred, an exception vector, a guest-thread identity, a breakpoint reinsertion fault, or an emulator defect. The original001 failing PC remains unknown and must not be retroactively equated with this002 observation.

## Limits and consumption

No EN object was selected; EN acquisition/native texture metadata/dictionary completion/rendering/Release/Hangul correctness/ending subtitles remain unproven. This is improved diagnostic evidence, not a product fix or validation success.

The retry activation,002 package and002 physical instance all have ATTEMPT_STARTED/CONSUMED records, plus the unchanged owner controller-entry marker. This retry binding is consumed. No further run is performed or promised. All frozen002/runtime/retry-source bytes and original001 outcome bytes remain unchanged. Subsequent work can analyze the recorded same-PC stop without further live actions.
