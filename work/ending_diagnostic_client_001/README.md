# Offline diagnostic client protocol fixture

This package exercises protocol parsing against synthetic bytes. It cannot connect to xemu or another service. It has no socket, network, process, file-backed transport, backend registration, command-line live mode, or live-enable flag. Importing the module performs no I/O. It reads no game, ISO, HDD, EEPROM or configuration files.

This is not a verified live debugger. Actual xemu transport support, negotiated register layout, breakpoint implementation, guest-thread awareness and independent diagnostic storage remain unverified. Installing GDB is not mandatory: a validated standard-library client is one possible future design, but this package does not supply a live backend.

## Public fixture API

- FixtureTransport(events): events are exact bytes objects, TIMEOUT or DISCONNECT. Partial chunks are consumed bytewise. Exhausted input produces FixtureTimeout. sent records outgoing bytes. No real clock waiting or external I/O occurs.
- Limits: immutable positive packet, expansion, memory, XML, chunk and retry bounds. Defaults: packet 4096, expansion 16384, memory read 256, XML 32768, chunks 64, attempts 3.
- frame(payload): RSP framing, escaping and checksum over escaped wire bytes.
- decode_payload(wire,limit): bounded RSP escape/RLE decoding. Invalid counts, malformed escapes and oversized expansions fail.
- RSPClient(transport,limits): accepts only an exact FixtureTransport. Strict acknowledgement mode; no no-ack negotiation, arbitrary commands, remote code execution or target writes.
- negotiate('i386'): qSupported, required PacketSize and qXfer target.xml support, bounded chunked XML retrieval, exact i386 architecture and contiguous inline register description. The schema must include integer register names and fit the negotiated packet size. DTDs and external includes are rejected, not fetched. This deliberately does not claim compatibility with xemu's actual register description.
- read_memory(address,size): bounded 32-bit virtual address range, exact returned hex length. The method does not establish physical translation or image identity.
- validate_identity({address: expected_bytes}): compare one to eight bounded, caller-supplied fixture ranges. Success identifies only those bytes, not the whole image, source atlas or guest thread. No actual game constants are embedded.
- read_registers(): exact negotiated register-packet length; unavailable registers encoded with x are rejected rather than invented.
- read_stop(): request stop status with ?, not an interrupt. parse_stop supports S and T responses with expedited hex register fields and opaque thread tokens. Unsupported fields fail closed. The returned guest_thread_identity is always None: a remote CPU/thread token is not an Xbox scheduler identity.
- QMPClient: bounded newline JSON, duplicate-key rejection, strict numeric version/response IDs, greeting then qmp_capabilities, and query_status only. Bounded asynchronous events can be skipped. No arbitrary QMP/HMP commands, input, reset, dumps, stop or cont are exposed.

RSP acknowledgement NACK retries and corrupt response retransmission requests are bounded for read-only queries. Timeouts/disconnects raise immediately, not after real-time waits. This implementation has no automatic reconnect. After a partial-frame exception, discard that client/fixture session rather than attempting to resynchronize a different operation.

## Explicit simulation-only controls

SimulationGrant defaults to denial. Set simulation_only=True and separately grant pause and/or resume. The immutable breakpoint allowlist contains exact (type,address,length) tuples; only types 0 and 1 with length 1 are accepted for this x86 formatting exercise. These labels do not prove guest INT3 insertion, hardware breakpoints, host translation-block behavior, or live support.

SimulationController(client,grant=None) requires an exact fixture RSP client with negotiated schema and successful bounded fixture identity comparison. Its state starts unobserved.

- pause(): explicit simulated interrupt byte 0x03, then one stop response. Successful parse changes state to stopped.
- resume(): requires stopped state; sends c and consumes its acknowledgement. State becomes running. No program-counter argument is accepted.
- observe_stop(): consumes one asynchronous stop packet from running state, then changes state to stopped.
- breakpoint(kind,address,length=1,insert=True): requires stopped state and an exact allowlisted tuple. Z/z insertion/removal expects OK and tracks only acknowledged simulated installations.

Controls never retransmit their command after NACK, timeout, disconnect or malformed/checksum response. An uncertain outcome latches state uncertain and refuses further controls; there is no recovery or live retry switch. An explicit simulated breakpoint error is conservatively treated as uncertain. No production cleanup claim is made.

Memory/register writes, program-counter changes and guest calls are not implemented in any mode. There is no public arbitrary-command sender. Private parsing helpers are implementation details, not an authorization interface. Exact fixture types prevent accidentally supplying an external transport; this is a scope guard, not a security sandbox against someone rewriting or monkey-patching Python.

## Scope and completion

Only synthetic in-memory protocol behavior is testable here. The independent test file and result report, supplied separately, define which cases have actually passed. No runtime compatibility or safe diagnostic session is implied by passing fixtures. Any future connection backend, real pause/breakpoint operation or diagnostic input preparation requires separate review and authorization.
