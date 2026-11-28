# Candi / Lucy / Monkey instructions: independent review 002

Static, file-only review of 9 complete groups and 18 instruction/lock entries. Human approval: **false**. Build selection: **false**. Distribution eligibility: **false**. Runtime verification: **false**.

## Result

All mechanical checks passed: 67 controls (65 literal backslash+n, 2 backslash+s), 10 empty segments, numeric digit sequences, per-segment trailing whitespace, quotes, lexical framing, and endings. All 1,115 original INF records were verified. Memory-only insertion reparsed 1,115 records and retained 1,097 untouched records. No INF was emitted.

No current confirmed meaning error was found. Two Korean-language concerns found in draft001 were independently checked as corrected in draft002. This is not wording approval.

## Exact baseline

- Draft: `workspace/text/translation/miniseries_candi_lucy_monkey_instructions_draft_002.json`
- SHA-256: `c0f6a5b24e16f4fc89a5bef46a430830e2752e5425b3df52d216347aebb63dc7`
- Context: `workspace/text/reports/miniseries_candi_lucy_monkey_instructions_002/context.json`
- SHA-256: `0617fc72e3cd317e8d87dd112f8d9fcec72a12358816ecbb93c92a82331db4c7`
- Prior draft001 SHA-256: `f38054042ba13eb4b74d642be934c8e4615559c27260b44a35e650725ccbd77b`
- Prior context001 SHA-256: `9b689105164c9485ab5950ac0f974217811ed92973ed17af43a5f5034e13bf63`

The 002 report was written directly after author revision; no review001 file had been written. Sixteen entries and all nine locks are unchanged. All full source groups, block evidence and terminology/manual dependencies are identical across the two contexts.

## Corrected findings

- LUCY_1: “너에게 사방치기를 진 닌자는” → “사방치기에서 너에게 진 닌자는”. The case construction is repaired; Ninja remains the loser.
- CHIKI_2: “두 분 안에” → “이 분 안에”. The Korean numeral form is repaired; the duration remains two minutes. This written number was checked semantically, beyond digit matching.

## Entry review

### global_en:IDS_INSTRUCT_VAR_SPANKY_1

Source: You have been sentenced to less than\n1 minute of community service\nfor skating in a disco while holding a large pair\nof scissors the wrong way.\n\nBounce 85 drunken brawlers into the\npolice boat to earn your freedom!\nAction is very very fast!

Candidate: 너는 1분도 안 되는\n사회봉사형을 선고받았다.\n커다란 가위를 위험하게 든 채\n디스코장에서 스케이트를 탔다는 죄다.\n\n술 취한 싸움꾼 85명을 튕겨서\n경찰 보트에 태우면 자유다!\n움직임이 아주아주 빠르다!

- The sentence is compulsory community service, not voluntary work. 1분도 안 되는 preserves strictly less than one minute.
- Large scissors carried improperly while skating at a disco, 85 drunken brawlers, bounce into a police boat, and very fast action are retained.
- 위험하게 든 채 interprets the safety joke rather than specifying an unsupported physical orientation. 잘못 쥔 채 is a closer alternative for human wording selection; no confirmed gameplay mistranslation.

### global_en:LOCK_VARIETY_SPANKY_1

Source: Complete Ninja Challenge To Unlock

Candidate: 닌자 챌린지를 완료하면 해제

- Complete Ninja Challenge to unlock is preserved. All three SPANKY lock strings remain identical, without inventing a star threshold. Ninja Challenge naming remains a candidate for human terminology approval.

### global_en:IDS_INSTRUCT_VAR_SPANKY_2

Source: You and your sister have been called to\nget rid of the super villain Captain Won Ton!\nBeware, as he is all-powerful and his every\nknock-out move will knock you off big-time!!\n\nCollaborate with your sister to\ndefeat the Captain 20 times!\nYou have 3 minutes!

Candidate: 너와 네 자매는 슈퍼 악당 캡틴 원톤을\n해치우라는 부름을 받았다!\n조심해라! 놈은 엄청난 힘을 지녀서\nKO 공격 한 방이면 너를 멀리 날려 버린다!!\n\n자매와 힘을 합쳐\n캡틴을 20번 물리쳐라!\n제한 시간은 3분이다!

