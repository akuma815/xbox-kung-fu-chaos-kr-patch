# HUD consumer context addendum 002

Scope: the four unresolved feedback expressions and the SUPER KILL flag only. No Korean text, game assets, old reports, source files, UI or emulator changed. Files in this new directory are original-source analysis artifacts. Run `python verify.py`.

## Useful result

Actor+7F1 is a transient credited-effect flag, not a permanent actor category or boss classification. Six complete state-entry units set it after resolving an event-associated actor. Several play source-named effects: `electrocuted`, `spin_dead`, `falling`, `implode`. A shared helper first clears the credit record, stores the causing actor, and clears the flag; each eligible entry then explicitly sets it to1. The flag feeds SUPER KILL feedback, credited score event10, and the stronger extra-wait penalty.

This supports interpreting SUPER KILL as a special credited defeat outcome. It does NOT prove that every such outcome requires the player's manual Super Attack input. Nor does the animation word `falling` prove an ordinary environmental fall uses this route. The precise upstream event provenance remains necessary to establish either claim.

GOOD KILL / YOU COOL / AMAZING KILL / SO BORING remain unresolved. This pass found no new producer for their feedback enums. They must not be assigned invented thresholds, combo counts, taunt counts, or scene conditions.

## Evidence and verification

Pinned original XBE: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
Frozen evidence.json: 978feb243cf43d1a77f2e9465f75b7067da6589bd948135997f04e19eb9786fb.
The verifier recomputes every bounded instruction and source data record and checks both previous evidence-package hashes unchanged. The new evidence includes 13 gap-free code units, exact English INF support rows with UTF-16 source offsets/bytes, animation names, operand/relative-edge scan records, and all 228 raw immediate-enum pattern candidates. Candidate patterns are search leads, NOT proven instructions/consumers. Supplemental feedback_writer_candidates.json retains heuristic contexts and is not part of the proof set; use evidence.json for byte-bound claims.

The physical native textures, original pixel transcriptions and enum table at2D8320 remain joined through the first package, unmodified. No re-decoding or image population was performed.

## Flag producer, credit owner, and consumers

### Shared helper 4EA40–4EA81

Called with EAX=actor+7A0 and EDX=event-associated actor. It writes that actor pointer to record+1C (=actor+7BC), sets record+24 (=actor+7C4) to1, clears multiple transient fields, and clears bytes+50/+51/+52 (=actor+7F0/+7F1/+7F2). Thus the following explicit +7F1=1 writes establish a new classified event after resetting old credit. They are not merely reading an immutable enemy type.

### Complete state-entry units

- 1B29F0–1B2AD9: valid event pointer and event+28 virtual+8 actor required, plus event vector+14 must be negative (ordered <0; equality skips the flag-setting branch). Calls4EA40; sets actor+7F1=1 and localstate+4C=1; plays `electrocuted`. State registry22CA20 assigns ID0x39 and vtable2DA548. Its +0C entry1BC420 adapts to1B29F0.
- 1B2F30–1B303A: plays `spin_dead`; if event and event+28 virtual+8 actor are valid, calls4EA40 and sets+7F1=1.
- 1B3060–1B314C: same valid source-actor guard/reset/set chain; plays `falling`.
- 1B3610–1B3755: event-source guard and vector comparison control setting+7F1 and localstate+44. Preserve the full branch; no guessed animation label is assigned here.
- 1B37C0–1B38A5: same valid source-actor guard/reset/set chain; plays `implode`.
- 1B3A60–1B3AE4: same valid source-actor guard/reset/set chain, actor flags and effect setup; no guessed source-facing name.

Literal +7F1 references elsewhere also clear it during construction/reset. The complete record helper proves a relative +51 clear too; searches for only the absolute displacement0x7F1 would miss that. No assertion that these six units exhaust all possible computed-address writes is made.

### Credited defeat accounting 19D360–19D4D6

The function resolves target actor+7BC through virtual+8 only when target+7C4 is set. It requires a nonnull credited actor and different shared score-record group IDs (+1534 -> +0C). It then selects:
- actor+7F1 set: event10;
- otherwise actor+7F2 set: event11;
- otherwise event12.

