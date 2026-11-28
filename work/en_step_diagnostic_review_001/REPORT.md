# Independent diagnostic-only delta review

## Verdict

PASS_DIAGNOSTIC_ONLY_DELTA for en_step_diagnostic_001 freeze7af282ff5e28a6e6935f918bb35c4653785e8c47356ef91766da2fa449a74cfe, probe.py SHA256d949be25cab3a38403b57574bec0c84d37d4bf1310518fefc30667cdec7d554b.

The bounded logging change preserves the existing protocol behavior in inspected code and controlled comparisons. No execution authority is granted. No actual xemu/process/socket/UI or used HDD/EEPROM/config access occurred. No consumed package, historical outcome, game or product artifact was changed.

## Frozen scope

The published probe.diff exactly matches the actual change from the previously reviewed probe81b655f4622fa4745e8df938281a148cb01202789ff03f678d4782bc7c59bbaf. The consumed001 probe still matches that baseline. All9 frozen candidate files,3 input pins and locally retained source-verification hashes were checked.

Only these additions exist: initialize last_control, reset it before a control send, preserve a returned bounded framed control reply before semantic stop checks, mark accepted stop shape/vCPU, attach the same seven parsed registers to the current event before semantic checks, and return last_control_observation. No command, guest read, register selection, validation ordering, breakpoint control, retry/recovery, deadline, wire limit or cleanup behavior changed.

## Independent verification

Producer27 fake-only tests reran successfully. Nine independent test methods passed, including a36-scenario differential matrix and targeted boundary tests. The differential comparison removes only the new diagnostic fields, then requires the complete remaining result to match baseline: status/error, command sequence, trap/control ledger, reads, events, byte counts, close outcome and remaining flags.

Tests verify:
- Third-step off-site EIP retains both preceding reader snapshot and failing step snapshot, while the event remains an unverified stop and result remains UNRESOLVED. Synthetic0x12345678 is a fixture value, never the missing actual PC.
- Wrong PC, ESP and each preserved register are recorded before rejection; no trap rearm follows failure.
- T02, changed-vCPU T05, non-stop and non-ASCII control replies retain exact bounded hex but remain terminal and issue no extra g. They do not rewrite the prior reader event as a new stop.
- Short/long/nonhex/error g packets do not attach stale or fabricated selected_registers to the newly created stop event.
- A new uncertain control clears the previous control reply. Send/NACK/missing ACK/timeout/checksum faults retain reply_received=false and no raw reply.
- A4096-byte framed control response retains exactly8192 hex characters;4097-byte response fails the existing size guard without claiming a received complete reply.
- Complete-frame response-ACK send failure still leaves reply_received=false, matching the producer's explicit limitation. The diagnostic does not preserve partial transport bytes or claim crash-resilient journaling.
- Unselected register sentinel bytes do not appear in the result. Each retained snapshot contains exactly EIP,ESP,EAX,EBX,EBP,ESI,EDI.

stop_validated means only accepted T05 format and consistent vCPU token. It does NOT mean expected successor PC/state, successful instruction execution, guest-thread identity or a passed step. A wrong-PC or malformed-g result can correctly have stop_validated=true together with UNRESOLVED. Verified step events remain separately labeled only after all existing checks pass.

The new persistence payload is bounded by existing130 events with seven32-bit register values per recorded event, plus at most one4096-byte control reply encoded as8192 hex characters. JSON overhead is additional. Existing guest-memory and inbound-wire budgets are unchanged; this is not a claim that serialized output size is unchanged.

## Actual-run interpretation and next integration

The prior runtime's actual wrong EIP was not recorded and cannot be recovered from this delta or fake tests. The source report appropriately treats exception/debug paths as possible interpretations, not an observed cause. Neither a game defect nor an emulator defect has been established, and this change is not a product repair.

Acceptance permits file-only002 integration review of this exact candidate. It does not authorize another run or permit reusing consumed001 authorization/storage.002 must separately preserve the already-reviewed owned same-channel, identity/removal, absolute-deadline, cleanup and explicit authorization boundaries. Its provenance-label normalization must remain separate from this logging-only delta and must not relabel historical001 evidence.

Artifacts: REVIEW_RESULT.json, VERIFICATION.json, PRODUCER_TEST_RESULTS.txt, INDEPENDENT_TEST_RESULTS.txt and test_delta_independent.py. No broad redesign or additional diagnostic command is required by this review.
