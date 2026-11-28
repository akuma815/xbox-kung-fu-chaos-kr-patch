# Owned xemu listener failure: static findings

## Confirmed boundary

Trial 0e7fe0b50fae437bbd4df31e32a2f030, retained PID 5348, stopped at WindowsOwnedBroker.claim -> _listener, windows_owned_transport.py lines 255-264. Its exception means the decoded IPv4 LISTEN rows at port 43217 with address 0.0.0.0 or 127.0.0.1 were not exactly one row owned by PID 5348 at 127.0.0.1. It does NOT specify zero rows versus wrong owner/address versus multiple rows. The table fetch returned without raising its separate sizing, growth, malformed-table or API errors. The later active-connection predicate was not reached. No TCP connect or RSP command occurred.

The immediately preceding claim attestation passed fresh authority, retained-handle running identity, executable hashing and scope validation. The previous caller-age bug is not this failure. Controller owner_controller.py lines 94-112 sleeps exactly one second after initial identity/hash verification, then performs scope verification, ticket creation and claim. There is no readiness observation before claim. Record start-to-ticket interval is 1.0444881 seconds; start-to-completion is 1.1307761 seconds. These are controller wall-clock intervals, NOT gdbserver timing or exact sample timestamps. Termination/wait/handle closure were intentional; exit code 1 is not spontaneous-crash evidence.

## Startup order from pinned source

Private stderr identifies xemu 0.8.136 and commit fc24584ce88f0915ad7f04775bb7712c2e3f49ee. Private stdout includes the generated exact `-gdb tcp:127.0.0.1:43217` arguments. This confirms forwarding, not completed option parsing or binding.

Existing pinned ui/xemu.c lines 1077-1085 emit the CPU/OS/GL vendor, renderer, version and shading-language markers inside display_very_early_init. Lines 1342-1348 call that function before creating the qemu_main thread. qemu_main calls qemu_init at line 1204. Thus these observed GL markers occur before QEMU initialization, not after listener startup. They prove successful early GL context creation, not completed renderer/game boot.

New pinned system/vl.c lines 3420-3422 registers -gdb as DEV_GDB. Lines 2867-2878 initialize the board and CLI devices before qemu_machine_creation_done; that function invokes gdbserver_start at line 2849 after qdev_machine_creation_done. Significant startup work can therefore remain after the observed GL markers. The geometry-winding line and final base-path line have no timestamp; this analysis does not assign them a precise gdbserver boundary. ui/xemu-settings.cc line 90 is a generic base-path accessor message, not listener-ready evidence.

## Argument and binding assessment

Existing gdbstub/system.c lines 333-380 handles the supplied tcp prefix and appends `wait=off,nodelay=on,server=on`, then calls qemu_chr_new_noreplay. Missing manual server/wait arguments are not a credible defect for this pinned source. chardev/char.c lines 456-481 parses the supplied host and decimal port separately and parses the appended flags; char-socket.c lines 1503-1516 and 1535-1547 preserve them. No port range (`to`) is supplied. tcp_chr_open_server calls qio_net_listener_open_sync (char-socket.c 1251); io/net-listener.c 99-139 and io/channel-socket.c 240-261 perform synchronous listener creation; util/qemu-sockets.c 323-395 resolves the nonempty host and binds/listens on the specified port. Its fallback port loop has one port without `to` (342-344).

Static expectation is therefore an IPv4 loopback listener at 43217, not automatic wildcard binding or a different-port fallback. Successful binding is NOT proven. Failures normally report diagnostics via char.c 763-765 and gdbstub/system.c 377-379; none appear in captured stderr. A fatal error before/around startup is not supported, but an unobserved stall, incomplete initialization or later failure cannot be excluded from this short observation.

## Competing explanations

- LIVE, leading discriminating hypothesis: the one-second claim sampled before gdbserver_start completed. Source order supports plausibility, not measured timing. Logs do not prove gdbserver_start was reached at all.
- LIVE but unobserved: a target-port wildcard row, wrong PID or duplicate/conflicting rows caused the deliberately exclusive predicate to reject. No relevant raw or decoded rows were recorded. Do not weaken exclusivity to make this pass.
- LOW SUPPORT, not conclusively eliminated: native owner-table decoding error. The AF_INET=2, TCP_TABLE_OWNER_PID_ALL=5, six DWORD row layout, 4-byte count offset, little-endian address reconstruction and ntohs(low16) are internally consistent with Windows IPv4 owner rows. Synthetic byte arithmetic yields 127.0.0.1:43217/PID5348 (SYNTHETIC_DECODING.json). This is not a live API test. Existing fixture tests mostly supply decoded TcpRow objects and cannot establish actual native-row contents.
- REJECT as demonstrated cause: missing server=on/wait=off; the pinned stub adds them. Also reject treating the observed exception as a TCP connect refusal, active-client rejection, authority-age failure or proof of a crash.
- UNCONFIRMED: early/late startup error or hang. Logs contain no explicit fatal message and retained identity was live immediately before the sample. That is not proof that initialization would eventually succeed.

## Smallest useful follow-up proposal, not executed

Use ONE separately approved fresh private launch with new writable storage and the same pinned executable/config intent and exact endpoint. Preserve the consumed instance untouched. Before any claim/connect, observe only that retained process handle and the exact approved port for a bounded startup window, for example 100 ms samples for at most 10 seconds. Record monotonic elapsed time, retained process alive/exit status, TCP API result/size/count and ONLY raw plus decoded target-port row fields (including mismatching owner/wildcard rows), plus explicit zero-match samples. Keep broad tables out of persisted logs. Do not inspect/adopt other processes or switch ports.

This should preferably be a listener-observation-only trial, with no socket connect/RSP at all: a later exact owned LISTEN row directly discriminates early sampling from persistent absence without adding connection side effects. Stop at the first exact exclusive owned row, process exit, conflicting/uncertain ownership, API failure, or deadline; preserve logs and terminate/wait/close only the verified original handle under the trial's cleanup approval. Record termination intent separately so final cleanup cannot overwrite it. A new reviewed controller revision would be required; do not edit or retry the frozen failed attempt. If a separate approved discovery trial is desired instead, readiness must be established before consuming the one-shot claim and all existing post-readiness ownership gates must remain.

Interpretation: absent at approximately one second then correct later supports readiness latency; raw/decoded disagreement identifies decoder trouble; wrong/wildcard/multiple rows identify a predicate rejection rather than absence; persistent absence plus startup error identifies the next startup issue. Persistent absence without diagnostics remains a bounded unresolved startup result, not permission to broaden probing or relax ownership.

## Scope and artifacts

This investigation used file reads and official pinned source downloads only. No xemu execution, live process/TCP API, socket connection/bind, UI/audio/input, or original/consumed storage inspection occurred. No runtime controller, frozen package, READINESS or original/current/historical user asset was changed. Only the two permitted private log files were read from the consumed instance. The guessed official context.c source URL returned HTTP 404; no access restriction was bypassed. Source downloads and their hashes are in SOURCE_PINS.json. Findings rely on OUTCOME.json, the exact runtime record, adapter/controller source and pinned xemu source; no game/localization validation is claimed.
