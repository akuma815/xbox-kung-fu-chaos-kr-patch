# Epilogue and reward consumer trace v002: current findings

This is the current predicate/identity supplement to report.md and consumer_evidence.json. It supersedes their statements that BIO/PAYOFF/character reward predicates were not reconstructed and that actor identity depended only on earlier context. Earlier rendering/intro/FES findings remain applicable. No runtime, translation or product claim is made. Only this new consumer_trace folder was written.

## Reproduction and evidence

Run from the project root: python -B work/epilogue_reward_context_001/consumer_trace/generate_v002.py --check

PASS on 2026-11-07:18 gap-free bounded code ranges,162 NC/character predicate model cases and216 miniseries completion-flag cases. The generator pins the entire original XBE SHA-256, exact instruction anchors and the previous consumer_evidence.json SHA-256. --check regenerates consumer_evidence_v002.json and compares exact bytes. Default is read-only; --write is create-only. Models explain bounded inspected branches; they are not execution of the XBE or a replacement for runtime tests.

Current evidence file consumer_evidence_v002.json SHA-256: cd44d88e4967c782e02665d539e1a266d66355580b6ac270da145b7dab786397.

## Numeric actor identity is now independently established

Exact PLAYER_* parser0x138D70..0x138E8F compares source key strings and writes0..8 to actor field+0x88: LAM0,NINJA1,CHOP2,SPANKY3,LUCY4,CHIKI5,CAPTAIN6,XUITAN7,ANG_WU8. For example0x138DE3 c7828800000003000000 writes3 after PLAYER_SPANKY matches;0x138E81 c7828800000008000000 writes8 after PLAYER_ANG_WU matches.

Independently, the actual game-state actor+0x30 at0x165ECA indexes jump table0x166010. The nine branch literals are LamVarietyGame,NinjaVarietyGame,ChopVarietyGame,SpankyVarietyGame,LucyVarietyGame,ChikiVarietyGame,CaptainVarietyGame,XuiVarietyGame,WuVarietyGame. They are resolved at0x165F2E and stored at game-state+0x26C. The same +0x30 field feeds the outro table0x3600BC at0x1405C1. This establishes numeric actor-to-named-template-to-outro correspondence beyond suffix resemblance. The complete user-input-to-state assignment chain and all alternate state writers are not exhaustively traced.

## Miniseries completion grants BIO, not PAYOFF

Miniseries result routine0x1663D0 has success and failure routes. Object vtable0x2EB948 slot+0x20 is0x1664A0, the failure predicate. It returns nonzero on failure;0x166412..0x16641A skips the success path then selects varietyresultsfail.fes. The successful path selects varietyresultswin.fes at0x166454. Special bypass/transition flags are visible at+0x24D,+0x24E,+0x255 and are not hidden by this summary.

The failure predicate checks the active rules: mode/scene cases with star targets call0x1957C0 then compare against configured template+0x28; other cases compare winning player or surviving-player score against the configured target. This is not a universal fixed3-star condition for miniseries.

Success0x166422..0x166429 passes episode+0x0C and actor+0x30 to0x161010. This selects one of27 completion bytes from [0x38D720]+0xDC..0xF6.0x161253 tests that byte; only a previously zero byte is set to1 at0x161263 and returns true. An already-completed episode returns false at0x16126C.

Only when that episode becomes newly complete does0x16643D call0x1612A0. Its actor-indexed branches test all three actor bytes, e.g.LAM0xDC,0xDD,0xDE. All must be nonzero. On true,0x16644E calls0x160340 with the actor. Its nine-way switch queues BIO reward indices30..38 through0x15F260, matching all nine LOCK_BIO_*_S records. SPANKY/CAPTAIN also reach additional outfit rewards87/90; these are contextual side effects outside the selected package, not BIO/PAYOFF substitution. Clearing group state and further all-actor rewards is visible after0x1603C1, but their full product context is out of scope.

Thus each actor BIO is granted after completing that actor's three miniseries episodes, not after Ninja Challenge, and replay of an already-completed episode does not take this new-completion branch.

## Ninja Challenge and playable-character gates

