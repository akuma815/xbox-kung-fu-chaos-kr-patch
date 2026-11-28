# HUD consumer context addendum 001

Original-game, file-only investigation. No game asset, Korean wording, previous package, image, emulator, or UI changed. This directory is new. Run `python verify_addendum.py` here. The verifier pins evidence SHA256 and regenerates every instruction/data record from the pinned original XBE and INF, checking the previous package hash as well. Verification does not establish runtime execution or source-level names.

## Most important translation consequences

1. LIFE UP! has two different effects. It is not universally one extra life.
2. DONKEY! occurs on a life-loss branch where at least one recorded life remains. It is not a game-over-only expression.
3. The seven feedback textures are not a proven seven-level kill-rating scale. Four expressions still lack an event producer.
4. Both sets of 1st–4th textures mean competitive placement, but one is a live HUD and the other a grouped results panel. They do not mean player number, stage number, or a movie star grade.
5. The penalty pictures' 3/6 seconds match extra wait relative to a baseline, not the complete timer value.

## Source and physical identity

Original XBE SHA256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
English strings.inf SHA256: 7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441.
Previous context.json SHA256: 60cab62dd25de77e8d2f27e7bda6cb1125560c6d2ae778f45a169a8681b8bbe4.
Addendum evidence.json SHA256: 8f3dc89ce476d01b201c568b03e746e5b4026af761ea550243dbb7d1f7e0737d.

The prior context package retains original native BC3/DXT5 texture bytes/physical identities and the survey's literal pixel transcriptions. This addendum joins those unchanged identities through table addresses and exact source names; it neither redecodes nor redraws them. See previous context's seven-record feedback table at 2D8320 and alphabet/banner tables. All addresses below are XBE virtual addresses; evidence.json additionally records original file offsets and raw bytes.

## Seven feedback expressions: producer status

- Enum 0, hud_good, GOOD KILL!: selector and asset binding proven; event producer unresolved.
- Enum 1, hud_you_cool, YOU COOL!: selector and asset binding proven; event producer unresolved.
- Enum 2, hud_amazing, AMAZING KILL!!!: selector and asset binding proven; event producer unresolved.
- Enum 3, hud_lifeup, LIFE UP!: full inlined producer 198AD0–198BE5 proven.
- Enum 4, hud_so_boring, SO BORING!: selector and asset binding proven; event producer unresolved.
- Enum 5, hud_donkey, DONKEY!: call 198838 in full life-loss function 198500–198846 proven.
- Enum 6, hud_super_kill, SUPER KILL!!!: call 19897F in full damage/defeat function 198850–198ACF proven; precise gameplay classification of flag actor+7F1 remains conditional.

All use the per-actor object at +C08, rather than the text-string INF channel. Prior package's loader 131000 initializes all seven cached materials/textures, selector 131170 binds the enum, and actor update/render routes age and draw it overhead. The selector's priority guards (active enum 2 resists 0/1; active 1 resists 0) do not prove that actions earn a linear seven-level score.

The executable-section relative-call scan finds only calls 198838 and 19897F to 131170; no absolute dword reference to 131170 was found. This is a scoped search result, not proof that the other four are unused. LIFE UP explicitly demonstrates an inlined producer bypassing that call, so counting direct calls is not sufficient.

### LIFE UP: exact branch and scene evidence

198AD0 guards game virtual+108 and actor+158A, binds enum 3 dimensions and cached texture/material directly, sets active=1, age=0, duration=1.0.

198B62 reads [global 38D9E4]+64:
- Zero: increment actor+158C and [actor+1534]+0; copy that life count into HUD; record statistic event 0x29.
- Nonzero: add int([38D8F4]+1920) * actor+1504 to actor+11E0 and clamp at 1.0. No life-count increment on this branch.

