# Independent review: Captain / Xui / Shao instructions

No confirmed semantic defect or mechanical mismatch found; human review, terminology/adaptation decisions and consumer/runtime checks remain pending.

This is a review record, not approval and not a build input. No translated prose or game assets were changed.

## Exact evidence baseline
- Draft: `workspace/text/translation/miniseries_captain_xui_shao_instructions_draft_001.json`
- Draft SHA-256: `ec485e30483cc2580a90a93599d0b0dbfe23e2ecb3b30708c46043d11883731a`
- Context: `workspace/text/reports/miniseries_captain_xui_shao_instructions_001/context.json`
- Context SHA-256: `5ebc1c69ab98cf90c9a324c9030b9c467fa7d36a44d71f5575747ccbdfc74a55`
- Full source context SHA-256: `f08376a578dfab4ec999512d636d4a19d6c2b8a35e027d23e62745748fc00012`
- English raw strings SHA-256: `7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441`
- Source objects.txt member SHA-256: `8be292d919b3c98227e216a89ed28146df0a6fcac36a3ed2d2e73a56fda40406`

## Independent mechanical checks
- PASS: 9 complete groups, 18 instruction/lock entries, 1,115 source records reread.
- PASS: 44 file hashes, 24 object/config blocks, 9 complete scripts, 8 level blocks, 8 wave files, 72 full-group source/support rows, 9 XBE menu records and 36 pointer/target pairs.
- PASS: 66 protected tokens (64 line breaks, one jump token, one spin/hit token); order, blank segments, literal-quote counts, source digit sequences and segment trailing whitespace match.
- SHAO_1 first-segment ASCII trailing space and XUI_3 terminal empty segment are preserved.
- PASS: exact authored wording, no-op byte-for-byte reconstruction, independent in-memory 1,115-record reparse and 1,097 untouched records.
- Memory-only simulation: 164,154 bytes; SHA-256 `4899f1baf0bfdacf0c024707ea2168a6680ce639e6b61cad8c82daaf9951cf22`. No INF was emitted.
- All guarded input hashes and the original-disc objects member were checked again unchanged before writing this report.

## Semantic review by complete group

### CAPTAIN_1
- The player is the superhero; two hostile women attack the mountain lair. The draft does not exchange the player/opponent roles.
- The asymmetric rule is intact: the player can block, while the women cannot block the player. MysticScriptFour independently has ProbabilityBlock = 0.0 and multiple Captain UnblockableFlag assignments.
- Every KO knocks the women off the platform; the draft retains KO and does not call it Super Attack or assert every ordinary hit is a KO. Disabled KOFlag assignments in the script are not treated as live commands.
- Five player lives versus the opponents' twenty is preserved without adding each. The two opponents share PLAYER_TEAM_TWO; raw OpponentLives does not independently authorize per-woman wording.
- The Ninja Challenge lock is unchanged in condition and does not refer to defeating the named Ninja character.

### CAPTAIN_2
- The rabbit-hunting setup, two women, suggestive bunny misunderstanding, women drawing shotguns, and instruction to dodge their blasts occur in the correct order. Rabbits are not turned into gun-wielding enemies.
- Five player lives versus ten for the women is preserved without adding each. DinoDSScriptOne selects Lucy shotgun-mode attacks, supporting the women-as-shooters reading.
- The literal Korean cute-bunnies image preserves a possible misunderstanding, but the strength of the English bunny double meaning in Korean remains a human wordplay/adaptation judgment. It is not established as a wrong-actor or gameplay-rule error.
- The Ninja Challenge completion lock is preserved.

### CAPTAIN_3
- Five ghosts haunt the town, and Captain Won Ton comes to rescue it. 캡틴 원톤 matches the current names002 full-name candidate.
- Five ghosts must be squashed with Super Attack, and all other attacks are ineffective. 필살기 matches the manual001 contextual evidence; no KO equivalence or physical button is inserted.
- KungFuMFScriptTwo sets ordinary AttackDamageScalar1 to zero; the candidate kungfu_waves1 contains five lam BossWave entries. These support but do not prove runtime combat behavior.
- The Ninja Challenge completion lock is preserved.

