# Run003: live controller handoff checkpoint

Authorized local retry of exact ISO008; ISO009 is not involved. No xemu conflict before launch. PID18424, window9178350, existing official xemu0.8.136. All writable media/config/output are under003. Source002 HDD hash3e7df4e53dcc0f6db5239269d2721e6562436b02d322b09a938b087601a14dea was verified, fully copied and hash-compared; only the new copy is mounted. Full ISO008 SHA256 was independently rechecked. prepared_inputs.json contains original firmware/config/media pins and exact input identity. Original001/002/cleanbaseline unchanged by preparation.

Windows present-device enumeration found Xbox Wireless Controller and Xbox360-compatible entries markedOK; an existing virtual-gamepad bus was also present. Device names alone do not prove a physical input route. Read-only XInputGetState found exactly one connected endpoint(slot0), repeated just before launch. No device drivers/software/virtual controllers were installed, no vibration/button injection was performed.

Configured port1 GUID0300fa675e0400008e02000010017801 matches the045e:028e endpoint and prior xemu mapping, other ports blank, auto_bind=false. Exact v0.8.136 ui/xemu-input.c lines402-430 show explicit default matching is attempted before optional auto_bind fallback. Actual guest button response is not yet verified.

Initial native F12 screenshot screenshots/xemu-2026-11-08-13-28-24.png shows an early movie/transition frame. No Korean/menu/controller-success claim yet. CUA cannot inject physical-gamepad buttons; parent asked to request exactly one user Start/menu-button press. Further input/focus changes are paused pending that response. Keep instance open. Completion requires parent acknowledgement before any normal closure. New Escape/user stop must halt all input immediately.

## User-assisted progress observation

User reported “메뉴는 잘 나오네”. This is USER_REPORTED; no direct menu frame was captured at that moment. The next native capture screenshots/xemu-2026-11-08-13-31-05.png directly shows a character video/introduction scene with B 뒤로, P1, A 계속 at the bottom. No controller-disconnected overlay is visible. The text is legible without obvious missing glyphs/clipping in this frame. This is not the main-menu/title/numeric state and does not independently identify the selected mode.

Proposed next user action: press physical A once for 계속. No physical-gamepad action was injected or claimed by the worker. Further player/character/level steps must be based on the resulting screen rather than an assumed sequence. Instance remains open; no additional game input by the worker.

User further reported “캐릭터 선택도 한글 정상 출력되네”. Record as USER_REPORTED, not a captured character-selection state.

screenshots/xemu-2026-11-08-13-32-50.png directly shows in-game characters, HUD, digit5/star and a Korean defense tutorial ending “약한 공격을 막아라!”. No missing-glyph box is apparent in the visible line; small-size legibility and all animated states are not fully graded. This is genuine gameplay rendering, but physical input timing and transition causality were not instrumented. Character selection, 잠김 and brief filming cues are not present in this retained frame. No rewind, reset or selection input was made.

The next observation call returned “window is minimized; call activate_window, refresh with get_window, then retry get_window_state”. Per the parent instruction not to force focus or interfere, no activation/restore/retry was performed. F12 did not execute in that failed call. All further GUI/input paused. Instance was not closed. Last retained actual scene remains13-32-50. This is an observation blocker, not a game crash or localization defect.
