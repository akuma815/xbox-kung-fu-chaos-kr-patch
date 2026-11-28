# Epilogue, rewards and related Special Features context 001

Source-only context. No Korean prose was drafted. No UI, emulator, process, focus, input, build, save or canonical-file changes.

## Exact scope

54 requested rows + 6 complete related menu rows = **60 new context targets**. All are disjoint from catalog012 (573), reviewed new packages (74) and pending character panel (21). The existing 1,115-row primary extraction is unchanged.

The nine complete biography sources are preserved in all three languages: 434 EN physical rows, 450 FR and 446 DE (1,330 total physical rows across 27 assets). These are context, not 1,330 new translation targets.

The added six are: IDS_SPECIAL_TITLE, IDS_SPECAIL_BUTTON_BIOS, IDS_SPECIAL_SUBTITLE_BIOS, IDS_SPECAIL_BUTTON_PAYOFF, IDS_SPECIAL_SUBTITLE_PAYOFF, IDS_BIO_MENU_TITLE. The main-menu Special Features label/description are existing context, not new targets. Trailer, Final Cuts, Credits, Previews and Downloads remain separately listed, not silently included or called unused.

Four additional unselected context rows complete the preceding narrative and reward headings: IDS_PAYOFF_EXPLAIN, IDS_LOCK_TYPE_BIO, IDS_LOCK_TYPE_PAYOFF and IDS_LOCK_TYPE_CHARACTER. They are separate from the 60 new targets and are recommended for a later scope decision, not silently selected.

## Source and consumer contract

- Narrative text describes fictional performers after the film. No named or spoken narrator is established by the prose alone.
- The common intro says Later in the bahamas ... with a trailing space. This caption does not establish that each later career event takes place in the Bahamas.
- Read each complete epilogue together with its whole biography and current name references before drafting.
- Keep NC completion, character-specific NC completion and miniseries completion distinct. Static consumer evidence is in the companion trace.
- LOCK_CHARACTER_SPANKY names Close Encounter singular; LOCK_GAME_CHAMPIONSHIP uses Encounters plural. Do not normalize source bytes.
- The referenced level titles are IDS_SCIFI_DELETED_TITLE/TIT_SCIFI_DELETED_TITLE and IDS_WAREHOUSE_MAIN_TITLE/TIT_WAREHOUSE_MAIN_TITLE. Existing Korean titles are candidates, not newly approved terms.
- Character-panel poster titles, fictional film titles, and technical move names have different referents. No animation is inferred from text.
- All current names, biography prose and 14 save aliases are immutable context; nothing is promoted, merged, renamed or reflowed.
- French/German are same-disc supporting evidence. They do not override English or establish Korean approval.
- Special Features uses the film-extras framing. Its Cast Bios subtitle calls the fictional actors lonely and underpaid; the Island Scenes subtitle invokes rich-and-famous lifestyles. Do not turn this satire into factual claims about real performers.
- IDS_PAYOFF_EXPLAIN precedes the island intro in the configured FES chain and praises the player for passing Shao Ting's final test. The literal KUNG FU CHAOS title remains source branding; this context does not approve a Korean title spelling.
- Raw source sequences, CRLF, inline escapes, internal quotes, spaces and terminal empty segments remain explicit. Reading views are not insertion inputs.
- FES geometry is not a Hangul width budget. No font route is assigned by ID spelling; only proved consumer routes apply.
- Absent exact references are unresolved or bounded negative evidence, never proof of unused strings.

## Consumer evidence

- work/epilogue_reward_context_001/consumer_trace/consumer_evidence.json (SHA-256 d60711556e396530fb6174f8ba0473775f90774bbd90bb6263e5c3da644b4864). Full report is embedded in JSON.
- work/epilogue_reward_context_001/consumer_trace/consumer_evidence_v002.json (SHA-256 cd44d88e4967c782e02665d539e1a266d66355580b6ac270da145b7dab786397). Full report is embedded in JSON.

report_v002.md supplements and supersedes v001 unresolved predicate/actor-mapping findings; original evidence retained unchanged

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



## Preceding explanation and reward categories (context only)

### IDS_PAYOFF_EXPLAIN

EN: SUPER JOB!!!\n\nYou've passed Shao Ting's final\ntest. You truly are the greatest,\nthe one and only star of\nKUNG FU CHAOS!\n 

FR: SUPER BOULOT !!!\n\nVous avez réussi le test final de\nShao Ting. Vous êtes véritablement\nla seule et unique grande star de\nKUNG FU CHAOS !

DE: TOLLE LEISTUNG!!!\n\nSie haben den letzten\nTest von Shao Ting bestanden.\nSie sind tatsächlich der größte,\nbeste und einzige Star von\nKUNG FU CHAOS!\n 

### IDS_LOCK_TYPE_BIO

EN: Cast Bio

FR: Biographies des acteurs

DE: Lebenslauf der Darsteller

### IDS_LOCK_TYPE_PAYOFF

EN: Island Scene

FR: Scène insulaire

DE: Inselszene

### IDS_LOCK_TYPE_CHARACTER

EN: Character

FR: Personnage

DE: Darsteller


## Full logical narratives and review cautions

### LAM / IDS_ISLAND_OUTRO_MASTER

EN source (literal escapes shown):

Master decided pack it all in and\nstart up a themed fast-food chain\ncombining Kung Fu with the best\nspiritually-modified noodles.\n\nSho-Yu now has over 200\nrestaurants around the world.

FR source (literal escapes shown):

Master a tout laissé tomber pour\nouvrir des fast-foods à thème\nalliant le Kung Fu aux meilleures\nnouilles spirituellement modifiées.\n\nSho-Yu possède désormais plus de\n200 restaurants dans le monde.

DE source (literal escapes shown):