- Player and sister cooperate against Captain Won Ton. The text does not invent which sister is older.
- KO 공격 and strong knockback preserve knock-out move in this context and do not rename it 필살기 / Super Attack. Target source and MysticScriptThree ordinary Captain attack KOFlag / knockback changes support the distinction.
- Defeat Captain 20 times is a combined goal, not 20 each. Three minutes remains the English instruction despite ShortLevelTime 195.

### global_en:LOCK_VARIETY_SPANKY_2

Source: Complete Ninja Challenge To Unlock

Candidate: 닌자 챌린지를 완료하면 해제

- Complete Ninja Challenge to unlock is preserved. All three SPANKY lock strings remain identical, without inventing a star threshold. Ninja Challenge naming remains a candidate for human terminology approval.

### global_en:IDS_INSTRUCT_VAR_SPANKY_3

Source: While on a cruise to the bahamas you are\npestered by two ugly burly men and get into\na shouting match!\nTime to taunt them into submission!\n\nTaunt 20 times to teach Captain and Chop\na lesson in manners!

Candidate: 바하마로 향하는 유람선 여행 중,\n못생기고 우락부락한 남자 둘이 치근덕대서\n너는 고함을 주고받는다!\n조롱해서 무릎을 꿇려 줄 시간이다!\n\n20번 조롱해서 캡틴과 촙에게\n예의범절을 가르쳐라!

- Bahamas cruise, two ugly burly men, shouting match and taunting into submission are retained.
- Twenty taunts, not twenty attacks or twenty per opponent, target Captain and Chop. TitanicMFScriptThree enables TauntingIncreasesScore; CharacterScoreTarget is 20.
- 치근덕대다 can imply unwanted advances more strongly than pester. 괴롭히다 is a more neutral alternative. This is a tone/adaptation choice for human review, not a proven actor or objective error.

### global_en:LOCK_VARIETY_SPANKY_3

Source: Complete Ninja Challenge To Unlock

Candidate: 닌자 챌린지를 완료하면 해제

- Complete Ninja Challenge to unlock is preserved. All three SPANKY lock strings remain identical, without inventing a star threshold. Ninja Challenge naming remains a candidate for human terminology approval.

### global_en:IDS_INSTRUCT_VAR_LUCY_1

Source: After beating Ninja in a game of hopscotch,\nNinja gets all sulky and challenges\nyou to a game he has just made up!\nHe calls it: DODGE THE CANNON NINJAS AND\nDEFEAT ME TO WIN!\n\nDodge the Cannon Ninjas!\nDefeat Ninja to win!\nYou have 3 lives!

Candidate: 사방치기에서 너에게 진 닌자는\n잔뜩 토라져서 방금 만든 놀이로\n다시 겨뤄 보자고 한다!\n이름하여 대포 닌자들을 피하고\n나를 물리치면 승리하는 놀이!\n\n대포 닌자들을 피해라!\n닌자를 물리치면 승리한다!\n목숨은 3개다!

- Current first line 사방치기에서 너에게 진 닌자는 fixes the case construction and clearly makes Ninja the loser of hopscotch.
- Ninja invents the game; 나를 is his game-name perspective, whereas the player-facing objective correctly says defeat Ninja.
- 대포 닌자들 are cannon-related ninjas and are not Lucy Cannon or her surname. Avoid them, defeat the named Ninja, and three lives are retained. Forest wave3 BossWave (nin) supports that distinction.

### global_en:LOCK_VARIETY_LUCY_1

Source: Get 5 Stars On Night Of The Living Fog To Unlock

Candidate: 안개 짙은 밤의 결투에서 별 5개를 받으면 해제

- Five stars and the unlock condition are preserved; the level referent matches current unapproved level-title candidate global_en:TIT_ADVENTURE_MAIN_TITLE: 안개 짙은 밤의 결투. This is consistency with a candidate, not approval of that title.

### global_en:IDS_INSTRUCT_VAR_LUCY_2

