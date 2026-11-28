# Entry identity probe003: launch-wide time budget

2026-11-10. FILE-ONLY COOPERATIVE BUDGET CHANGE. No launch, API/socket or private-storage action.

## Narrow result

The future controller now captures a monotonic timestamp immediately before Popen, checks that it is finite, and derives one absolute launch deadline at start+90 seconds. Startup, verification callbacks, connection, discovery, protocol, transport close and retained-handle cleanup consume this same interval. No separate watchdog, service or generic framework is added.

Only owner_controller.py and entry_probe.py change production behavior. windows_owned_transport.py, discovery_adapter.py, exact -accel tcg -S argv, manifest pins and fixed RSP command order remain byte-for-byte unchanged from002. Existing001/002 packages and freezes remain untouched. LAUNCH_BUDGET_DIFF.patch is the002-to003 delta. Earlier reports/diffs and baseline_test_results are historical evidence, not claims of new execution.

## Conservative allocation

- Epoch: monotonic immediately before Popen. Files/source verification that happens before this epoch does not consume the window-visible runtime budget.
- Startup-ready cutoff: no later than launch+15, including Popen/initial identity work already elapsed. The existing15-second readiness cap is clipped to this absolute cutoff rather than restarted after launch.
- Active-work cutoff: launch+80. Controller checks elapsed before/after postlaunch preparation verification, claim and connect, and inside ongoing broker-verification callbacks. Late callbacks cannot authorize the next operation. If Popen itself overruns, original-handle identity is established for safe cleanup before active work is rejected.
- Probe: at most65 seconds from its start, further clipped to launch+80. Dependency loading, actual discovery (at most15 within this budget), capability queries, insertion, continue, natural-stop wait, register/identity reads, removal and final reread share this deadline. All partial I/O retains the same absolute endpoint. Natural-stop receive is min(60, remaining probe time), never a reset60-second interval beyond the launch cutoff.
- Before another command, including Z1/c/z1, require remaining active-work time. Deadline exhaustion or uncertain partial command immediately ends the sequence without resend/reconnect/repair and proceeds to owned cleanup. No mutation is permitted to consume the reserved cleanup interval by resetting a timer.
- Close: requested at most2 seconds, clipped to the reserved close endpoint launch+82. A failing/reversed/invalid clock never suppresses the close attempt; timing or close uncertainty is recorded. An already-overdue close is attempted with the minimal positive timeout rather than omitted.
- Owned cleanup: verify original process identity and terminate only that retained handle. No disk save or arbitrary callback precedes terminate within cleanup. Exit wait is min(5 seconds, remaining to launch+90). With no wait budget, termination is still attempted, followed only by nonblocking poll; unresolved exit is recorded. Nominal active cutoff80 + close2 + exit wait5 leaves3 seconds for bookkeeping/identity checks. Record elapsed and mark overall unresolved if observed launch-wide elapsed exceeds90.

This is a conservative cooperative design, not a promise to forcibly preempt a blocked Popen, Win32 query, filesystem operation, socket close, process termination or other synchronous OS call. Such a call can return late; elapsed checks reject further active work and preserve uncertainty. No source/fake test is runtime proof that a real window cannot remain longer than90 seconds under an OS stall. The caller must retain that limitation rather than claim a hard real-time watchdog guarantee.

## Focused fake evidence

Eleven selected test groups pass: eight new budget groups plus the concrete owned-channel success/cleanup, exact argv parity and reversed-clock regressions. Cases include min(start+65,launch+80), already-expired probe, deferred stop at59/61 seconds and4/6 seconds with only5 seconds remaining, fragmented mutation crossing the absolute cutoff without resend, no removal after exhausted budget, late close, clock failure still closing, cleanup wait clipped to5/2/0 seconds, termination even when overdue, prelaunch startup cutoff, and controller-to-probe/cleanup argument propagation. All channels, processes and APIs are in-memory fakes. The broader unchanged protocol suite was not repeated wholesale.

## Activation handoff

Bind the new003 freeze and changed owner_controller.py/entry_probe.py hashes in the separately reviewed unused-instance activation. The real approval reference remains with the parent/runtime preparation worker; this file change adds no approval requirement and consumes no activation marker. Concrete readiness remains blocked here. No guest operation, configuration change, disk/image copy, used-storage read or actual runtime observation occurred. New budget claims are implementation/fake-test claims only.

Final review also checks cleanup/final clocks for nonfinite or reversed values. Termination/close remain attempted, while uncertain timing prevents successful overall status. No NaN comparison can silently count as meeting the90-second budget.
