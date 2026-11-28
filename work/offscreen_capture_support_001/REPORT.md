# xemu v0.8.139 offscreen capture/control support

Date: 2026-11-08. Static official-source research only.
Target commit: aa54c34cae1c09410d74c69a44210a9867fe2d16.

## Decision

No supported end-to-end, focus-free CLI/QMP/HMP/stdin/file route was established for BOTH actual accelerated Xbox display capture and ordinary controller input in this stock version. Do not proceed to game/firmware transfer or claim that offscreen game verification is ready. The blocker is an exposed capture/input interface, not merely an X server.

A documented monitor on inherited stdin/stdout exists and requires no monitor socket. That is useful for machine management and legacy screen diagnostics, but it does not bridge either missing interface. This does not authorize retrying the failed Xvfb socket operation or substituting another socket transport.

## 1. Actual screenshot path

- ui/xui/menubar.cc:71-72 checks ImGuiKey_F12 and calls ActionScreenshot; the Screenshot menu does the same at line 97.
- ui/xui/actions.cc:89-92 sets g_screenshot_pending.
- ui/xui/main.cc:325-338 consumes the flag during xemu_hud_render and calls SaveScreenshot(g_tex, g_flip_req).
- ui/xemu.c:833-867 explicitly says its fast path BYPASSES the usual VGA path. It obtains tex from nv2a_get_framebuffer_surface(), falling back to the VGA surface only if no GPU surface is found, and passes that texture to the HUD.
- hw/xbox/nv2a/pgraph/pgraph.c:377-391 calls the selected renderer's get_framebuffer_surface.
- hw/xbox/nv2a/pgraph/gl/display.c:376 onward synchronizes the GL renderer, finds the color surface at the PCRTC display address, and renders the display texture including its overlay path.
- ui/xui/gl-helpers.cc:978-1009 renders the supplied display texture to a separate FBO and glReadPixels RGB pixels; 1012-1055 writes PNG. It is NOT a screenshot of the entire application window or desktop and excludes the ImGui menu composition. It applies display aspect correction/render processing, so it is not a bit-identical raw VRAM dump either.
- Output is general.screenshot_dir, or process working directory when empty, named xemu-YYYY-MM-DD-HH-MM-SS.png (local time), fallback xemu.png. Existing same-name file can be overwritten; directory must exist and be writable.

The inspected HMP command table, QAPI UI schema, xemu monitor, screenshot action, and CLI paths expose no command that invokes this screenshot action. Sending guest F12 through QMP is not an ImGui F12 event. No documented file-trigger screenshot route was found. This is a bounded negative finding, not an exhaustive proof about all possible unofficial integrations.

## 2. HMP/QMP screendump is a different surface

qapi/ui.json:173-202 documents screendump. It is compiled with CONFIG_PIXMAN; PNG additionally needs libpng (ui/ui-qmp-cmds.c:293). HMP hmp-commands.hx:255-270 calls hmp_screendump, which calls the same QMP implementation.

ui/ui-qmp-cmds.c:331-395 waits for a QemuConsole update, references qemu_console_surface(con)->image, and writes that pixman image. It never invokes nv2a_get_framebuffer_surface or the screenshot FBO readback.

The console is genuinely connected to NV2A's VGA compatibility path: hw/xbox/nv2a/nv2a.c:203-212 delegates gfx_update to VGA and raises vblank; 259-261 creates that graphics console. hw/display/vga.c:1785-1820 draws VGA text/graphics/blank from its ordinary surface/VRAM path. This does NOT establish accelerated PGRAPH readback. The explicit fast-path separation in ui/xemu.c is decisive. A successful screendump might contain software-written framebuffer content, stale/blank content, or other legacy display content; it must not be accepted as proof of the rendered game frame without independent comparison. There is no claim here that it must always be blank.

## 3. Controller routing

- hw/xbox/xid-gamepad.c:129-140 services USB gamepad IN requests via update_input.
- hw/xbox/xid.c:55-103 gets the bound ControllerState and calls xemu_input_update_controller, then maps buttons/axes to Xbox USB reports.
- ui/xemu-input.h:71-74 has only SDL keyboard and SDL gamepad input types.
- ui/xemu-input.c:507-521 dispatches those two types. Lines 535-584 read SDL_GetKeyboardState; 586-651 poll SDL_GetGamepadButton/Axis.
- Background gamepad input is supported through g_config.input.background_input_capture, setting SDL_HINT_JOYSTICK_ALLOW_BACKGROUND_EVENTS (around 260). It does not turn QMP/stdin into a controller, and still requires a real SDL-recognized gamepad in the emulator environment.
- ui/input-legacy.c:86-109 sends QMP keys into qemu_input_event_send_key. ui/input.c dispatches QEMU InputEvent handlers; qapi/ui.json's input-send-event schema is keyboard/pointer/touch, not an Xbox controller API. No reverse bridge updates SDL keyboard state or calls ActionScreenshot.

Thus HMP sendkey or QMP send-key/input-send-event should not be proposed as Start/A/D-pad input for this stock xemu controller. An SDL virtual-controller injector, uinput helper, custom renderer capture bridge, debugger invocation, binary patch, or source build would be a different task with different requirements, not a supported CLI solution established here. None was attempted.