Source: Uh oh! Ebola-carrying monkeys have broken free!\nIf they kiss you, you will instantly die!\nUnfortunately, Candi thinks the monkeys\nare cute and will not hurt them!\n\nYou and Candi are on the same team\nand have 10 Lives!\nThe monkey team has 10 lives!\nDo not let them kiss you and protect Candi!

Candidate: 이런! 에볼라를 옮기는 원숭이들이 탈출했다!\n놈들이 네게 입을 맞추면 즉사한다!\n그런데 캔디는 원숭이들이 귀엽다며\n해칠 생각이 없다!\n\n너와 캔디는 한 팀이며\n목숨은 10개다!\n원숭이 팀의 목숨도 10개다!\n입맞춤을 피하고 캔디를 지켜라!

- Ebola-carrying escaped monkeys kiss the player and cause instant death in the fictional rule. The current wording does not reverse the kissing agent.
- Candi declines to harm the monkeys because she finds them cute; she is an ally to protect, not a second enemy.
- Ten lives belongs to the player/Candi team description and ten to the monkey team; no assertion of ten lives per person or a particular sharing algorithm is added. Plural monkeys are not globally replaced with the character name 손오공.

### global_en:LOCK_VARIETY_LUCY_2

Source: Get 5 Stars On Seal Of Destiny To Unlock

Candidate: 운명의 물개에서 별 5개를 받으면 해제

- Five stars and the unlock condition are preserved; the level referent matches current unapproved level-title candidate global_en:TIT_TITANIC_CLOSING_TITLE: 운명의 물개. This is consistency with a candidate, not approval of that title.

### global_en:IDS_INSTRUCT_VAR_LUCY_3

Source: While secretly practicing cage-dancing,\na wizard gate-crashes the fun and summons\ntwo INVINCIBLE smoke spirits!!\n\nDefeat the wizard but avoid the smoke spirits!\nYou and the wizard have 1 life each!\nUse Spin Attack \s to keep the spirits at bay!\n

Candidate: 몰래 철창 댄스를 연습하던 중,\n마법사가 불청객으로 끼어들어\n무적의 연기 유령 둘을 불러낸다!!\n\n연기 유령은 피하고 마법사를 물리쳐라!\n너와 마법사의 목숨은 각각 1개다!\n스핀 어택 \s로 유령들이 다가오지 못하게 해라!\n

- Secret cage-dancing and the gate-crashing wizard are retained without adding imprisonment.
- Exactly two smoke spirits are invincible. Avoid them and defeat the wizard; player and wizard each have one life.
- 스핀 어택 plus the exact \s action token preserves keeping spirits at bay without inventing a fixed physical button. Final literal \n and its empty terminal segment are retained.

### global_en:LOCK_VARIETY_LUCY_3

Source: Get 5 Stars On Close Encounter Of The Worst Kind To Unlock

Candidate: 최악의 근접 조우에서 별 5개를 받으면 해제

- Five stars and the unlock condition are preserved; the level referent matches current unapproved level-title candidate global_en:TIT_SCIFI_DELETED_TITLE: 최악의 근접 조우. This is consistency with a candidate, not approval of that title.

### global_en:IDS_INSTRUCT_VAR_CHIKI_1

Source: Posing as a human archaeologist you infiltrate\nA newly discovered ancient tomb!\nSteal all the gold before you get found out!\nAfter all, you have not held down a real\njob for several thousand years!\n\nSteal all gold in less than 30 seconds!\nYou can use the Directional Pad if you prefer!

Candidate: 인간 고고학자로 변장한 너는\n새로 발견된 고대 무덤에 잠입한다!\n들키기 전에 금을 모두 훔쳐라!\n어쨌든 넌 제대로 된 직장을\n수천 년째 다니지도 않잖는가!\n\n30초가 되기 전에 금을 모두 훔쳐라!\n원한다면 방향 패드를 써도 된다!

- Player poses as a human archaeologist and infiltrates a newly discovered ancient tomb; the player is not stated to have discovered it.
- Steal all gold before discovery; 수천 년째 다니지도 않잖는가 preserves the several-thousand-year lack of a real job rather than claiming a lifetime of zero work or requiring a job to last thousands of years.
- 30초가 되기 전에 is strictly less than 30 seconds. Directional Pad remains an optional preference, not mandatory. The raw script value 45 is not substituted for the target English.

