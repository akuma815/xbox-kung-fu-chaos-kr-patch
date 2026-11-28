# Addendum: stock keyboard controller, exact v0.8.136

Official tag resolved to commit fc24584ce88f0915ad7f04775bb7712c2e3f49ee. Read-only source inspection on 2026-11-08; no emulator or GUI operation by this researcher.

Defaults in config_spec.yml:
- Xbox A/B/X/Y: keyboard A/B/X/Y (SDL scancodes 4/5/27/28).
- Start: Return/Enter (40). Back: Backspace (42).
- D-pad: arrow keys (left 80, up 82, right 79, down 81).
- Left stick: E/S/F/D for up/left/right/down.
- Right stick: I/J/L/K for up/left/right/down.
- White/Black: 1/2. Left/right stick click: 3/4. Guide: 5.
- Left trigger: W (26). Right trigger: scancode 18, O; source comment incorrectly says w. Not needed for current selection task.

Ctrl is not stock A. Existing user keyboard mapping can override these defaults; inspect the active configuration rather than assuming reset defaults.

Binding is required. ui/xemu-input.c initializes a keyboard ControllerState, then calls xemu_input_get_controller_default_bind_port. This compares literal keyboard against the configured input.bindings.port1 through port4. If no match, it leaves keyboard unbound. config_spec.yml declares these port values as strings with no keyboard default. The auto_bind=true path binds newly added SDL gamepads, not the startup keyboard path. For the first player, the desired saved setting is [input.bindings] port1 = "keyboard". Do not edit a live configuration file assuming it will take effect immediately; use an authorized existing controller binding UI or an approved controlled configuration/restart flow. This note does not authorize either action.

USB XID input reads bound ControllerState via xemu_input_update_controller; keyboard values come from SDL_GetKeyboardState. Ordinary focused SDL key input is required for the stock keyboard route. QMP send-key is not that route. Seeing the game menu does not prove a keyboard controller is bound. First verify binding, then ordinary A or Enter and arrows as appropriate to the game. A failed Ctrl press is not evidence that the translated build or game is stuck.

Official immutable sources:
https://github.com/xemu-project/xemu/blob/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/config_spec.yml
https://github.com/xemu-project/xemu/blob/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/ui/xemu-input.c

Source snapshots are retained beside this addendum with their notices. Findings concern v0.8.136 specifically, not inferred from the earlier v0.8.139 report. No cloud assets transferred or changes to the emulator made.
