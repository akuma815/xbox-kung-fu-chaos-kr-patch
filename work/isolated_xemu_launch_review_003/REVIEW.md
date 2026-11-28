# Narrow startup-readiness review 003

Verdict: PASS_ACTIVATION_BINDING. Existing user authorization is coordinated by the parent; this review creates no new approval requirement. Actual execution belongs solely to run_isolated_xemu_discovery.

## Reviewed changes

Controller adds exact target-port native observation and a bounded readiness loop in place of the fixed one-second sleep. Monotonic deadline is 15 seconds, empty samples sleep at most 250 ms, and deadline is rechecked after observation. Original retained Popen is polled and its handle-derived identity checked before and after each table observation. Exit, changed identity, ambiguous/multiple rows, wrong owner/address/state, API error or timeout abort before DiscoveryAttempt construction. Only exactly one LISTEN row at 127.0.0.1:43217 owned by the retained PID admits continuation.

The native table remains transient memory. Returned/persisted entries contain only exact local port 43217 rows, as raw six DWORD fields and decoded values with elapsed/wall timestamps. Other-port addresses/PIDs are not persisted. Zero rows remain explicit samples. Native layout is 24-byte rows after the four-byte count; network-order low16 ports and little-endian IPv4 DWORD conversion match the unchanged adapter. This is synthetic decoding evidence, not a live table result.

The frozen adapter002 and all protocol/ownership gates are unchanged. Readiness calls no socket factory. After readiness, exactly one existing DiscoveryAttempt runs and independently revalidates ownership. Retained-handle-only termination/wait/close is preserved; termination intent now also remains in events instead of being overwritten by final exit status. No other-port search, reconnect, process adoption, kill sweep, guest command or protocol expansion was added. Host API deadlines remain cooperative.

## Evidence

Static import path established inert before test loading. Six independently authored fake cases passed: delayed readiness at 1.75 seconds, 60 absent samples ending at 15 seconds, post-observation identity change, process exit, ambiguous rows, and exact native raw/decoded filtering of a target row between two unrelated-port rows. Producer's 11 focused fake cases were read and supplement this evidence. No actual Win32, process query, socket object or emulator call occurred in this review. Tests and outputs are retained beside this report.

All fresh prepared input hashes, sizes, single-link/distinct source-destination identities and reparse-free ancestors independently verified. HDD/EEPROM match immutable safe base digests, are writable standalone copies, and QCOW has no backing or snapshots. Firmware and ISO017 copies are read-only. Config bytes equal original reviewed authored configuration except fresh003 root paths. No consumed HDD/EEPROM/config or protected user data was read; no used instance was modified.

activate_once verifies the five reviewed activation files, fresh package and unchanged adapter hashes, then executes exact hashed controller bytes. It checks original preparation metadata without reading consumed instance storage. Runtime callback retains identity/path checks and permits expected private mutable-file writes. Exclusive attempt marker limits this new instance to one attempt.

Final package freeze: 295cba0e120c764a6b098fc42a08868f803fc37461aa8fc9248266f727f8008e
Adapter freeze: 4dafa9fb24b9a1901a2347ab3798606c2675ed502eba129afbd3f911c7346ac3
Exact five activation hashes: ACTIVATION_REVIEW.json. Initial asset evidence: ASSET_RECHECK.json. Independent fake cases: STARTUP_INDEPENDENT_RESULTS.json.

Next step: designated runtime owner may proceed with the already-authorized single fresh-instance trial, preserve exact startup/discovery/cleanup outcomes, and do not infer game/localization success from listener readiness or XML discovery.
