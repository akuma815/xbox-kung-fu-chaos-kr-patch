# ISO008 local runtime003: user-assisted gameplay, observation paused

## Current known state

The last retained native frame directly shows gameplay and a Korean defense tutorial. On the next observation attempt the UI tool reported that the xemu window was minimized. No restoration, activation, input retry, process query or closure followed. This worker has not closed the003 instance. PID18424/window9178350 identify its launch/earlier binding, not a freshly verified current process state. The instance may still be running; its present state is deliberately not inferred or queried.

Full chronological notes are at:
G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\local_runtime_iso008_003\STATUS.md

The finalization step only wrote records and read protected source files. Live003 HDD and EEPROM were neither parsed nor hashed as a final state. Future cleanup or resumed observation requires coordination with the parent/user, without assuming the window should be restored or closed.

## Exact test identity

Only ISO008 was tested. ISO009 and title-video edits are outside this run.

- ISO: build/poc_integrated_1010_008/KungFuChaos_Integrated1010_Loading_Locked_HUD11_Dev_008.iso.
- Size3,482,644,480 bytes; complete prelaunch SHA25691c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56.
- Existing xemu0.8.136 atH:\xemu-win-release\xemu.exe onDESKTOP-43R97KL; requested existing MCPX/retail4627 BIOS, Vulkan renderer.
- Source HDD: preserved002/hdd.runtime.qcow2, complete SHA2563e7df4e53dcc0f6db5239269d2721e6562436b02d322b09a938b087601a14dea. Parent reported its three resource caches byte-exact to008, with separate evidence atwork/runtime_cache_refresh_002/REPORT.md.
- A new full copy was made as003/hdd.runtime.qcow2, then whole-hash compared before launch. Only the003 copy was mounted writable. EEPROM/config/output/temp are also separate003 files.
- prepared_inputs.json, launch.json, process_binding.json, stdout.log and stderr.log bind the input paths and launch. Exact paths and hashes are in the JSON records. No independent monitor query or live file-read trace was performed.

## Device evidence and limitations

Present-device enumeration reported Xbox Wireless Controller andXbox360-compatible entries markedOK, alongside an existing virtual-gamepad bus. Those names do not distinguish a physical path from a virtual endpoint. Read-only XInputGetState confirmed exactly one connected endpoint(slot0), repeated before launch. No device drivers, virtual gamepads, software or lower-level input workaround were installed or used.

The isolated config selected GUID0300fa675e0400008e02000010017801 forport1, matching the045e:028e endpoint and prior xemu mapping. input.auto_bind=false and other ports blank prevented unspecified fallback binding. The official v0.8.136 source attempts explicit saved bindings before optional auto_bind fallback. Presence/configuration alone does not prove button transmission.

CUA cannot press the user's physical-gamepad buttons. Parent/user coordination supplied the requested Start/menu and laterA progression. This worker did not inject or claim physical pad input. Actual resulting scenes demonstrate that the game reached later states, but exact individual button timing/causality was not instrumented. The short-keypress and unsupported durationMs limitations from earlier tests were not bypassed.

## Separate user reports and direct images

User reports relayed verbatim by the parent:
- “메뉴는 잘 나오네”
- “캐릭터 선택도 한글 정상 출력되네”

These are USER_REPORTED for003. The worker's subsequent captures had already advanced beyond those exact screens, so these reports are not relabeled as direct captured menu/character-selection evidence.

Original native F12 files:

1. screenshots/xemu-2026-11-08-13-28-24.png: early movie/transition frame. No localization claim from this image.
2. screenshots/xemu-2026-11-08-13-31-05.png: character introduction/video scene. Bottom labels directly showB 뒤로, P1 andA 계속. No controller-disconnected overlay is visible. These Korean labels are legible without obvious missing-glyph squares or clipping in this frame. It does not show the selected main-menu mode, title string, percentage or a locked character.
3. screenshots/xemu-2026-11-08-13-32-50.png: actual in-game characters, HUD, digit5 and a star icon. Korean defense instruction visibly ends“약한 공격을 막아라!”. The smaller preceding text/button symbol is not transcribed by guess. No clearly identifiable English HUD or obvious missing-glyph boxes appear in this frame. This limited observation is not an all-text/layout/HUD-quality PASS.

These are actual game-rendered captures, not static art previews. No rewind, reset, cheat, unlock manipulation, save intervention or forced gameplay route was used. Source video localization remains paused.

## Observation blocker

The next UI call returned: “window is minimized; call activate_window, refresh with get_window, then retry get_window_state”. The worker did not follow the restoration suggestion because the task required avoiding focus interference with the user's actions. The attempted call stopped before its F12 instruction. The last actual capture remains13-32-50. No Escape stop was reported during003; minimization was treated as a reason to stop observation, not as proof of a crash, hang or localization defect.

No further GUI/input/focus operations or process query/termination occurred during file finalization. No claim is made that the emulator is currently closed or that its live files are final/stable.

## Preservation

protected_files_check.json records full read-only hashes of eight protected files: six originals(executable, original config, HDD, EEPROM, MCPX, retail BIOS), the preserved002 source HDD, and the clean cache-excluded baseline. All match their pre-established hashes and were stable in size/mtime during reading. Original/001/002/cleanbaseline files were not written by this worker. No EEPROM secrets were parsed/displayed.

Only003 preparatory copies and report/evidence files were written. Hash records deliberately exclude live003 HDD, EEPROM and mutable configuration/logs from any fixed-final-state claim. Logs and config remain available as launch/runtime records but can still change if the emulator continues running.

## Coverage classification

- Exact008 boot: OBSERVED.
- Menu and character-selection Hangul normal: USER_REPORTED for003.
- KoreanB 뒤로/A 계속 in introduction: DIRECTLY OBSERVED.
- Controller-disconnection overlay absent in retained introduction/gameplay scenes: DIRECTLY OBSERVED; complete input reliability not established.
- Actual gameplay scene and Korean defense tutorial: DIRECTLY OBSERVED.
- Korean title string 쿵푸 카오스, percentages, complete main-menu layout: NOT_CAPTURED in003.
- 잠김 and locked-selection behavior: NOT_CAPTURED/NOT_VERIFIED.
- Loading Korean logo: user-reported elsewhere in the parent conversation; NOT_CAPTURED by this worker.
- 라이트!, 카메라!, 액션!, 컷!, 촬영 끝!,1위-4위 and+3/+6 penalties: NOT_CAPTURED/NOT_VERIFIED.
- Complete gameplay continuity, all glyphs/layouts, audio, saves/reload and release readiness: NOT_TESTED.

The short test demonstrates actual Korean game text rendering and gameplay reachability on this path. It is not whole-project completion.