The configuration-owner constructor publishes ESI into 38D9E4; its parser uses EBP for that same object. FC769 takes EBP+64 and FC76C supplies exact property string `UseLongEnergyBar`, then FC77A assigns that field address to the descriptor. This ties the flag to a named setting, not a guessed health interpretation.

English source row IDS_INSTRUCT_VAR_CHIKI_3 explicitly ends: “Your energy drains fast in the poison air!\nCollect Life Up awards to increase your energy!” The complete UTF-16 source row, source offset, and bytes are in evidence.json, along with STAT_LIVES_GAINED = “Life Ups”. This confirms a scene in which the award replenishes energy. The concrete title-to-CHIKI_3 join was not independently closed here.

### DONKEY: life-loss branch, not last-life/game-over label

198500 decrements target actor+158C and its shared life record except for its explicit mode/setting exclusions. It separately creates LAST LIFE or numeric-life feedback where applicable. At 1985F2, it compares the resulting recorded life count unsigned against 1. If >=1, execution branches to 198825, obtains event-context+18 -> actor+C08, and selects enum5 for 1.0.

The zero-life branch instead proceeds through completion/scoring rules and 195B60. Therefore DONKEY cannot be described as exclusively announcing elimination. Do not assume that the event-context+18 actor and the life-loss target are identical in every call: that upstream ownership relationship has not yet been proven. The broad role is a taunting feedback expression in life-loss handling, not a newly earned positive kill grade.

### SUPER KILL: conditional defeated-target branch

198850 applies damage to its target, checks normalized actor+11E0 against zero, and on the eligible defeated-target route tests target+7F1 and excludes the special actor pointer [38D8F4]+18CC. With an inactive feedback object on event-context+18, it selects enum6 for 1.0, then proceeds to points/stat handling 199020 and target defeat handling.

The +7F1 flag is demonstrably set in 1B37C0's path when its event argument has a nonnull +28 object with virtual+8 actor, after copying a relationship at target+7A0. This route plays the `implode` animation. The same flag selects the stronger time penalty below. It is not yet safe to rename +7F1 “boss”, “enemy”, or “Super Attack” solely from these facts. Preserve SUPER KILL's distinction without silently equating it with the manual's Super Attack/필살기 terminology.

## Two placement consumers

### Live HUD: 35D2C8, four rank assets

170410 constructor loads four texture/material pairs. Object+DC is one-based rank (1–4), with 0 explicitly meaning hidden, and +E4 is the sprite. The live updater 16BFB0 collects up to four party-group records through 16BF30:
- party-group identity;
- current mode's virtual+B0 value;
- whether every member has actor state ID 0x4A;
- minimum state+24 among those members, initialized FLT_MAX.

Sort is primarily descending virtual+B0 value. On equal values, a group with at least one member outside state0x4A precedes an all-0x4A group. The float field participates when both are all-0x4A; keep it as the state's timer field until that state is named independently. Equal full comparison keys retain the prior place; a changed key gets list-position+1 (competition ties, e.g. 1,1,3).

Either any flag [38DA64]+58..5B or all entries finishing tied at rank1 clears every rank's bound material/texture and sets rank0. This includes a sole participant. 170C90 queues +E4 only for nonzero rank. Thus absence of a badge can be intentional rather than missing art.

### MULTISTAT results panel: 3601E8, four rank assets

144BD0 passes each payload's group ID (+14) into 162E50, saving the returned zero-based rank at payload+4. 162E50 reads four stored group values from global38D9F8 offsets EC/13C/18C/1DC (same +4C field in the four stride50 groups). It repeatedly removes one maximum until the target value equals the maximum, returning the count removed. This produces competition rank indices with ties, not a player ID.

144D90 loops the grouped results list. When group ID changes, it constructs a colored left hoop and selects `3601E8[rank_index]`; the rank sprite is payload+6C, dimension40x40. Further members of the same contiguous group get split panes rather than another badge. A single-member group receives a right hoop too. This is grouped results decoration, not the independently changing live HUD rank.

