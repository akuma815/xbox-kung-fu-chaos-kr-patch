# Minimal client option, not an available or installed debugger

## Conclusion

The lack of a discovered GDB executable does not imply that GDB installation is mandatory. Python's existing standard library could implement the small GDB Remote Serial Protocol (RSP) subset needed for this observation. That is a design option, not a verified capability: this package contains no client implementation, opens no socket, starts no server and makes no connection.

QMP alone is not an equivalent substitute for instruction-address event capture. Status queries and monitor memory/register reads do not establish that several reads belong to the same instruction or guest-thread invocation. Do not replace verified breakpoints with uncontrolled register polling or assume generic trace events capture all required game data.

## Minimum proposed RSP functions

- Parse and validate packet framing, checksums, acknowledgments, escaping, run-length encoding, bounded packet sizes, partial reads and disconnects.
- Negotiate supported features. Obtain a verified target/register description before interpreting register packets; do not guess register offsets from a CPU name.
- Query the stop reason and read registers and small bounded game-memory spans.
- Install/remove only a verified breakpoint type at declared original instruction boundaries. Do not fall back to manually writing INT3 bytes. Z0/Z1 acceptance alone does not establish how this particular stub implements the breakpoint or whether guest memory changes.
- Resume only according to the approved event schedule. An asynchronous interrupt, a breakpoint and a resume are explicit execution interventions, not read-only memory queries.
- Track which breakpoints and execution state this client owns. Handle a disconnect or uncertain request as an uncertain state, not an invitation to resend a mutating command blindly.

Do not implement register writes, memory writes, guest function calls, PC changes, save-state loading, grade/scene changes or arbitrary monitor command forwarding for this diagnostic.

QMP may be an optional status channel. If used, validate the greeting, capability negotiation, request IDs and asynchronous events. Use one execution-control owner; do not let independent RSP and QMP controllers race stop/resume operations.

## Required validation before any use claim

First test an implementation against a mocked transport with no sockets or emulator: split/corrupt packets, escaped data, negative acknowledgments, timeouts, unsupported operations, target-description differences, non-atomic responses and connection loss around a pending control command. It must reject malformed or oversized data and preserve an accurate intervention log.

Then a separately permitted isolated handshake must verify the installed stub's actual target description, stop semantics, address basis, breakpoint behavior and cleanup. Source strings alone do not complete that step. The test must use verified expendable storage and an explicit loopback/local endpoint. No listening endpoint or port exposure is authorized by this document.

If these checks are not complete, the status remains **no verified diagnostic client available**. Installing another debugger would be a separate possible solution, not a requirement or an action requested here.

## Keeping the observation small

Use staged capture: identify the intended EN dictionary invocation, capture the matching native-reader result and dictionary completion, then observe one qualified frame/drain relationship. Record a matching teardown only if it occurs naturally within the approved bounded session. Do not force a destructor or extend the session indefinitely to manufacture a release event.

The protocol plan defines exact stop addresses and phase-dependent stack offsets. Breakpoint capacity and implementation must be verified before assuming all points can remain installed simultaneously. Guest CPU IDs must not be labeled Xbox guest-thread IDs. If no verified guest-thread mapping is available, record that field as unknown and limit conclusions accordingly.

The first renderer-boundary observation does not require a four-star Tomb Robber replay or full ending voice synchronization. It is also not suitable for judging natural audiovisual timing: stopping execution can alter scheduling, buffered sound and the order/timing being measured.