19D2D0–19D354 aggregates the selected event by credited actor, timing and count, and flushes earlier events through19CED0. The first package already binds event10 in19CED0 to the S/SUPER KILL alphabet score popup. This independently connects the newly traced flag to a special credited outcome rather than to a character class.

The first addendum's full198850 unit separately binds flag+7F1 on a depleted target to feedback enum6 when the credited feedback owner is inactive, excluding the special actor pointer. It also shows conditional doubling controlled by another flag, so do not state that all SUPER KILL messages invariably double points.

### Independent source-text support, not a binary equivalence proof

The original English instructions say defeating enemies with Super Attacks can give double points, and the Wooden Man rules say Super Attacks keep enemies away longer. Exact complete source rows are included. These agree with the special-flag consumers (conditional doubling and stronger waiting penalty), making a relationship to Super Attack plausible. They do not establish that this flag is exclusively caused by that input or map the four unresolved praise/insult messages to actions.

Parent reported pending locale-pixel support in graphics_text_population_006 (German SUPER SIEG!!! and French SUPER COUP!!!). Those reported readings were not used as a substitute for producer evidence or added to the frozen source proof without independently checking the finalized artifact.

## Four unresolved feedback expressions: bounded writer investigation

Object layout proven by constructor/selector:
- actor+C08 -> feedback object;
- +0 active byte, +4 age, +8 duration, +0C enum;
- +10 sprite;
- +14+4*enum texture handles;
- +30+4*enum material handles.

Constructor131000 loads all seven cached handle pairs, then explicitly sets active=0. It does not automatically activate GOOD KILL merely because it is enum0. The generic selector131170 takes ESI=feedback object, EDI=enum, and duration on the stack; binds the corresponding handles, resets age, enables active, and writes EDI at1311EE. Priority suppression for0/1/2 is logic for possible selections, not evidence of their occurrence.

This pass searched field accesses and inlined selection patterns rather than repeating label-name searches:
1. All literal displacement0xC08 occurrences were reviewed. Main gameplay occurrences are construction B02D7, destruction B0588, update B1164, render B26DE, and producers198828/19896A/198AFD. AA5DA is indexed parser storage, and the later apparent matches are instruction-overlap constants rather than actor+C08 loads. These observations are scoped to literal displacements.
2. All E8/E9 relative targets into selector131170–1311F7 were scanned. Only198838 and19897F target its entry; no tail-jump or interior-entry producer was found. Exact dword references to the entry and main interior selection boundaries are also absent.
3. Raw direct writes of enum0/1/2/4 to [register+0C] were collected (228 byte-pattern candidates). Broad nearby signatures for zero age, active=1 or a material call reduced leads to8. Reviewed leads are other object resets/constructors, matrix/object fields, and resource management, not a feedback-handle binding chain. None proves a new label producer. This heuristic does not cover register-valued enum writes, computed address aliases, split writes or every compiler instruction form.

The known direct selector calls remain enum5 DONKEY and enum6 SUPER KILL. LIFE UP's enum3 is known inlined code from the previous addendum. No new evidence justifies assigning events to0 GOOD KILL,1 YOU COOL,2 AMAZING KILL or4 SO BORING.

## Exact remaining boundary and stop condition

For the four expressions, the missing proof is a producer reaching the selector with EDI in{0,1,2,4}, or an alias of *[actor+C08] that changes +0C and binds the corresponding cached handles. The exact known register-valued enum store is1311EE (`mov [esi+0xc], edi`); the unproven alternatives are inlined/alias writes to that same runtime object. This bounded static pass cannot connect an upstream event to those values. Loaded assets and priority guards alone cannot tell whether these are reachable, obsolete, or only reachable through an unrecognized alias. This is not a theorem that further static analysis is impossible, and no global-unused claim is made.

For SUPER KILL, the remaining boundary is the originating event object supplied to the six state entries, especially event+28 -> virtual+8 and the event vector+14 discriminator in0x39. The state entry consumes that source at runtime; this pass does not trace every dispatcher/event constructor that can fill it. The next useful static step is cross-referencing the registered state0x39 and its event producers, then matching the other five state dispatchers, rather than searching the words SUPER KILL again. Until then, label the outcome distinctly but do not equate the label automatically with the manual's player-command term.

No access was denied. Work stopped at the requested bounded evidence gap, not because of a tool blocker. No live watchpoint, process inspection, emulator launch or foreground action was attempted.

