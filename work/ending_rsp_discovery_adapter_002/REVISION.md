# Revision 002: callback observation-time ordering

## Defect and change

The actual owner_controller.verify callback creates observed_unix_ns with
time.time_ns() while returning its verified PreparationProof. Revision 001
captured now before calling verify, then required now - observed_unix_ns >= 0.
Normal elapsed time therefore made a valid callback-stamped proof look future
dated. The prelaunch blocker is retained in
../isolated_xemu_launch_001/ACTIVATION_BLOCKED_001.json; it records zero xemu
launches and zero endpoint contacts for that blocked attempt.

The only production code change is WindowsOwnedBroker._authority:

1. Validate the admission ticket against the pre-callback timestamp.
2. Invoke the existing verifier unchanged.
3. Read completion time, reject non-integer or backward time, and revalidate the
   ticket/digest at completion.
4. Apply the unchanged 0-to-2-second proof age bound against completion time.

This accepts proofs stamped during a callback. Future and stale proofs remain
invalid, as do tickets expired or older than the internal freshness limit during
verification. A backward sampled wall-clock transition fails closed. These are
internal ticket/observation checks, not expiry of the user's authorization.

No monotonic deadline is reset or extended. Existing DiscoveryAttempt total and
open/send/recv cooperative budgets still include callback elapsed time. Tests
demonstrate that a callback exhausting the total attempt or open budget prevents
even fake socket construction. Hard preemption of a blocked callback or kernel
call remains unsupported, exactly as in 001.

## Preserved scope and inputs

001 and every existing freeze remain unchanged. revision_pins.json binds all
12 predecessor files, the copied files, blocker record and read-only launcher
source. discovery_adapter.py and the original three test files are byte-for-byte
unchanged. The existing 51 tests are rerun; eight focused in-memory callback-clock
tests were added in test_authority_freshness.py. No original test was weakened.

This worker did not change any launcher package, runtime approval or storage
record. There was no actual Windows API query, socket, xemu startup, process
discovery, UI operation or game/ISO/HDD/EEPROM access. No new framework or retry
behavior is introduced.

## Launcher migration, separate worker only

Change the selected adapter directory from ending_rsp_discovery_adapter_001 to
ending_rsp_discovery_adapter_002 and bind its new PACKAGE_FREEZE.json hash. Update
the windows_owned_transport.py source pin to the 002 value reported by the freeze.
discovery_adapter.py retains its 001 hash. Preserve original launcher001 and its
freeze by recording any activation changes in the designated new launcher version.

The callback signature and PreparationProof fields do not change. Do not move
its observed timestamp earlier or freeze the clock to work around the old defect.
No user reconfirmation is required solely for this implementation correction
within the already authorized trial scope. Actual execution remains the separate
runtime owner's action after independent review and pin verification.