The exact upstream writer and display-name meaning of group+4C remains a next trace. The report intentionally does not assert it equals the live mode virtual+B0 value at every moment or that it is always raw combat points. Both consumers establish ordinal placement, so ordinary placement wording need not differ merely because their lookup tables differ.

## 3/6-second penalty: event -> state -> picture -> timer

Complete binding chain:
- Registration 22CFD0 writes state ID 0x46 to 387DF4 and vtable2DA6B4 to 387DF0.
- Vtable+0C is 1BBF00, a tail-call adapter into state entry 1B40E0; +14 is update1B4230.
- Entry plays `wait`, sets actor flags and timer. For game virtual+A4 ==7: target+7F1 false -> state+44=1 and state+2C=6.0; true -> +44=2 and +2C=9.0. Ordinary non-special fallback -> +44=0 and +2C=3.0. A separate mode5/special-actor condition can choose4.0, so do not globalize the baseline beyond the traced comparison.
- Live HUD updater170820 checks mode7, actor state0x46, and state+44, and stores1/2 into the child HUD+28.
- Constructor binds hud_time_penalty at child+2C and hud_double_penalty at +30 (prior package). Draw170C90 reads child+28 and queues the respective sprite.
- State update1B4230 decrements +2C by [38DA84]+38, compares against constant2.0, and enters a positioning/reappearance path that ultimately transitions to states47/48/49. Mode/actor conditions also gate that path.

Thus +3/+6 is precisely the additional timer relative to ordinary3.0: (6−3)/(9−3). Do not describe the visible numbers as a 3/6-second clock running on the HUD, an elapsed-duration counter, a deduction from a match clock, or total respawn duration. This chain establishes an increased actor waiting/reappearance delay, conditional on mode7. Mode7's source-facing title and the exact cause of +7F1 still need a join before a mode-specific translation note can be finalized.

## Language selection: bounded result

174AC0 obtains a numeric setting through1D7C8D and a region-like fallback through1D7B93. The jump table174DB8 maps setting1->en,2->ja,3->de,4->fr. The selector probes `%sglobal_%s.group` using the shared path buffer386498. If the selected container probe returns -1 or the suffix is null, it falls back to suffix382234. That fallback is initially en, or ja on the selector's region==2 path when the Japanese global container exists. The chosen suffix is stored at382240. Other numeric values use the fallback.

Localized resource candidate construction1944F0 passes that suffix into the `%s_%s.group` and `%s_%s.streams` patterns (the pattern table also contains common resources). This is source evidence that global_en is one language-specific container, not a declaration that the running game currently selected English. The later language.id/cache maintenance is preserved as code evidence but was not executed. Final global group mounting -> specific resident texture-dictionary handle provenance remains open; previously proven name lookup19E820 alone does not close that lifecycle.

## Interpretation-changing open items / lowest-cost next work

1. Feedback enums0/1/2/4: find inlined writes to actor+C08 state+0C or aliases; compare cached handle accesses +14..2C/+30..48 with LIFE UP producer. Trace state-object access paths, not just references to label strings. No global-unused claim.
2. Context+18 vs target identity in198500/198850: bind the event-controller vtable containing198500 at2DBD68 and the upstream virtual calls. This decides whom DONKEY addresses.
3. Identify actor+7F1 through the `implode` state event producers and manual combat context. It controls both SUPER KILL and doubled extra wait.
4. Name mode ID7 via actual vtable+A4 return and existing mode/frontend factory records. The delay/picture connection is already byte-bound; this is a source-scene join.
5. Trace group+4C writers to establish the results ranking metric, and state0x4A+24 to name the live rank tie-break precisely.
6. Bind chosen global-language group through mount/asset-dictionary insertion to19E820 resident lookup. No need to modify textures or run an emulator for this next static step.

No blockers or denied actions occurred. The unresolved items are evidence gaps, not tool restrictions. No Korean text was drafted.
