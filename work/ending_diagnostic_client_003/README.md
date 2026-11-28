# Offline diagnostic client protocol fixture 003

Continuation of frozen 002. Its exact 13 authored files, including regression tests and prior lineage, are preserved in lineage_002 with SHA256 values in lineage_pins.json. The original 002 package is unchanged. This package is a synthetic protocol preparation artifact, not a game patch or live debugger.

This package exercises protocol parsing against synthetic bytes. It cannot connect to xemu or another service. It has no socket, network, process, file-backed transport, backend registration, command-line live mode, or live-enable flag. Importing the module performs no I/O. It reads no game, ISO, HDD, EEPROM or configuration files.

This is not a verified live debugger. Actual xemu transport support, negotiated register layout, breakpoint implementation, guest-thread awareness and independent diagnostic storage remain unverified. Installing GDB is not mandatory: a validated standard-library client is one possible future design, but this package does not supply a live backend.

## Public fixture API

- FixtureTransport(events): events are exact bytes objects, TIMEOUT or DISCONNECT. Partial chunks are consumed bytewise. Exhausted input produces FixtureTimeout. sent records outgoing bytes. No real clock waiting or external I/O occurs.
- Limits: immutable positive packet, expansion, memory, XML, chunk and retry bounds. Defaults: packet 4096, expansion 16384, memory read 256, XML 32768, chunks 64, attempts 3.
- frame(payload): RSP framing, escaping and checksum over escaped wire bytes.
- decode_payload(wire,limit): bounded RSP escape/RLE decoding. Invalid counts, malformed escapes and oversized expansions fail.
- RSPClient(transport,limits): accepts only an exact FixtureTransport. Strict acknowledgement mode; no no-ack negotiation, arbitrary commands, remote code execution or target writes.
- negotiate('i386'): qSupported, required PacketSize and qXfer target.xml support, bounded chunked XML retrieval, exact i386 architecture and contiguous inline register description. The schema must include eax, ebx, ecx, edx, esp, ebp, esi, edi, eip and eflags, each exactly 32 bits, and fit the negotiated packet size. Only the exact source-known XML preamble/DOCTYPE and literal unbound xi:include of i386-32bit.xml are accepted. The known DOCTYPE is stripped without resolving it. The annex travels only through simulated RSP qXfer, never a filesystem/URL/DTD fetch. All entity references, arbitrary annex names, namespace repairs, mixed or nested includes and unrecognized constructs are rejected. The included feature must match the pinned 7,372-byte source/executable-derived SHA256 exactly. No captured live response or runtime compatibility is claimed.
- read_memory(address,size): bounded 32-bit virtual address range, exact returned hex length. The method does not establish physical translation or image identity.
- validate_identity({address: expected_bytes}): compare one to eight bounded, caller-supplied fixture ranges. Success identifies only those bytes, not the whole image, source atlas or guest thread. No actual game constants are embedded.
- read_registers(): exact negotiated register-packet length; unavailable registers encoded with x are rejected rather than invented.
- read_stop(): retired and fails closed without sending. Outgoing ? is forbidden even at the internal command boundary because the pinned stub removes breakpoints and emits synthetic T05. Pure parse_stop supports received S and T bytes with expedited hex register fields and opaque thread tokens. Unsupported fields fail closed. The returned guest_thread_identity is always None: a remote CPU/thread token is not an Xbox scheduler identity.
- QMPClient: bounded newline JSON, duplicate-key rejection, strict numeric version/response IDs, greeting then qmp_capabilities, and query_status only. Bounded asynchronous events can be skipped. No arbitrary QMP/HMP commands, input, reset, dumps, stop or cont are exposed.

RSP acknowledgement NACK retries and corrupt response retransmission requests are bounded for read-only queries. Timeouts/disconnects raise immediately, not after real-time waits. This implementation has no automatic reconnect. An unrecovered public protocol/read/schema/identity error permanently poisons the client: negotiated/identity/schema or QMP-ready flags are cleared, and every subsequent public operation is rejected before sending bytes. Re-negotiation cannot revive that client. Control uncertainty also poisons its underlying RSP client. Discard the entire fixture session after any such error; no automatic reconnect or resynchronization is provided. Local invalid argument errors are deliberately conservative and also poison the public reader session. Recoverable checksummed-read NACK handling within its bounded retry loop does not poison a successful operation.

## Explicit simulation-only controls

SimulationGrant defaults to denial. Set simulation_only=True and separately grant pause and/or resume. The immutable breakpoint allowlist contains exact (type,address,length) tuples; only types 0 and 1 with length 1 are accepted for this x86 formatting exercise. These labels do not prove guest INT3 insertion, hardware breakpoints, host translation-block behavior, or live support.

