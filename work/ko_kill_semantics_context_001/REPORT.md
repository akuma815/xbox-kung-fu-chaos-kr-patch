# KO / KILL semantics context 001

## Result that changes translation readiness

KO and KILL must remain distinct score-feedback categories. KO is attached to the action-score event channel, not established as another spelling of a life-loss KILL. Its DOUBLE/TRIPLE forms count aggregated action events, not proven simultaneous deaths. The numbered KO COMBO form uses a separate cumulative counter in steps of five. KILL and SUPER KILL use the other credited-outcome channel. Generic distinct outcome wording can be considered without claiming a particular input, lost life, point value, simultaneous victim count, or permanent elimination; this report drafts no Korean prose and adopts no terms. Translating KO specifically as a death/life-loss count is not supported by this evidence. Retaining the recognizable KO category is safer than inventing an expanded mechanic.

A new +7F2 producer establishes indirect actor credit through the event-associated object's current state. It does not establish an English gameplay name for that classification. Both +7F2 event11 and fallback event12 already display KILL, so the missing subtype name need not be invented in their shared graphic translation. SUPER KILL should retain a special-outcome distinction; equating it with the manual's player-command term remains unsupported.

Important correction to prior addenda: 198850 does NOT universally require target energy depletion before SUPER KILL feedback. Its energy-subtraction and zero-energy test belong to the special-target branch. The ordinary-target branch bypasses that test. Do not use the prior generalized depleted-target description as proof of universal life/energy semantics.

## Scope and reproduction

File-only, original XBE SHA256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. The three preceding frozen evidence packages are pinned in verify.py. Only this new directory was created after checking absence. No assets, previous artifacts, game source, translations, builds, UI, processes, emulators, save files or playback were changed or inspected. No access denial occurred.

Run `python work/ko_kill_semantics_context_001/verify.py` from the project. Default verification is read-only and re-creates all 11 gap-free bounded code units plus raw table/string/constant records from original file bytes. It checks the source hash, prior evidence hashes, exact JSON and evidence.sha256. Evidence SHA256: 36ff5b134cdda9744bc3760802c86ef530f344e989507106b3d504c47c7cf295. This is static proof, not runtime coverage. Repeated consumers are included to bind new conclusions, not claimed as new discoveries.

## 1. KO: concrete producer and two different counts

The score-object constructor19C4B0 installs vtable2DC2D8. Slots+5C/+60/+64/+68/+6C/+70/+74/+78/+18/+50 lead to action-related handlers; nine small adapters19D600..19D716 explicitly supply event IDs1..9 to19D240. Exact mapping:19D600->8,620->1,640->4,660->2,680->9,6A0->5,6C0->6,6E0->7,700->3. These join the earlier alphabet mapping rather than infer action names from input keys.

A complete concrete caller1AF750..1AF9A5 resolves the recipient actor from its state+1C and a causing actor from event+28 virtual+8. The causing actor, not the recipient, is passed to the score virtual calls. After the two exceptional attack-record identities38221C/382220, source actor state0x31 selects virtual+5C (event8/JUMP KICK). Otherwise recipient's stored attack record+ A0 values0/4/5/7 select+60/+64/+68/+6C (events1/4/2/9). Value6 also selects+70, which is a no-op in this particular score vtable, not event6. Do not label every virtual slot an award. The function eventually calls virtual+0C with recipient when attack-record+28 is nonzero; this is distinct from causing-actor action scoring.

This producer does not test recipient+158C life count or recipient+11E0 energy before the action-award calls. Nor does this producer/aggregator independently exclude same-group actors. Upstream eligibility remains unproven, so the absence of these local checks is not proof that friendly attacks score in normal play. The concrete join is enough to reject a claimed *local life-depletion gate* for KO.

19D240 locates the causing actor in the player list and selects its stride16 record at score-owner+58. A different event flushes the old record through19C9D0 and starts a new record with count0, current time, and deadline current time+0.5; each call increments count. Same-event repeats leave the original deadline unchanged. The event10 alternate constant exists in this helper but the nine proven adapters only pass1..9.19C880 checks current time against deadline and flushes pending records independently of event-change flushing. Do not interpret these grouped counts as an instantaneous simultaneous-defeat test.