### XUI_1
- The holiday/jungle setup and fictional yellow-fever hunger and visual-effect premise are retained as story, without adding a general medical claim or treatment advice.
- The player must hit the fast giant fish ten times using scarce turtles; 한 마리도 허투루 쓰지 마라 preserves the demand to make each turtle count, rather than granting unlimited turtles or ten fish.
- DinoCSScriptOne sets StarFive = 10, turtle/fish-speed parameters, slow motion and yellow filters. Generic difficulty CharacterScoreTarget = 5 is not used to change the explicit ten-hit instruction.
- The five-star Enter the Dino lock uses the exact current level-title candidate 공룡의 습격.

### XUI_2
- One boastful monkey claims he can jump higher than any girl; the player challenges him at noon. The draft preserves the rivalry and does not replace a scene epithet with the global personal-name candidate 손오공.
- Literal control j remains associated with jumping over the rotating pole, and s with hitting the pole. The action labels are not converted to unverified physical buttons.
- Each contestant has five lives. This is explicit in the source and agrees with the difficulty block.
- The five-star Tomb Robber lock uses the exact current level-title candidate 도굴꾼.

### XUI_3
- The invisible ninjas threaten the forest and must be found and defeated before becoming too powerful. The draft preserves both defeat-as-many-as-possible and the separate invisible-boss objective.
- The invisible boss still lives in Ninja Fortress; no unrelated level-name candidate or named Ninja personal name is substituted.
- ForestMFScriptThree makes ninja templates invisible; candidate forest_waves2 places a nin BossWave after the preceding waves. The draft does not invent a numerical quota from generic CharacterScoreTarget = 5.
- The source terminal line-break token and empty terminal segment are retained. The English can-hurt premise is not reversed to match the contradictory German description.
- The five-star Climbing Fish, Falling Turtle lock uses the exact current title candidate 기어오르는 물고기, 떨어지는 거북이.

### SHAO_1
- The instruction is a pole-standing world-record attempt to appear in the local paper, not a pole-vault or local-record attempt. The draft keeps this distinction despite the intentionally different title/description context.
- Three other contestants must be knocked off their poles while the judges are at lunch and before they return. The player jumps between poles to fight rivals.
- Five player lives versus two lives each for the three rivals is preserved. The raw target value six is not inserted as a replacement instruction. ForestDSScriptThree supplies a 90-second limit, but no new timing is added to the target prose.
- The source first segment's trailing ASCII space before the first line-break token is preserved.
- The lock still requires all other miniseries, not the current one or just the Shao series.

### SHAO_2
- Shao learned to fight in 1950 after an invitation to a Playboy penthouse party revealed neither a penthouse nor bunny girls, only Bunny Ninjas. All negations, the year and comic surprise are preserved, without historical correction.
- 샤오 팅 is the current full-name candidate for Shao Ting; source Shao is a narrative contraction, not the separate menu-short-name source Ting. The draft does not invent a new actor.
- The player and Captain cooperate to destroy all Bunny Ninjas within three minutes. 캡틴 matches the current short-name candidate, and config places Captain on PLAYER_TEAM_ONE with OpponentNumbers = 1. Inactive slots are not promoted to extra active teammates/opponents.
- Taunting is prohibited because the Bunny Ninjas are impervious to humiliation. WarehouseScriptNewThree sets ShortLevelTime = 180 and AllowTauntMoves = false. The draft does not soften the prohibition into a recommendation.
- The all-other-miniseries lock is preserved.

