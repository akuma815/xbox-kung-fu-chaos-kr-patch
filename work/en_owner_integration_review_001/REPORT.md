# Final EN preparation binding review

## Verdict

PASS_EN_PREPARATION_BINDING for work/isolated_en_trial_001, exact freeze e7e36d8821241e645dcf630d844f3233692e38075157bf48bbfa684a6c454ee6.

PREPARED_NOT_RUN / NOT_AUTHORIZED. No emulator launch, process access, socket, UI, input or audio action was performed. No CURRENT_AUTHORIZATION, ATTEMPT_STARTED, CONTROLLER_ENTERED or CONSUMED marker exists in the actual prepared package or its instance. This review is an integrity/preparation verdict, not permission to execute.

Final frozen rerun:61 producer tests and14 independent tests pass.24 package files and101 input pins verified. The seven newly prepared destination files were independently hashed and checked; recorded source paths were not opened for this input validation.

## Integration findings

The new owner retains one original Popen and opens one broker connection. Entry discovery supplies actual pinned50-register/344-byte metadata. Seven identity reads total96 bytes; entry trap removal must be acknowledged and the24-byte entry reread must match. Empty entry buffer, exact same channel, matching annex/deadline, completed entry ledger and unconsumed transfer are required before EN admission. The vCPU token is transferred but never called guest-thread identity. Independent tests reject mismatched channel/deadline/annex, entry removal uncertainty and changed post-removal bytes before any EN command.

The EN probe copy retains its previously reviewed SHA25681b655f4622fa4745e8df938281a148cb01202789ff03f678d4782bc7c59bbaf. No alternate protocol or arbitrary debugger interface was introduced. Its normal texture-loop, duplicate-target rejection and raw native-metadata limits remain as described in ../en_resource_probe_review_001/REPORT.md. Full-chain fixtures include64 readers on exactly one connection.

Transport buffers at most4096 bytes per actual receive, counts actual EN inbound bytes against262144, validates ownership at every real send/receive, and checks the same deadline while serving cached bytes. Any buffered trailing bytes block the next send, including response ACK. This avoids per-byte file hashing and native table queries without changing the reviewed probe or permitting another connection. Partial sends must be the exact remaining suffix; uncertain controls do not replay, reconnect or resume.

## Common deadline and cleanup

Launch time is recorded before Popen. Startup has the original15-second bound; entry and EN receive the SAME absolute launch+90 deadline. Both protocol stages stop no later than launch+80, preserving10 seconds for transport close and original-handle cleanup. Local65-second protocol limits cannot reset the common deadline. Close attempts use at most2 seconds; process wait is clipped to the remaining deadline and at most5 seconds. Every late reply, partial-send timeout, invalid/reversed clock or overrun is unresolved.

This is a cooperative deadline, not a guarantee that Windows or a synchronous API can be forcibly preempted. A hung creation call without a retained handle cannot safely be replaced by PID scanning or broad process termination. No such workaround exists. Overrun or unobserved exit never becomes success.

Cleanup acts only through the retained object returned by this new launch. If API construction or initial identity acquisition fails after successful Popen, that exact retained handle is still terminated; no PID lookup/adoption occurs. Initial log failure prevents Popen. Later log failures do not suppress cleanup. Final-clock exceptions and close-timing errors preserve cleanup evidence. Independent outer-controller tests replace every process/API/channel with an in-memory fake and exercise these real orchestration branches.

## Defects caught and corrected

- Entry result now becomes UNRESOLVED if final buffer/deadline checks fail, rather than retaining a prematurely assigned pass.
- Early native API/identity failure no longer strands the newly created owned process.
- Activation hashes the exact owner source bytes it executes. Runtime modules likewise execute exact checked bytes; dependencies are pinned when loaded. Source checks occur at stages, not once per byte. This minimizes accidental replacement risk under the documented nonmalicious-host model, not a hostile-host security proof.
- New scope explicitly names the EN continuation; an entry-only ticket is not silently repurposed.
- A stale test assumed preparation blockers must always remain. It now tests the real missing-authority gate and asserts no Popen.
- The independent transient disk-failure case found a genuine persistence-order bug: final runtime file could say OBSERVED while the returned record was downgraded. The corrected owner downgrades prior persistence failures before final save and still downgrades in memory if that final save fails. Both persisted and returned status are now UNRESOLVED_EVIDENCE_PERSISTENCE for the reproduced case.

Historical INITIAL_* test logs include reviewer fixture mistakes, not implementation failures: the entry fake timeout mode uses override=None, and the outer-controller fake clock must also be injected into the cleanup default. Corrected final tests are the authoritative results. TRANSIENT_WRITE_RESULTS.txt records the real reproduced persistence defect; FINAL_OWNER_RESULTS.txt confirms its correction.

## Input isolation and authorization boundary

INPUT_VALIDATION.json records hashes, sizes, distinct normal-file identities, single links, readonly flags and unchanged before/after metadata for all seven prepared destinations. The fresh HDD has no QCOW backing file or snapshots. The authored new config points only to the prepared private copies, disables networking/update checks/shader caching, sets guest volume0, and disables controller auto-binding/background capture. Empty games/screenshots directories and absence of runtime outputs/markers were checked. No original/current/historical/used HDD, EEPROM, save or configuration was read or changed by this review.

A visible SDL/OpenGL window, focus or error dialogs remain possible. Guest-volume0 does not guarantee silent device/system/error behavior, and a focused GUI can receive user input. No automation input is planned or authorized by this review.

Default entrypoints are inert. Actual execution still needs externally verified current user permission for the concrete trial, exact current authorization/review hashes, the exact reviewed freeze and unused storage. A local transcript file, this binding or a timestamp is not itself user permission. Exclusive markers in both trial and instance plus controller-entry consumption prevent reuse, including failed activation. Previous consumed entry evidence is not an active session or EN authorization.

## Freeze history

All preparations below were unused and unrun:

1.7ceefe39e1363f1adb89fe59482a4c58c2efd0543aa82b26e9908ff9032f5aef: superseded because final readiness invalidated a stale test assertion.
2.1bf7c8af6ab7b0d77aad4c0e0dfa1fa70e875b08680278caafeb95d7faa4ddbb: test-only correction and FINAL_TEST_RESULTS addition, no runtime-code change from the previous freeze.
3.e7e36d8821241e645dcf630d844f3233692e38075157bf48bbfa684a6c454ee6: narrow owner persistence-order fix and updated final test evidence. ONLY this final freeze is accepted by REVIEW_BINDING.json.

External history: ../en_trial_preparation_history_001/HISTORY.md. No missing old snapshot bytes were reconstructed. Existing003 and the earlier independent EN probe review remain preserved.

## Artifacts and interpretation

REVIEW_BINDING.json is the machine-readable exact-freeze verdict. FINAL_VERIFY_RESULTS.txt, FINAL_PRODUCER_TESTS.txt, FINAL_CHAIN_RESULTS.txt and FINAL_OWNER_RESULTS.txt contain final reruns. test_chain_independent.py has7 same-channel boundary tests; test_owner_faults.py has7 outer-owner failure tests. Synthetic markers existed only in isolated reviewer temporary fixtures and were removed by their test harness; no real preparation markers or approval were created.

No runtime EN acquisition, rendering, Hangul visibility, residence/lifetime, natural A/V behavior or product correctness is established. No product patch/build or game/firmware transfer occurred. Reviewer outputs remain separate from the prepared package and prior probe review.