Caller0x165AC0 obtains the discrete0..5 rating from0x1957C0 (score compared to five rule-supplied thresholds), stores it on the stack, then0x165BDE compares it with3. Below3 skips reward dispatcher0x15FBE0. The dispatcher receives level inEDX, scene inEAX, actor inECX and rating on the stack. Actor is read from player configuration+0x40 at0x165BF9.

Level numbers are corroborated by the independently consumed instruction table0x35FD90: level5 scene2 selects IDS_INSTRUCT_LEVEL_SCIFI_DS; level6 scene0 selects IDS_INSTRUCT_LEVEL_WAREHOUSE_MF; level6 scene2 selects IDS_INSTRUCT_LEVEL_WAREHOUSE_DS. Dispatcher jump table0x1602DC sends level5 to0x16006C and level6 to0x160147.

- Candi/SPANKY: level5,scene2, rating>=3.0x160074 decrements the scene to the2-case;0x160084 loads reward96;0x16008B calls grant. The later >4 branch grants a different reward, not Candi. Hence do not add an invented5-star requirement to Candi's unlock.
- Captain: level6,scene0, rating>=4.0x160147 branches on scene0 to0x160207; compare4/jl excludes0..3;0x16020C loads reward97;0x160213 grants. A following >4 branch grants a separate reward15. Distinguish the4-star Captain grant from the5-star next-scene gate.
- Shao Ting: level6,scene2, rating exactly5.0x160159 83fd05 and0x16015C jne reject other ratings.0x160162 loads reward98;0x160169 grants it.
- Actor PAYOFF: the SAME level6,scene2,5-star branch continues to actor switch0x1601C1. Indices0..8 select rewards39..47 via0x1601C8..0x160205 and shared call0x160224. Exact table strings are LOCK_PAYOFF_LAM_S through LOCK_PAYOFF_WU_S. This is completion of the final Ninja Challenge scene as that actor, not miniseries completion. Shao's already-unlocked status does not prevent the actor-specific payoff branch; grant helper suppresses an individual already-unlocked reward but returns to its caller.

The bounded truth models cover all0..5 ratings and nine actors for these three relevant scene coordinates. They exclude unrelated rewards and presume entry through the inspected caller, valid actor coordinates and ordinary retained state.

## Queue, unlock state and after-unlock UI

0x15F260 reads [lock_manager+0x28+reward_index]. Nonzero means still locked. If zero it returns false without queuing. If nonzero it enqueues unlockgeneric.fes through0x15F190, then the numeric reward index through0x15F1F0. The latter appends to manager+0x20 queue, increments count+0x24, and calls serialization0x19EBE0.

The unlock screen consumes that queue at0x1452FD..0x14533C. Crucially,0x145340 c644012800 clears lock_manager+0x28+index, THEN0x145345 calls serialization. Unlock state is therefore cleared at queued reward-screen initialization on this inspected path, not inside0x15F260 itself. Already-unlocked suppression uses that flag; duplicate queuing before consumption is not exhaustively ruled out.

The lock object registration field+4 points to the same status byte (BIO_LAM points to manager+0x46, which equals0x28+30). OPTION parsing0x149C58 dereferences lock_record+4 and copies the byte into primary locked flag+0x18E; altlock analog at0x149CA5 stores+0x194. Existing selected-option getter0x14B140 returns locked prose when these flags are set, otherwise ordinary subtitle+0x13C. Re-entering/rebuilding the FES after the reward screen therefore snapshots cleared status and takes the normal option route. This is a proved parser/getter transition, not a claim that every existing live option object refreshes immediately.

Unlock success prose remains table+16 -> getter0x145FC0 -> SCREEN subtitle style3 SIMPLE0.8. Category heading/table+0 and actor title/table+8 are separate. The menu FESs route unlocked BIO to corresponding biography pages and unlocked PAYOFF selection through payoffload.fes. Their lock and altlock declarations remain in v001 evidence.

## Serialization and persistence boundary

0x19EBE0 serializes126 bytes of lock statuses from manager+0x28 to output+0x7C (31 dwords plus one word), and208 bytes of progression from [0x38D720]+0x28 to output+0xFC. This includes all BIO/PAYOFF/character status bytes and all27 miniseries completion bytes. It opens the exact path T:\GameOptions.opt, then passes456 bytes (0x1C8) to writer0x19EF60, which checks reported counts and writes a20-byte signature payload. Errors are possible and a successful save is NOT assumed.