Master beschloss, es sein zu lassen,\nund gründete eine Fastfood-Kette,\nin der er Kung-Fu mit den besten,\nspirituell angehauchten\nNudeln verbindet.\n\nSho-Yu besitzt nun über\n200 Restaurants weltweit.

Sequence:
- Decides to give up his former pursuit and start a themed fast-food chain combining Kung Fu and spiritually-modified noodles.
- Sho-Yu now has over 200 restaurants around the world.

Meditation, spirituality, the meaning of life and Nothingness in the biography supply the ascetic contrast with a worldwide fast-food chain.

- Over 200 means more than 200, not exactly 200.
- Spiritually-modified is the written joke; do not replace it with a confirmed genetic-engineering process.

Whole English biography (reading-only; all exact multilingual physical rows and complete current drafts are in JSON):








Master Sho-Yu

Age:
66.

Born:
Year of the Dragon.

Sign:
Leo.

Hobbies:
Meditation, spirituality,
finding the meaning of life.

Most Valuable Worldly Possession:
Nothingness.

Film History:
Sho-Yu is best known for his
supporting roles in "Limping Spider"
and "Something Exciting 2: Revenge
of Something Exciting," which
contained twice as many severed
limbs, decapitations, and sprained
ankles as the original; he also
starred in "Where Am I, Are You?,"
"Thoughtful Fists," and "Staring
Contest Battle," a commercial
failure that still sparks some
interest at experimental film
festivals and features Sho-Yu
staring into the camera for 74
minutes before finally blinking--
audience members able to
out-stare Master were given free
buttered popcorn and eye drops.




### NINJA / IDS_ISLAND_OUTRO_NINJA

EN source (literal escapes shown):

Ninja went back to his home\ntown in Delaware to a hero's\nwelcome.\n\nHe set up The Ninja Invisibilty\nSchool which is successfully\nattracting Ninja wannabes and\nperverts from around the globe.

FR source (literal escapes shown):

Ninja est rentré chez lui,\ndans le Delaware, en héros.\n\nIl a ouvert l'École d'invisibilité ninja\nqui attire des aspirants ninjas et\npervers du monde entier.

DE source (literal escapes shown):

\nNinja kehrte in seine Heimatstadt\nin Delaware zurück und wurde\nals Held gefeiert.\n\nEr gründete die Ninja-\nUnsichtbarkeitsschule, die\nzahlreiche Ninja-Möchtegerne\nund Perverse aus der ganzen\nWelt anlockt.

Sequence:
- Returns to his home town in Delaware to a hero's welcome.
- Sets up The Ninja Invisibilty School, attracting Ninja wannabes and perverts from around the globe.

The biography establishes a ninja enthusiast and kung-fu-film actor. Delaware is supplied by the epilogue, not by the biography's zodiac Born field.

- Preserve both groups in the punchline. Do not infer a sexual act, a real school or a named Delaware town.
- Invisibilty is the exact source spelling. No silent English correction is performed.

Whole English biography (reading-only; all exact multilingual physical rows and complete current drafts are in JSON):








Ninja Fu Hiya

Age:
25.

Born:
Year of the Snake.

Sign:
Aries.

Hobbies:
All things ninja, practicing moves
in mirror.

Most Valuable Worldly Possession:
His kung-fu movie collection,
signed poster of Bruce Lee.

Film History:
Ninja Fu Hiya has redefined the
role of ninja in Western
civilization, beginning with his
debut in "Ninja Cry Too." In "The
Nun and the Ninja," a renegade
nun attempts to steal the Great
Sceptre of Saltama to give to
charity, and Ninja is there to stop
her pettiness. In "Did Someone
Order a Ninja," Ninja Fu Hiya
takes on tax evaders, jaywalkers,
and a gang of mattress tag
rippers, and in "Ninja-in-Law,"
marriage into a family of ninjas
proves that Ninja can juggle work
and family in this heartwarming
holiday film.




### CHOP / IDS_ISLAND_OUTRO_CHOP

EN source (literal escapes shown):

Chop & Styx formed their own\ncomedy duo and have been\nperforming to packed crowds in\nGermany for a number of years.\n

FR source (literal escapes shown):

Chop & Styx ont formé un duo\ncomique dont les spectacles ont fait\nsalles combles en Allemagne pendant\ndes années.\n

DE source (literal escapes shown):

Chop & Styx gründeten ein\nComedy-Duo und treten seit\nJahren in Deutschland vor\nvollen Häusern auf.

Sequence:
- Chop & Styx form their own comedy duo.
- Have performed to packed crowds in Germany for a number of years.

The paired biography identifies Chop and his son Styx, ages 50 and 2 in that earlier profile, and describes Chop's acting career. Both names participate in the epilogue duo.

- Do not calculate updated ages or supply an exact duration from a number of years.
- Do not turn this into a solo career, a touring date or a confirmed German-comedy stereotype.
- EN and FR end in a literal backslash-n; DE does not. Preserve source-specific differences.

Whole English biography (reading-only; all exact multilingual physical rows and complete current drafts are in JSON):








Chop & Styx

Age:
50 and 2.

Born:
Year of the Rabbit (both).

Sign:
Capricorn (both).

Hobbies:
Practicing the ancient art of
Bloodless Limb Removal.

Most Valuable Worldly Possession:
His son, his dad.

Film History:
A veteran of samurai cinema,
Chop starred in legendary
Japanese films including "Your
Funerals," "Dying by Death,"
"Bleeding Wound Makes Happy,"
and "Angry Respect," for which
he won critical acclaim as a film
critic who takes to dismembering
the work of directors he does not
like. Like many actors, Chop has
taken his share of commercial
work to pay the bills, including
ads for Sugar High Energy Drink
("Drink it!") and Yokai Bowl
of Noodles ("Slurp it!").




### SPANKY / IDS_ISLAND_OUTRO_CANDI

EN source (literal escapes shown):

