# Epilogue and reward consumer trace

Source-only analysis. No UI, process, emulator, input, font, translation or game asset edits. Original XBE SHA-256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. consumer_evidence.json records source bytes, offsets, pointers, disassemblies, FES contents and hashes. Some supplementary bounded disassembly starts may cut an instruction; only the explicit anchored instructions below underpin conclusions.

## Actual epilogue selection

The nine entries at 0x3600BC, stride4, are MASTER, NINJA, CHOP, CANDI, LUCY, MONKEY, CAPTAIN, XUI, SHAO. Their actor index order agrees with the existing actor/miniseries mapping: LAM, NINJA, CHOP, SPANKY, LUCY, CHIKI, CAPTAIN, XUITAN, ANG_WU. The direct consumer, not merely matching pointer bytes, is:

- 0x1405B7 c783d000000026000000 sets body style38.
- 0x1405C1 8b4830 reads game-state actor +0x30.
- 0x1405C4 8b148dbc003600 selects [0x3600BC+actor*4].
- 0x140625 sets slot index3; 0x14062B calls0x140280.
- 0x14029B pushes context4; 0x14029D pushes selected slot style; 0x1402A2 calls keyed factory0x137FD0.

Instruction type comes from exact INSTRUCTION_TYPE_PAYOFF string at0x2ED438. Parser0x1401E6..0x1401FE sets type3, which dispatches through the switch at0x140550 to0x1405B2. The relevant FES objects are global_en/payoffoutro.fes and payoffgameoutro.fes, not front_end_en. Both declare position(.5,.4) and 0.3-second BLACK_FADE entrance/exit. Their source closing tag is </STATIC> despite opening INSTRUCTION. This is recorded unchanged; actual parser tolerance and entered UI remain runtime questions.

## Intro and sequence

IDS_ISLAND_INTRO has no exact XBE key occurrence but DOES have direct STATIC references in global_en/payoffintro.fes and payoffload.fes. Both explicitly select STYLE_PAYOFF_INTRO_OUTRO. Thus no-XBE-occurrence must not be interpreted as unused.

- payoffpreoutro.fes displays IDS_PAYOFF_EXPLAIN, then COUNTDOWN8 targets payoffintro.fes.
- payoffintro.fes displays IDS_ISLAND_INTRO with LOAD shellmode GAME, sly=true, countdowntime3.5.
- Replay character selection payoffcharacter.fes targets payoffload.fes; this displays the same intro with LOAD4.5.
- payoffoutro.fes displays actor-dependent outro, COUNTDOWN12 targets storyresultsfinish.fes.
- payoffgameoutro.fes displays actor-dependent outro, COUNTDOWN12 targets payoffcharacter.fes and supplies a back option.

These are exact configured transitions/countdowns. Game completion -> which route and the full scene animation sequence are not established solely by these files. XBE references to payoffoutro at0x165DE8/0x16648A and payoffgameoutro at0x1474DF support code usage but complete entry predicates were not reconstructed.

## Font, copy and renderer constraints

STYLE_PAYOFF_INTRO_OUTRO is numeric38: exact comparison0x138569..0x138583 returns0x26. Loader pushes its string at0x137E29, looks it up at0x137E36 and stores the result at manager+0x104 at0x137E44 (0x6C+4*38). Source template global_en/fontstyle.txt uses FONT_SIMPLE, scale1.5, white, middle/centre, Wonk true, LineSpacing1.0, VOffset0.0. Intro uses explicit textstyle override0x15D53F..0x15D56B and base text creation0x15CDE1..0x15CE29; outro selects the same template through instruction body.

The common keyed factory0x137FD0 retains the resident UTF-16 value through text constructor0x136AF0, rather than copying prose into a short fixed per-row buffer. Existing instruction_text_consumer_001 evidence applies to this shared renderer: literal backslash+n controls explicit lines; physical LF is not equivalent; action escapes are configuration-sensitive glyph objects; initial scale prefix has separate parsing. Do not remove or rewrite controls.

Instruction rectangle0x140210 uses640x480 centered on the owner's normalized position. At(.5,.4), nominal outro bounds are [0,-48,640,432]. This is not a safe visual text box: animation, Wonk, shadows, overscan and neighboring elements remain to verify. Renderer measurement0x137330 and layout0x1376F0 do not establish auto-wrap or auto-shrink; horizontal overflow changes alignment/opacity and no general vertical clipping guarantee is established. Existing exact renderer evidence is retained in the new JSON. No new glyph coverage or Korean width/layout claim is made. Intro STATIC geometry was not independently reduced to exact final bounds in this pass.

## Locked and newly-unlocked reward messages

LOCK_BIO_* and LOCK_PAYOFF_* are distinct from their *_S success messages. Constructor registration copies the locked key into lock object+0x0C using bounded ASCII key copy31 and a terminating byte. The31-byte bound applies to the key identifier, NOT localized prose. Representative0x10081E forms object+0x0C;0x100824 pushes LOCK_BIO_LAM;0x100838 performs the copy. JSON has all21 matching registration windows.

OPTION lock and altlock resolve records through0x113BA0 and store pointers at+0x190/+0x198. Getter0x14B140 chooses altlock when+0x194 is set, otherwise primary lock when+0x18E is set, otherwise normal subtitle+0x13C. Relevant locked returns at0x14B169 and0x14B197 add0x0C to the corresponding record. Special hidden-state branch can substitute another string, so this is conditional on option/game state. SCREEN0x14F7BF calls virtual+0x24, then0x14F7C7 calls subtitle factory0x140B50. That factory pushes style3 at0x140B92: STYLE_SUBTITLE, SIMPLE scale0.8, line spacing1.0. Character-selection screen variants also funnel locked options through this dispatch.

Newly unlocked *_S messages are field+16 of20-byte records at0x35E228. JSON joins all21 exactly: BIO indices30..38, PAYOFF39..47, SPANKY96, CAPTAIN97, ANG_WU98. These records also carry a portrait, PLAYER_* title and an audio key. Exact getter0x145FC0 reads selected index+0x7C, computes20*index, and returns [0x35E238+20*index] at0x145FC6. Vtable0x2EC428 slot+0x24 (0x2EC44C) points to this getter. Hence success prose is the SCREEN subtitle route, SIMPLE0.8, NOT the large ORNATE unlock title. Large title field+8 independently goes to style39 at0x145BCC..0x145BD7; category heading uses style40. Do not allocate success-prose glyphs to ORNATE on the basis of the unlock screen name.

Unlock initializer0x1452FD..0x14533C pops a queued reward index and sets object+0x7C. This proves consumption of the queued item, NOT the gameplay condition that originally enqueued it. The unlocked state subsequently takes normal subtitle instead of lock prose; BIO/PAYOFF FES lock/altlock and nextscreen relationships are captured in JSON. Text alone does not establish the exact moment of unlock or persistence.

## Remaining uncertainties

- Full predicates for granting each BIO, PAYOFF and playable-character reward, star thresholds, queue insertion and save persistence were not reconstructed. Source wording distinguishes completing each miniseries from completing Ninja Challenge; do not claim this pass independently proved their conditions in code.
- Actual character enum assignment upstream of game-state+0x30 is supported by prior actor context, not newly exhaustively traced here. Direct numeric-index-to-outro mapping itself is fully exposed.
- All aliases/writers, failed allocations, localization lookup failures, malformed FES handling and actual entered screens are unverified.
- No scene imagery, actor gesture or animation can be inferred from epilogue prose. Full gameplay ordering and runtime timing require later authorized verification.
- No release, translation approval, glyph completeness, candidate-font acceptance or final layout result follows from this report.

