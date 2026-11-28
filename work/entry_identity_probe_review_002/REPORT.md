# Independent start-paused delta review 002

2026-11-10. PASS_FILE_ONLY_START_PAUSED_DELTA. No launch, socket, real process/TCP/Win32 API, UI/input/audio, or used writable-storage access.

This is a narrow addendum to entry_identity_probe_review_001, not a repeat of the protocol review. All original001 files and review records are preserved.

An independent complete-text comparison confirms that the only production changes are appending exact -S to controller argv and the broker's required argv. The entry protocol and scope-validator module are byte-identical to001. The exact suffix is ['-accel', 'tcg', '-S']; absent, duplicate, reordered or alternative accelerator arguments are rejected before a fake connection. No extra RSP command, unsolicited initial stop assumption, resume, retry, or altered cleanup was introduced.

Read STARTUP_ADDENDUM.md and inspected pinned system/vl.c anchors: input argv is retained; QEMU_OPTION_S sets autostart=0; normal startup calls qmp_cont only if autostart is true. The source review additionally finds no automatic resume in the normal UI initialization paths. Explicit menu/keyboard resume, snapshots/migration and other external control remain excluded. These are source facts, not observed behavior of the installed binary. Future entry T05, EIP and all96 identity bytes remain necessary.

Re-ran four focused invented-channel groups: reject unsuitable argv; controller/broker exact argv alignment; same owned channel with original-handle cleanup; unprepared default remains blocked. All passed. Independently verified final package/source pins. No full parser suite rerun or actual runtime was needed.

Code readiness PASS does not authorize activation. New preparation must pin this code/review and the actual unused input identities. Current conversation scope and retained ownership remain required by the concrete future activation. Guest-thread identity and EN-load evidence remain absent.

Implementation PACKAGE_FREEZE.json SHA256: da465a2972e3a5929a520b6c8e585db69ef435a58e1b4104c452e2e2180fd4e1

BASELINE_REPORT.md SHA256 fb1c07cb4de7f8154ebe0d9b270e56ebc7289355dc27368bc1ed62e1467c3162
baseline_test_results.txt SHA256 76e316c134f64a2737a82cc2305f389e24da7956c47c5dd295795715645ec1ff
discovery_adapter.py SHA256 b574308b2345ce308ee62f7cc690ca40cd996963c01f5b97b8d4342f824dbe28
entry_probe.py SHA256 1d01f32cbd1110268dc9a97a7e4394133cba0af916834557178d172295a2ee20
input_pins.json SHA256 ae4f138ea0dbf92867274fe06b2edad9d935691d7910da94d3a8411b2c920d92
INTEGRATION_DIFF.patch SHA256 7956ad015fbc292f39402af032ac8bf8d1b19c6493b5386aafd868fdfc077a30
owner_controller.py SHA256 68633c89fef10edca2dc58b773c9a1802ece0a39aceb82c10d642eda16a2d9bc
READINESS.json SHA256 918024d8b2f272133387bdf31083c654428b52c31625e8b510d1e1d0a9377203
REPORT.md SHA256 7915093419e1a8991df41a356d7657f01cf865aa76df87b9f3e1b485da142e39
START_PAUSED_DIFF.patch SHA256 ebae1a0cabbb22182cab70a4e0b7a66642fd645741854f17f9b1878e7cb3270f
test_entry_probe.py SHA256 1829e06c06f81b151d05bd0feca93a33bdcb8bec427c39479122d001ed256833
test_owned_integration.py SHA256 c078915fd8c0476eb8035696eff71cf984ade59da54602d690de33c61bdaddab
test_results.txt SHA256 7a8ee6f7a6f39594d031e2de7c979ff419388e7d255dda9515b6c927a80489ad
verify_package.py SHA256 b5528ef1ccd5f7d3f7a84503740ac94f5b38f79d68a7a53952028fdeab41522b
windows_owned_transport.py SHA256 bdf3b6980b1e13a2103783cada7549468c457637f083dac48ed79b29135ae269
