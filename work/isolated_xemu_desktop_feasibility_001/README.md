# Inactive Win32 desktop feasibility: analysis only

Date: 2026-11-08. Machine verified by COMPUTERNAME: DESKTOP-43R97KL.
Baseline: xemu v0.8.136, commit fc24584ce88f0915ad7f04775bb7712c2e3f49ee.

## Decision

Do not launch this experiment under a promise of zero disruption. A real Win32 desktop is a plausible way to isolate ordinary xemu windows, but documentation does not establish that every failure path stays there or that this machine's OpenGL driver renders and permits useful capture while that desktop remains inactive. No desktop, helper, emulator, input event, installation or settings change was executed for this investigation. Existing files and runtime artifacts were not modified.

This is not a rejection of feasibility. It is an unverified execution route, and does not close actual Hangul rendering, resource-loader behavior or the game's START transition.

## Windows isolation boundary

- A Win32 desktop owns windows, menus and hooks. Only the active/input desktop is visible and receives ordinary user input; messages and hooks are desktop-scoped. This is stronger than minimizing or hiding a window. [Microsoft Desktops](https://learn.microsoft.com/en-us/windows/win32/winstation/desktops)
- Windows Task View virtual desktops merely organize windows that still share the same underlying desktop. They are not this isolation boundary. [Microsoft explanation](https://devblogs.microsoft.com/oldnewthing/20171002-00/?p=97116)
- Explicit STARTUPINFO.lpDesktop is necessary but not sufficient if other desktop handles are inherited: inherited desktop selection precedes that field, and multiple inherited desktop handles give undefined selection. Use no inherited desktop handles, or exactly the intended one; whitelist only required log handles. [Thread connection rules](https://learn.microsoft.com/en-us/windows/win32/winstation/thread-connection-to-a-desktop)
- CreateDesktop is not SwitchDesktop. Use a unique name, default security, no hook-enabling flag, and no registry/heap changes. Perform desktop API work in a dedicated controller rather than rebinding the existing automation host. [CreateDesktop](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-createdesktopw)
- This is not a process, GPU, audio, device or filesystem sandbox. A process can explicitly open another desktop, invoke external brokers, or use shared devices. Error handling has exceptions: MB_DEFAULT_DESKTOP_ONLY and MB_SERVICE_NOTIFICATION can deliberately address another desktop. This does not prove xemu uses these flags, but defeats a blanket claim that every possible error window is confined merely by lpDesktop. [MessageBox](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-messageboxw)

## Pinned xemu observations

[Exact source](https://github.com/xemu-project/xemu/blob/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/ui/xemu.c): display_very_early_init creates an ordinary SDL OpenGL window and requires OpenGL 4.0. Context failure invokes an SDL dialog owned by that window; config failure can invoke one before the main window exists. Startup reads -config_path, registers config saving, optionally calls setup_nvidia_profile, and may attach the parent console or write xemu.log in its working directory. Therefore copied config alone is insufficient: output directory, NVIDIA-profile flag, fullscreen, audio, controller bindings and writable media all need explicit isolation. The visible-window failure already recorded in docs/background_runtime_2026-11-07.md remains valid; do not retry hide/minimize/-display none.

The SDL 3.4.10 Windows message-box implementation uses TaskDialogIndirect with its parent HWND and an older fallback; the inspected file has no SwitchDesktop call. This is supporting evidence for ordinary dialog confinement, not a proof about the installed binary's complete dependency graph. Bundled SDL version and binary provenance still need exact verification. [SDL implementation](https://github.com/libsdl-org/SDL/blob/release-3.4.10/src/video/windows/SDL_windowsmessagebox.c)

Settings base-path selection is separate from the explicit config-path override and can use the executable directory or SDL preference directory. Audit ancillary writes before execution. [Settings source](https://github.com/xemu-project/xemu/blob/v0.8.136/ui/xemu-settings.cc)

## Rendering, capture and control

WGL documentation defines contexts through device contexts and matching pixel formats. It does not guarantee accelerated OpenGL 4.0 initialization, swap progress, or readback on an inactive Win32 desktop for this hardware/driver. Microsoft describes inactive desktops as an occlusion case for DXGI; that is not proof that WGL fails, but is a reason not to equate window creation with rendered-frame availability. [WGL](https://learn.microsoft.com/en-us/windows/win32/opengl/rendering-context-functions), [DXGI occlusion](https://learn.microsoft.com/en-us/windows/win32/direct3ddxgi/waiting-when-occluded)

Do not use desktop screenshot/BitBlt as evidence of the guest framebuffer. PrintWindow asks the target application to paint and may block; it is not an assured OpenGL framebuffer capture path. [PrintWindow](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-printwindow)

Candidate observation route: local QMP/log channel plus renderer-owned readback. The existing project correctly leaves QMP screendump validity unverified. NV2A registers a VGA console update path, which alone does not prove that QMP captures the final accelerated game image. A capture must show the known guest scene and changing frames, not merely a successful command or nonempty file. [NV2A console source](https://github.com/xemu-project/xemu/blob/v0.8.136/hw/xbox/nv2a/nv2a.c)

Stock keyboard-controller mapping polls SDL_GetKeyboardState, while physical gamepads are polled separately and can rumble. QEMU keyboard injection is not thereby proven to drive Xbox START. Never use global SendInput, SendKeys, focus changes or desktop switching as a fallback. An explicit local emulator controller endpoint or verified SDL-targeted path is another independent prerequisite. [Input source](https://github.com/xemu-project/xemu/blob/v0.8.136/ui/xemu-input.c)

## Smallest discriminating next execution, not authorized here

First seek permission for a short isolated-graphics probe, preferably while the user can tolerate residual disruption. A reviewed helper would create one temporary inactive desktop and run a minimal matching SDL/OpenGL 4.0 context probe there, never switch desktops, and draw/read back a known pattern with a strict timeout. It should record desktop identity and API return codes and verify the input desktop remains unchanged. This tests the unresolved driver/context condition without loading game assets, mutating saves or claiming game QA. A pass does not prove xemu capture/control or complete error isolation.

Before any later xemu run, review the launcher and copied configuration; use an isolated cwd and all writable media copies; suppress startup feedback; disable profile setup, fullscreen and physical controller/rumble use; provide a verified silent audio route; do not change system defaults. Start suspended, assign a non-breakaway job with kill-on-close, then resume only after all safeguards succeed. Never fall back to the active desktop on any failure. A local IPC channel must not become an externally reachable debug service.

Timeout cleanup must terminate only the created job, wait for its processes to exit, close pipes and process/thread handles, and release desktop handles only after helper threads stop using them. Closing a desktop handle does not terminate its processes. [Jobs](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects), [CloseDesktop](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-closedesktop)

Residual risks to disclose: GPU/CPU contention and UI stutter; driver faults or device-reset flicker affecting the shared display; external/system error dialogs; shared audio or controller effects if a route was missed; orphaned processes if supervision fails; partial writes to disposable copies on forced timeout. No desktop-switch API is needed, but that does not eliminate these risks.

## Current status

Analysis complete. Experiment NOT RUN. Runtime verification remains open. If zero disruption is a hard requirement, a separate machine or genuinely separate graphics session is the safer route; same-machine inactive-desktop execution cannot currently be represented as guaranteed non-disruptive.