Candi turned her back on film and\nlaunched a pop music career. After\n only 1 hit out of 245 singles, she quit.\n\nShe is now rumoured be filming a\nseries of movies exclusive to a major\nDutch network.

FR source (literal escapes shown):

Candi a tourné le dos au cinéma pour\nse lancer dans une carrière de\nchanteuse pop. Avec  un seul tube sur\n245 singles, elle a tout abandonné.\n\nIl paraîtrait qu'elle tourne une\nsérie de films en exclusivité pour\nune grande chaîne hollandaise.

DE source (literal escapes shown):

Candi drehte dem Film den Rücken zu\nund wollte Popstar werden. Nach\nnur einem Hit bei 245 Singles ließ\nsie es sein.\n\nJetzt steht sie angeblich für eine\nFilmreihe bei einem großen\nholländischen Sender vor der Kamera.

Sequence:
- Leaves film for a pop-music career.
- Quits after only 1 hit out of 245 singles.
- Is now rumoured to be filming a series of movies exclusive to a major Dutch network.

The biography establishes film, exercise-video and self-help-video work. It does not identify the Dutch network or the films' genre.

- Retain the exact 1/245 contrast and rumour status.
- An adult-entertainment innuendo may be considered during human adaptation, but the text and FR/DE do not confirm pornography, a specific broadcaster or sexual acts. Do not explicate it as a fact.

Whole English biography (reading-only; all exact multilingual physical rows and complete current drafts are in JSON):








Candi Roll

Age:
22.

Born:
Year of the Rabbit.

Sign:
Aquarius.

Hobbies:
Roller-dating, schmoozing,
yo-yo-ing.

Most Valuable Worldly Possession:
Yo-yos, rollerskates, little black
book.

Film History:
Candi has been an actress since
the tender age of five when she
starred in "Tiny Tammy and the
Magic Mushroom," in which Tammy
(Candi) wanders into the garden
of the local neighborhood hippy.
Her most recent feature, "Sorority
Slaughterhouse," in which
roommates become possessed
when wearing a haunted t-shirt
that has inexplicable powers of
perpetual dampness, was marred
by production complications and
was never released. Candi also
starred in several exercise and
self-help videos including the
hugely successful "Hissyfitness:
Anger Management and Shapely
Abs."




### LUCY / IDS_ISLAND_OUTRO_LUCY

EN source (literal escapes shown):

Lucy traded her cannon for a\nmike and is now hosting a\nsuccessful children's TV show.\n\nShe promises to return to the silver\nscreen as soon her mail-order\nbazooka comes in.

FR source (literal escapes shown):

Lucy a troqué son canon contre un\nmicro pour animer une émission\nenfantine à succès à la télévision.\n\nElle a promis de faire son retour sur\nle grand écran dès qu'elle reçoit le\nbazooka qu'elle a commandé par VPC.

DE source (literal escapes shown):

Lucy tauschte ihre Kanone gegen ein\nMikro ein und moderiert eine erfolg-\nreiche TV-Sendung für Kinder.\n\nSie gelobt, auf die Leinwand\nzurückzukehren, sobald die bestellte\nBazooka eingetroffen ist.

Sequence:
- Trades her cannon for a mike and hosts a successful children's TV show.
- Promises to return to film once her mail-order bazooka arrives.

The biography describes an action-film actor and names Babydoll as her shotgun. The epilogue says cannon, mike and bazooka; it does not rename Babydoll or make these all the same object.

- Mike means microphone here, supported by FR micro and DE Mikro, not a person named Mike.
- Return is a promise conditional on delivery, not an already completed return.
- The juxtaposition is the joke. No attack on children or her TV audience is stated.

Whole English biography (reading-only; all exact multilingual physical rows and complete current drafts are in JSON):








Lucy Cannon

Age:
28.

Born:
Year of the Horse.

Sign:
Libra.

Hobbies:
Kicking butt, taking names, sorting
names for future butt-kicking made
easy.

Most Valuable Worldly Possession:
Babydoll (her shotgun).

Film History:
Cannon has appeared in action
classics such as "This Town Ain't
Big Enough for the Both of
These," "Nice I Ain't," and
"Bustin' Outta Everything," an
acclaimed women's prison movie
in which Cannon organizes a group
of inmates to put on a production
of "Everybody Escape during the
Second Act" and escapes in the
process. Cannon finally hit it big
with recent films "Stacked" and
"Stacked 2: Double-Stacked," in
which she stars as Lieutenant Anita
Stack, an officer who must "rewrite
the law to make justice legible to
the illiterate."




### CHIKI / IDS_ISLAND_OUTRO_MONKEY

EN source (literal escapes shown):

Monkey went on to become\npresident like his father\nbefore him.\n

FR source (literal escapes shown):

Monkey est devenu président,\ncomme son père avant lui.\n

DE source (literal escapes shown):

Monkey ließ sich zum Präsidenten\nwählen, wie es sein Vater\nschon getan hatte.\n

Sequence:
- Becomes president like his father before him.

The biography supplies the immortality legend and work in Ting's experimental cinema. It does not name a father, a nation or a political office.

- Do not name a real president, family, country or dynasty. No specific real-world allusion is established.
- DE adds an election verb. English only states became president; do not silently import a verified election history.
- EN and FR end in a literal backslash-n, preserving a terminal empty display segment.

Whole English biography (reading-only; all exact multilingual physical rows and complete current drafts are in JSON):








Monkey

Age:
1,000+ years.

Born:
Year of Himself.

Sign:
Monkey.

Hobbies:
Trickery, magic, picking bugs off
nether regions.

Most Valuable Worldly Possession:
Magical staff.

Life History:
An infinity ago, the Mountain
God invited all the creatures of
the animal kingdom to a fabulous
feast. When only 11 animals and
Monkey showed up, the god rewarded
the animals who attended by naming
a year after each one. Monkey got
drunk and urinated on the god's
favorite tablecloth. The god was 
incensed and made Monkey immortal,
giving him "plenty of time to think 
about" what he had done.


