# First xemu RSP discovery adapter 002

Revision 002 fixes only callback-time freshness ordering in the Windows broker's
_authority method. See REVISION.md for the exact change, preserved inputs and
launcher pin migration. No protocol or live-operation scope is expanded.

**Offline preparation only. No xemu execution, process discovery, socket, port
binding, UI operation, game/storage access, installation or upload was performed.**
Storage and launch readiness belong to the separate isolated-launch package.
This correction does not read or reverify runtime assets and does not replace
those separate readiness and authorization checks.

This is a new package. Frozen ending_diagnostic_client_003, its retained lineage,
the diagnostic plan and the static source contract remain unchanged. input_pins.json
binds the 46 existing input files. No runtime authorization record is included.

## Small implemented scope

- discovery_adapter.py handles one qSupported followed by bounded qXfer retrieval
  of target.xml and i386-32bit.xml. Only the exact source-derived target document
  and SHA-bound 7,372-byte annex are accepted. The two documents total 7,519 bytes.
- The captured documents are replayed through a newly created exact
  frozen003 FixtureTransport. Frozen003 receives no live channel or live backend.
  Its source and freeze manifest hashes are checked before any connection attempt.
- windows_owned_transport.py supplies a future Windows binding around an exact
  retained, separately launched subprocess.Popen object. It does not launch xemu
  or acquire a process by PID. Its retained argv must be exactly the dedicated
  executable, -config_path plus the dedicated config, and -gdb plus the explicit
  tcp:127.0.0.1:PORT. Additional options require separate review. See its tests
  and the future procedure for bounds.
- Import and normal CLI are non-connecting. CLI arguments, including live/connect
  flags, are rejected. Explicit in-process runtime use requires a fresh internal
  admission ticket referencing valid scope and the concrete owned-instance
  binding. There is no port scan,
  arbitrary host, automatic reconnect or generic debugger command interface.

Outgoing commands are only qSupported:qXfer:features:read+ and qXfer:features:read
for the two exact annex names. The only unframed outgoing byte is successful
response ACK, `+`. No initial `?`, detach `D`, interrupt, continue, step,
breakpoint, memory/register read/write, QMP/HMP, monitor, guest input or kill
command exists in the discovery engine.

## Intervention and failure semantics

Pinned source gdbstub/system.c:85-105 calls vm_stop(RUN_STATE_PAUSED) on channel
open. Discovery is an execution/timing intervention even before a packet is sent.
gdbstub/gdbstub.c:2041-2055 makes `?` remove breakpoints and emit synthetic T05.
Its lines1010-1047 make `D` remove breakpoints and potentially resume execution.
Neither is cleanup and neither is sent.

The examined gdb_chr_event switch has no explicit close/resume handler. A socket
close is not proof of resumed, safely stopped, restored or unchanged execution.
The adapter closes only its own channel without RSP cleanup and records VM state
as unobserved. A separate approved owner must resolve the disposable process
afterward. No process termination/resume policy is invented here.

Any failed admission consumes that attempt. Any uncertain open, partial send,
timeout, EOF, NACK, checksum error, unsolicited packet, schema mismatch or close
failure ends it permanently. No retransmission, resynchronization or reconnect
is attempted, including after benign-looking errors. A possibly effected open
is recorded before calling the connection API. Close failure prevents success.
The concrete owner also prevents reusing the same retained Popen for another
claim in the current controller process. See the remaining limitations below.
It rejects another active server-side connection before connecting and requires
only its exact established reverse tuple afterward. The private transport also
checks the outgoing discovery-only grammar, checksums and partial-send suffixes.

## Limits and evidence

Default wire packet cap 4096, maximum decoded response 4096, aggregate XML 16384,
XML chunks 32, aggregate received wire bytes 65536, single I/O 2 seconds and total
discovery 15 seconds. Limits have conservative hard maximums. XML chunk lengths
reserve worst-case binary escaping; offsets count decoded bytes, not wire bytes.
Partial sends/receives are handled without replaying any completed command.
Close gets a separate 2-second budget. Socket timeouts and cooperative overall
deadlines are not a guarantee against an uninterruptible Windows kernel call.

The qSupported advertisement is parsed conservatively; only PacketSize and
qXfer:features:read are required. Multiprocess/no-ack features are not enabled.
No XML DTD/entity/file/network resolution takes place. A byte change in target
or annex fails rather than silently adopting a new architecture or register map.
Passing discovery identifies only those negotiated bytes. It establishes no
guest image identity, Xbox thread identity, renderer path, storage safety,
breakpoint semantics or complete diagnostic readiness.

All tests here use injected in-memory dependencies. Fixture outputs are labeled
as such, not saved as live evidence. Final test/review reports apply only to their
recorded code hashes. No claim of Windows API, xemu, HDD or EEPROM runtime
verification follows from these tests.

## Local offline validation

From this directory, run `python -B -W error -m unittest discover -v`.
Normal CLI `python -B -W error discovery_adapter.py` only prints offline status.
Do not run a runtime entry as a test. No socket/loopback-server test is provided.

## Explicit boundaries

ScopeEvidence is an internal admission ticket referencing user permission, not
self-authenticating proof. A caller cannot manufacture authority by filling its
fields. The future operator must verify the applicable user/parent-provided
authorization and independent storage preparation, then bind the ticket to the
actual owned launch. Its 60/120-second checks constrain ticket freshness, not
user-consent lifetime or the time allowed for the user to respond. The
backend's trusted approval verifier is a narrow authorization integration, not a
replacement for those checks. No actual runtime ticket or preparation-verifier
result is created here.

Python objects and dependency injection are not a hostile-code sandbox. The
target threat is accidental attachment to an existing user xemu, stale/reused
PID, changed executable, wrong port owner, path/config mix-up, stale scope and
unsafe error recovery. A compromised local host or caller rewriting the code is
outside this model. TCP peer metadata is not cryptographic process identity;
pre/post retained-process and owner-table checks bound but cannot atomically
eliminate every local race before the TCP open's pause side effect.