SimulationController(client,grant=None) requires an exact fixture RSP client with negotiated schema and successful bounded fixture identity comparison. Its state starts unobserved.

- pause(): explicit simulated interrupt byte 0x03, then one stop response. Successful parse changes state to stopped.
- resume(): requires stopped state; sends c and consumes its acknowledgement. State becomes running. No program-counter argument is accepted.
- observe_stop(): consumes one asynchronous stop packet from running state, then changes state to stopped.
- breakpoint(kind,address,length=1,insert=True): requires stopped state and an exact allowlisted tuple. Z/z insertion/removal expects OK and tracks only acknowledged simulated installations.

Controls never retransmit their command after NACK, timeout, disconnect or malformed/checksum response. An uncertain outcome latches state uncertain, poisons the underlying RSP session and refuses further reads or controls; there is no recovery or live retry switch. An explicit simulated breakpoint error is conservatively treated as uncertain. No production cleanup claim is made.

Memory/register writes, program-counter changes and guest calls are not implemented in any mode. There is no public arbitrary-command sender. Private parsing helpers are implementation details, not an authorization interface. Exact fixture types prevent accidentally supplying an external transport; this is a scope guard, not a security sandbox against someone rewriting or monkey-patching Python.

## Scope and completion

Only synthetic in-memory protocol behavior is testable here. The independent test file and result report, supplied separately, define which cases have actually passed. No runtime compatibility or safe diagnostic session is implied by passing fixtures. Any future connection backend, real pause/breakpoint operation or diagnostic input preparation requires separate review and authorization.

## Preserved revision 002 safety fixes

Changes close three recorded draft gaps: irreversible session invalidation after failed reads, exact 32-bit i386 core widths, and the bytes-regex escape warning. QMP response IDs require exact integers (not booleans or floats), duplicate keys and nonfinite JSON (including nested exponent overflow such as 1e400) are rejected, and these earlier fixes remain subjects of independent regression tests. Public diagnostic methods never accept network transports or real-target control grants. Test results and independent review, when present, apply only to their pinned source hash.

Additional reviewed rejection boundaries: duplicate T stop fields cannot overwrite prior fields, and the internal memory-query formatter enforces the same bounded range/size policy as read_memory. Private helpers are not a public command interface.

## Remaining preparation limits

QMP implements only greeting, qmp_capabilities and query-status, not query-commands or query-qmp-schema discovery. XML definitions may be the retained inline fixture subset or the single exact pinned i386-32bit.xml annex. All other includes remain unsupported. The default 256-byte per-read bound is not an aggregate observation event/time/candidate budget. A full observation controller with those aggregate policies is absent. Identity comparison is limited to caller-supplied fixture byte ranges; actual017 identity, atlas identity and guest-thread identity are not verified. No live transport or compatibility is implied. Internal control formatting also enforces grants, allowlisted Z/z tuples and state transitions, so it cannot be used to format arbitrary memory/register writes.

## Revision 003 XML contract and intervention caveats

The source contract is pinned in source_contract_pins.json, from work/xemu_rsp_static_contract_001. embedded_i386-32bit.xml has SHA256 79cc5899bf4232344dec4efaca01c06d2283ffb7ae1cb4e9005ebcd0a63b7e9a and includes 50 registers totaling 344 bytes. It contains comments and flag/vector/union definitions; these are accepted only under the exact annex byte hash, without evaluating type definitions. The source-derived illustrative target document is not a captured runtime reply.

There are at most two documents and one include level. Limits.xml and Limits.chunks apply to their combined transferred bytes/chunks. The local packet cap remains 4096 even if a fixture advertises source-shaped PacketSize=20020 (hexadecimal, 131104 decimal). Requests remain at most 1024 payload bytes per chunk. A different annex, altered source XML, target shape, byte budget or chunk budget fails negotiation and poisons the session. No broad XML or target profile expansion is included.

Pinned source establishes that opening the debugger transport itself pauses the VM. Its ? handler emits synthetic T05 and removes CPU breakpoints; T05 must not be described as a preserved historical stop cause. Detach D removes breakpoints and may resume the process. Therefore attachment/discovery is not passive, and this client does not send ? or D. Simulated pause, resume and breakpoints remain explicitly granted, effectful operations with no uncertain-command retries. No transport attachment occurred here.

003 tests must retain the applicable002 rejection suite while replacing former ? query expectations with explicit rejection and pure received-stop parsing. Passing source-shaped fixtures does not establish a live endpoint, guest-thread identity, resource lifetime or a safe observation session. The full observation controller and aggregate event/time/candidate policy remain absent. Independent003 test/review results, when supplied, bind their exact current source hash only.

Target/inline XML comments are deliberately unsupported. Comments are removed only from the whole-document SHA-bound source annex, preventing malformed markup from being repaired into valid tags or includes.