Film History:
Monkey appeared one day on the
set of the early Ting experimental
short "Un Singe Andalusia." Although 
up until that point Ting had not 
been using any live actors whatsoever
(early cuts of the film consisted 
entirely of muddy puddles drying to
dust in the sun), Ting took the 
arrival of Monkey as an omen and 
wrote him into the script. Monkey
has since been an integral element
of Ting's cinematic symbology.




### CAPTAIN / IDS_ISLAND_OUTRO_CAPTAIN

EN source (literal escapes shown):

Captain used his success to found\nthe Won Ton Organization, to fight\nfor "truth, justice and other heroic\nthings."\n\nHe is currently organizing a \nSing-a-Thon to promote peace and\nunderstanding in the world of\nprofessional wrestling.

FR source (literal escapes shown):

<0.9>Captain a profité de son succès pour\nfonder  l'organisation Won Ton qui\nlutte pour « la vérité, la justice\net autres actes héroïques ».\n\nIl organise actuellement un\nmarathon de la chanson pour\nencourager la paix et la\ncompréhension dans le monde de\nla lutte professionnelle.

DE source (literal escapes shown):

Captain nutzte seinen Erfolg, um die\nWon Ton-Organisation zum Kampf für\n"Wahrheit, Gerechtigkeit und andere\nHeldentaten" zu gründen.\n\nDerzeit organisiert er einen\nGesangsmarathon, um in der Welt des\nProfi-Wrestling für Frieden und\nVerständnis zu sorgen.

Sequence:
- Uses his success to found the Won Ton Organization to fight for "truth, justice and other heroic things."
- Is currently organizing a Sing-a-Thon to promote peace and understanding in professional wrestling.

The biography lists wrestling among his hobbies, himself as the hero of his sole feature, and an advertising slogan about bringing dirt to justice. It does not identify a real organization or charity.

- Keep the internal quotation and its deliberately vague final item.
- Sing-a-Thon is a singing marathon, supported by FR/DE, and is being organized, not completed.
- The peace/understanding goal is specifically in professional wrestling. Do not generalize it to all world conflict.
- FR begins with <0.9>; EN does not. This is per-language evidence, not permission to copy its scale into another route.

Whole English biography (reading-only; all exact multilingual physical rows and complete current drafts are in JSON):








Captain Won Ton

Age:
35.

Born:
Year of the Ox.

Sign:
Cancer.

Hobbies:
Eating, babysitting, watching TV,
wrestling.

Most Valuable Worldly Possession:
Cape.

Film History:
Captain Won Ton's only feature
role to date has been an action
movie shot in the snowy mountains
of Spain, in which he starred as
himself in "Captain Won Ton Versus
Langosta-Hombre," in which Ton
must defeat his rival or be pinched
mercilessly for eternity. Television
appearances include being a special
guest on "The Euphoria Emporium
Bambino Hour" and as "cadaver"
in the popular true-crime show
"Mortifo." Captain Won Ton is a
common and popular face on
television commercials, including
being the spokesman for
Mosta-Costa Ultra Detergent
("Bringing dirt to justice!").




### XUITAN / IDS_ISLAND_OUTRO_XUI

EN source (literal escapes shown):

Xui went on to found a charity to help\nall those who have lost a loved one in\na deadly circus accident.\n\nAll donations can be sent to the\nDeadly Circus Bloody Revenge Trust.

FR source (literal escapes shown):

Xui a fondé une oeuvre de\nbienfaisance au profit de tous\nceux qui ont perdu unêtre cher\ndans un accident de cirque.\n\nVous pouvez envoyer vos dons au\nFonds de vengeance contre les\ncirques mortels.

DE source (literal escapes shown):

Xui gründete eine\nWohltätigkeitsorganisation für\nalle, die jemanden bei einem\ntödlichen Zirkusunfall\nverloren haben.\n\nAlle Spenden sind an die\nStiftung "Tödlicher Zirkus -\nBlutige Rache" zu senden.

Sequence:
- Founds a charity for people who lost a loved one in a deadly circus accident.
- Invites donations to the Deadly Circus Bloody Revenge Trust.

Her biography explicitly says a rival circus's midget elephant killed her entire family and pets and that acting finances revenge. Her charity name preserves the unresolved revenge motif under charitable language.

- The epilogue expands beneficiaries to all those with such losses. Do not reduce it to compensation solely for Xui.
- Do not turn the fictional donation line into real charity guidance or invent a recipient address.
- The exact official-looking trust name is a narrative name, not a technical move label.

Whole English biography (reading-only; all exact multilingual physical rows and complete current drafts are in JSON):








Xui Tan Sour

Age:
16.

Born:
Year of the Rooster.

Sign:
Gemini.

Hobbies:
Plotting revenge.

Most Valuable Worldly Possession:
Her fans.

Film History:
Raised by her father, patriarch of
the touring Circus of Sharp and
Steel, Xui Tan became a highly
respected acrobat, fighting expert
and contortionist, drawing massive
crowds everywhere. Circus life for
Xui ended tragically the day the
midget elephant of rival circus
company Fun Tent Wonderful
trampled her entire family and
pets to death. Xui moved into film
acting purely to finance her grim
resolve to seek revenge on those
who killed her family. In the
critically acclaimed gender-bender
"Food Big Fight," Xui Tan plays I-Fu
Yu, a teenage boy who single-handedly
saves the family restaurant while
coming to grips with his/her own
puberty.





### ANG_WU / IDS_ISLAND_OUTRO_SHAO

EN source (literal escapes shown):

Shao went on to direct an\nexperimental art film where he\nruns around naked for 2 hours\nchased by zombie nurses!\n\nIt was banned in 120 countries\nand never released. He has not\nbeen seen in public since.

FR source (literal escapes shown):

