# EN owner integration independent review plan

Status: IN_PROGRESS, PREPARED_NOT_RUN, NOT_AUTHORIZED. Existing en_resource_probe_review_001 retained unchanged.

Review single exact owned connection from discovery through entry96-byte identity, entry trap acknowledged removal plus24-byte reread, and EN acquisition/dictionary protocol. Preserve shared absolute launch+90 deadline across startup/entry/EN/close/owned cleanup, including late response, timeout, malformed response, partial send and disk-write failure. Original retained handle only; no PID adoption/retry/reconnect. Check consumed markers, explicit current scope binding, final hashes and exact checked-byte execution. Verify new prepared inputs only when needed; never touch original/current/used HDD/EEPROM/save/config. No runtime/process/network/UI operations in this review.

Early findings sent to integration and preparation workers:
- Entry PASS assignment preceded final buffer/deadline guard; exception must reset result.
- Fresh Popen succeeded but early API/identity failure previously suppressed cleanup; exact retained newly created handle needs terminal cleanup.
- Initial persistence failure should stop before launch; later persistence failure must never suppress cleanup and must be visible/unresolved.
- Activation read owner source then hashed file separately; hash exact bytes executed.
- Per-byte EN recv combined with repeated full package hashing/TCP queries risks consuming bounded trial before evidence; use staged pin checks and carefully bounded buffering if needed.
- Entry-only scope ticket must not alone grant EN admission; bind explicit EN scope to the new same-channel transition.

Final certification will bind exact frozen preparation and integration files, run controlled fixtures only, and state remaining authorization separately.
