# Narrow follow-up: proof freshness and activation integration

Final verdict: PASS_ACTIVATION_BINDING for the narrow correction and activation integration. No runtime authorization is created by this report; the parent has supplied the applicable existing user approval.

The former adapter sampled wall time before the trusted verification callback. The actual controller stamps PreparationProof.observed_unix_ns at callback return, so ordinary positive elapsed time could make proof age negative. ACTIVATION_BLOCKED_001.json records discovery before any xemu or socket creation. The original package and review are preserved as historical evidence, not silently replaced.

Required correction: compare callback observation to a post-callback wall-clock sample, reject clock rollback, and revalidate ticket/digest after callback. A fresh observation must not reset the monotonic total-attempt or per-operation deadlines. Independent callback-clock regressions are retained beside this report. No full protocol reimplementation, new framework, storage recreation or ISO copy is required.

Review boundary: read-only inspection of exact new backend/controller bytes, injected fake clock/callback tests and existing dedicated asset provenance. No real Win32 process/TCP probes, socket creation, emulator/UI/audio/input actions or protected user configuration/storage reads.

The unchanged initial instance file validation remains a prelaunch condition. After launch, normal writes to the dedicated HDD, EEPROM, config and logs are expected; initial mutable-file hashes must not be demanded by a runtime callback. Applicable user scope has been coordinated by the parent. PID, port and internal ticket freshness do not create a new consent round.

## Backend findings

PASS for the narrow production correction. The only production diff is WindowsOwnedBroker._authority: initial scope checked against before, callback invoked once, post-callback now sampled, noninteger/reversed completion clock rejected, ticket/digest revalidated, existing proof age checked against completion now. This matches the actual owner_controller callback, whose PreparationProof timestamp is produced during its execution. No protocol expansion, retry, new command or deadline reset was introduced.

Independently executed seven cases in test_callback_clock.py: ordinary advancing callback accepted; future proof, stale proof, wall-clock rollback and expired ticket rejected; callback time exceeding open deadline and monotonic rollback rejected before the fake socket factory. FRESHNESS_TEST_RESULTS.json pins the tested backend bytes. The adapter producer's existing independent test author also supplied eight focused cases and reported 59/59 complete fake-suite tests passing (51 unchanged prior cases plus eight new). Reviewed those eight source cases, including the 15-second total-attempt budget and ticket maximum age. They supplement, rather than replace, this review's independently executed seven cases.

Existing discovery total deadline starts before claim; after callback/claim, remaining budget is recomputed without resetting start. open_owned, send and recv also capture operation start before revalidation and subtract elapsed callback time before I/O. Synchronous verifier/Win32 calls remain cooperatively bounded, not forcibly preempted. Future observations and elapsed proof ages remain rejected, not clamped. No user permission expiry is inferred from internal ticket age.

## Final activation integration

Verified final adapter freeze 4dafa9fb24b9a1901a2347ab3798606c2675ed502eba129afbd3f911c7346ac3 and every member hash. The activation controller differs from reviewed 001 only in adapter directory and that freeze digest. The loader executes exact just-hashed module bytes and still rejects preloaded modules. PREPARED_ASSETS is byte-identical; READINESS differs only in status and resolved administrative blockers, preserving all instance paths, port and caveats. The original unused private instance is reused without copying assets.

ACTIVATION preserves the exact message/transcript/hash recorded in the prelaunch blocker. activate_once.py verifies all five reviewed activation files, original preparation/review and new adapter pins before loading controller bytes. The callback binds the actual original retained process, argv, instance and runtime identity record. Before launch it validates initial files; during runtime it checks file identities/reparse/hardlinks and small immutable trusted records without rehashing mutable HDD/EEPROM/config contents. The exclusive ATTEMPT_STARTED marker prevents rerun. Actual execution remains solely assigned to run_isolated_xemu_discovery.

Exact final activation hashes are in ACTIVATION_REVIEW.json. Next step: the already-authorized single trial by its designated runtime owner, then report actual response and cleanup evidence. Reviewer executed no live API, xemu or socket.