Shao a réalisé un film d'art et essai\nexpérimental dans lequel on le voit\ncourir nu pendant 2 heures poursuivi\npar des infirmières zombies !\n\nInterdit dans 120 pays, ce film n'est\njamais sorti. Shao n'a pas fait la\nmoindre apparition publique depuis\ncette date.

DE source (literal escapes shown):

Shao drehte einen experimentellen\nKunstfilm, in dem er zwei Stunden\nlang nackt herumläuft und von\nZombi-Krankenschwestern gejagt wird!\n\nEr wurde in 120 Ländern auf\nden Index gesetzt und niemals\ngezeigt. Seitdem wurde Shao nicht\nmehr gesehen.

Sequence:
- Directs an experimental art film in which he runs naked for 2 hours while chased by zombie nurses.
- The film is banned in 120 countries and never released.
- He has not been seen in public since.

Shao Ting's biography describes his Hong Kong filmmaking, and Monkey's biography identifies Ting's earlier experimental short. The epilogue gives no film title.

- Keep 2 hours and 120 countries, the ban and non-release as separate claims. Do not resolve the absurdity by changing never released.
- Nudity and pursuit are fictional, non-explicit comic events, not a sexual act.
- Not seen in public does not establish death, total disappearance or imprisonment. DE is broader; retain the English public qualifier.

Whole English biography (reading-only; all exact multilingual physical rows and complete current drafts are in JSON):








Shao Ting

Age:
Mid-life crisis.

Born:
Year of the Rat.

Sign:
Virgo.

Hobbies:
Criticizing others, therapy,
womanizing.

Most Valuable Worldly Possession:
The Wandering Eye Film Award for
"Best Subtitle Color Selection."

Film History:
Ting's Hong Kong action movies 
include "Kung-Fu Movie: The Movie
of Kung-Fu," which has no plot
whatsoever; "Screaming Fist: The
Legend of History," an epic
dramatizing the rise and fall of
the seventh-century warrior-king
Wu T'ing, whose mandate that all
his citizens be buried with him
ensured his empire's downfall;
"Broken Cane Keeps Father Home,"
in which an elegant dinner party
ends in violence and overturned
bowls, and the Asian western
"Fury with Wings of Misfire and
Discipline," in which the principal
character is a chef with a haunted
wok.




## Source-order target list

### 1. LOCK_GAME_BIO [primary_54]

EN: Complete A Miniseries To Unlock

FR: Terminez une minisérie pour déverrouiller

DE: Zum Freischalten Miniserie beenden

### 2. LOCK_GAME_PAYOFF [primary_54]

EN: Complete The Ninja Challenge To Unlock

FR: Terminez le "Défi Ninja" pour déverrouiller

DE: Zum Freischalten "Ninja-Aufgabe" beenden

### 3. LOCK_BIO_LAM [primary_54]

EN: Finish Master Sho-Yu's Miniseries To Unlock

FR: Terminez la minisérie de Master Sho-Yu pour déverrouiller

DE: Zum Freischalten Miniserie von Master Sho-Yu beenden

### 4. LOCK_BIO_NINJA [primary_54]

EN: Finish Ninja Fu Hiya's Miniseries To Unlock

FR: Terminez la minisérie de Ninja Fu Hiya pour déverrouiller

DE: Zum Freischalten Miniserie von Ninja Fu Hiya beenden

### 5. LOCK_BIO_CHOP [primary_54]

EN: Finish Chop & Styx's Miniseries To Unlock

FR: Terminez la minisérie de Chop & Styx pour déverrouiller

DE: Zum Freischalten Miniserie von Chop & Styx beenden

### 6. LOCK_BIO_SPANKY [primary_54]

EN: Finish Candi Roll's Miniseries To Unlock

FR: Terminez la minisérie de Candi Roll pour déverrouiller

DE: Zum Freischalten Miniserie von Candi Roll beenden

### 7. LOCK_BIO_LUCY [primary_54]

EN: Finish Lucy Cannon's Miniseries To Unlock

FR: Terminez la minisérie de Lucy Cannon pour déverrouiller

DE: Zum Freischalten Miniserie von Lucy Cannon beenden

### 8. LOCK_BIO_CHIKI [primary_54]

EN: Finish Monkey's Miniseries To Unlock

FR: Terminez la minisérie de Monkey pour déverrouiller

DE: Zum Freischalten Miniserie von Monkey beenden

### 9. LOCK_BIO_CAPTAIN [primary_54]

EN: Finish Captain Won Ton's Miniseries To Unlock

FR: Terminez la minisérie de Captain Won Ton pour déverrouiller

DE: Zum Freischalten Miniserie von Captain Won Ton beenden

### 10. LOCK_BIO_XUITAN [primary_54]

EN: Finish Xui Tan Sour's Miniseries To Unlock

FR: Terminez la minisérie de Xui Tan Sour pour déverrouiller

DE: Zum Freischalten Miniserie von Xui Tan Sour beenden

### 11. LOCK_BIO_WU [primary_54]

EN: Finish Shao Ting's Miniseries To Unlock

FR: Terminez les miniséries de Shao Ting pour déverrouiller

DE: Zum Freischalten Miniserie von Shao Ting beenden

### 12. LOCK_PAYOFF_LAM [primary_54]

EN: Finish Ninja Challenge As Master Sho-Yu

FR: Terminez le "Défi Ninja" en tant que Master Sho-Yu

DE: Ninja-Aufgabe als Master Sho-Yu beenden

### 13. LOCK_PAYOFF_NINJA [primary_54]

EN: Finish Ninja Challenge As Ninja Fu Hiya

FR: Terminez le "Défi Ninja" en tant que Ninja Fu Hiya

DE: Ninja-Aufgabe als Ninja Fu Hiya beenden

### 14. LOCK_PAYOFF_CHOP [primary_54]

EN: Finish Ninja Challenge As Chop & Styx

