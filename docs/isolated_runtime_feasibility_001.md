# Isolated Windows runtime feasibility 001

Date: 2026-11-07. Scope: read-only source/document research. No emulator, test window, desktop, window station, input, UI capture, settings change, installation, or asset transfer was performed.

## Decision

Do not launch under current authorization. An alternate Win32 desktop is a plausible ordinary-window isolation mechanism, not a verified noninterference solution for this exact xemu build and GPU. A separate noninteractive window station provides stronger ordinary input/display separation but has greater unverified graphics compatibility. Neither substitutes for permission after the user's objection to foreground activity. Continue static patch work. Ask before any runtime trial; prefer a separate computer/environment with separately authorized assets and setup.

## Evidence matrix

| Claim | Status | Finding |
|---|---|---|
| STARTUPINFO.lpDesktop selects process station/desktop without SwitchDesktop | Verified | Microsoft documents selection and thread attachment. Never leave lpDesktop empty or silently fall back to Default. |
| Ordinary SDL windows/dialogs stay on assigned desktop | Verified conditionally | Normal window creation follows the thread desktop. SDL 3.4.10 message boxes use TaskDialogIndirect / DialogBoxIndirectParam. This assumes no subsequent desktop switch/reassignment or outside broker. |
| All crash/driver/error UI is guaranteed contained | Unknown; blanket guarantee refuted | Microsoft permits MB_SERVICE_NOTIFICATION to target the active desktop. This is a documented exception, not evidence xemu uses it. WER, driver, shell/broker, security prompts were not exhaustively audited. |
| Inactive desktop receives ordinary foreground keyboard messages/hooks | Refuted for ordinary desktop-scoped path | Microsoft limits window messages and hook scope to the desktop. GetAsyncKeyState returns zero when the caller desktop is not active. |
| Every input/device path is isolated | Unknown | Raw-input INPUTSINK permits background reception; that statement alone does not prove cross-desktop delivery. xemu supports background gamepad events and physical controller rumble. Desktop isolation is not hardware/device isolation. No claim of zero consumption/suppression is established for all libraries/drivers. |
| OpenGL/Vulkan works while desktop stays inactive | Unknown | No authoritative guarantee found for this driver/build. xemu's UI makes an SDL OpenGL context current and swaps a real window; Vulkan guest rendering does not remove this UI dependency. GPU contention, context failure, stale frames, presentation stalls or device loss remain possible. |
| QMP screendump needs CUA/desktop screenshot | Refuted | It writes the emulator console's pixman DisplaySurface directly, without OS screen capture. |
| QMP screendump contains the actual accelerated game frame | Unknown, material risk | Exact source uses qemu_console_surface; xemu UI explicitly bypasses the normal VGA surface for accelerated NV2A textures. A successful PNG/PPM can therefore not certify the rendered game output. |
| QMP input-send-event supplies Xbox controller buttons | Refuted as an assumed equivalence | QMP dispatches QEMU input handlers; xemu keyboard-controller mapping reads SDL_GetKeyboardState. No stock QMP-to-SDL/controller bridge was established. Input may be rejected or affect a different guest device. |
| Two xemu processes can safely share all paths | Refuted | Config save opens the config with wb. Shared config can be truncated/overwritten; writable HDD/EEPROM/save state and logs need independent paths. No concurrency safety certification established. |

## Exact source findings

Target: xemu v0.8.136, commit fc24584ce88f0915ad7f04775bb7712c2e3f49ee. The tag pins bundled SDL3 3.4.10 in subprojects/sdl3.wrap. These are source findings, not proof of the installed executable's linked library identity.

- ui/xemu.c:810-855 obtains accelerated texture using nv2a_get_framebuffer_surface; lines 815-823 explicitly explain bypassing VGA; UI context remains OpenGL.
- ui/ui-qmp-cmds.c:330-395 waits for console update, references surface->image, writes PNG/PPM. No host desktop capture call. No claim that this surface equals the accelerated texture.
- ui/input.c:125-175 checks registered QEMU handlers and dispatches QEMU events.
- ui/xemu-input.c:265-266 enables SDL joystick background events when configured; 515 onward reads SDL keyboard state to map controller buttons; 645 invokes gamepad rumble.
- ui/xemu-settings.cc:209-214 opens config with wb. CLI documents -config_path and -snapshot. Snapshot HDD writes alone do not isolate EEPROM, config, logs, save-state or every auxiliary file, and do not justify concurrent access to a base image being modified elsewhere.
- SDL_windowsmessagebox.c:903 uses DialogBoxIndirectParam; 938 onward uses TaskDialogIndirect with fallback. Ordinary dialog path is desktop-scoped; this is not an audit of OS/driver crash reporters.

## Minimum safe next step

No live test now. Static analysis can continue without changes to desktops or inputs. If runtime verification is needed, obtain explicit approval for either a bounded experiment during an agreed interruption-tolerant period or a separate computer/environment. Explain that invisible ordinary windows do not guarantee no error UI, audio, rumble, CPU/GPU contention or graphics failure.

A future approved trial requires: a reviewed launcher that fails closed on any desktop-assignment error; no SwitchDesktop/OpenInputDesktop fallback, CUA, SendInput or global hotkeys; local-only control endpoint; process-tree cleanup/time limit; muted audio and no physical controller mapping; separate configuration, HDD/EEPROM/save-state/log paths with immutable verified inputs; no concurrent writable sharing; and an emulator-native frame/controller path validated independently. Do not widen desktop/window-station ACLs, change security policy, install drivers/software, or transmit assets without the corresponding permission. Creating private objects is not itself proof that ACL/security changes are needed; if needed, they require separate approval.

No implemented launcher or trial commands are supplied because the current task forbids experimentation. Do not turn this report into an alternate-route retry after a denied/cancelled UI action.

## Primary sources

- https://learn.microsoft.com/en-us/windows/win32/winstation/desktops
- https://learn.microsoft.com/en-us/windows/win32/winstation/window-stations
- https://learn.microsoft.com/en-us/windows/win32/winstation/thread-connection-to-a-desktop
- https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/ns-processthreadsapi-startupinfoa
- https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-getasynckeystate
- https://learn.microsoft.com/en-us/windows/win32/api/winuser/ns-winuser-rawinputdevice
- https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-messagebox
- https://github.com/xemu-project/xemu/blob/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/ui/xemu.c#L810-L855
- https://github.com/xemu-project/xemu/blob/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/ui/ui-qmp-cmds.c#L330-L395
- https://github.com/xemu-project/xemu/blob/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/ui/input.c#L125-L175
- https://github.com/xemu-project/xemu/blob/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/ui/xemu-input.c#L515
- https://github.com/xemu-project/xemu/blob/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/ui/xemu-settings.cc#L209-L214
- https://github.com/xemu-project/xemu/blob/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/subprojects/sdl3.wrap
- https://github.com/libsdl-org/SDL/blob/release-3.4.10/src/video/windows/SDL_windowsmessagebox.c#L903
- https://xemu.app/docs/cli/

Research limitation: GitHub tree API returned a rate-limit error; no authentication or bypass was attempted. Exact public raw files remained independently readable. This was not an exhaustive whole-program/driver audit.
