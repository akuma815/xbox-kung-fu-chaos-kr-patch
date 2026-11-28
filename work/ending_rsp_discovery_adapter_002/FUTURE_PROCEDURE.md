# Future first-discovery procedure, not authorization or an executed run

Do not turn this document or a synthetic test record into permission to run.
This assignment is offline/file-only, so it does not perform runtime actions.
The parent coordinates the applicable user authorization, storage and runtime
scope. The source request '로컬 사용 가능하니 다시 진행하자' resumes project work;
this package neither expands nor cancels that authorization. No actual runtime
admission ticket or approval JSON is fabricated or pre-populated.

## Before considering runtime

1. Establish an authorized clean independent HDD plus EEPROM pair and prove
   the intended pairing/format for this game. The historical cache-excluded HDD
   clone may contain user saves and is not an approved clean base. Do not read,
   hash, copy, overlay or fall back to original/active HDD or existing EEPROM.
2. Review the exact final package hashes and independent offline review. Verify
   the pinned xemu executable matches SHA256
   7da537938ea2ac09f894186ba793c9ae51dff37c95903b0002273b8d363818b7.
   Review a changed executable/source separately, never relax the hash gate.
3. Prepare an exact dedicated instance directory with distinct executable,
   configuration, HDD, EEPROM, ISO, BIOS, bootrom and log paths. Lexical containment
   in the adapter is not proof of resolved paths or clean provenance. The separate
   preparation review must resolve junction/reparse/hardlink/backing-chain aliases,
   protect active files, inspect the exact configuration and establish all paths
   actually consumed. No preparation is performed by this adapter.
4. Coordinate UI, graphics, audio, game navigation and storage independently.
   The source-derived -config_path and -gdb options are not proof of complete
   isolation. Do not use default -s, wildcard listeners, headless assumptions or
   unverified environment variables as isolation mechanisms.
5. Agree on the exact disposable-process cleanup policy before connection. TCP
   connection pauses the VM; closing does not restore it. This package cannot
   resume, detach, stop, kill or otherwise clean up a guest/process. Any such
   later action needs its own applicable authorization and verified identity.

## Valid task scope and a fresh internal admission ticket

The runtime operator checks the user's request and any valid authorization the
parent forwards. The applicable scope must cover this isolated diagnostic,
connection-caused VM pause/timing change, two-document discovery, transport-only
closure and the separate cleanup plan. Ask only if authorization is missing or
the material risk, scope, data or storage destination changes. Do not require the
user to approve each internal PID, FILETIME, port or implementation detail anew.

The trusted controller binds that existing valid scope to the actual executable
hash, launch identity, retained process/PID and creation FILETIME, exact IPv4
127.0.0.1 port and dedicated paths. It issues ScopeEvidence with the real message
reference/digest immediately before the attempt. This ticket is not permission by
itself. No remote hostname, localhost DNS resolution or port search is allowed.

The 60-second age check and maximum 120-second declared validity are internal
ticket freshness checks. They are not expiry of user permission and do not demand
a user reply within 60 seconds. A changed or expired launch ticket is rejected;
the operator may bind a fresh ticket under still-valid user authorization without
requesting approval again when the action's material scope has not changed.
Once an attempt claims a retained Popen, that object is consumed even if it fails.
Do not reconnect to that same instance by issuing another ticket.

## One bounded attempt after all independent gates are satisfied

1. The separately authorized controller starts exactly the dedicated instance and
   retains its original subprocess.Popen object/handle. Startup is not implemented
   by this adapter. Do not substitute a PID found through enumeration, a process
   opened by PID, an existing user's xemu or another controller's stale record.
2. Construct the concrete WindowsOwnedBroker from that retained object and the
   verified task-scope/storage evidence and fresh internal ticket. Use the production Win32/socket
   implementation, never fixture injection for a runtime claim. The backend checks
   the retained handle's PID, creation time and executable identity plus the exact
   explicit listener owner. It requires exact retained argv: the dedicated
   executable, -config_path and exact config path, -gdb and tcp:127.0.0.1:PORT,
   without extra flags. It rejects any other active endpoint connection.
   Failure means no connect and no search/retry.