FR: Terminez le "Défi Ninja" en tant que Chop & Styx

DE: Ninja-Aufgabe als Chop & Styx beenden

### 15. LOCK_PAYOFF_SPANKY [primary_54]

EN: Finish Ninja Challenge As Candi Roll

FR: Terminez le "Défi Ninja" en tant que Candi Roll

DE: Ninja-Aufgabe als Candi Roll beenden

### 16. LOCK_PAYOFF_LUCY [primary_54]

EN: Finish Ninja Challenge As Lucy Cannon

FR: Terminez le "Défi Ninja" en tant que Lucy Cannon

DE: Ninja-Aufgabe als Lucy Cannon beenden

### 17. LOCK_PAYOFF_CHIKI [primary_54]

EN: Finish Ninja Challenge As Monkey

FR: Terminez le "Défi Ninja" en tant que Monkey

DE: Ninja-Aufgabe als Monkey beenden

### 18. LOCK_PAYOFF_CAPTAIN [primary_54]

EN: Finish Ninja Challenge As Captain Won Ton

FR: Terminez le "Défi Ninja" en tant que Captain Won Ton

DE: Ninja-Aufgabe als Captain Won Ton beenden

### 19. LOCK_PAYOFF_XUITAN [primary_54]

EN: Finish Ninja Challenge As Xui Tan Sour

FR: Terminez le "Défi Ninja" en tant que Xui Tan Sour

DE: Ninja-Aufgabe als Xui Tan Sour beenden

### 20. LOCK_PAYOFF_WU [primary_54]

EN: Finish Ninja Challenge As Shao Ting

FR: Terminez le "Défi Ninja" en tant que Shao Ting

DE: Ninja-Aufgabe als Shao Ting beenden

### 21. LOCK_CHARACTER_CAPTAIN [primary_54]

EN: Get 4 Stars On Everybody's A Critic To Unlock

FR: Gagnez 4 étoiles sur\n"Tout le monde est un critique" pour déverrouiller

DE: Zum Freischalten 4 Sterne in "Filmkritik für Jedermann" verdienen

### 22. LOCK_CHARACTER_SPANKY [primary_54]

EN: Get 3 Stars On Close Encounter Of The Worst Kind To Unlock

FR: Gagnez trois étoiles sur "Rencontres du pire type" pour déverrouiller

DE: Zum Freischalten 3 Sterne in\n"Unheimliche Begegnung der übelsten Art" verdienen

### 23. LOCK_CHARACTER_ANG_WU [primary_54]

EN: Complete Ninja Challenge To Unlock Secret Mysteryness

FR: Terminez le "Défi Ninja" pour déverrouiller "Le mystère secret"

DE: Zum Freischalten des Geheimen Geheimnisses Ninja-Aufgabe beenden

### 24. IDS_ISLAND_INTRO [primary_54]

EN: Later in the bahamas ... 

FR: Plus tard aux Bahamas... 

DE: Später auf den Bahamas ... 

### 25. IDS_ISLAND_OUTRO_NINJA [primary_54]

EN: Ninja went back to his home\ntown in Delaware to a hero's\nwelcome.\n\nHe set up The Ninja Invisibilty\nSchool which is successfully\nattracting Ninja wannabes and\nperverts from around the globe.

FR: Ninja est rentré chez lui,\ndans le Delaware, en héros.\n\nIl a ouvert l'École d'invisibilité ninja\nqui attire des aspirants ninjas et\npervers du monde entier.

DE: \nNinja kehrte in seine Heimatstadt\nin Delaware zurück und wurde\nals Held gefeiert.\n\nEr gründete die Ninja-\nUnsichtbarkeitsschule, die\nzahlreiche Ninja-Möchtegerne\nund Perverse aus der ganzen\nWelt anlockt.

### 26. IDS_ISLAND_OUTRO_MASTER [primary_54]

EN: Master decided pack it all in and\nstart up a themed fast-food chain\ncombining Kung Fu with the best\nspiritually-modified noodles.\n\nSho-Yu now has over 200\nrestaurants around the world.

FR: Master a tout laissé tomber pour\nouvrir des fast-foods à thème\nalliant le Kung Fu aux meilleures\nnouilles spirituellement modifiées.\n\nSho-Yu possède désormais plus de\n200 restaurants dans le monde.

DE: Master beschloss, es sein zu lassen,\nund gründete eine Fastfood-Kette,\nin der er Kung-Fu mit den besten,\nspirituell angehauchten\nNudeln verbindet.\n\nSho-Yu besitzt nun über\n200 Restaurants weltweit.

### 27. IDS_ISLAND_OUTRO_LUCY [primary_54]

EN: Lucy traded her cannon for a\nmike and is now hosting a\nsuccessful children's TV show.\n\nShe promises to return to the silver\nscreen as soon her mail-order\nbazooka comes in.

FR: Lucy a troqué son canon contre un\nmicro pour animer une émission\nenfantine à succès à la télévision.\n\nElle a promis de faire son retour sur\nle grand écran dès qu'elle reçoit le\nbazooka qu'elle a commandé par VPC.

DE: Lucy tauschte ihre Kanone gegen ein\nMikro ein und moderiert eine erfolg-\nreiche TV-Sendung für Kinder.\n\nSie gelobt, auf die Leinwand\nzurückzukehren, sobald die bestellte\nBazooka eingetroffen ist.

### 28. IDS_ISLAND_OUTRO_CANDI [primary_54]

EN: Candi turned her back on film and\nlaunched a pop music career. After\n only 1 hit out of 245 singles, she quit.\n\nShe is now rumoured be filming a\nseries of movies exclusive to a major\nDutch network.

FR: Candi a tourné le dos au cinéma pour\nse lancer dans une carrière de\nchanteuse pop. Avec  un seul tube sur\n245 singles, elle a tout abandonné.\n\nIl paraîtrait qu'elle tourne une\nsérie de films en exclusivité pour\nune grande chaîne hollandaise.