### global_en:LOCK_VARIETY_CHIKI_1

Source: Get 5 Stars On Fry Hard To Unlock

Candidate: 죽도록 튀겨라에서 별 5개를 받으면 해제

- Five stars and the unlock condition are preserved; the level referent matches current unapproved level-title candidate global_en:TIT_ADVENTURE_DELETED_TITLE: 죽도록 튀겨라. This is consistency with a candidate, not approval of that title.

### global_en:IDS_INSTRUCT_VAR_CHIKI_2

Source: A gang of football fans arrive demanding beer!\nYou have a disagreement about what you are\nlooking at and all hell breaks loose!\n\nYou have two minutes to defeat the\nhooligans and score 5 Stars\nWatch out! These thugs all attack at once!\nUse SPIN ATTACK \s to divide and conquer!

Candidate: 축구 팬 무리가 몰려와 맥주를 내놓으라 한다!\n뭘 쳐다보느냐며 시비가 붙고\n아수라장이 된다!\n\n이 분 안에 훌리건들을 물리치고\n별 5개를 받아라!\n조심해라! 놈들은 한꺼번에 덤빈다!\n스핀 어택 \s로 흩어 놓고 각개격파해라!

- Beer-demanding football fans, a confrontation about staring, and the ensuing brawl are preserved. It is not a football match or leading their team.
- Current 이 분 안에 uses the correct Sino-Korean two-minute reading. Written number two is semantically checked separately from digit 5; the Arabic-digit equality check alone could not validate it.
- Two minutes, five stars, all thugs attacking together, and using Spin Attack \s to separate them and defeat them are retained. All seven literal newline tokens and the final action token \s retain their source order.

### global_en:LOCK_VARIETY_CHIKI_2

Source: Get 5 Stars On The Good, The Bad And The Ugly Princess To Unlock

Candidate: 좋은 것과 나쁜 것, 그리고 못생긴 공주에서 별 5개를 받으면 해제

- Five stars and the unlock condition are preserved; the level referent matches current unapproved level-title candidate global_en:TIT_FOREST_MAIN_TITLE: 좋은 것과 나쁜 것, 그리고 못생긴 공주. This is consistency with a candidate, not approval of that title.

### global_en:IDS_INSTRUCT_VAR_CHIKI_3

Source: A terrible wizard has been sending ghosts\nto scare your friends!\nYou travel to his poisonous otherworldly\nlair to teach him a lesson!\n\nDefeat 5 ghosts and the wizard will materialize!\nDefeat the wizard to win!\nYour energy drains fast in the poison air!\nCollect Life Up awards to increase your energy!

Candidate: 끔찍한 마법사가 유령들을 보내\n네 친구들을 겁주고 있다!\n혼쭐을 내 주려고 너는 독이 가득한\n이세계의 소굴로 찾아간다!\n\n유령 5명을 물리치면 마법사가 모습을 드러낸다!\n마법사를 물리치면 승리한다!\n독기 때문에 체력이 빠르게 줄어든다!\n라이프 업 보상을 모아 체력을 늘려라!

- The wizard has been frightening the player’s friends with ghosts; the player goes to his poisonous otherworldly lair to confront him.
- Defeat five ghosts, then the wizard materializes; defeating the wizard wins. Poison drains energy rapidly.
- 라이프 업 retains the identifiable Life Up award name and 체력을 늘려라 retains the stated energy-increase effect. It does not infer an extra life. Maximum-health increase versus replenishment is not established, so no more specific replacement is adopted.

### global_en:LOCK_VARIETY_CHIKI_3

Source: Get 5 Stars On Four Poles And A Princess To Unlock

Candidate: 장대 넷과 공주 하나에서 별 5개를 받으면 해제

- Five stars and the unlock condition are preserved; the level referent matches current unapproved level-title candidate global_en:TIT_FOREST_DELETED_TITLE: 장대 넷과 공주 하나. This is consistency with a candidate, not approval of that title.