19C9D0:
- Count2, event other than5: DOUBLE KO template2DC4C0, gated by positive configured bonus.
- Count>2, event other than5: TRIPLE KO template2DC4B0, gated by positive configured bonus. TRIPLE is therefore a capped category, not proof that precisely three targets were affected.
- Event5 uses DOUBLE/TRIPLE SPIN ATTACK compositions2DC4C8/2DC4B8 instead of those KO labels.
- Separately, non-event5 adds count to owner+D8[player] unless the credited actor's current state ID is0x2C or0x29. A newly crossed integer quotient counter/5 triggers numbered KO COMBO; displayed number is5*floor(counter/5), with a configured multiple applied to its bonus. Do not collapse this cumulative counter into one pending-event batch or a normal action-history combo.
- Base action and bonus deltas update causing actor+1590 and its shared score record+4; no fixed point values are asserted.

## 2. KILL/SUPER KILL: credit subtype and aggregation

Prior19D360 resolves target+7BC only when target+7C4 is set; credited actor must resolve nonnull and differ in shared group ID (+1534 -> +0C). It chooses event10 for+7F1, else event11 for+7F2, else12. That order matters: setting+7F2 alone does not override an existing+7F1.

New complete producer1AA850..1AA9D3 resolves recipient argument virtual+8. If event+28 is nonnull, it calls its virtual+24; from the returned object it obtains current state+3A0, then state+34, and resolves that object's virtual+8 to an actor. It calls a separate object's virtual+A8 with recipient and resolved actor, then, if recipient and that actor differ, writes target+7BC=that actor, +7C4=1 and+7F2=1. It does not call4EA40 or clear+7F1 here. This is demonstrably a transient credited-event classification, not a permanent target category. Do not silently call it throw, environmental kill, counterattack or Super Attack: the returned object's concrete type and current-state+34 ownership have not been named independently.

After that producer, event+10 selects from12 entries at1AA9D4. Return states include0x37..0x43 with guarded branches, including0x39 from the prior electrocuted entry family. These state choices do not establish that+7F2 and+7F1 are mutually exclusive over the whole event lifecycle.

19D2D0 uses independent stride16 records at owner+98 and deadline current time+0.8 (stored float approximately0.800000012). A type change flushes; repeated same type increments without extending deadline.19C880 separately flushes this channel after expiry.19CED0 uses S for10 and K for11/12 and adds score to credited actor+1590/shared score+4. Its count2 and count>2 bonus labels are DOUBLE/TRIPLE KILL; the positive-configuration guards remain. Do not require an exact three-target count from TRIPLE or assume that SUPER KILL cannot also participate in KILL-family count bonuses.

Actual physical life loss at the caller of vtable+8/19D360 is still not joined here. Therefore the exact universal distinction between knockdown, energy depletion, one lost life and final elimination remains a boundary, not a solved gameplay definition.

## 3. Correction:198850 energy and feedback branches

198850 resolves credited actor, compares target with special pointer[38D8F4]+18CC and stores the equality byte. At1988AC, NOT special branches to198A29. The special branch chooses a damage amount, conditionally subtracts it from target+11E0, and checks it at198927..198938. The non-special branch instead checks credit/group eligibility (with separate configuration+34 exception), then jumps directly to198942. It does not traverse the11E0 comparison.

198942 tests+7F1. When set and not special, it may double the selected value under another configuration flag and, if the feedback object is inactive, selects SUPER KILL enum6 on event-controller+18's actor+C08. The credited actor resolved at function entry, the recipient, and this feedback-owner actor must not be assumed identical. The earlier actor/group and inactive-feedback guards still apply. This correction removes a false universal zero-energy prerequisite; it does not prove the ordinary target was alive or was not defeated, since callers may impose additional state constraints.

## Stop boundary

This pass advanced KO counting/ownership and the+7F2 producer and corrected an interpretation-changing branch error. It does not claim a universal life-depletion definition, point schedule, runtime reachability, source-facing subtype name, or exclusive manual Super Attack cause. The next evidence must join the score-vtable+8 invocation to actual actor-life mutation, or identify the object/state+34 in1AA850. Searching English KO/KILL labels again would not resolve those boundaries. Generic distinct category wording can proceed for review without those invented details; mechanism-specific explanatory wording cannot.