DE: Candi drehte dem Film den Rücken zu\nund wollte Popstar werden. Nach\nnur einem Hit bei 245 Singles ließ\nsie es sein.\n\nJetzt steht sie angeblich für eine\nFilmreihe bei einem großen\nholländischen Sender vor der Kamera.

### 29. IDS_ISLAND_OUTRO_MONKEY [primary_54]

EN: Monkey went on to become\npresident like his father\nbefore him.\n

FR: Monkey est devenu président,\ncomme son père avant lui.\n

DE: Monkey ließ sich zum Präsidenten\nwählen, wie es sein Vater\nschon getan hatte.\n

### 30. IDS_ISLAND_OUTRO_CHOP [primary_54]

EN: Chop & Styx formed their own\ncomedy duo and have been\nperforming to packed crowds in\nGermany for a number of years.\n

FR: Chop & Styx ont formé un duo\ncomique dont les spectacles ont fait\nsalles combles en Allemagne pendant\ndes années.\n

DE: Chop & Styx gründeten ein\nComedy-Duo und treten seit\nJahren in Deutschland vor\nvollen Häusern auf.

### 31. IDS_ISLAND_OUTRO_XUI [primary_54]

EN: Xui went on to found a charity to help\nall those who have lost a loved one in\na deadly circus accident.\n\nAll donations can be sent to the\nDeadly Circus Bloody Revenge Trust.

FR: Xui a fondé une oeuvre de\nbienfaisance au profit de tous\nceux qui ont perdu unêtre cher\ndans un accident de cirque.\n\nVous pouvez envoyer vos dons au\nFonds de vengeance contre les\ncirques mortels.

DE: Xui gründete eine\nWohltätigkeitsorganisation für\nalle, die jemanden bei einem\ntödlichen Zirkusunfall\nverloren haben.\n\nAlle Spenden sind an die\nStiftung "Tödlicher Zirkus -\nBlutige Rache" zu senden.

### 32. IDS_ISLAND_OUTRO_CAPTAIN [primary_54]

EN: Captain used his success to found\nthe Won Ton Organization, to fight\nfor "truth, justice and other heroic\nthings."\n\nHe is currently organizing a \nSing-a-Thon to promote peace and\nunderstanding in the world of\nprofessional wrestling.

FR: <0.9>Captain a profité de son succès pour\nfonder  l'organisation Won Ton qui\nlutte pour « la vérité, la justice\net autres actes héroïques ».\n\nIl organise actuellement un\nmarathon de la chanson pour\nencourager la paix et la\ncompréhension dans le monde de\nla lutte professionnelle.

DE: Captain nutzte seinen Erfolg, um die\nWon Ton-Organisation zum Kampf für\n"Wahrheit, Gerechtigkeit und andere\nHeldentaten" zu gründen.\n\nDerzeit organisiert er einen\nGesangsmarathon, um in der Welt des\nProfi-Wrestling für Frieden und\nVerständnis zu sorgen.

### 33. IDS_ISLAND_OUTRO_SHAO [primary_54]

EN: Shao went on to direct an\nexperimental art film where he\nruns around naked for 2 hours\nchased by zombie nurses!\n\nIt was banned in 120 countries\nand never released. He has not\nbeen seen in public since.

FR: Shao a réalisé un film d'art et essai\nexpérimental dans lequel on le voit\ncourir nu pendant 2 heures poursuivi\npar des infirmières zombies !\n\nInterdit dans 120 pays, ce film n'est\njamais sorti. Shao n'a pas fait la\nmoindre apparition publique depuis\ncette date.

DE: Shao drehte einen experimentellen\nKunstfilm, in dem er zwei Stunden\nlang nackt herumläuft und von\nZombi-Krankenschwestern gejagt wird!\n\nEr wurde in 120 Ländern auf\nden Index gesetzt und niemals\ngezeigt. Seitdem wurde Shao nicht\nmehr gesehen.

### 34. IDS_SPECIAL_TITLE [added_menu_6]

EN: Special Features

FR: Extras

DE: Spezialfunktionen

### 35. IDS_SPECAIL_BUTTON_BIOS [added_menu_6]

EN: Cast Bios

FR: <0.6>Biographies des acteurs

DE: <0.6>Lebenslauf\nder Darsteller

### 36. IDS_SPECIAL_SUBTITLE_BIOS [added_menu_6]

EN: Read Gripping Life Stories Of Lonely Underpaid Actors

FR: Des histoires passionnantes sur de pauvres acteurs esseulés

DE: Ergreifende Schicksal von einsame, unterbezahlte Darsteller lesen

### 37. IDS_SPECAIL_BUTTON_PAYOFF [added_menu_6]

EN: Island Scenes

FR: <0.8>Scènes insulaires

DE: Inselszenen

### 38. IDS_SPECIAL_SUBTITLE_PAYOFF [added_menu_6]

EN: See The Life Styles Of Rich And Famous

FR: Regardez vivre les personnes riches et célèbres

DE: So leben die Reichen und Berühmten

### 39. IDS_BIO_MENU_TITLE [added_menu_6]

EN: Cast Bios

FR: Biographie des acteurs

DE: Lebenslauf der Darsteller

### 40. LOCK_BIO_LAM_S [primary_54]

EN: Go Read Life Story Of Master In Special Features!

FR: Allez lire la vie de Master dans les extras !

DE: Los, Lebensgeschichte von Master in Spezialfunktionen lesen!

### 41. LOCK_BIO_NINJA_S [primary_54]

EN: Go Read Life Story Of Ninja In Special Features!

FR: Allez lire la vie de Ninja dans les extras !

DE: Los, Lebensgeschichte von Ninja in Spezialfunktionen lesen!

### 42. LOCK_BIO_CHOP_S [primary_54]