## Pending decisions

### D001_TERMINOLOGY_NAMES_VOICE

Character names002, level titles001, miniseries titles002 and manual combat expressions are not adopted terminology. KO 공격, 스핀 어택, 조롱, 라이프 업, 사방치기, 철창 댄스, 연기 유령, and directive second-person narration remain human wording/voice choices.

Review these exact candidates within their actor/action/level scope; do not infer approval from consistency or the manual.

### D002_SPANKY1_SCISSORS

holding a large pair of scissors the wrong way → 커다란 가위를 위험하게 든 채

- Retain the dangerous-carrying interpretation of the safety joke.
- Consider 잘못 쥔 채 to preserve wrong-way ambiguity more directly, without specifying an orientation.
Either requires human wording selection; this review does not call a proven objective error.

### D003_SPANKY3_PESTER

pestered by two ugly burly men → 못생기고 우락부락한 남자 둘이 치근덕대서

- Retain 치근덕대다 as pestering/unwanted attention in the cruise scene.
- Consider 괴롭히다 for a less suggestive reading.
Choose tone explicitly; the source does not establish sexual advances as a fact.

## Source and scope limits

- This is independent static semantic and mechanical review, not human approval, rendering proof, runtime verification, or release eligibility. No UI, emulator, window, focus, input or process inspection/control was performed.
- SPANKY_1 target English says less than 1 minute but KungFuCSScriptThree says 72; SPANKY_2 says 3 minutes but MysticScriptThree says 195; CHIKI_1 says less than 30 seconds but AdventureCSScriptOne says 45. Target text is retained. Timing transformations and effective runtime values are unverified.
- LUCY_3 candidate warehouse_deleted_scene has no matching bounded level block in the context. Its exact character/level/difficulty configuration and complete BigEndDSScriptThree were reviewed. Do not claim a resolved level/wave resource or runtime route.
- LUCY_2 CharacterLives 5 and OpponentLives 10 do not independently prove team-life accounting. The translation preserves the source team description without claiming each ally receives ten lives or how a life is consumed.
- CHIKI_3 target five ghosts precedes wizard appearance. adventure_waves1 contains four explicit supE wave rows then BossWave(lam), while CharacterScoreTarget is 5. Wave repetition/quota dispatch and runtime encounter count are not proven; preserve the target five, do not source-correct from raw row count.
- Life Up is an English award name with a stated energy-increase effect in this unit; neither extra-life behavior nor maximum-energy growth is established by the present evidence.
- Manual evidence was read from the pinned manual audit, not independently re-rendered in this review. Its combat matches are contextual action associations, not direct bilingual authority. KO is explicitly unattested as a universal equivalent and is not Super Attack.
- Full English groups, source snippets, scripts and settings were independently read. French/German title/description bytes were verified as supporting context, never used to correct target English instructions.
- All 44 context input hashes, exact source-INF records, original-disc objects member, selected block spans and XBE pointer/target bytes were reread. The whole ISO was not rehashed; its profile identity is inherited, its size and the objects region were checked.
- Finite display geometry, Korean glyph coverage/encoding, line wrapping, clipping, actual action-icon rendering and runtime consumption remain unverified. Smaller character counts do not prove Korean width or capacity.
- Only the two new review files are written. Existing drafts001/002, authored001/002/003, contexts, canonical state, INF, JAM, XBE, ISO, fonts and product artifacts are not edited.

## Integrity evidence

- 44 linked context hashes verified; 50 input files guarded through final write.
- Original-disc objects member at byte 388517888, length 298937: `8be292d919b3c98227e216a89ed28146df0a6fcac36a3ed2d2e73a56fda40406`.
- 24 configuration blocks, 9 scripts, 7 level blocks, 6 wave files, 72 English/supporting-language source records, and 36 XBE pointer/target pairs match direct bytes.
- Memory-only candidate SHA-256: `da95b31dce47d1fb3a37e5a126edf2807a36dd17b0eb349d866eabadeb465156`.
- Machine-readable JSON contains every entry’s checks, exact reviewed text, all guarded hashes, corrected-finding lineage, and unresolved dependencies.
