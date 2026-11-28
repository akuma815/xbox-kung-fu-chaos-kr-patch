# Immutable addendum: v0.8.136 White mapping and continuous L3

Static-only investigation, 2026-11-08. No UI API was initialized or called. No process/device queries, live config, runtime003 HDD/EEPROM, or input were accessed. Prior REPORT.md and static_identity.json remain unchanged.

## Established default mapping
For standard SDL-recognized Xbox/XInput pads, stock xemu v0.8.136 maps White to the LEFT SHOULDER (LB), Black to RIGHT SHOULDER (RB), Back separately to Back, and L3 to left-stick click. This is now source-derived, not an LB/Back guess.

Evidence chain from official commit fc24584ce88f0915ad7f04775bb7712c2e3f49ee, retained project snapshots:
- config_spec.yml lines 162-182: back=4, lstick_btn=7, lshoulder=9, rshoulder=10.
- Official SDL3 SDL_GamepadButton enum defines those values as BACK, LEFT_STICK, LEFT_SHOULDER, RIGHT_SHOULDER respectively.
- ui/xemu-input.c lines 566-584 polls SDL_GetGamepadButton with the per-controller mapping; lshoulder is placed in internal bit 10, rshoulder bit 11, lstick_btn bit 12, back bit 8.
- The same file's explicit keyboard mapping, lines 528-533, labels the exact bits: back=8, white=10, black=11, lstick_btn=12. The debug output at lines 71-75 agrees.

Sources:
https://github.com/xemu-project/xemu/blob/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/config_spec.yml#L162
https://github.com/xemu-project/xemu/blob/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/ui/xemu-input.c#L510
https://wiki.libsdl.org/SDL3/SDL_GamepadButton

Caveat: config_spec declares defaults, not current device settings. xemu permits per-controller remapping and SDL can map device controls. No current configuration/device was inspected, so report LB as the DEFAULT pending a permitted mapping check, not as a confirmed observation of the user's exact pad.

## Practical character sequence
With standard mapping verified, main menu: hold left-stick click continuously; press B, A, LB, D-pad Down, Y, B, A, D-pad Left, D-pad Left, A, D-pad Down; release left-stick click. Each repeated Left must be a separate tap. Do not use Back in place of White. This route remains NOT_RUN on the pinned game revision and must use a disposable QA save because unlocks may persist through autosave.

## Can the supported automation hold L3?
No supported continuous-L3 automation route is established by the available interfaces.

xemu v0.8.136 ui/xemu-input.c lines 482-494 dispatches only SDL keyboard or SDL gamepad, and lines 561-586 polls the real SDL gamepad button state. There is no callable external gamepad-press/hold protocol in the inspected path. The existing offscreen report's bounded monitor/QMP finding is for v0.8.139; this addendum does not silently promote that full schema analysis to v0.8.136. The exact v0.8.136 input consumer still provides no evidence of a QMP-to-SDL-state bridge, so QMP send-key is not a justified replacement.

Read the installed supported sky window2 API documentation without invoking it. Its input API offers press_key(key, window), a single keyboard chord; no gamepad button API, independent key_down/key_up, duration parameter, or across-call held-state contract is documented. Repeated chords such as 3+B, 3+A are NOT evidence of continuously held L3 across a sequence. Do not invent such a guarantee, directly invoke helpers, inject input with a custom driver, or install a trainer to compensate.

Stock keyboard fallback is technically distinct: config_spec lines 95-103 maps White to keyboard 1 and L3 to keyboard 3; ui/xemu-input.c reads SDL_GetKeyboardState and can represent concurrent held 3 plus other keys. However, keyboard must be explicitly bound to the relevant controller port, active mappings may override defaults, focused SDL input is needed, and the available automation API does not document continuous key holding. Therefore this does not unblock assistant automation. No binding/config changes were made.

## Next step and scope
Human controller input is required for the documented continuously held-L3 sequence using the presently established supported interfaces. Once local interaction and a disposable QA runtime are approved, verify the controller mapping and let the user hold L3 while entering the sequence. Alternatively, a human may use an already correctly bound keyboard and hold 3 continuously, but neither binding nor input is authorized by this static research task. Assistant must not touch runtime003 or user saves. No new authorization has been inferred.

The skill-page resource read for API documentation returned an environment callback error; the same installed static documentation file was successfully read directly. No denied UI action was attempted or retried.