Inverse restore0x19EB25..0x19EB4E copies those same two blocks back into the managers. The format/version guard at0x19EAF0 precedes these copies. This establishes a concrete serialization/restore route, not verified persistence to a user-selected save device or after reboot. The completion-byte setter calls serialization before its new byte assignment; later queued reward/initialization writes include the new state, but every nonfinal episode's eventual flush schedule has not been exhaustively reconstructed.

## Four contextual IDs, not extra selected translations

IDS_PAYOFF_EXPLAIN is the STATIC on global_en/payoffpreoutro.fes, using STYLE_PAYOFF_INTRO_OUTRO; its8-second COUNTDOWN targets payoffintro.fes. It explains the next phase before the shared island intro. This source route does not prove specific scene imagery.

Reward category field0 selects the heading table0x35E200, consumed at0x145B96..0x145BB5 using style40 STYLE_UNLOCK_SMALL (SIMPLE0.9):

- BIO records30..38 have kind4; pointer0x35E210 bytes08942e00 -> IDS_LOCK_TYPE_BIO.
- PAYOFF records39..47 have kind7; pointer0x35E21C bytesc0932e00 -> IDS_LOCK_TYPE_PAYOFF.
- Character records96..98 have kind6; pointer0x35E218 bytesd8932e00 -> IDS_LOCK_TYPE_CHARACTER.

These headings and IDS_PAYOFF_EXPLAIN remain unselected context, so the selected package denominator remains60. The actor title is separately style39 ORNATE0.9; success prose is separately subtitle SIMPLE0.8.

## Current remaining limits

- Complete UI-input-to-actor-state assignment, all alternative state writers and cheats are not exhaustively traced; numeric actor identity and the actual selected-state consumers are directly verified.
- Miniseries per-episode winning requirements derive from active rule templates and are not all individually rederived here. Exact three-episode completion and BIO grant is proved.
- Full reward-screen queue lifetime, duplicate suppression before screen consumption, failure recovery and user save-device commit/restart persistence remain unresolved.
- Source-configured countdowns/transition references, ordinary renderer constraints and malformed FES closing tags remain as in report.md. Actual parser tolerance, timing, game animation, glyph coverage, ink bounds and whole-screen layout are unverified.
- No Korean prose, fonts, products, existing reports or sources were modified. No UI, emulator, process, window, focus or input actions were taken.

## Category gates: LOCK_GAME_BIO and LOCK_GAME_PAYOFF

These category locks are additionally joined with read-only test_category_locks_v002.py (PASS, whole-XBE hash plus11 exact anchors). They are not merely inferred from individual reward messages.

- LOCK_GAME_BIO registration0x0FF655 8d8d90000000 points the lock-record status to manager+0x90;0x0FF65B pushes key0x2F6288 and0x0FF66C stores the status pointer at record+4.0x160340 enters the already-described all-three-episodes BIO grant routine;0x16034B zeroesEBX and0x160351 889890000000 clears manager+0x90. Thus completion of a first actor miniseries opens the BIO category alongside that actor biography. It does not require completing all nine miniseries. In the inspected control flow the clear precedes the actor-range rejection, so valid actor entry through the caller is a necessary context assumption.
- LOCK_GAME_PAYOFF registration0x0FF6E6 8d8d91000000 points to manager+0x91;0x0FF6EC pushes key0x2F6274 and0x0FF6FD stores the pointer at record+4. The level6,scene2,exactly5-star branch clears manager+0x91 at0x1601B8 c6809100000000 before dispatching the actor PAYOFF reward. Thus the category opens on Ninja Challenge's final5-star completion, not miniseries completion and not merely Captain's4-star grant. As with BIO, this direct category clear is separate from individual reward flags cleared when queued unlock screens initialize.
- Category and individual flags are both inside the126-byte serialized lock block, and both are consumed through the same option lock-record+4 -> flag snapshot -> locked/normal subtitle routes. Category flag clears occur before queued individual reward consumption; immediate live-object refresh and all alternate writers remain unverified.
