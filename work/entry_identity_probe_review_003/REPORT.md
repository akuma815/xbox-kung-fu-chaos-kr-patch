# Independent launch-budget delta review003

2026-11-10. PASS_FILE_ONLY_COOPERATIVE_LAUNCH_BUDGET. No runtime, socket, Win32/process/TCP query, UI/audio/input or writable runtime-storage access occurred.

This is a narrow timing addendum to review002. The exact -accel tcg -S argv, manifest, command order, broker and ownership-scope types remain unchanged. No wider protocol review or new approval requirement is introduced.

The controller samples and validates monotonic time immediately before Popen and derives launch+90. Startup is clipped to launch+15; postlaunch verification, claim/open and ongoing scope callbacks check the same active-work cutoff launch+80. The probe receives that absolute launch deadline, and uses min(probe start+65, launch+80), including dependency loading, discovery, partial I/O and deferred stop. It never starts a new command after the active cutoff. No local timer reset extends the shared deadline.

Close receives at most2 seconds, clipped toward launch+82; even broken clocks or already-overdue state do not suppress the underlying close attempt. Cleanup terminates only the verified original retained handle, with no file save/callback delaying the termination step, then waits at most min(5, remaining to launch+90). No remaining wait budget or invalid cleanup clock still permits the termination attempt and records uncertainty. Final nonfinite/reversed clock or elapsed>90 cannot produce overall success. Nominal80+2+5 leaves3 seconds for identity/bookkeeping work.

This is a conservative cooperative budget, not hard OS preemption. Blocking Popen, native identity/file operations, close or terminate can return after budget. The code detects available elapsed overruns, stops further active operations and records uncertainty. It cannot prove that a real window will close before90 seconds under an OS stall; no watchdog or such guarantee is claimed.

Independently reran eleven selected producer fake groups and source/package pin verification: PASS. Added ten focused fake cases: start70 with9-second stop succeeds;11-second stop fails against10-second remaining budget; start80 emits no command; late Z1 and z1 replies remain uncertain without retry; cleanup at83/87/91 uses5/3/0 wait seconds with termination attempted; NaN/reversed cleanup time stays uncertain after termination. All use invented channels/processes/clocks. Their exact current tested code hashes are in the two INDEPENDENT_*_CASES.json files.

No remaining narrow timing blocker found. Final runtime preparation must bind these exact003 bytes and this review, while retaining the same unused instance and original-handle lifecycle. This review itself executes or authorizes nothing.

## Exact reviewed implementation

PACKAGE_FREEZE.json SHA256: 734d7fb8a639c8a5fb94294f501587fecdf5fe73af70dd4ff9aa15aefaa19bb4

BASELINE_REPORT.md SHA256 fb1c07cb4de7f8154ebe0d9b270e56ebc7289355dc27368bc1ed62e1467c3162
baseline_test_results.txt SHA256 76e316c134f64a2737a82cc2305f389e24da7956c47c5dd295795715645ec1ff
discovery_adapter.py SHA256 b574308b2345ce308ee62f7cc690ca40cd996963c01f5b97b8d4342f824dbe28
entry_probe.py SHA256 ba3e103872069a3bba9aab8f72d3d99621a5189bed02d9baf1f7f0a6619023b3
input_pins.json SHA256 2b1f237e3b6a30e87577886d39743ba8f1780867539628dd4061f12b4bfc920a
INTEGRATION_DIFF.patch SHA256 7956ad015fbc292f39402af032ac8bf8d1b19c6493b5386aafd868fdfc077a30
LAUNCH_BUDGET_DIFF.patch SHA256 5ab138782eba9b374df7ad07789ab4be574cdbd24603affd79e8e684a9a00756
owner_controller.py SHA256 65eb635d8a971ff930f7b7e159ea63f98d9c2c2fb2de8fa892a69f3f8a34d40d
READINESS.json SHA256 918024d8b2f272133387bdf31083c654428b52c31625e8b510d1e1d0a9377203
REPORT.md SHA256 cd7398208aab72f99337df07a6196e72c76db5aa775d9bb82974c4e446655b89
START_PAUSED_DIFF.patch SHA256 ebae1a0cabbb22182cab70a4e0b7a66642fd645741854f17f9b1878e7cb3270f
test_entry_probe.py SHA256 1829e06c06f81b151d05bd0feca93a33bdcb8bec427c39479122d001ed256833
test_launch_budget.py SHA256 55ab3d4b87963e1e8ae677fe3b3541ecdf2457d173868082c37782d33654fd9c
test_owned_integration.py SHA256 c078915fd8c0476eb8035696eff71cf984ade59da54602d690de33c61bdaddab
test_results.txt SHA256 a8c7376631c2a490825e736d3aa9c8ecac93024b039b6b723f85ec0d028b4f51
verify_package.py SHA256 b5528ef1ccd5f7d3f7a84503740ac94f5b38f79d68a7a53952028fdeab41522b
windows_owned_transport.py SHA256 bdf3b6980b1e13a2103783cada7549468c457637f083dac48ed79b29135ae269
