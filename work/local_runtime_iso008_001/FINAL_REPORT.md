# Local ISO008 runtime test: partial observation, user-stopped

## Result

Exact ISO008 launched and reached the original intro and a normal main-menu scene in xemu 0.8.136. Native F12 screenshots show English text, not the intended Korean main-menu title or strings. This is a runtime localization discrepancy, not a successful localization verification and not proof of its cause. No full playthrough or release-readiness claim is made.

The user stopped Computer Use with the physical Escape key during the attempted Return input. That input's outcome is uncertain. All GUI/input operations stopped immediately. The isolated emulator process PID 16140 may remain open; its current state has not been queried and it has not been closed. Screen/input control was released.

The later record-finalization step performed only read-only file hashes and wrote new report/hash records here. It did not query or control any process, emulator or controller, or modify the live clone/config.

## Exact artifact and execution binding

- Target: build/poc_integrated_1010_008/KungFuChaos_Integrated1010_Loading_Locked_HUD11_Dev_008.iso
- Size: 3,482,644,480 bytes.
- Independently recomputed whole-image SHA256 immediately before launch: 91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56.
- Target identity: target_identity.json. Independent static evidence remains work/integrated_image_independent_verify_008/FINAL_REPORT.md; static checks do not replace this runtime result.
- Host: DESKTOP-43R97KL. Existing executable: H:\xemu-win-release\xemu.exe.
- Actual logged version: 0.8.136, commit fc24584ce88f0915ad7f04775bb7712c2e3f49ee; VULKAN renderer, AMD Radeon RX 9070 XT, 128 MiB guest setting.
- launch.json and process_binding.json record the exact executable, isolated working directory, config_path and PID at launch.
- stdout.log records generated QEMU launch parameters naming the exact ISO008 CD image, isolated HDD and EEPROM, and requested original MCPX/retail BIOS paths.
- No independent monitor query of mounted CD was performed. Launch/config evidence must not be described as runtime proof that the localized asset bytes were consumed from that disc.
- No firmware fallback, target replacement, rebuild, source-video change, cache clearing, or cloud transfer occurred.

## Isolation and original preservation

prepare.py records the preparation. A fresh directory and full local HDD/EEPROM copies were used. Copy hashes were checked before launch. The existing HDD contains prior game progress and potentially cached resources: the menu visibly reports 9% UNLOCKED. This was not a blank HDD run. EEPROM contents/secrets were not parsed or displayed.

original_before.json and original_after.json establish identical SHA256, size and modification time for all six protected originals: xemu executable, xemu.toml, xbox_hdd.qcow2, eeprom.bin, mcpx_1.0.bin and bios_retail_4627.bin. All after-hash reads had stable size and modification time during the read. This establishes preservation at the recorded hash time, not a claim about any later user activity. The original HDD's complete 1,542,979,584 bytes were hashed.

config_before.json binds the initial isolated config. At the last pre-stop file read, xemu had rewritten that config to add a discovered physical gamepad on port2 despite the initial blank port2-4 values. Port1 remained keyboard. This auto-binding is a limitation of the attempted controller isolation. No further controller changes were attempted. Initial display.window.fullscreen was logged as an unrecognized key; the instance nevertheless exposed a normal titled window. Shader caching and NVIDIA profile setup were disabled in the isolated config. Original settings were not edited.

## Observations and native captures

All images below are original xemu F12 framebuffer captures in screenshots/. No mockups, static asset previews or QMP VGA screendumps were used as runtime evidence.

- xemu-2026-11-08-12-39-21.png: original intro, 'Presents a Shao Ting Film'.
- xemu-2026-11-08-12-39-38.png: normal main menu, English 'KUNG FU CHAOS', 'NINJA CHALLENGE', 'BATTLE GAME', 'CHAMPIONSHIP', 'MINISERIES', 'FREESTYLE', 'REHEARSAL', 'SPECIAL FEATURES', 'GAME OPTIONS', '9% UNLOCKED' and English help/SELECT labels.
- xemu-2026-11-08-12-40-05.png: English main menu after Ctrl attempt; no visible selection transition.
- xemu-2026-11-08-12-41-14.png: English main menu after A attempt; no visible selection transition.

Windows window capture failed twice with FrameArrived/window capture timeouts. Native F12 was the successful observation route. Its changing intro/menu frames are actual scene evidence. Source-confirmed stock v0.8.136 mapping is A=a, B=b, Start=Return, D-pad=arrow keys; Ctrl was an initial ineffective input, not a valid mapped A action. A did not produce a visible transition in the retained capture, so controller interaction is not verified. Return was interrupted by Escape and is not credited as executed or failed.

Source references for keyboard defaults and SDL controller handling:
- https://github.com/xemu-project/xemu/blob/v0.8.136/config_spec.yml
- https://github.com/xemu-project/xemu/blob/v0.8.136/ui/xemu-input.c

## Explicit coverage limits

- Boot and original intro: OBSERVED on this exact launch configuration.
- Main-menu rendering: OBSERVED, English; intended Korean title/font/text NOT_OBSERVED.
- Korean loading logo: NOT_TESTED; no retained loading-screen capture.
- Korean locked label and navigable locked-state behavior: NOT_TESTED.
- Normal gameplay, Korean HUD cues, ranks 1-4 and +3/+6 penalties: NOT_TESTED.
- Gameplay input/START transition: UNVERIFIED; Return outcome uncertain.
- Language setting, resource residency, cache-versus-disc selection and discrepancy cause: NOT_TESTED/UNPROVEN. English appearance alone does not prove the selected locale or exact source asset bytes.
- Save/reload, long-session stability, audio, complete playthrough and release readiness: NOT_TESTED.

## Evidence files

prepare.py; target_identity.json; original_before.json; original_after.json; config_before.json; launch.json; process_binding.json; stdout.log; stderr.log; screenshots/*.png. The live xemu.toml and local media remain in place and were not modified during finalization. evidence_hashes.json records file hashes for the retained evidence, with before/after stat checks; it excludes live media/config and itself. No original files were deleted.
