# ISO008 retry: prerequisite checkpoint only

No emulator was launched or controlled in this checkpoint. New user approval permits the exact local retry, but launch is waiting for the separately verified fresh HDD copy with the confirmed stale game cache excluded. Prior 001 records and all user originals were preserved.

## Process state

process_precheck.json records zero processes matching xemu* or executables under H:\xemu-win-release at the check time. Our prior isolated PID 16140 was not found; no close or termination action was required. No running xemu was observed using the original HDD. This is not an exhaustive system-wide open-file-handle check and does not guarantee the original HDD is unused by every possible program. Repeat the xemu conflict check immediately before any future launch.

The prior isolated 001 config was read only and still points to 001/hdd.local.qcow2, 001/eeprom.local.bin and the exact ISO008 image. It does not point to the original HDD. Original H:\xemu-win-release\xemu.toml still points to the user's original HDD/EEPROM and older UI667 ISO004; it must not be used for this retry.

## Read-only original pins

original_before.json records all six full SHA256 values and stable size/mtime during reads. Executable, original config, HDD, EEPROM, MCPX and retail BIOS all match the prior 001 original-before SHA256 values. Original HDD is 1,542,979,584 bytes; its full hash remains e618ea7b68f67959365c0087c62bddd051311f6c6014c4b8b6ca7736cb89e8cd. No EEPROM secrets were parsed or displayed.

## Supported controller settings

The exact official v0.8.136 config_spec.yml declares input.auto_bind as a boolean with default true. See auto_bind_source.txt. The new isolated config should set [input] auto_bind=false, explicitly bind port1='keyboard', leave ports2-4 blank, and avoid saved physical mappings. No new config was applied during this checkpoint. Keyboard mapping remains A=a, Start=Return, D-pad=arrows. Actual guest input must be observed rather than inferred from key-tool success. Source: https://github.com/xemu-project/xemu/blob/v0.8.136/config_spec.yml

## Gate

No known emulator collision remains at the observation time, and original hashes are preserved. The next step remains blocked on the fresh offline HDD verification/path handoff, followed by exact config/media identity checks. No GUI inputs, process closure, force termination, deletion, disk repair or cache changes were performed here.