## 4. Exact monitor syntax, for a later separately approved diagnostic only

The same-commit qemu-options.hx:3969,4264,4791-4834 documents stdio chardev and control monitor. system/vl.c:3486-3509 parses these options. chardev/char-stdio.c:88-125 connects existing fd 0 and fd 1 and rejects daemonize or two stdio owners.

Append to an otherwise approved xemu launch (NOT executed here):

    -monitor none -serial none -chardev stdio,id=researchmon,signal=off -mon chardev=researchmon,mode=control

Short form: -qmp stdio, with no competing stdio serial/monitor. Use inherited anonymous stdin/stdout pipes supplied by the parent process; keep stderr separate. No TCP/Unix listener, pty, socketpair, or named-pipe setup is part of this plan. No -daemonize. Keep the stdin pipe open and parse asynchronous QMP events as well as command responses. Availability still needs to be checked in the exact installed build, not inferred from source compilation conditions.

After receiving the QMP greeting, newline-delimited messages:

    {"execute":"qmp_capabilities","id":"caps"}
    {"execute":"query-commands","id":"commands"}
    {"execute":"screendump","arguments":{"filename":"/APPROVED/OUTPUT/legacy-vga.ppm"},"id":"legacy"}

Only send the last command if present in query-commands and the exact output directory is approved/existing. File is written on the emulator host; an absolute filename avoids ambiguity. This is a legacy diagnostic, NOT the required GPU screenshot. PPM avoids optional PNG support. PNG form adds "format":"png".

HMP alternative (choose one transport, not both stdio owners): -monitor stdio -serial none, then:

    screendump /APPROVED/OUTPUT/legacy-vga.ppm
    screendump /APPROVED/OUTPUT/legacy-vga.png -f png

The following is valid guest-key QMP syntax, but is NOT a solution and should not be executed hoping it triggers F12:

    {"execute":"send-key","arguments":{"keys":[{"type":"qcode","data":"f12"}],"hold-time":100}}

## 5. Offscreen graphics prerequisites and bounded next decision

Parent-supplied diagnostics, not rerun here: official Linux AppImage can print -version with SDL_VIDEO_DRIVER=offscreen; software EGL1.5 llvmpipe/OpenGL4.5 is available; Xvfb AF_UNIX socket creation failed EPERM. No VM/game boot has occurred.

-version success is not proof that the actual xemu SDL main window, shared GL contexts, renderer threads/fences, shaders, or game run work. ui/xemu.c requests OpenGL 4.0 and an SDL OpenGL window. hw/xbox/nv2a/pgraph/thirdparty/gloffscreen/sdl.c:38-80 creates hidden SDL OpenGL windows with shared 4.0 core contexts; its 'Offscreen Window' title is not itself proof of SDL offscreen-driver compatibility. Software GL could be very slow. Vulkan behavior was not validated and is not assumed from EGL results.

Recommended stop point now: report that the stock supported monitor route does not solve verification. Do not move private game or firmware just to test the known-missing controller/screenshot bridge. A later human choice can authorize investigation of a maintained, explicit automation bridge in an isolated non-user-GUI environment, or choose another supported verification setup. First require both a true renderer-frame capture trigger and focus-free controller interface; then separately approve any build/install, private assets, launch and bounded smoke test. Do not use the user's PC GUI/input, OS global key injection, network listeners, or workarounds around the denied Xvfb operation.

No emulator was operated, no computer was attached/switched, no GUI/input used, no game/firmware transferred, no install/build/code change made, and no listener started. Work writes are restricted to this new research directory.

## Sources and retention

All inspected implementation sources are from the official xemu-project/xemu repository at the exact commit above, not generic upstream QEMU documentation. Full source files are retained unmodified with their notices under sources/ for reproducibility, with source URLs and SHA-256 in source_manifest.json. COPYING is included. The single failed guessed source path ui/xemu-settings.toml returned HTTP 404; it is not evidence of a feature and was not retried. Tag API evidence is saved separately.

Use this canonical prefix followed by each cited repository path and #L<line>:
https://github.com/xemu-project/xemu/blob/aa54c34cae1c09410d74c69a44210a9867fe2d16/

Key direct links:
- https://github.com/xemu-project/xemu/blob/aa54c34cae1c09410d74c69a44210a9867fe2d16/ui/xemu.c#L833
- https://github.com/xemu-project/xemu/blob/aa54c34cae1c09410d74c69a44210a9867fe2d16/ui/xui/gl-helpers.cc#L978
- https://github.com/xemu-project/xemu/blob/aa54c34cae1c09410d74c69a44210a9867fe2d16/ui/ui-qmp-cmds.c#L331
- https://github.com/xemu-project/xemu/blob/aa54c34cae1c09410d74c69a44210a9867fe2d16/ui/xemu-input.c#L507
- https://github.com/xemu-project/xemu/blob/aa54c34cae1c09410d74c69a44210a9867fe2d16/chardev/char-stdio.c#L88
