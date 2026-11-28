# Independent offline review: final

## Decision and verification

PASS for bounded offline preparation only. No blocking code defect remains from
this review. This is not runtime authorization, live compatibility proof, full
diagnostic readiness, game behavior evidence or localization completion.

`python -B -W error -m unittest discover -v` passed **51 tests**: 16 independent
adapter tests, 12 independent backend/API/integration tests and 23 backend-author
tests. Full output is in test_results.txt. Final code/test/document/output hashes
are in INDEPENDENT_REVIEW.json. Neither this report nor a later package freeze is
hashed recursively.

## Findings resolved

- Listener ownership alone originally allowed other connected clients. Final code
  rejects every active preconnect endpoint row and allows only our sole matching
  server-side established tuple afterward. Independent pending/competing-client
  regressions pass, including a client appearing during connect.
- TCP row count originally used allocation length rather than returned API size.
  Final code validates returned size against allocation and row count against that
  size. Independent short/oversized returned-size regressions pass.

## Coverage

Internal admission-ticket freshness, exact identities and lexical dedicated paths are validated before
opening. Backend checks retained Popen identity, creation time, executable hash,
exact launch argv, explicit loopback listener and established tuple ownership.
Denied/failed attempts consume their claim. Arbitrary fake brokers and injected
OS/socket/clock dependencies cannot label output runtime.

Tests cover bytewise reads and partial sends; malformed ACK, checksum, escaping,
RLE and capabilities; XML and packet/chunk bounds; nonprogress and deadline errors;
exact target/annex checks; frozen003 exact FixtureTransport replay; interruption,
terminal retries and close errors. Private channel framing admits only checksummed
bounded discovery packets and ACK, one qSupported and exact partial-send suffixes.
No question-mark, detach, guest read/write, breakpoint, monitor, interrupt or
execution-control command is allowed. Full adapter-to-concrete-broker-to-fake-socket
integration passes with three-byte sends and one-byte reads.

Low-level tests bypass _WindowsAPI construction and inject fake kernel/IP Helper
functions. They exercise actual ctypes DWORD/table decoding, IPv4/port network
byte order, size/count bounds, FILETIME assembly, process-image return and rejection
of a signaled process even with STILL_ACTIVE exit code. No real WinDLL, process,
TCP table or socket operation was performed.

## Residual limits and future prerequisites

- Approval and storage verification require trusted external controller code.
  PreparationProof and ScopeEvidence are not self-authenticating authorization.
  Final paths, aliases, backing chains, effective configuration, storage provenance
  and a fresh dedicated launch must be verified externally.
- Retained Popen args are Python launch metadata, not an OS command-line query.
  The trusted controller must bind the original object to its authorized launch.
- TCP snapshots and connect are not atomic. Replacement between checks can pause
  an unintended process before postconnect rejection. Non-malicious-host accidental
  attachment is the stated threat model; no atomic ownership guarantee is claimed.
- Deadlines are cooperative. Elapsed validation is deducted before socket I/O,
  but synchronous verifier callbacks, Win32 calls and executable reads cannot be
  forcibly preempted. This is not a hard wall-clock guarantee.
- Per-object one-use consumption is interpreter-local. The external authority must
  prevent cross-process admission-ticket replay. Executable hashing proves on-disk bytes,
  not loaded-memory integrity.
- Real Win32 APIs, actual socket behavior, xemu discovery shape and isolation remain
  untested. Unexpected target shape must fail closed rather than relax exact pins.
- Buffered unsolicited data is rejected; absence of later socket data is not
  established. DiscoveryAttempt owns sequence/budgets. The private channel firewall
  is defense in depth, not a standalone discovery client.
- Opening pauses the VM. Closing sends no D and does not restore VM state. A separate
  cleanup policy must be approved before any future live connection.

## Preserved inputs and not-run scope

Frozen003 code and manifest match both requested SHA256 pins before and after
review. No prior package was edited. No game/ISO/HDD/EEPROM access, process discovery,
real OS/socket invocation, xemu startup, listener/server, UI/settings change,
installation, upload or deletion occurred. Tests used local authored code, pinned
source fixtures and in-memory fakes only. No live observation was made.

## Final scope wording review

The 60/120-second limits apply to internally issued admission tickets, not expiry
of user consent. Existing valid authorization does not require repeated user
approval for each internal PID, FILETIME or port. Material changes still need
applicable authorization. The final minimal retained-owner call example is
consistent with this boundary and was not executed. Separate HDD/EEPROM/config
readiness remains pending; no further generic fixture framework is required by
this review. After these documentation/error-text changes, all 51 tests passed
again and current code, documentation and test-output hashes were refreshed.
