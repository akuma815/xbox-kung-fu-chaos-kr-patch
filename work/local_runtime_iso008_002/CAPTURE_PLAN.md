# Planned capture and input check

No launch until the parent supplies independent PASS for the cache-excluded HDD. Preserve the candidate baseline; only hdd.runtime.qcow2 is writable runtime media. prepared_inputs.json binds copies/config before execution.

At launch, recheck no xemu collision and exact ISO identity, candidate/runtime copy hash, config paths and original firmware pins. Log the actual PID, commandline and generated QEMU drive arguments. Select only the returned xemu window. Use immediate native F12 after target binding rather than Windows Graphics Capture, which timed out on run001. Inspect the saved native frame, then take another native capture when the next normal scene becomes available. Loading logo is an opportunistic early observation; missing it must be recorded rather than reconstructed. Prioritize actual Korean main-menu text/font/title after the original intro.

Only keyboard port1 is intended; input.auto_bind=false and blank other ports prevent the previous automatic physical-controller binding. Verify the persisted config after startup. Normal A/Return/arrows are the verified mappings. Current Windows CUA documentation explicitly rejects durationMs for Windows native app input, so a held-key test cannot be claimed available. Do not use SendInput/SendKeys/custom OS injection as a workaround. Try a single mapped ordinary key and inspect the resulting native frame. If no transition occurs, report input unresolved rather than repeat indefinitely.

On a new Escape/user stop, immediately stop GUI/input. No forced closure, cache repair, source substitution or changes to original/001 files are permitted. Full gameplay is secondary to a discriminating Korean-loading/menu observation.