3. Invoke DiscoveryAttempt.run once. It verifies immutable parser pins and fresh
   admission before channel opening. The owner rechecks identity before connection;
   after connection, verify the actual local/peer TCP tuple's server-side owner
   and retained process before sending any packet. Opening already has possible
   pause effects even if this second check fails.
4. Send the sole qSupported query, record its actual response, then fetch only
   target.xml and the exact whitelisted annex with bounded offsets/chunks.
   Preserve actual returned raw bytes, code/input hashes, identity fields,
   provenance, timestamps and intervention events locally. Never substitute the
   source fixture for a missing response or claim an actual register read.
5. Reject unexpected ACK/packet/XML/owner/time state immediately. No '?' polling,
   breakpoint clearing, detach D, retransmission, auto-reconnect or recovery
   control is permitted. On connection failure retain the uncertain-side-effect
   record. On every returned channel, close only that transport; record close
   success/failure without claiming a VM state restoration.
6. Report one of: admission rejected/no connect; connection or protocol outcome
   uncertain; exact first discovery passed; or closure uncertain. Apply the
   separately approved disposable-process cleanup policy outside this adapter.
   Even exact discovery success is not full diagnostic readiness or localization
   proof. Further guest reads, controls and observation need separate scope/review.

## Minimal launch-owner contract and call example

There is no launcher here. The separately authorized runtime controller retains
the original subprocess.Popen from its own dedicated launch. Its args must be
exactly `[dedicated_executable, '-config_path', dedicated_config, '-gdb',
'tcp:127.0.0.1:PORT']`. The adapter does not adopt an already-running user's
instance, open a process by PID, create/repair storage or alter a launch config.

The controller supplies:
- `retained_popen`: that original object, matching the approved dedicated launch.
- `admission_ticket`: ScopeEvidence with the actual OwnedInstance and current
  internally issued times, bound to the applicable user-message reference/digest.
- `verify_preparation(process, evidence, digest)`: trusted controller verification
  of the existing task scope, its own launch record and independently verified
  effective config/storage. It returns PreparationProof with the matching instance
  and digest, real record references, current observation time, runtime provenance,
  fresh_dedicated_launch=True, existing_user_instance=False and
  final_paths_and_storage_verified=True. These are results to verify, not defaults
  to fill merely to unlock connection. No such records are created by this package.

The minimal future call, after those concrete values exist, is:

```python
from discovery_adapter import DiscoveryAttempt
from windows_owned_transport import WindowsOwnedBroker

broker = WindowsOwnedBroker(retained_popen, verify_preparation)
attempt = DiscoveryAttempt(broker, admission_ticket)
result = attempt.run()  # EFFECTFUL: exactly one future TCP connect can pause xemu.
```

This example was not executed. On any exception retain attempt.events and its
exception chain, then follow the externally coordinated cleanup plan. Do not
repeat the call, reconstruct a broker around the same process, or send detach.
The immediate next runtime step is this one bounded discovery only after separate
HDD/EEPROM/config readiness and applicable scope are established. No additional
generic debugger framework or more fixture-only implementation is a prerequisite.

## Source anchors

The exact pinned files are retained in ../xemu_rsp_static_contract_001/official_source.
gdbstub__system.c:85-105 gives open/close callback semantics; its gdbserver_start
adds TCP server=on,wait=off,nodelay=on. gdbstub__gdbstub.c:354-409 constructs the
two-document description;1672-1766 advertises PacketSize/features and emits bounded
escaped qXfer chunks; 2041-2055 makes '?' effectful; 1010-1047 makes D effectful.
source_retrieval.json records the upstream URLs and exact source hashes. Those
source facts are static evidence, not an observed running endpoint.