EN: Go Read Life Story Of Chop In Special Features!

FR: Allez lire la vie de Chop dans les extras !

DE: Los, Lebensgeschichte von Chop in Spezialfunktionen lesen!

### 43. LOCK_BIO_SPANKY_S [primary_54]

EN: Go Read Life Story Of Candi In Special Features!

FR: Allez lire la vie de Candi dans les extras !

DE: Los, Lebensgeschichte von Candi in Spezialfunktionen lesen!

### 44. LOCK_BIO_LUCY_S [primary_54]

EN: Go Read Life Story Of Lucy In Special Features!

FR: Allez lire la vie de Lucy dans les extras !

DE: Los, Lebensgeschichte von Lucy in Spezialfunktionen lesen!

### 45. LOCK_BIO_CHIKI_S [primary_54]

EN: Go Read Life Story Of Monkey In Special Features!

FR: Allez lire la vie de Monkey dans les extras !

DE: Los, Lebensgeschichte von Monkey in Spezialfunktionen lesen!

### 46. LOCK_BIO_CAPTAIN_S [primary_54]

EN: Go Read Life Story Of Captain In Special Features!

FR: Allez lire la vie de Captain dans les extras !

DE: Los, Lebensgeschichte von Captain in Spezialfunktionen lesen!

### 47. LOCK_BIO_XUITAN_S [primary_54]

EN: Go Read Life Story Of Xui In Special Features!

FR: Allez lire la vie de Xui dans les extras !

DE: Los, Lebensgeschichte von Xui in Spezialfunktionen lesen!

### 48. LOCK_BIO_WU_S [primary_54]

EN: Go Read Life Story Of Shao Ting In Special Features!

FR: Allez lire la vie de Shao Ting dans les extras !

DE: Los, Lebensgeschichte von Shao Ting in Spezialfunktionen lesen!

### 49. LOCK_PAYOFF_LAM_S [primary_54]

EN: Go See What Became Of Master In Special Features!

FR: Allez voir ce qu'est devenu Master dans les extras !

DE: Los, in Spezialfunktionen erfahren, was aus Master geworden ist!

### 50. LOCK_PAYOFF_NINJA_S [primary_54]

EN: Go See What Became Of Ninja In Special Features!

FR: Allez voir ce qu'est devenu Ninja dans les extras !

DE: In Spezialfunktionen erfahren, was aus Ninja geworden ist!

### 51. LOCK_PAYOFF_CHOP_S [primary_54]

EN: Go See What Became Of Chop In Special Features!

FR: Allez voir ce qu'est devenu Chop dans les extras !

DE: In Spezialfunktionen erfahren, was aus Chop geworden ist!

### 52. LOCK_PAYOFF_SPANKY_S [primary_54]

EN: Go See What Became Of Candi In Special Features!

FR: Allez voir ce qu'est devenue Candi dans les extras !

DE: In Spezialfunktionen erfahren, was aus Candi geworden ist!

### 53. LOCK_PAYOFF_LUCY_S [primary_54]

EN: Go See What Became Of Lucy In Special Features!

FR: Allez voir ce qu'est devenue Lucy dans les extras !

DE: In Spezialfunktionen erfahren, was aus Lucy geworden ist!

### 54. LOCK_PAYOFF_CHIKI_S [primary_54]

EN: Go See What Became Of Monkey In Special Features!

FR: Allez voir ce qu'est devenu Monkey dans les extras !

DE: In Spezialfunktionen erfahren, was aus Monkey geworden ist!

### 55. LOCK_PAYOFF_CAPTAIN_S [primary_54]

EN: Go See What Became Of Captain In Special Features!

FR: Allez voir ce qu'est devenu Captain dans les extras !

DE: In Spezialfunktionen erfahren, was aus dem Captain geworden ist!

### 56. LOCK_PAYOFF_XUITAN_S [primary_54]

EN: Go See What Became Of Xui Tan In Special Features!

FR: Allez voir ce qu'est devenue Xui Tan dans les extras !

DE: In Spezialfunktionen erfahren, was aus Xui Tan geworden ist!

### 57. LOCK_PAYOFF_WU_S [primary_54]

EN: Go See What Became Of Shao Ting In Special Features!

FR: Allez voir ce qu'est devenu Shao Ting dans les extras !

DE: In Spezialfunktionen erfahren, was aus Shao Ting geworden ist!

### 58. LOCK_CHARACTER_SPANKY_S [primary_54]

EN: Now You Can Play With Candi! Whee!

FR: Maintenant, vous pouvez jouer\navec Candi ! Hourra !

DE: Jetzt mit Candi spielen können! Juchhu!

### 59. LOCK_CHARACTER_CAPTAIN_S [primary_54]

EN: Now You Can Play With Captain! Whee!

FR: Maintenant, vous pouvez jouer\navec Captain ! Hourra !

DE: Jetzt mit Captain spielen können! Juchhu!

### 60. LOCK_CHARACTER_ANG_WU_S [primary_54]

EN: Now You Can Play With Shao Ting Himself! Whee!

FR: Maintenant, vous pouvez jouer\navec Shao Ting en personne ! Hourra !

DE: Jetzt mit Shao Ting selbst spielen können! Juchhu!


## Verification and limits

Run `python work/epilogue_reward_context_001/build_context.py --check` and `python work/epilogue_reward_context_001/test_context.py`. Guards pin every consumed source/context file. JSON and Markdown reproduce byte-for-byte. A guard mismatch blocks reuse rather than silently changing the evidence baseline.

The JSON contains raw EN/FR/DE lines for all targets, source sequence, internal quote positions, literal control tokens, per-segment spaces/numbers/terminal empty segments; complete source bytes and physical rows for 27 biographies; whole nine current biography drafts and names; exact menu option-to-player-to-biography links; and source identity/dependency hashes.

This is not a translation draft, product build input, human approval, final layout or runtime observation.