### SHAO_3
- Shao Ting's nightmare contains evil Clown Monkeys and separate Ninja spectres in a dark jungle. The draft keeps both populations and does not relabel the plural monkeys with the personal-name candidate 손오공.
- The objective is to defeat five Clown Monkeys to retain sanity, while ghosts threaten the player's nine lives. It does not become defeat-five-ghosts or nine monkeys.
- WuVarietyLevelThreeDiff has CharacterLives = 9 and target = 5; DinoMFScriptTwo assigns ninja types zero points and Chiki one, while candidate dinosaur_waves1 includes five chi2 BossWave entries. Static evidence supports the distinction without proving execution.
- The all-other-miniseries lock is preserved.

## Confirmed defects
None found in this review. This does not assert that human approval or runtime verification is complete.

## Human judgments still pending
- The source rabbit/bunny and women double meaning is represented by literal 귀여운 토끼 둘. The story keeps women as shooters, but whether the suggestive misunderstanding lands in Korean needs human judgment. No replacement prose is proposed or adopted.
- KO is retained rather than silently equated with 필살기, 죽음 or a universally approved Korean action term. manual_combat_terms_001 does not establish a direct Korean KO label.
- Names002, level titles001, miniseries titles002 and manual001 evidence are exact current baselines, not newly adopted terminology or release approval.

## Source differences deliberately retained
- CAPTAIN_1/CAPTAIN_2: Plural they have 20/10 is not explicitly each. Raw OpponentLives and two same-team opponents do not justify adding per-opponent allocation to the target.
- XUI_1: Instruction ten hits and script StarFive = 10 coexist with generic CharacterScoreTarget = 5. Target English ten is retained; effective runtime counting is not inferred from one field.
- XUI_3: Target English says what cannot be seen can hurt. The German description says cannot; target English and boss sequence are not reversed.
- SHAO_1: Pole Vault title and local-record description coexist with pole-standing world record and local-paper instruction. No silent harmonization.
- SHAO_2: 1950, Playboy and absent penthouse/girls are target narrative content; no external historical correction. Raw generic quota and unused opponent slots do not override all Bunny Ninjas or Captain teammate.

