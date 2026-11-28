# Independent FILE-ONLY review: isolated xemu launch 001

Verdict: PASS for FILE-ONLY preparation and controller review after both narrow corrections. Runtime remains unexecuted and blocked pending parent scope coordination. This review does not authorize a launch.

## Evidence scope

Inspected controller, preparation scripts, private configuration, manifests, frozen adapter contract, and retained exact-version source. Independently rehashed all seven private inputs including ISO017; checked file size, distinct device/file identity, single hardlink, reparse-free ancestors, writable HDD/EEPROM, readonly ISO/BIOS/MCPX, and standalone QCOW header with no backing reference and zero snapshots. ASSET_RECHECK.json records those results. Source snapshots agree with SOURCE_PINS and the required fc24584ce88f0915ad7f04775bb7712c2e3f49ee URLs. Existing input/config source has an explicit v0.8.136 addendum; its separate older v0.8.139 tag record is not the version evidence used here.

Static inspection first established owner_controller import/default path inert. Independently invoked default status-only CLI and rejection of --run, with Python bytecode writing disabled. No xemu launch, Win32 process/TCP probe, socket, game/UI/audio/input operation occurred. No protected original/current/historical HDD, EEPROM, save-state or installed xemu.toml was read or hashed. The 51-test protocol package was not duplicated or rerun.

## Concrete boundary findings

The adjacent authored xemu.toml enables portable base-path selection (settings source 51-91), while explicit -config_path selects that same private configuration. Absolute sys.files paths select only the dedicated copied firmware/HDD/EEPROM/ISO. Snapshot metadata opens the configured HDD and its block backend; no external snapshot path or load command is supplied. Working directory confines relative xemu.log; stdout/stderr are exclusive-created private outputs. App shader caching is disabled and its base path is private. No guessed isolation environment variable or fallback to user config is used.

Volume_limit=0 is grounded in SDL stream gain, not a promise of no device initialization or system sounds. Empty Xbox bindings, auto_bind=false, background_input_capture=false, net.enable=false and update checks disabled are explicit. Focused SDL GUI input, visible window/dialog/focus effects, GPU/driver contention and ordinary OS/driver cache writes remain residual limits, not reasons to demand total-machine noninterference.

The controller's one-second grace is not port probing. Exact dedicated executable/config and tcp:127.0.0.1:43217 form its only argv. The original Popen is retained, identity verified through that handle, one frozen DiscoveryAttempt runs, and only that owned verified handle can be terminated/waited/closed. No reconnect, resume, detach D, ?, guest access or kill-by-name/PID sweep is added. Five-second wait and protocol deadlines are cooperative; host calls are not forcibly preemptible. Callback evidence must be real current scope and preparation references. Ticket age is internal freshness, not per-PID user reapproval.

## Corrections requested

1. Runtime record-write failure must not skip owned-process cleanup. Original finally path called save() immediately before terminate(), so I/O failure could leave the owned VM alive/paused.
2. Module cache must not bypass frozen adapter binding. Original sys.path insertion plus ordinary imports could reuse earlier same-name modules even after checking the intended files.

## Exact remaining runtime step

After final file review and parent verification of applicable current scope, release only the documented readiness blockers, bind real scope/preparation records, and make one local owned isolated launch and one bounded two-document loopback discovery. Connection itself may pause the VM; closing transport does not restore it. Terminate/wait/close only the retained verified disposable instance. Preserve truthful partial results and cleanup uncertainty, do not retry or adopt its modified storage. Boot/locking/graphics readiness, actual endpoint responses and absence of runtime interference remain untested.

## Final correction verification and pins

Both requested corrections are resolved. Inspected and independently reran the two focused fake regressions: actual extracted cleanup terminates, waits and closes its fake retained handle despite three simulated record-write failures; all four cached-module cases fail closed. The loader compiles the exact source bytes it has just hashed. No adapter or Windows API was instantiated by these tests. This is narrow regression evidence, not a real launch result.

All entries in final PACKAGE_FREEZE.json independently rehashed successfully, including the dedicated input files. Final freeze SHA256: 319cda58df85e983393f3629d01b5f028cfeddaf867ef0e4ee7ab3fc9a735290. Controller SHA256: b3217096444a0b286928fc76ce766a6317c54efb088e68b915e0a83eae49f6a3. Full final file pins are in REVIEW.json. Prior freeze 0ba7907fbd546f2db1f772873c2d2f90efa195689e0f991b9a52665c234c312a is preserved and verified in producer history/pre_review_001.
