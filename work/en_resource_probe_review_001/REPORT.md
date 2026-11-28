# Frozen independent review: EN resource observer001

## Result

PASS for the bounded file-only protocol implementation and its stated acquisition/dictionary-correlation scope. NOT runtime ready: no live owner/channel integration or EN observation was performed. Frozen package and input pins verified; producer22 tests and independent40 tests passed on the same final snapshot.

Reviewed package: work/en_resource_probe_001
PACKAGE_FREEZE.json SHA256: 29713828ac98ba39246fa8882db037c5f23fab98726e88839671554523713489
probe.py SHA256: 81b655f4622fa4745e8df938281a148cb01202789ff03f678d4782bc7c59bbaf

## Source review and fixes

The exact reader stop is0x1F5592 before ADD ESP,12. Six sparse caller DWORDs total24 bytes, with guards P+2C=1947E9, P+68=17520A, and P+4=P+20 checked before output. Failed native return cannot read output. At dictionary0x1947E9, C=P+30 and C+38 rechecks the surviving caller, adding4 bytes. EAX must equal captured dictionary ESI; descriptor+10 has not yet been published and is never read as if it had.

The source-worker active-item addendum establishes the exact job filename location and wrapper-name extent. Active EBP cursor, group, index and EBX descriptor association are source-correlated, not arbitrary pointer enumeration. Count1..192 is consistent with the initializer's16128-byte range, stride84. Exact16-byte global_en.group NUL prefilters other groups before wrapper reads. Exact15-byte fe_font_simple NUL, descriptor hash/type/sector/length, new-wrapper dictionary0 and refcount1 identify the bounded candidate.

Fresh native provenance is linked through native reader -> raster -> compressed allocator1F2540 -> native allocator2BAA10 -> primary store1F2582 -> successful wrapper output. Native header allocation is exactly0x14 bytes. Reads include raster512x2048x32 and extension format15/mips1, then native+0,+8,+C,+10 only. Native+4 backing pointer and texels are not read.

Independent review found and producer corrected:
- Callback identity was originally checked after wrapper reads. It now precedes output/object reads. A premature entry-time check was also removed because initialization need not have occurred.
- Nonzero native EAX now requires exact1; a failed later reader after font selection terminates the transaction.
- An initial native extension implementation confused +14 mip count with compressed format. Source argument flow proves +11=format15 and +14=mips1. Final code and independent fixtures explicitly test this distinction.
- Native+8 is now word8_raw, not an unsupported serial/generation claim.
- Inbound byte limit is checked before receiving another byte.

These source arguments apply to the unchanged hash-bound ordinary game. They are not literal observed memory mappings, malicious-guest safety proofs, universal allocator bounds, or future object-lifetime guarantees. No qRcmd route is implemented or needed for this scoped argument.

## Controller and bounds

The actual pinned negotiated XML contains50 registers and describes344-byte g packets. The whole packet is validated transiently; seven needed scalar registers are selected by parsed offsets. Metadata mutations and malformed short/long/nonhex packets fail before trap insertion. A vCPU token is not labeled a guest thread.

The reader trap remains logically covered across each ordinary iteration: verify original instruction, remove owned trap with OK, issue one plain s, verify natural T05, same vCPU, expected next PC/ESP and preserved registers, then rearm with OK. Source-bound step flags0x7 are queried, never set. Multiple nonfont textures before/after the font are valid. Duplicate font names on the same or a different wrapper terminate with explicit ambiguity rather than overwrite selection.

Z/z/c/s uncertainty never triggers command retransmission, speculative removal, resume or recovery. Uncertain trap states remain in the ledger. Close is attempted once; failure downgrades success. Owned process termination remains external and is not falsely reported as done by this library.

Hard bounds are64 reader hits,130 stop/step events (ordinary successful maximum129),512 guest bytes/event,16384 guest bytes aggregate including rejections,262144 inbound wire bytes,4096 response payload bytes, and at most65 seconds observation within the original90-second owner deadline with10 seconds reserved for cleanup. Wire cap is inbound, not bidirectional. Tests cover exact64 success versus65th-hit rejection, byte/event prechecks, and clock expiry immediately after continue without retry.

## Frozen tests

FROZEN_VERIFY_RESULTS.txt: package and input hashes verified.
FROZEN_PRODUCER_RESULTS.txt:22 producer test methods passed, including fault matrices.
FROZEN_SEMANTIC_RESULTS.txt:24 independent semantic methods passed.
FROZEN_WIRE_RESULTS.txt:16 independent controller/wire methods passed.

Independent semantic fixtures use separate byte maps and direct phase methods. Wire tests reuse only the producer's invented byte-channel fixture and assert controller outcomes independently. They cover wrong source phase/callers/output, failure suppression, EN/name/descriptor mismatch, normal texture order, duplicate target, native offset/type/count/null/wrap/shape faults, malformed registers, wrong step, changed CPU, final removal and rearm uncertainty, deadlines and budgets. Tests establish implementation behavior only. Initial failed tests and draft notes are retained as historical work, not the final result.

## Remaining live prerequisites and claim limits

The separate owner integration must preserve fresh isolated ownership, exact game/emulator pins, actual negotiated metadata,003's seven entry identity reads and acknowledged entry-trap removal on the SAME channel, and the original absolute launch deadline. Existing003 closes its channel, so invoking it then invoking this library is not an integration. A reviewed composition plus retained owned-handle cleanup on every outcome is still required. Any live trial must be within the user's concrete authorized scope and use a fresh instance; none was run here.

A future accepted trace would establish source-correlated EN font acquisition and that dictionary invocation's completion, including limited raster shape and raw native metadata. Native format/size decoding, secondary topology, cryptographic texel identity, guest-thread identity, long-term residency, frame/drain/release, GPU completion, rendering, Korean visibility, natural A/V timing and product correctness remain unproved. No additional register-only experiment is required to resolve the source read domains.

Existing isolated_entry_trial_003 remains actual entry/fingerprint/removal/owned-exit evidence, not an EN trace and not a reusable instance.

## Scope preservation

Read-only source/file inspection and synthetic tests only. No emulator or process control, network, UI, input/audio, HDD/EEPROM/save/config access, firmware/game transfer, activation marker, product patch/build, or edits to producer/prior packages. All reviewer outputs are confined to work/en_resource_probe_review_001. No denied, pending, or uncertain live action occurred.
