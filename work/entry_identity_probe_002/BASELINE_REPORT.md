# Entry identity probe 001

2026-11-10. FILE-ONLY IMPLEMENTATION, FAKE TESTS ONLY. No runtime claim or authorization.

## Result

A concrete new owned-channel protocol and Windows lifecycle version is implemented. The frozen discovery002 and launch003 files remain unchanged. Seventeen focused unittest groups exercise the protocol and its new concrete broker with in-memory socket/API/process doubles. Import/default CLI never launch or connect. READINESS deliberately blocks run_once; no activation or new storage has been prepared.

- entry_probe.py: actual discovery on the same channel, pinned parsers, exact finite entry sequence, per-call and total deadlines, one-shot phase admission and owned-site ledger.
- discovery_adapter.py: copied ownership evidence types/validators with new explicit entry scope and 120-second admission ticket bound. No generic/discovery runner is carried forward here. Ticket freshness is internal admission bookkeeping, not a new per-PID user approval requirement.
- windows_owned_transport.py: separate copied broker preserving original retained-handle identity, fresh storage proof, exclusive listener, established connection ownership, no reconnect, partial-write suffix tracking and cleanup-on-open-failure. Exact launch argv adds -accel tcg. After verified discovery, arm_entry admits only the fourteen ordered commands below, plus one response ACK per command. Only the pending c receive can wait up to60 seconds; other I/O stays bounded to2 seconds in the probe.
- owner_controller.py: new inert copy of003 startup/readiness/cleanup path. Verifies new package files and executes verified snapshots of all three runtime modules without cached imports; binds selected ISO017 SHA independently; records actual provenance only on the concrete runtime path; final success is downgraded if original-handle exit/cleanup is uncertain. cleanup_owned is factored for fake tests.
- test_entry_probe.py / test_owned_integration.py: protocol errors, uncertainty, fake concrete transport and cleanup tests. No production API invoked by tests.

## Exact finite operation

1. The future controller validates unused prepared private assets and current scope, launches exact [exe, -config_path, private_config, -gdb, tcp:127.0.0.1:port, -accel, tcg], observes bounded startup and claims one retained process/listener/connection. No old instance/storage is reused.
2. Reuse pinned discovery002's XML negotiation and pure003 frame/stop parsers over that same channel. Metadata must be the actual received pinned target/7372-byte annex, 50 registers/344 bytes. Derive EIP's four-byte offset32 from that received metadata; retain only the metadata digest/layout facts.
3. vCont? -> exact vCont;c;C;s;S; qqemu.PhyMemMode -> 0. No initial unsolicited stop is assumed.
4. Z1,1d8cb0,1 once; require ACK plus OK. Ledger becomes insertion_uncertain before any send and installed only after a fully validated/ACKed OK. No Z0, duplicate, retransmission or fallback.
5. Exactly c once; ordinary command ACK then at most60 seconds for a natural T05thread:<opaque vCPU>; no immediate OK, interrupt, heartbeat/query or guest I/O while running. Any error/timeout ends this attempt. Probe total90 seconds, discovery15, startup15, cleanup wait5. Cooperative OS/file validation may exceed its budget before being detected; no preemptive watchdog is claimed.
6. Exactly g, require688 hex characters (344 bytes). Decode/retain EIP only, discard other values. Require EIP0x1D8CB0 with no subtraction/repair. T05 metadata alone never identifies the intended hit.
7. Exactly seven manifest reads in order, 96bytes: m1d8cb0,18; m136722,25; m1f558c,9; m1947e9,4; m1a163e,9; m1833fd,7; m1f28d5,6. Missing/error/wrong bytes abort immediately. No masks, arbitrary addresses, pointer chasing, certificate/header reads or alternative mapping. Complete set goes through pinned validate_capture.py in one stopped epoch.
8. Exactly z1,1d8cb0,1 once; require ACK plus OK, ledger cleared_acknowledged. Reread only entry24 bytes (m1d8cb0,18), compare to the earlier captured bytes. Total selected guest memory120bytes including this post-removal sample; only96bytes contribute to identity. No final resume, no second breakpoint, no EN trace.
9. Close transport, then terminate/wait only the original verified process handle, on success and every failure. An uncertain insertion/removal remains uncertain in the recorded ledger even after process exit. Close/termination does not substitute for acknowledged z1 removal. Cleanup failure prevents overall success.

## Source and claim binding

Manifest SHA25671a64c1a80eab150cc63dc8b4961d330db04f59a39baca2eb8477cf27698693e; selected XBE SHA2561cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce; selected ISO017 SHA25636322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4. The controller requires the separate prepared ISO hash entry and hashes its bytes at the future preparation gate; the seven-read fingerprint does not establish full XBE/ISO identity. This file-only task did not rehash/copy the ISO or read game data.

Pinned xemu fc24584ce88f0915ad7f04775bb7712c2e3f49ee TCG Z0/Z1 both use the same host CPUBreakpoint/BP_GDB list, without guest INT3/architectural DR writes. Source facts remain static, not actual breakpoint results. Source files and original packages are linked/hash-checked in input_pins.json. Future sampled equality proves only those24 sampled code bytes unchanged across removal, not every guest byte, no-timing-effect execution, or guest Xbox thread identity. The opaque thread token is a vCPU token; guest_thread_identity remains null.

Synthetic result status is SYNTHETIC_ENTRY_SEQUENCE_PASS. The concrete future controller may label actual observed entry/fingerprint/removal ENTRY_IDENTITY_REMOVAL_OBSERVED only when protocol passes; uncertain owned exit changes it to UNRESOLVED_CLEANUP. Identity observation provenance is recorded consistently even if subsequent removal fails. No EN transaction, frame, release or localization completion follows.

## Remaining future integration/activation requirements

The broker and controller changes are code, not a TODO to build another debugger. No live activation exists. Before any runtime, independent review must approve exact final package bytes, current lifecycle/control scope and prepared input binding. Provision a genuinely new private instance, never consumed001/003. Create a future PREPARED_ASSETS.json and concrete READINESS paths/port from authorized fresh-source preparation, verify no aliases/backing/snapshots or preexisting output, exact executable/config paths, and full ISO017 hash. A separately reviewed activation must pin PACKAGE_FREEZE.json and supply the trusted conversation/preparation verifier to run_once; clearing readiness blockers alone cannot prove authorization. Preparation-specific files will need a separate reviewed binding because current package readiness is intentionally blocked. No ISO copying or writable storage read happened now.

Existing003 readiness/startup code was reused, not rerun. No UI/audio/input, sockets, TCP-table/Win32 operations, emulator process, user/used HDD, EEPROM, save or config was accessed. No cloud game/BIOS transfer, product patch/build or generic debugger is added. No action was denied or has uncertain external effects; all reported uncertainty cases are invented fixtures.

## Reproduce without runtime

python -B -m unittest -v test_entry_probe test_owned_integration
python -B verify_package.py

Independent reviewer feedback fixed per-call late-result rejection, buffered-stop deadline checks, snapshot loading of entry_probe.py, and actual capture provenance on later failure. The final independent review belongs to its separate review folder, not this implementation's self-test claim.
