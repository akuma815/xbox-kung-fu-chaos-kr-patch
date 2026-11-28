# One bounded EN-load → frame → release observation

**PLAN ONLY. Nothing was run, connected, attached, installed or scheduled.** This observes unchanged actual017 behavior. It does not inject a caption, call guest functions, add a texture reference, edit PC/grades/game state or prove the native patch ready.

## Readiness and permission

Before one run, separately approve the isolated test configuration, clean test HDD/EEPROM, ordinary navigation, debugger intervention and audio policy. Verify the observation client's state, bounded reads, stop/resume behavior, breakpoint mode and event coverage first. An existing debugger or the separate Python RSP/QMP design may be options; neither availability nor a required installation is assumed. Missing support means blocked, not permission to install or substitute a tool.

Do not use, read, hash, copy or back an overlay with the active/original HDD or existing user EEPROM. Metadata confirms a separate historical cache-excluded clone exists, but it descends from the original HDD and may retain personal saves. It is **not a clean approved test base**. Only its file metadata and prior reports were inspected; no disk image was opened. A separately approved fresh test HDD and fresh test EEPROM remain the preferred unresolved storage option.

## Minimal sequence

Use the eight source points and bounded reads in `address_schema.json`; do not improvise debugger commands or guessed structure offsets.

1. Observe the first eligible native reader return for the exact EN job and SIMPLE texture. At **0x1F5592 before ADD ESP,12**, let P=ESP: caller guards are **P+0x2C and P+0x68**, not the replacement-wrapper offsets. The original output-pointer argument is at P+4, pointing to the expected local slot P+0x20. Validate the bounded job/descriptor/dispatch/resource guards before following pointers. Aggregate rejected candidates instead of retaining unrelated names.
2. Correlate dictionary return at 0x1947E9 using the same invocation, EBX/EBP and C=P+0x30. EAX is the result; descriptor+0x10 is not stored yet. On failure, never dereference potentially freed wrapper/raster/native objects.
3. Observe **one** qualified graphics frame at 0x1A163E→0x1A1643 and its index-1 drain at 0x1833FD→0x183402. Pair calls/returns by the recorded stack phase and verified guest execution context. Shared return PCs alone do not identify an invocation. An ordinary unlocked route is sufficient; no four-star replay, ending voice or full playthrough is required.
4. Record a matching natural raster Release at 0x1F28D5 and, if covered reliably, its return at 0x1F28DA. Do not dereference the native resource after Release. If the global atlas persists beyond the bounded run, report release unobserved. **Do not force Release, quit, unload, replay or alter settings to complete the sequence.**

Default planning limits are one transaction, one selected frame, 64 relevant events, 512 guest bytes per event and a short bounded run. The exact caps are in the schema. A limit or trace gap ends the attempt as unresolved, not an invitation to expand it.

## Context, intervention and outcomes

Debugger-reported CPU IDs may be emulator vCPUs, not Xbox threads. Unless a guest-aware mapping is verified, record guest thread as unknown. Stack/context tokens still help identify observations but do not prove same-thread ownership or concurrency exclusion.

Keep three claims separate: **disk image bytes unchanged**, **guest RAM/register interventions**, and **execution paused/timing altered**. Software INT3 breakpoints alter guest code; hardware breakpoints alter debug state; even a verified nonwriting emulator breakpoint changes timing. Record the actual mode and restoration status. No natural audio/video timing claim is permitted from this trace.

- **Observed sequence passes:** the identity guards, one frame/drain pairing and matching natural Release/return are all captured with the necessary verified context, without conflicting overlap. This supports only that observed baseline sequence, not universal concurrency safety or private-reference rollback.
- **Reject the proposed boundary:** wrong source/guards, conflicting nested/concurrent events, or matching teardown during the selected active drain contradict its prerequisites.
- **Unresolved:** unavailable safe storage/tooling/thread mapping, missing source or shape proof, no qualified frame, no matching Release, missing return, limit or event gap. Successful EN-load/frame observations may still be reported separately. No visibility, loader or full-localization pass follows.

`event_log_schema.json` specifies a minimal future log. No run log exists. Retain only local whitelisted scalars and correlation tokens; no texel buffers, arbitrary dumps, screenshots, audio, save data or rejected raw filenames. No upload is proposed.
