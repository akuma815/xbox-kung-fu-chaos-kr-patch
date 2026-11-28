# Remaining HUD feedback context 001

## Useful results

The DONKEY feedback owner is now joined to an explicit controller-designated actor setter, rather than left as an unexplained context+18 pointer. This does not prove the designated actor always equals the actor whose life is processed. The four other expressions still have no proven event producer; do not invent kill counts, scores, praise thresholds or boredom triggers.

Direct original-PNG review also found a transcription discrepancy: hud_you_cool reads **YOU COOL!!**, with two exclamation marks. The inherited population transcription reads YOU COOL! with one. The evidence preserves both. No existing transcription, translation or wording catalog was changed.

## Source and exact evidence

Original XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
Evidence JSON SHA-256: b706ae03eb4f3a56d45ab9482bf251dd2196b53dc9b6f8697910b8318e362c45.

`evidence.json` records each exact XBE VA start/end-exclusive, file offset, raw bytes, SHA-256 and gap-free disassembly. It includes the 7-record table 2D8320..2D8374 and controller vtable 2DBD60..2DBE78. Five source PNG hashes, raw texture struct ranges/hashes, inherited pixel hashes, XBE name strings and source-context input hashes are pinned. Verification re-reads and checks the original TXD texture structs and XBE name bytes; the PNG hashes make the visual-review input reproducible. PNG transcriptions come from actually viewing the five individual existing PNGs, not deriving them from filenames.

Run `python work/remaining_hud_feedback_context_001/verify.py` from the project. Default mode is read-only. Initial creation and a subsequent verification both passed. Full runtime verification remains **NOT_RUN**.

## 1. DONKEY recipient and trigger

### New ownership join

- Base constructor195750..1957A6 publishes this controller at global38DA68 and initializes +18 to zero. Derived constructor198290..1982AD installs vtable2DBD60 after invoking the base constructor.
- Vtable2DBD60+8 is198500, the known life handler; +AC is196180. The complete setter196180..19618A copies its sole argument into this+18.
- Setup bounded region1658B0..16590A gets the first node from [38DA08]+34, takes node+8 actor, assigns its input-related state through B0850, invokes controller virtual+4, then sends the first node's actor to controller virtual+AC. Alternate setup165A38..165A78 also sends the first node's actor to that slot after life initialization.
- Reassignment bounded region164B77..164BD7 selects a list actor satisfying actor+75C -> +44 equal to the configured value and actor+721 nonzero, then passes that selected actor to controller virtual+AC. This establishes that +18 is an explicit designated actor selection, not a field automatically overwritten by every life-loss argument. The semantic name of the selection condition is not guessed.
- Complete adapterB0970..B0993 passes ESI as the actor argument to controller virtual+8, then to virtual+10 with flag0. It does not set +18 before the life call.

Therefore the physical feedback recipient is the controller-designated actor's +C08 object. The decremented actor is a separate argument. They may coincide on a given route, but this package does not prove universal equality, inequality or local-human-player identity. Do not draft a sentence asserting that DONKEY always addresses a killer, a victim, a losing human, or a particular character.

### Existing trigger, revalidated with full unit

198500..198846 checks controller virtual+108 before doing work. The argument actor+158A and several settings control whether actor+158C and shared record[actor+1534]+0 are decremented. An explicit no-decrement path exists. Actor+158A also suppresses the later feedback branch. After optional LAST LIFE/numeric-life popup handling,1985F2 compares shared count unsigned with1. JAE198825 selects enum5 on this+18 -> actor+C08 with duration float1.0. The zero-count branch instead follows completion/scoring handling. Negative sentinel values would also satisfy the unsigned comparison, so the exact source claim is unsigned>=1; ordinary positive remaining lives are the straightforward case, not a global sentinel invariant.

This is life-processing criticism/taunting feedback, not a proven positive kill award or game-over-only expression. The new evidence extends recipient provenance; the life-processing connection was already recorded in addendum001 and is not claimed as a new discovery.

## 2. All five expressions, with meaning kept separate from trigger proof

- Enum0 hud_good: pixels GOOD KILL! Positive evaluation of a kill in the expression itself. Recipient/kill definition/trigger/count unknown.
- Enum1 hud_you_cool: pixels YOU COOL!! Direct positive appraisal of the addressed person. Preserve two exclamation marks. The referred-to person and trigger are unknown.
- Enum2 hud_amazing: pixels AMAZING KILL!!! Strong positive evaluation in the expression itself. No numerical magnitude, combo requirement or relative kill threshold proved.
- Enum4 hud_so_boring: pixels SO BORING! Negative evaluation expressing boredom. It does not specify what is boring. Idle time, repeated moves, poor performance, and player identity remain unproved.
- Enum5 hud_donkey: pixels DONKEY! The known life-handling context supports a derogatory/taunting expression. It is not evidence for a literal donkey creature or positive rating. Physical display owner and trigger are bounded as above; precise persona/severity require additional context or human wording judgment.

These are not four praise labels: three expressions are praise, SO BORING is criticism, and DONKEY is taunting/derogatory in the known context. Lexical polarity does not establish gameplay conditions.

## 3. Speaker, state composition and magnitude

No named speaker, director persona, character dialogue or accompanying voice/audio was joined. The established presentation is on-screen HUD feedback. Do not infer a character's speech style from a colored image or from the game premise.

The selector131170..1311F7 binds one sprite's texture and material handles from the enum's cached arrays, copies width/height from its 12-byte table record, sets age0, duration supplied by caller, active1 and current enum. This is one whole-expression texture, not tokenized KO/KILL popup composition. It can replace a previous expression. When active enum1 or2, incoming0 is suppressed; when active2, incoming1 is suppressed. No equivalent suppression applies to enum4/5. Those priority guards support replacement precedence for0<1<2, not an earned seven-level scoring ladder or numeric action threshold.

The complete draw unit131200..131344 fades according to age/duration, positions the shared sprite and queues it. It does not compose these expressions with an attached score or noun. Other separate HUD displays may coexist; simultaneous runtime composition is not asserted. DONKEY's known selector argument is1.0, but actual game timing/playback has not been observed.

## 4. What remains unresolved and bounded stop

The raw executable-section E8/E9 scan in this package retains only two selector-target candidates,198838(enum5) and19897F(enum6), agreeing with prior addendum002. This is a byte-candidate inventory, not proof of exhaustive callgraph coverage. No inferred instruction boundary from that scan is used to establish a novel call; the known full code units bind the actual calls.

Prior addendum002 already examined literal actor+C08 displacements and heuristic inlined setters without finding producers for0/1/2/4. This pass does not rebrand that negative result as proof of unreachability. Loaded textures, selector priorities and source wording cannot decide whether a label is reachable through an alias, obsolete or active elsewhere. The useful missing evidence is a producer that actually chooses enum0/1/2/4 and its actor/context, or an explicitly authorized later runtime observation. Repeating label searches cannot supply that proof.

No wording was drafted or adopted, no build input changed, and no title-video work resumed. All work was file-only read analysis plus new files in this directory. No GUI, screen capture, focus, input, emulator or process interaction was attempted. No access denial occurred. The stop is an evidence boundary, not a permission/tool blocker.