## Exact per-entry guards
Offsets and sizes are in the original UTF-16LE English strings file. Full raw bytes, exact source/draft text, token lists, numeric sequences, blank masks and whitespace masks are in the companion JSON.
- global_en:IDS_INSTRUCT_VAR_CAPTAIN_1: offset 76884, size 610, line SHA-256 `77ac7abfd180db26afcdc4b280eae7bafc102523ef182f25b128c42362e69ebc`; 7 tokens; digits ['5', '20']; PASS.
- global_en:LOCK_VARIETY_CAPTAIN_1: offset 156996, size 126, line SHA-256 `7ed0ff59bf418175540ef4d71d4144064de21406d245bdb4c1b61ad8da504b86`; 0 tokens; digits []; PASS.
- global_en:IDS_INSTRUCT_VAR_CAPTAIN_2: offset 77494, size 588, line SHA-256 `6d61e1a4e1126fafbc60b745dfd7366158a0b53ecc6768932dc73826054281c4`; 6 tokens; digits ['5', '10']; PASS.
- global_en:LOCK_VARIETY_CAPTAIN_2: offset 157122, size 126, line SHA-256 `3cfb6506fcd45ebfbae0b13db2b38c91e117a4f87de1435374574fa54cbd084f`; 0 tokens; digits []; PASS.
- global_en:IDS_INSTRUCT_VAR_CAPTAIN_3: offset 78082, size 412, line SHA-256 `75b1e93a5d01993137e2d93bd0752d4be2d5b8b11abea2aa3d752c727f6eaec9`; 5 tokens; digits ['5', '5']; PASS.
- global_en:LOCK_VARIETY_CAPTAIN_3: offset 157248, size 126, line SHA-256 `8bf383d6e6a4b6f5af65e66b3ba7eb11956876346fbd8ce3dda129855f778d6e`; 0 tokens; digits []; PASS.
- global_en:IDS_INSTRUCT_VAR_XUITAN_1: offset 78560, size 726, line SHA-256 `d0fd57da2217f2e9bfb914c02d3131f8d69a2e4e59556fb111e9a471c1bdf2ce`; 8 tokens; digits ['10']; PASS.
- global_en:LOCK_VARIETY_XUITAN_1: offset 157374, size 134, line SHA-256 `d05f5960e4c10003ca5879f6f7abb319fc6b76a483a14a9bf47ff0130e700dd4`; 0 tokens; digits ['5']; PASS.
- global_en:IDS_INSTRUCT_VAR_XUITAN_2: offset 79286, size 544, line SHA-256 `71f7edb2c1126b326a84f432edde664136801695c5c4e8501b7012ff4c930d35`; 8 tokens; digits ['5']; PASS.
- global_en:LOCK_VARIETY_XUITAN_2: offset 157508, size 128, line SHA-256 `2e8494b2dfdb5437e6b65fd867e9d228df43187ae2d027e8289e8c554e8ed18a`; 0 tokens; digits ['5']; PASS.
- global_en:IDS_INSTRUCT_VAR_XUITAN_3: offset 79830, size 670, line SHA-256 `5e543d4b01175aec71b65c44aca3f5bc5241334cb9b9a5d9c321f0a3731699a2`; 9 tokens; digits []; PASS.
- global_en:LOCK_VARIETY_XUITAN_3: offset 157636, size 164, line SHA-256 `32b8bdcc6bfcf7794401cdbbffc136321e970543131648bba4325a08295af93d`; 0 tokens; digits ['5']; PASS.
- global_en:IDS_INSTRUCT_VAR_WU_1: offset 80564, size 738, line SHA-256 `be768b0df8ad9a851d1648ff612679bd6b51301e330b6b2898b43c5ea69896c1`; 8 tokens; digits ['3', '3', '5', '2']; PASS.
- global_en:LOCK_VARIETY_WU_1: offset 157800, size 126, line SHA-256 `6a811d6eaec18022a1c00d85ee3cb1b3004764e22d1e312ea84a00a75adfb537`; 0 tokens; digits []; PASS.
- global_en:IDS_INSTRUCT_VAR_WU_2: offset 81302, size 666, line SHA-256 `c9133330e37a78b128782f8683b33fe0835c4197574e3e3b04c8f3da69edc28a`; 8 tokens; digits ['1950', '3']; PASS.
- global_en:LOCK_VARIETY_WU_2: offset 157926, size 126, line SHA-256 `36588a9ac4f7d351115c0a724f7f8aa4897b5361e2d746437801096cecf9c905`; 0 tokens; digits []; PASS.
- global_en:IDS_INSTRUCT_VAR_WU_3: offset 81968, size 628, line SHA-256 `661c865e5dbac5ee6344b96dc2244a18ff173caa9f6bd739db281a9fd2b4bbf2`; 7 tokens; digits ['5', '9']; PASS.
- global_en:LOCK_VARIETY_WU_3: offset 158052, size 126, line SHA-256 `7fc84eb03a2879c88caae0e9080bc04e01d3d94801d652e7325f4821e040ef02`; 0 tokens; digits []; PASS.

## Honest limits
- No emulator, UI, window, focus, input, process inspection or gameplay action was performed.
- Rendering capacity, glyph repertoire, clipping, Korean line breaks and layout are not established by token preservation or source character counts.
- Instruction and lock full rendering/consumption paths, effective config overrides, success/lock gameplay execution and source-name-to-loaded-resource links remain beyond this static review.
- Source rows, all 44 input-file hashes, the objects.txt ISO member, 49 included config/script/level/wave spans, nine menu records and 36 pointer/target pairs were independently reread. The whole 3.48 GB ISO hash was inherited, not recomputed.
- Manual evidence JSON was reread and matched exactly; this review did not independently re-open the archived PDF or repeat its visual transcription audit.
- No prose was changed and no source/config contradiction was resolved by changing translation numbers.
- No existing draft, canonical ledger, README, STATUS, font, game asset, INF, JAM, ISO or product-build artifact was written. Only the two newly named review reports are created.

Human approval: false. Distribution eligible: false. Selected for build: false. Runtime verified: false.
