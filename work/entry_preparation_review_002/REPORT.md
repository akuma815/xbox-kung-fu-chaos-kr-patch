# Independent preparation binding addendum 002

2026-11-10. PASS_ENTRY_PREPARATION_BINDING for preparation freeze1ce6594e52ad58aef3506abe401f42cb59dc99c9ad3b3b330e611cc00647d68c. This is a file-only binding review, not a runtime action or authorization grant.

## Narrow checks

- The five runtime/input-pin copies exactly match reviewed entry_identity_probe_002. Its implementation freeze is da465a2972e3a5929a520b6c8e585db69ef435a58e1b4104c452e2e2180fd4e1; narrow code-review freeze is97a4123f6c82b7948b74b3e40f17ff8d863b8be40e2ff3b1f7a74ff9b72a46df. Both controller and broker append exact ['-accel','tcg','-S']; activation verifies the same argv.
- Reuses only the still-unused isolated_entry_trial_001/instance. All seven prepared input files were independently hashed, including the full ISO017. New destination file IDs are distinct, single-link and non-reparse; readonly/writable attributes match the manifest. New QCOW2 has no backing file/snapshots. The new config points only at these private inputs, with unbound Xbox ports, background capture/vibration off, zero guest audio gain, network/update checks/application shader cache off. No old used HDD, EEPROM, config or save was read.
- ISO017 SHA256 is36322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4. Config SHA256 is c8c31b7b4e794f058872a1afc2eee83123ba89bb092f71862669b5448121356d. Source disk identity is separate from the96-byte runtime fingerprint.
- Both001 and002 attempt markers and runtime outputs are absent. The new activation checks both markers, then exclusively creates the original001 marker before its own002 marker, all before controller invocation. A partial marker failure remains consumed without launching. This prevents old/new activation races from reusing the same instance.
- Default/import/CLI are inert. No valid current runtime authorization is embedded. A trusted caller must supply the final review hash plus a genuine current-scope callback. The callback must retain the real message/transcript binding and exact entry scope; an old discovery-only grant is insufficient. Review files themselves do not grant this authority.
- Only the existing reviewed controller can launch; its exact retained Popen/instance/argv is checked on subsequent scope verification. Original-handle termination/wait/close remains in its finally path, with uncertain cleanup preventing overall success. No PID adoption/reconnect path was added.

## File-only checks performed

Six focused preparation tests passed. Independently exercised validate_preparation with this final review binding: all code/source pins and seven new asset hashes passed. Then called the activation gate with a deliberately invalid current-scope callback returning None: it raised the expected scope error before any marker or controller invocation. Both attempt markers and runtime records remained absent. No actual process, socket, TCP-table, Win32, emulator, UI/audio/input API was invoked.

The startup -S rationale is source-supported normal-startup behavior, not a measurement of the installed binary. The actual future observation still must establish entry T05/EIP, seven reads totaling96 bytes, acknowledged removal and24-byte sampled equality, followed by owned cleanup. No EN trace or localization result is claimed.

## Exact binding

Activation-review file: REVIEW_BINDING.json
SHA256: 6ccfc843cb1cc91e02dfea763b91a41ecb3712547018e8590dbacd8ff54bfa4a

Prepared activate.py SHA256:6659e3962a9bde979777773c3285e37478113eb306036731a1a4c51c71485091
READINESS.json SHA256:ed3846f85e8fbff3600b5743377fe99db374dac14dc4ecdb819b12133f04091d
PREPARED_ASSETS.json SHA256:c97c7a33c0fafaedc5a197597d8deca1a5e02a250946ff5031dd72987d06cc87

No remaining narrow preparation/binding defect was found. A future actual run remains a separate parent decision under the current task scope, never an implication of this PASS.
