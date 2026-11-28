# Independent entry identity review 001

2026-11-10. FILE-ONLY REVIEW AND INVENTED-CHANNEL TESTS. No real xemu, Win32 process/TCP API, socket, UI/audio/input, or user/used HDD/EEPROM/config/save access occurred.

## Decision

PASS for the narrow future-only implementation at the exact hashes below. No remaining protocol/integration code blocker found in this reviewed snapshot. This is not runtime authorization, runtime success, whole-disc identity, EN asset reachability, or localization verification. Default readiness remains blocked and no activation exists.

The implementation now includes the concrete broker and retained-process lifecycle path, rather than only an abstract injected-channel seam. Old frozen packages are unchanged according to input pin verification.

## Findings fixed before freeze

1. Independent invented late replies initially showed that a 3-second insertion/removal receive could pass a supplied 2-second I/O timeout while inside the overall budget. The final timed-channel wrapper rejects those responses, preserving uncertain mutation state with no retry. The actual broker also preserves its per-I/O elapsed checks.
2. The controller initially verified entry_probe.py but imported it through the normal module cache. It now rejects preloaded runtime modules and executes the exact verified snapshots of all three runtime modules.
3. Actual capture provenance now remains observed_unattested when identity passes but later removal, comparison or cleanup fails. Overall failure is not promoted to success.

## Verified finite contract

Explicit -accel tcg in exact owned argv; one owned connection; pinned actual discovery metadata (50 registers, 344 bytes, EIP offset32/width4); exact vCont? and virtual-mode gate; one Z1,1d8cb0,1; one plain c; one expected natural T05; exact 688-hex g payload with only EIP retained; seven fixed manifest reads totaling96 bytes; one acknowledged z1,1d8cb0,1; entry24-byte reread equality; transport close and original retained-handle termination/wait/close. No second resume, no Z0, no arbitrary m addresses, no PC repair, no interrupt, ?, D, monitor, single-step, guest call, mutation retry, reconnect or existing-process adoption.

The seven identity reads total96 bytes. The g read is separately344 register bytes. The final entry reread is separately24 bytes, making selected guest-memory budget120 bytes. Partial samples do not prove whole XBE/ISO identity; separate full launch ISO017 binding remains required. The source supports the host-list TCG path, not an observed runtime nonwriting result. Guest Xbox thread identity stays unknown.

The owned ledger distinguishes insertion_uncertain, installed, removal_uncertain and cleared_acknowledged. A wrong site/stop/identity or late/ambiguous mutation fails without recovery commands. Process exit does not relabel uncertain removal as acknowledged removal. Overall success is downgraded when owned cleanup is uncertain.

## Deadline meaning and tests

The 2-second bound is per send/receive/close call, not a new 2-second whole-command bound. Partial frame I/O may use several calls within the90-second total probe bound. Discovery is bounded15 seconds; natural-stop reception after c ACK is bounded60 seconds; startup readiness15 seconds; cleanup wait5 seconds. Natural-stop deadline is checked for buffered bytes and after stop ACK. Synchronous OS/file checks are cooperative and not a hard-preemptive watchdog.

Independently reran all17 producer unittest groups and verify_package.py on the final frozen bytes: PASS. Added three focused late-mutation cases: late insertion3s, late removal3s, late removal91s all end UNRESOLVED without mutation retransmission. Added two concrete-channel fake cases with c ACK separated from deferred T05:59s passes the sequence;61s fails while running, sends no subsequent debugger command and closes. These use only invented sockets/API/process objects, not real OS APIs. Exact test outputs and hashes are in INDEPENDENT_CASES.json and DEFERRED_STOP_CASES.json.

## Smallest remaining step

Prepare one genuinely new unused dedicated instance and bind exact paths, executable, config, fresh writable assets and full ISO017 hash in a separately reviewed preparation/activation record. The activation must pin the final reviewed package, provide the current scope/preparation verifier, and call the existing concrete run_once path once. Current blocked READINESS must not simply be cleared without that binding. No new general debugger framework or per-PID/port user approval is implied. This step observes entry identity/removal only; it does not include a subsequent EN load trace.

## Exact reviewed hashes

PACKAGE_FREEZE.json SHA256 9c2f5152a056e0da239065b3e04e10b7c9807a37575f44f5c371f32684414e2f

discovery_adapter.py SHA256 b574308b2345ce308ee62f7cc690ca40cd996963c01f5b97b8d4342f824dbe28
entry_probe.py SHA256 1d01f32cbd1110268dc9a97a7e4394133cba0af916834557178d172295a2ee20
input_pins.json SHA256 fe5b80bf0c8866c0e8b47667d1b7afdace65854171251c87e1c9f49d942ad8a6
INTEGRATION_DIFF.patch SHA256 7956ad015fbc292f39402af032ac8bf8d1b19c6493b5386aafd868fdfc077a30
owner_controller.py SHA256 4c2bd938bd24261318aeeac77b529cfa09ad43ac73b5253b4e8afcb1f44489f6
READINESS.json SHA256 ead21d8423c0aca1644a9e41ae87595c630a27011ad755a7bbf9af5b1f603f74
REPORT.md SHA256 fb1c07cb4de7f8154ebe0d9b270e56ebc7289355dc27368bc1ed62e1467c3162
test_entry_probe.py SHA256 1829e06c06f81b151d05bd0feca93a33bdcb8bec427c39479122d001ed256833
test_owned_integration.py SHA256 6c392437fd0922d511f5b3feee93ff0ef1d7969e9fcd4ab5abae9550edb13e25
test_results.txt SHA256 76e316c134f64a2737a82cc2305f389e24da7956c47c5dd295795715645ec1ff
verify_package.py SHA256 b5528ef1ccd5f7d3f7a84503740ac94f5b38f79d68a7a53952028fdeab41522b
windows_owned_transport.py SHA256 e252b940908f80e1e70e8efe660ca7325793df91100353fb55a7b36f415b124a
