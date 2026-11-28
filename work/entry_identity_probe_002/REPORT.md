# Entry identity probe 002: start paused

2026-11-10. FILE-ONLY NARROW REVISION; NO RUNTIME.

## Change

Preserve entry_identity_probe_001 and its reviewed freeze unchanged. This002 adds explicit -S to both the future controller argv and the broker's exact retained-process argv check:

[executable, -config_path, private_config, -gdb, tcp:127.0.0.1:port, -accel, tcg, -S]

Both production modules differ from001 by this single appended argument only. READINESS's expected suffix agrees. START_PAUSED_DIFF.patch contains the before/after changes and focused fake-test changes. INTEGRATION_DIFF.patch and BASELINE_REPORT.md are historical001 baseline records, not002 delta claims.

The fixed protocol, discovery/ownership scope validators, identity manifest, seven96-byte reads, final24-byte entry reread, insertion/removal ledger, deadlines, no-retry policy and cleanup are unchanged. entry_probe.py and discovery_adapter.py are byte-for-byte identical to001.

## Source reason and limits

work/xemu_breakpoint_contract_001/STARTUP_ADDENDUM.md and startup_source_retrieval.json bind the source justification at commit fc24584ce88f0915ad7f04775bb7712c2e3f49ee. system/vl.c handles -S by setting autostart=0 and suppresses normal-startup qmp_cont when autostart is false. The inspected UI initialization path does not automatically resume execution. This avoids the source-identified race where guest entry could pass before the owned loopback listener is ready and the entry trap is installed.

This is source-supported startup preparation, not measured behavior of the installed executable. -S does not promise an unsolicited RSP stop packet, identify the guest, or prove boot/breakpoint success. No UI pause/resume, monitor control, snapshot/migration or extra input is introduced. The same one plain c remains the first intentional guest resume after acknowledged entry-trap insertion.

## Focused tests

Four fake-only test groups passed:

- Complete fixed sequence over the concrete new broker with in-memory socket/API/process doubles, both whole and fragmented writes, then original-handle fake cleanup.
- Before any fake connection, reject missing accelerator/-S, -accel tcg without -S, different accelerator, duplicate -S and reordered argv.
- Default unprepared controller remains blocked without reaching verifier or launch.
- AST inspection confirms controller and broker both have exactly eight argv elements and matching [-accel, tcg, -S] tails.

The seventeen-group001 test record is retained separately as baseline_test_results.txt; it is not represented as newly rerun. The protocol did not change, so no duplicate generic suite was required. Run the selected tests listed in test_results.txt through unittest, or run verify_package.py for source/dependency and file hashes.

## Future handoff

Use this002 package freeze and the new owner_controller.py/windows_owned_transport.py hashes in the separately reviewed fresh-input binding and one-shot activation. Keep explicit -accel tcg and -S in both the controller invocation and owned broker verification. Preparation and activation are outside this file change; READINESS remains blocked and no activation is included.

Only new002 code, reports, pins and fake tests were written. No emulator, Win32/TCP operation, real socket/API, UI/audio/input, config or writable storage copy/read/change, full ISO copy, cloud transfer or product patch/build occurred. Existing001 files and freeze reverify unchanged. No denied or uncertain external action occurred. Actual startup and entry identity remain runtime-unverified.

The parent source report gained the startup addendum reference after001 was frozen. This002 input pin follows that current report;001 implementation files and its historical input pins remain untouched. The new source addendum itself is separately pinned.
