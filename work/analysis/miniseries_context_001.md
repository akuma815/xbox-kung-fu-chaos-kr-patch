# miniseries_context_001

Source-only context preparation. No Korean drafting, source edits, runtime testing, or build.

## Useful findings

- 27 complete units retain 108 English TITLE/DESC/LOCK/INSTRUCT records and 108 French/German TITLE/DESC support records.
- Each unit has explicit character-to-level-to-difficulty-to-script links from the source disc objects.txt, not just an owner enum.
- Mystic Chop has a PLAYER_CHOP opponent. Mystic Captain explicitly names Captain Won Ton. Mystic Candis has two Candi-template opponents. Xui Barfight explicitly configures Xui as the opponent.
- Forest Cannons is dodging Cannon Ninjas; Football Survival is a football-hooligan brawl; Shotgun Hare is a rabbit/bunny misunderstanding with shotgun-wielding women.
- Dojo Monkeys and Nightmare Monkeys remain plural story creatures. Jumping Monkey identifies a single Chiki-template opponent, but noun/epithet versus proper-name wording is not a mechanical substitution.
- HARD-space-close-parenthesis and every literal backslash control are preserved. Supporting-language mistakes and apparent instruction/config timing differences are flagged, not silently fixed.

## Identity and bounds

- Source ISO SHA-256 recomputed: 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2
- Source XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635
- objects.txt extent: 388517888 + 298937 bytes; SHA-256 8be292d919b3c98227e216a89ed28146df0a6fcac36a3ed2d2e73a56fda40406.
- JSON is the exact-byte evidence package, including raw record IDs, offsets, full originals, hashes, config blocks, wave files and bounded disassembly.

## All 27 full functional groups

### miniseries:LAM_1

TITLE [global_en:IDS_VARIETY_LAM_TITLE_1]: Drunken Safety\n(EASY)

DESC [global_en:IDS_VARIETY_LAM_DESC_1]: Save Drunken Brawlers In A Haze

LOCK [global_en:LOCK_VARIETY_LAM_1]: Get 5 Stars On Legend of the Drunken Bastards To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_LAM_1]: After a long LONG day in the local bar, a fight\nbreaks out between the locals and some cows!\nEven though you can barely walk or see,\nyou decide to rescue your fellow drinkers!\n\nYour vision is blurry!\nRescue 20 locals but dodge the cows!\nUse \j to jump across faster!

Context: The player rescues fellow drinkers after a bar fight with cows. This is rescue play with blurred vision, not defeating the drunken brawlers.

Config: {"character": "LamVarietyGame", "continues": "LamVarietyContinues", "level": "LamVarietyLevelOne", "difficulty": "LamVarietyLevelOneDiff", "script": "KungFuCSScriptTwo"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_KUNGFU", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_CLOSING", "CombatRule": "COMBAT_RULE COMBAT_RULE_CLOSING_SCENE", "OpponentOne": "Characters PLAYER_NULL", "OpponentTwo": "Characters PLAYER_NULL", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "LamVarietyLevelOneDiff", "AttackWaveIndex": "0", "SuppressBossAlert": "false", "ScriptName": "KungFuCSScriptTwo"}

Difficulty: {"CharacterLives": "10", "CharacterScoreTarget": "5", "OpponentNumbers": "0", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_MEDIUM", "OpponentLives": "5"}

French title: Sécurité d'ivrognes\n(FACILE)
German title: <0.9>Betrunkene\nSicherheit\n(EINFACH)

### miniseries:LAM_2

TITLE [global_en:IDS_VARIETY_LAM_TITLE_2]: Icy Ninjas\n(EASY)

DESC [global_en:IDS_VARIETY_LAM_DESC_2]: Knock Ninjas Off Your Peaceful Berg

LOCK [global_en:LOCK_VARIETY_LAM_2]: Get 5 Stars On Big Trouble On Little Iceberg To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_LAM_2]: Tired of city life, you find a nice quiet\niceberg to fast and meditate on,\nbut suddenly Evil Ice Ninjas attack!\n\nSmash the hardened ice walls open using \a!\nKnock all Ninjas off the iceberg in 60 seconds!\nYou have 5 lives!\n

Context: Ninjas interrupt iceberg meditation. Break ice walls and knock ninjas off the iceberg.

Config: {"character": "LamVarietyGame", "continues": "LamVarietyContinues", "level": "LamVarietyLevelTwo", "difficulty": "LamVarietyLevelTwoDiff", "script": "TitanicDSScriptOne"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_TITANIC", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_DELETED", "CombatRule": "COMBAT_RULE COMBAT_RULE_NINJA_QUOTA", "OpponentOne": "Characters PLAYER_NULL", "OpponentTwo": "Characters PLAYER_NULL", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_ONE", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "LamVarietyLevelTwoDiff", "AttackWaveIndex": "1", "SuppressBossAlert": "false", "ScriptName": "TitanicDSScriptOne"}

Difficulty: {"CharacterLives": "5", "CharacterScoreTarget": "5", "OpponentNumbers": "0", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_MEDIUM", "OpponentLives": "1"}

French title: Ninjas de glace\n(FACILE)
German title: Eisige Ninja\n(EINFACH)

### miniseries:LAM_3

TITLE [global_en:IDS_VARIETY_LAM_TITLE_3]: Mystic Chop\n(EASY)

DESC [global_en:IDS_VARIETY_LAM_DESC_3]: Defeat Samurai In Invigorating Atmosphere

LOCK [global_en:LOCK_VARIETY_LAM_3]: Get 5 Stars On Waterwhirl To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_LAM_3]: A mountain top will provide some peace and quiet!\nYou climb a sacred mountain\nbut are challenged by a squatting Samurai!!\nSomething in the air makes you both\nfeel super strong!\n\nYou have 10 lives each!\nEvery KO is supercharged!!

Context: The opponent is a squatting Samurai and the named opponent config is PLAYER_CHOP. Chop is supported as the Chop & Styx actor reference, while an additional chop/strike pun is not disproved. German renders Karateschlag; that localization is conflicting evidence, not authority to erase the actor reference.

Config: {"character": "LamVarietyGame", "continues": "LamVarietyContinues", "level": "LamVarietyLevelThree", "difficulty": "LamVarietyLevelThreeDiff", "script": "MysticScriptOne"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_DOJO", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_DELETED", "CombatRule": "COMBAT_RULE COMBAT_RULE_TAKES", "OpponentOne": "Characters PLAYER_CHOP", "OpponentTwo": "Characters PLAYER_NULL", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "LamVarietyLevelThreeDiff", "AttackWaveIndex": "1", "SuppressBossAlert": "false", "ScriptName": "MysticScriptOne"}

Difficulty: {"CharacterLives": "10", "CharacterScoreTarget": "10", "OpponentNumbers": "1", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_HARD", "OpponentLives": "10"}

French title: Chop mystique\n(FACILE)
German title: <0.9>Mystischer\nKarateschlag\n(EINFACH)

### miniseries:NINJA_1

TITLE [global_en:IDS_VARIETY_NINJA_TITLE_1]: Mystic Shadows\n(EASY)

DESC [global_en:IDS_VARIETY_NINJA_DESC_1]: Overcome Your Fears And Defeat The Shadows

LOCK [global_en:LOCK_VARIETY_NINJA_1]: Get 5 Stars On To Catch A Princess To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_NINJA_1]: Sometimes at night you have terrible nightmares!\nThis time you are attacked by a gang of shadows!\nYou will only wake up if you overcome your fears\nand defeat the shadows! If you fail, you may\nnever wake up again!\n\nEvery hit will knock off a shadow!\nGet 5 Stars in 90 seconds!\nYou have 5 lives!

Context: A nightmare gang of shadows must be defeated to wake up. MysticScriptTwo makes ninja templates invisible with the shadow effect.

Config: {"character": "NinjaVarietyGame", "continues": "NinjaVarietyContinues", "level": "NinjaVarietyLevelOne", "difficulty": "NinjaVarietyLevelOneDiff", "script": "MysticScriptTwo"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_DOJO", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_DELETED", "CombatRule": "COMBAT_RULE COMBAT_RULE_NINJA_QUOTA", "OpponentOne": "Characters PLAYER_NULL", "OpponentTwo": "Characters PLAYER_NULL", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "NinjaVarietyLevelOneDiff", "AttackWaveIndex": "0", "SuppressBossAlert": "false", "ScriptName": "MysticScriptTwo"}

Difficulty: {"CharacterLives": "5", "CharacterScoreTarget": "5", "OpponentNumbers": "0", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_MEDIUM", "OpponentLives": "1"}

French title: Ombres mystiques\n(FACILE)
German title: <0.9>Geheimnisvolle\nSchatten\n(EINFACH)

### miniseries:NINJA_2

TITLE [global_en:IDS_VARIETY_NINJA_TITLE_2]: Lunar Ninjas\n(EASY)

DESC [global_en:IDS_VARIETY_NINJA_DESC_2]: Defeat Ninjas On Gravity-Challenged Moon

LOCK [global_en:LOCK_VARIETY_NINJA_2]: Get 5 Stars On Invasion Of The Brain Snatcher To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_NINJA_2]: You arrive on the moon (well, sort of)\nonly to be attacked by Moon Ninjas\nwho happen to look just like ordinary\nNinjas!\n\nYou have 5 lives!\nDefeat the Moon Ninjas\nthen defeat their boss, Lucy!\nGravity is much lower here, so do not get hit!

Context: Moon Ninjas resemble ordinary Ninjas. The instruction explicitly names Lucy as their boss and warns of low gravity.

Config: {"character": "NinjaVarietyGame", "continues": "NinjaVarietyContinues", "level": "NinjaVarietyLevelTwo", "difficulty": "NinjaVarietyLevelTwoDiff", "script": "ScifiDSScriptOne"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_SCIFI", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_DELETED", "CombatRule": "COMBAT_RULE COMBAT_RULE_NINJA_QUOTA", "OpponentOne": "Characters PLAYER_NULL", "OpponentTwo": "Characters PLAYER_NULL", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "NinjaVarietyLevelTwoDiff", "AttackWaveIndex": "1", "SuppressBossAlert": "false", "ScriptName": "ScifiDSScriptOne"}

Difficulty: {"CharacterLives": "5", "CharacterScoreTarget": "5", "OpponentNumbers": "0", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_MEDIUM", "OpponentLives": "0"}

French title: Ninjas lunaires\n(FACILE)
German title: <0.9>Ninjas auf\ndem Mond\n(EINFACH)

### miniseries:NINJA_3

TITLE [global_en:IDS_VARIETY_NINJA_TITLE_3]: Xui Barfight\n(EASY)

DESC [global_en:IDS_VARIETY_NINJA_DESC_3]: Don't Let Others Take Out Revenge On You

LOCK [global_en:LOCK_VARIETY_NINJA_3]: Get 5 Stars On A Few Good Stuntmen To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_NINJA_3]: Back in the town bar, you spot a nice girl.\n"Hello," you say. "My name is Ninja."\n"MAYBE YOU KILLED MY FAMILY!" she cries!\n"AND NOW I MUST MAYBE KILL YOU!"\nYou both get so mad that only a\nSuper Attack will stop either of you!\n\nYou need FIVE Taunts for a Super Attack!\nThe first to kill with a Super Attack wins!

Context: The girl in the bar accuses Ninja of possibly killing her family; config explicitly selects PLAYER_XUITAN. Xui is the opponent, not the owner of this Ninja episode.

Config: {"character": "NinjaVarietyGame", "continues": "NinjaVarietyContinues", "level": "NinjaVarietyLevelThree", "difficulty": "NinjaVarietyLevelThreeDiff", "script": "KungFuMFScriptOne"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_KUNGFU", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_MAIN", "CombatRule": "COMBAT_RULE COMBAT_RULE_POINTS", "OpponentOne": "Characters PLAYER_XUITAN", "OpponentTwo": "Characters PLAYER_NULL", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "NinjaVarietyLevelThreeDiff", "AttackWaveIndex": "0", "SuppressBossAlert": "false", "ScriptName": "KungFuMFScriptOne"}

Difficulty: {"CharacterLives": "5", "CharacterScoreTarget": "1", "OpponentNumbers": "1", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_HARD", "OpponentLives": "5"}

French title: Bagarres de Xui\n(FACILE)
German title: Xui-Kneipenkampf\n(EINFACH)

### miniseries:CHOP_1

TITLE [global_en:IDS_VARIETY_CHOP_TITLE_1]: Quick Aliens\n(MEDIUM)

DESC [global_en:IDS_VARIETY_CHOP_DESC_1]: The Truth About UFOs Is Finally Revealed

LOCK [global_en:LOCK_VARIETY_CHOP_1]: Get 5 Stars On Revengance Day To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_CHOP_1]: New archive footage has been found explaining\nthe mystery behind the Roswell UFO crash!\nIt shows a mysterious angry man at the\ncrash site chasing the 5 aliens after being\nembarrassingly probed!\n\nCollect all 5 aliens in 60 seconds using \g!\nand throw them into the basket\nArchive footage plays back very fast!

Context: Roswell archive footage shows an angry man chasing five aliens after being probed. Collect and throw all five into the basket; it is not an ordinary fight against fast alien opponents.

Config: {"character": "ChopVarietyGame", "continues": "ChopVarietyContinues", "level": "ChopVarietyLevelOne", "difficulty": "ChopVarietyLevelOneDiff", "script": "ScifiCSScriptOne"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_SCIFI", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_CLOSING", "CombatRule": "COMBAT_RULE COMBAT_RULE_TAKES", "OpponentOne": "Characters PLAYER_CHOP", "OpponentTwo": "Characters PLAYER_NULL", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "ChopVarietyLevelOneDiff", "AttackWaveIndex": "0", "SuppressBossAlert": "false", "ScriptName": "ScifiCSScriptOne"}

Difficulty: {"CharacterLives": "1", "CharacterScoreTarget": "5", "OpponentNumbers": "0", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_HARD", "OpponentLives": "100"}

French title: <0.9>Extraterrestres\nrapides\n(MOYEN)
German title: Flinke Aliens\n(MITTEL)

### miniseries:CHOP_2

TITLE [global_en:IDS_VARIETY_CHOP_TITLE_2]: Brotherly Tomb\n(MEDIUM)

DESC [global_en:IDS_VARIETY_CHOP_DESC_2]: Explore An Abandoned Tomb

LOCK [global_en:LOCK_VARIETY_CHOP_2]: Get 5 Stars On Gigantic Crack To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_CHOP_2]: You get a call from your half-brother who has just\ndiscovered an abandoned tomb! When you both\narrive, you find two tomb robbers inside!\nKnock some sense into them and reclaim the gold!\n\nFumes in the tomb keep energy bars full!\nYou have 3 minutes before the tomb seals shut\nYou cannot taunt (someone might hear you)!\nUse the mouth traps or pots to beat them 8 times!

Context: The instruction explicitly calls the teammate the player's half-brother. The config has two PLAYER_LAM tomb robbers on team two and another PLAYER_CHOP on team one. Preserve the family/team premise; do not invent an independently named brother or claim the tomb belongs to the brother.

Config: {"character": "ChopVarietyGame", "continues": "ChopVarietyContinues", "level": "ChopVarietyLevelTwo", "difficulty": "ChopVarietyLevelTwoDiff", "script": "AdventureDSScriptOne"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_ADVENTURE", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_DELETED", "CombatRule": "COMBAT_RULE COMBAT_RULE_SCORE", "OpponentOne": "Characters PLAYER_LAM", "OpponentTwo": "Characters PLAYER_LAM", "OpponentThree": "Characters PLAYER_CHOP", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_ONE", "DifficultySettings": "ChopVarietyLevelTwoDiff", "AttackWaveIndex": "0", "SuppressBossAlert": "false", "ScriptName": "AdventureDSScriptOne"}

Difficulty: {"CharacterLives": "10", "CharacterScoreTarget": "8", "OpponentNumbers": "3", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_MEDIUM", "OpponentLives": "10"}

French title: Tombeau fraternel\n(MOYEN)
German title: <0.9>Brüderliche\nGrabkammer\n(MITTEL)

### miniseries:CHOP_3

TITLE [global_en:IDS_VARIETY_CHOP_TITLE_3]: Poison Duel\n(MEDIUM)

DESC [global_en:IDS_VARIETY_CHOP_DESC_3]: No Rest For The Honorable

LOCK [global_en:LOCK_VARIETY_CHOP_3]: Get 5 Stars On Fish Of Fury To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_CHOP_3]: While looking for an honest job in the city\nyou come across two sisters who challenge\nyou to a deadly wooden man duel!\nYou sneakily lace your sword with poison as you\nfigure that a two-on-one fight is unfair!\nDestroy more wooden men than\nXui and her sister!\nTrip attacks \g will kill them instantly!

Context: Two sisters challenge the player to a wooden-man duel; the instruction names Xui and her sister, and the config uses two PLAYER_XUITAN opponents. Poison on the player's sword makes trip attacks instantly kill them.

Config: {"character": "ChopVarietyGame", "continues": "ChopVarietyContinues", "level": "ChopVarietyLevelThree", "difficulty": "ChopVarietyLevelThreeDiff", "script": "ScifiMFScriptTwo"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_SCIFI", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_MAIN", "CombatRule": "COMBAT_RULE COMBAT_RULE_WOODEN_MAN", "OpponentOne": "Characters PLAYER_XUITAN", "OpponentTwo": "Characters PLAYER_XUITAN", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_THREE", "DifficultySettings": "ChopVarietyLevelThreeDiff", "AttackWaveIndex": "0", "SuppressBossAlert": "false", "ScriptName": "ScifiMFScriptTwo"}

Difficulty: {"CharacterLives": "5", "CharacterScoreTarget": "0", "OpponentNumbers": "2", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_MEDIUM", "OpponentLives": "5"}

French title: Duel empoisonné\n(MOYEN)
German title: Giftiges Duell\n(MITTEL)

### miniseries:SPANKY_1

TITLE [global_en:IDS_VARIETY_SPANKY_TITLE_1]: Community Brawl\n(HARD)

DESC [global_en:IDS_VARIETY_SPANKY_DESC_1]: Pay Your Debt To Society

LOCK [global_en:LOCK_VARIETY_SPANKY_1]: Complete Ninja Challenge To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_SPANKY_1]: You have been sentenced to less than\n1 minute of community service\nfor skating in a disco while holding a large pair\nof scissors the wrong way.\n\nBounce 85 drunken brawlers into the\npolice boat to earn your freedom!\nAction is very very fast!

Context: Community refers to a sentence of community service. Bounce 85 drunken brawlers into a police boat, with very fast action.

Config: {"character": "SpankyVarietyGame", "continues": "SpankyVarietyContinues", "level": "SpankyVarietyLevelOne", "difficulty": "SpankyVarietyLevelOneDiff", "script": "KungFuCSScriptThree"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_KUNGFU", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_CLOSING", "CombatRule": "COMBAT_RULE COMBAT_RULE_CLOSING_SCENE", "OpponentOne": "Characters PLAYER_NULL", "OpponentTwo": "Characters PLAYER_NULL", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "SpankyVarietyLevelOneDiff", "AttackWaveIndex": "0", "SuppressBossAlert": "false", "ScriptName": "KungFuCSScriptThree"}

Difficulty: {"CharacterLives": "5", "CharacterScoreTarget": "5", "OpponentNumbers": "1", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_HARD", "OpponentLives": "5"}

French title: Querelle locale\n(DIFFICILE)
German title: Gruppenkeilerei\n(SCHWER)

### miniseries:SPANKY_2

TITLE [global_en:IDS_VARIETY_SPANKY_TITLE_2]: Mystic Captain\n(HARD)

DESC [global_en:IDS_VARIETY_SPANKY_DESC_2]: Rid The World Of Villains

LOCK [global_en:LOCK_VARIETY_SPANKY_2]: Complete Ninja Challenge To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_SPANKY_2]: You and your sister have been called to\nget rid of the super villain Captain Won Ton!\nBeware, as he is all-powerful and his every\nknock-out move will knock you off big-time!!\n\nCollaborate with your sister to\ndefeat the Captain 20 times!\nYou have 3 minutes!

Context: The instruction explicitly names super villain Captain Won Ton. The player and her sister fight him together. Config has a PLAYER_SPANKY teammate and PLAYER_CAPTAIN opponent.

Config: {"character": "SpankyVarietyGame", "continues": "SpankyVarietyContinues", "level": "SpankyVarietyLevelTwo", "difficulty": "SpankyVarietyLevelTwoDiff", "script": "MysticScriptThree"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_DOJO", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_DELETED", "CombatRule": "COMBAT_RULE COMBAT_RULE_SCORE", "OpponentOne": "Characters PLAYER_SPANKY", "OpponentTwo": "Characters PLAYER_CAPTAIN", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_ONE", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "SpankyVarietyLevelTwoDiff", "AttackWaveIndex": "0", "SuppressBossAlert": "false", "ScriptName": "MysticScriptThree"}

Difficulty: {"CharacterLives": "20", "CharacterScoreTarget": "20", "OpponentNumbers": "2", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_HARD", "OpponentLives": "20"}

French title: Captain mystique\n(DIFFICILE)
German title: <0.9>Geheimnisvoller\nCaptain\n(SCHWER)

### miniseries:SPANKY_3

TITLE [global_en:IDS_VARIETY_SPANKY_TITLE_3]: Shouting Lesson\n(HARD)

DESC [global_en:IDS_VARIETY_SPANKY_DESC_3]: No One Talks To You Like That

LOCK [global_en:LOCK_VARIETY_SPANKY_3]: Complete Ninja Challenge To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_SPANKY_3]: While on a cruise to the bahamas you are\npestered by two ugly burly men and get into\na shouting match!\nTime to taunt them into submission!\n\nTaunt 20 times to teach Captain and Chop\na lesson in manners!

Context: The instruction names Captain and Chop as the two men on a cruise. Win by taunting 20 times rather than by interpreting shouting as a training lesson.

Config: {"character": "SpankyVarietyGame", "continues": "SpankyVarietyContinues", "level": "SpankyVarietyLevelThree", "difficulty": "SpankyVarietyLevelThreeDiff", "script": "TitanicMFScriptThree"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_TITANIC", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_MAIN", "CombatRule": "COMBAT_RULE COMBAT_RULE_POINTS", "OpponentOne": "Characters PLAYER_CAPTAIN", "OpponentTwo": "Characters PLAYER_CHOP", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "SpankyVarietyLevelThreeDiff", "AttackWaveIndex": "0", "SuppressBossAlert": "false", "ScriptName": "TitanicMFScriptThree"}

Difficulty: {"CharacterLives": "1", "CharacterScoreTarget": "20", "OpponentNumbers": "2", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_EASY", "OpponentLives": "100"}

French title: Leçon de cri\n(DIFFICILE)
German title: <0.9>Nachhilfe im\nBrüllen\n(SCHWER)

### miniseries:LUCY_1

TITLE [global_en:IDS_VARIETY_LUCY_TITLE_1]: Forest Cannons\n(MEDIUM)

DESC [global_en:IDS_VARIETY_LUCY_DESC_1]: Ninja Dodging

LOCK [global_en:LOCK_VARIETY_LUCY_1]: Get 5 Stars On Night Of The Living Fog To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_LUCY_1]: After beating Ninja in a game of hopscotch,\nNinja gets all sulky and challenges\nyou to a game he has just made up!\nHe calls it: DODGE THE CANNON NINJAS AND\nDEFEAT ME TO WIN!\n\nDodge the Cannon Ninjas!\nDefeat Ninja to win!\nYou have 3 lives!

Context: Ninja challenges Lucy after losing hopscotch. His game is DODGE THE CANNON NINJAS AND DEFEAT ME TO WIN. Cannons are the challenge mechanism, not a character name. The wave file names nin as the boss.

Config: {"character": "LucyVarietyGame", "continues": "LucyVarietyContinues", "level": "LucyVarietyLevelOne", "difficulty": "LucyVarietyLevelOneDiff", "script": "ForestMFScriptTwo"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_FOREST", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_MAIN", "CombatRule": "COMBAT_RULE COMBAT_RULE_NINJA_QUOTA", "OpponentOne": "Characters PLAYER_NULL", "OpponentTwo": "Characters PLAYER_NULL", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_ONE", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "LucyVarietyLevelOneDiff", "AttackWaveIndex": "3", "SuppressBossAlert": "false", "ScriptName": "ForestMFScriptTwo"}

Difficulty: {"CharacterLives": "3", "CharacterScoreTarget": "5", "OpponentNumbers": "0", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_MEDIUM", "OpponentLives": "1"}

French title: Canons forestiers\n(MOYEN)
German title: Waldkanonen\n(MITTEL)

### miniseries:LUCY_2

TITLE [global_en:IDS_VARIETY_LUCY_TITLE_2]: Dojo Monkeys\n(MEDIUM)

DESC [global_en:IDS_VARIETY_LUCY_DESC_2]: Kiss Of Death

LOCK [global_en:LOCK_VARIETY_LUCY_2]: Get 5 Stars On Seal Of Destiny To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_LUCY_2]: Uh oh! Ebola-carrying monkeys have broken free!\nIf they kiss you, you will instantly die!\nUnfortunately, Candi thinks the monkeys\nare cute and will not hurt them!\n\nYou and Candi are on the same team\nand have 10 Lives!\nThe monkey team has 10 lives!\nDo not let them kiss you and protect Candi!

Context: The story explicitly describes plural deadly-kissing monkeys; Candi is the teammate who will not hurt them. Config uses two PLAYER_CHIKI enemies and a PLAYER_SPANKY teammate. Their actor/template origin does not make the plural noun a personal name.

Config: {"character": "LucyVarietyGame", "continues": "LucyVarietyContinues", "level": "LucyVarietyLevelTwo", "difficulty": "LucyVarietyLevelTwoDiff", "script": "BigEndDSScriptTwo"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_WAREHOUSE", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_MAIN", "CombatRule": "COMBAT_RULE COMBAT_RULE_TAKES", "OpponentOne": "Characters PLAYER_SPANKY", "OpponentTwo": "Characters PLAYER_CHIKI", "OpponentThree": "Characters PLAYER_CHIKI", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_ONE", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "LucyVarietyLevelTwoDiff", "AttackWaveIndex": "0", "SuppressBossAlert": "false", "ScriptName": "BigEndDSScriptTwo"}

Difficulty: {"CharacterLives": "5", "CharacterScoreTarget": "10", "OpponentNumbers": "3", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_EASY", "OpponentLives": "10"}

French title: Singes du dojo\n(MOYEN)
German title: Dojo-Affen\n(MITTEL)

### miniseries:LUCY_3

TITLE [global_en:IDS_VARIETY_LUCY_TITLE_3]: Ghostly Cage\n(MEDIUM)

DESC [global_en:IDS_VARIETY_LUCY_DESC_3]: Smoking Spirits Are Bad For Your Health

LOCK [global_en:LOCK_VARIETY_LUCY_3]: Get 5 Stars On Close Encounter Of The Worst Kind To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_LUCY_3]: While secretly practicing cage-dancing,\na wizard gate-crashes the fun and summons\ntwo INVINCIBLE smoke spirits!!\n\nDefeat the wizard but avoid the smoke spirits!\nYou and the wizard have 1 life each!\nUse Spin Attack \s to keep the spirits at bay!\n

Context: Defeat a wizard while avoiding two invincible smoke spirits. Config uses two PLAYER_XUITAN and PLAYER_LAM; the prose does not identify those characters by their ordinary actor names.

Config: {"character": "LucyVarietyGame", "continues": "LucyVarietyContinues", "level": "LucyVarietyLevelThree", "difficulty": "LucyVarietyLevelThreeDiff", "script": "BigEndDSScriptThree"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_WAREHOUSE", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_DELETED", "CombatRule": "COMBAT_RULE COMBAT_RULE_TAKES", "OpponentOne": "Characters PLAYER_XUITAN", "OpponentTwo": "Characters PLAYER_XUITAN", "OpponentThree": "Characters PLAYER_LAM", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "LucyVarietyLevelThreeDiff", "AttackWaveIndex": "3", "SuppressBossAlert": "false", "ScriptName": "BigEndDSScriptThree"}

Difficulty: {"CharacterLives": "1", "CharacterScoreTarget": "1", "OpponentNumbers": "3", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_MEDIUM", "OpponentLives": "1"}

French title: Cage fantomatique\n(MOYEN)
German title: <0.9>Gespenstischer\nKäfig\n(MITTEL)

### miniseries:CHIKI_1

TITLE [global_en:IDS_VARIETY_CHIKI_TITLE_1]: Ancient Gold\n(EASY)

DESC [global_en:IDS_VARIETY_CHIKI_DESC_1]: Earn Some Easy Money

LOCK [global_en:LOCK_VARIETY_CHIKI_1]: Get 5 Stars On Fry Hard To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_CHIKI_1]: Posing as a human archaeologist you infiltrate\nA newly discovered ancient tomb!\nSteal all the gold before you get found out!\nAfter all, you have not held down a real\njob for several thousand years!\n\nSteal all gold in less than 30 seconds!\nYou can use the Directional Pad if you prefer!

Context: The player poses as a human archaeologist and steals tomb gold before being found out. Description easy money is intentionally indirect.

Config: {"character": "ChikiVarietyGame", "continues": "ChikiVarietyContinues", "level": "ChikiVarietyLevelOne", "difficulty": "ChikiVarietyLevelOneDiff", "script": "AdventureCSScriptOne"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_ADVENTURE", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_CLOSING", "CombatRule": "COMBAT_RULE COMBAT_RULE_CLOSING_SCENE", "OpponentOne": "Characters PLAYER_NULL", "OpponentTwo": "Characters PLAYER_NULL", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "ChikiVarietyLevelOneDiff", "AttackWaveIndex": "0", "SuppressBossAlert": "false", "ScriptName": "AdventureCSScriptOne"}

Difficulty: {"CharacterLives": "5", "CharacterScoreTarget": "5", "OpponentNumbers": "0", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_EASY", "OpponentLives": "0"}

French title: Or ancien\n(FACILE)
German title: Antikes Gold\n(EINFACH)

### miniseries:CHIKI_2

TITLE [global_en:IDS_VARIETY_CHIKI_TITLE_2]: Football Survival\n(EASY)

DESC [global_en:IDS_VARIETY_CHIKI_DESC_2]: Take On The Team

LOCK [global_en:LOCK_VARIETY_CHIKI_2]: Get 5 Stars On The Good, The Bad And The Ugly Princess To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_CHIKI_2]: A gang of football fans arrive demanding beer!\nYou have a disagreement about what you are\nlooking at and all hell breaks loose!\n\nYou have two minutes to defeat the\nhooligans and score 5 Stars\nWatch out! These thugs all attack at once!\nUse SPIN ATTACK \s to divide and conquer!

Context: The instruction identifies a gang of football fans demanding beer, then calls them hooligans and thugs. This is a fight with football supporters, not a football match or a survival ball game. All attack together.

Config: {"character": "ChikiVarietyGame", "continues": "ChikiVarietyContinues", "level": "ChikiVarietyLevelTwo", "difficulty": "ChikiVarietyLevelTwoDiff", "script": "DojoDSScriptOne"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_WAREHOUSE", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_MAIN", "CombatRule": "COMBAT_RULE COMBAT_RULE_NINJA_QUOTA", "OpponentOne": "Characters PLAYER_NULL", "OpponentTwo": "Characters PLAYER_NULL", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "ChikiVarietyLevelTwoDiff", "AttackWaveIndex": "1", "SuppressBossAlert": "false", "ScriptName": "DojoDSScriptOne"}

Difficulty: {"CharacterLives": "5", "CharacterScoreTarget": "5", "OpponentNumbers": "0", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_MEDIUM", "OpponentLives": "1"}

French title: <0.9>Survie\nfootballistique\n(FACILE)
German title: <0.9>Lebensgefährlicher\nFußball\n(EINFACH)

### miniseries:CHIKI_3

TITLE [global_en:IDS_VARIETY_CHIKI_TITLE_3]: Poison Lair\n(EASY)

DESC [global_en:IDS_VARIETY_CHIKI_DESC_3]: Poisonous Air Doesn't Keep Monkey Down

LOCK [global_en:LOCK_VARIETY_CHIKI_3]: Get 5 Stars On Four Poles And A Princess To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_CHIKI_3]: A terrible wizard has been sending ghosts\nto scare your friends!\nYou travel to his poisonous otherworldly\nlair to teach him a lesson!\n\nDefeat 5 ghosts and the wizard will materialize!\nDefeat the wizard to win!\nYour energy drains fast in the poison air!\nCollect Life Up awards to increase your energy!

Context: Ghosts and their wizard occupy a poisonous lair. The paired description's Monkey refers to the player context; it is not evidence that every occurrence of monkey in other episodes names the same actor.

Config: {"character": "ChikiVarietyGame", "continues": "ChikiVarietyContinues", "level": "ChikiVarietyLevelThree", "difficulty": "ChikiVarietyLevelThreeDiff", "script": "AdventureMFScriptTwo"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_ADVENTURE", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_MAIN", "CombatRule": "COMBAT_RULE COMBAT_RULE_NINJA_QUOTA", "OpponentOne": "Characters PLAYER_NULL", "OpponentTwo": "Characters PLAYER_NULL", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "ChikiVarietyLevelThreeDiff", "AttackWaveIndex": "1", "SuppressBossAlert": "false", "ScriptName": "AdventureMFScriptTwo"}

Difficulty: {"CharacterLives": "1", "CharacterScoreTarget": "5", "OpponentNumbers": "0", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_HARD", "OpponentLives": "1"}

French title: Antre toxique\n(FACILE)
German title: <0.9>Giftiger\nUnterschlupf\n(EINFACH)

### miniseries:CAPTAIN_1

TITLE [global_en:IDS_VARIETY_CAPTAIN_TITLE_1]: Mystic Candis\n(HARD)

DESC [global_en:IDS_VARIETY_CAPTAIN_DESC_1]: Disturbance Of Your Peace

LOCK [global_en:LOCK_VARIETY_CAPTAIN_1]: Complete Ninja Challenge To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_CAPTAIN_1]: You are a super hero minding your own business\non your mountain lair when a pair of nasty\ngirls attack!\nLuckily you are all powerful!\n\nYou can block them, but they cannot block you!\nEvery KO will knock the girls off the platform!\nYou have 5 lives, and they have 20!

Context: The instruction describes a pair of girls attacking Captain's mountain lair; config uses two PLAYER_SPANKY opponents. English Candis is plural actor wording; French/German singular Candi do not erase the English plural pair.

Config: {"character": "CaptainVarietyGame", "continues": "CaptainVarietyContinues", "level": "CaptainVarietyLevelOne", "difficulty": "CaptainVarietyLevelOneDiff", "script": "MysticScriptFour"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_DOJO", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_DELETED", "CombatRule": "COMBAT_RULE COMBAT_RULE_TAKES", "OpponentOne": "Characters PLAYER_SPANKY", "OpponentTwo": "Characters PLAYER_SPANKY", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "CaptainVarietyLevelOneDiff", "AttackWaveIndex": "0", "SuppressBossAlert": "false", "ScriptName": "MysticScriptFour"}

Difficulty: {"CharacterLives": "5", "CharacterScoreTarget": "20", "OpponentNumbers": "2", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_HARD", "OpponentLives": "20"}

French title: Candi mystique\n(DIFFICILE)
German title: <0.9>Geheimnisvolle\nCandi\n(SCHWER)

### miniseries:CAPTAIN_2

TITLE [global_en:IDS_VARIETY_CAPTAIN_TITLE_2]: Shotgun Hare\n(HARD)

DESC [global_en:IDS_VARIETY_CAPTAIN_DESC_2]: A Terrible Misunderstanding ...With Guns

LOCK [global_en:LOCK_VARIETY_CAPTAIN_2]: Complete Ninja Challenge To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_CAPTAIN_2]: While hunting for rabbits in the jungle\nyou come across two ladies!\nWhen you tell them you are looking for two\ncute bunnies to take home and play with\nthey pull out their shotguns and attack!\nDodge their shotgun blasts!\nYou have 5 lives, and they have 10!

Context: Captain is hunting rabbits and tells two ladies he wants two cute bunnies to take home and play with; they attack with shotguns. Config uses two PLAYER_LUCY opponents. Hare is not a new named actor, and reducing this to actual shotgun-carrying rabbits would lose the misunderstanding. The precise intended English idiom/pun remains an adaptation decision.

Config: {"character": "CaptainVarietyGame", "continues": "CaptainVarietyContinues", "level": "CaptainVarietyLevelTwo", "difficulty": "CaptainVarietyLevelTwoDiff", "script": "DinoDSScriptOne"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_DINOSAUR", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_DELETED", "CombatRule": "COMBAT_RULE COMBAT_RULE_TAKES", "OpponentOne": "Characters PLAYER_LUCY", "OpponentTwo": "Characters PLAYER_LUCY", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "CaptainVarietyLevelTwoDiff", "AttackWaveIndex": "0", "SuppressBossAlert": "false", "ScriptName": "DinoDSScriptOne"}

Difficulty: {"CharacterLives": "5", "CharacterScoreTarget": "10", "OpponentNumbers": "2", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_HARD", "OpponentLives": "10"}

French title: Chasse au lièvre\n(DIFFICILE)
German title: <0.9>Schrotgewehrhäschen\n(SCHWER)

### miniseries:CAPTAIN_3

TITLE [global_en:IDS_VARIETY_CAPTAIN_TITLE_3]: Ghost Town\n(HARD)

DESC [global_en:IDS_VARIETY_CAPTAIN_DESC_3]: Not Even Ghosts Are Safe From Your Bottom

LOCK [global_en:LOCK_VARIETY_CAPTAIN_3]: Complete Ninja Challenge To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_CAPTAIN_3]: A town is being haunted by 5 evil ghosts!\nCaptain Won Ton to the rescue!!!\n\nDestroy 5 ghosts by squashing\nthem with your Super Attack!\nNo other attack will damage them!

Context: Captain Won Ton rescues a town from five ghosts. Only his Super Attack squash damages them, explaining the description's reference to his bottom.

Config: {"character": "CaptainVarietyGame", "continues": "CaptainVarietyContinues", "level": "CaptainVarietyLevelThree", "difficulty": "CaptainVarietyLevelThreeDiff", "script": "KungFuMFScriptTwo"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_KUNGFU", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_MAIN", "CombatRule": "COMBAT_RULE COMBAT_RULE_NINJA_QUOTA", "OpponentOne": "Characters PLAYER_NULL", "OpponentTwo": "Characters PLAYER_NULL", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "CaptainVarietyLevelThreeDiff", "AttackWaveIndex": "1", "SuppressBossAlert": "true", "ScriptName": "KungFuMFScriptTwo"}

Difficulty: {"CharacterLives": "5", "CharacterScoreTarget": "5", "OpponentNumbers": "0", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_HARD", "OpponentLives": "5"}

French title: Ville hantée\n(DIFFICILE)
German title: Geisterstadt\n(SCHWER)

### miniseries:XUI_1

TITLE [global_en:IDS_VARIETY_XUI_TITLE_1]: Hungry Fever\n(MEDIUM)

DESC [global_en:IDS_VARIETY_XUI_DESC_1]: Do Some Fishing From Your Sickbed

LOCK [global_en:LOCK_VARIETY_XUITAN_1]: Get 5 Stars On Enter The Dino To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_XUITAN_1]: While on holiday in the jungle you manage\nto catch yellow fever which makes you hungry!\nMore food! Time to catch a huge fish!\nThe fish you spot is a fast one!\n\nHit the giant fish 10 times using turtles!\nThere are very few turtles left in the river,\nso make each one count!\nWatch out for the strange effects of yellow fever!

Context: Yellow fever makes the player hungry during a jungle holiday. Hit the giant fish ten times with scarce turtles. Preserve the source story without presenting it as a real medical claim.

Config: {"character": "XuiVarietyGame", "continues": "XuiVarietyContinues", "level": "XuiVarietyLevelOne", "difficulty": "XuiVarietyLevelOneDiff", "script": "DinoCSScriptOne"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_DINOSAUR", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_CLOSING", "CombatRule": "COMBAT_RULE COMBAT_RULE_TAKES", "OpponentOne": "Characters PLAYER_LAM", "OpponentTwo": "Characters PLAYER_NULL", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "XuiVarietyLevelOneDiff", "AttackWaveIndex": "0", "SuppressBossAlert": "false", "ScriptName": "DinoCSScriptOne"}

Difficulty: {"CharacterLives": "10", "CharacterScoreTarget": "5", "OpponentNumbers": "0", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_EASY", "OpponentLives": "5"}

French title: Fièvre affamante\n(MOYEN)
German title: Hungriges Fieber\n(MITTEL)

### miniseries:XUI_2

TITLE [global_en:IDS_VARIETY_XUI_TITLE_2]: Jumping Monkey\n(MEDIUM)

DESC [global_en:IDS_VARIETY_XUI_DESC_2]: Making A Point For High-Jumping Girls Everywhere

LOCK [global_en:LOCK_VARIETY_XUITAN_2]: Get 5 Stars On Tomb Robber To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_XUITAN_2]: You overhear a naughty Monkey bragging\nthat he can jump higher than any girl.\nYou challenge him at high-noon for a\njumping contest to teach him a lesson!\n\nJump over the spinning pole using \j.\nHit pole using \s. You have 5 lives each!

Context: A naughty Monkey boasts he can jump higher than any girl. The config selects one PLAYER_CHIKI opponent; a spinning-pole jumping contest follows. The opponent identity is supported, but Monkey remains the source epithet/noun. Do not automatically replace the title word with a proper name.

Config: {"character": "XuiVarietyGame", "continues": "XuiVarietyContinues", "level": "XuiVarietyLevelTwo", "difficulty": "XuiVarietyLevelTwoDiff", "script": "KungFuDSScriptTwo"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_KUNGFU", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_DELETED", "CombatRule": "COMBAT_RULE COMBAT_RULE_TAKES", "OpponentOne": "Characters PLAYER_CHIKI", "OpponentTwo": "Characters PLAYER_NULL", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "XuiVarietyLevelTwoDiff", "AttackWaveIndex": "0", "SuppressBossAlert": "false", "ScriptName": "KungFuDSScriptTwo"}

Difficulty: {"CharacterLives": "5", "CharacterScoreTarget": "5", "OpponentNumbers": "1", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_MEDIUM", "OpponentLives": "5"}

French title: Singe sauteur\n(MOYEN)
German title: Springender Affe\n(MITTEL)

### miniseries:XUI_3

TITLE [global_en:IDS_VARIETY_XUI_TITLE_3]: Invisible Ninjas\n(MEDIUM)

DESC [global_en:IDS_VARIETY_XUI_DESC_3]: What You Can't See Can Hurt You

LOCK [global_en:LOCK_VARIETY_XUITAN_3]: Get 5 Stars On Climbing Fish, Falling Turtle To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_XUITAN_3]: A new breed of Ninja is threatening the forest!\nThese Ninjas have mastered invisibility!\nTo put a stop to this threat you must spot\nand destroy them before they get too powerful!\n\nSpot and defeat as many Invisible\nNinjas as you can!\nDefeat the Invisible Ninja boss who\nlives in Ninja Fortress!\n

Context: Invisible ninjas and their Invisible Ninja boss threaten the forest. English description says what cannot be seen CAN hurt; German incorrectly supplies the opposite negation. Do not let the supporting translation reverse the target English meaning.

Config: {"character": "XuiVarietyGame", "continues": "XuiVarietyContinues", "level": "XuiVarietyLevelThree", "difficulty": "XuiVarietyLevelThreeDiff", "script": "ForestMFScriptThree"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_FOREST", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_MAIN", "CombatRule": "COMBAT_RULE COMBAT_RULE_NINJA_QUOTA", "OpponentOne": "Characters PLAYER_NULL", "OpponentTwo": "Characters PLAYER_NULL", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "XuiVarietyLevelThreeDiff", "AttackWaveIndex": "2", "SuppressBossAlert": "false", "ScriptName": "ForestMFScriptThree"}

Difficulty: {"CharacterLives": "5", "CharacterScoreTarget": "5", "OpponentNumbers": "0", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_EASY", "OpponentLives": "0"}

French title: Ninjas invisibles\n(MOYEN)
German title: Unsichtbare Ninja\n(MITTEL)

### miniseries:SHAO_1

TITLE [global_en:IDS_VARIETY_SHAO_TITLE_1]: Pole Vault\n(HARD)

DESC [global_en:IDS_VARIETY_SHAO_DESC_1]: Aiming For A Local Record

LOCK [global_en:LOCK_VARIETY_WU_1]: Complete All Other Miniseries To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_WU_1]: You are gunning for the pole-standing world \nrecord so you will appear in the local paper!\nThere are 3 other contestants you must beat!\nThe judges have just gone to lunch, so knock the\nother 3 contestants off their poles\nbefore the judges return!\n\nJump across the poles to beat up your rivals!\nYou have 5 lives, and they have 2 each!

Context: The story is a pole-standing record attempt with three rivals; beat them off their poles while judges are at lunch. The title Pole Vault is a playful label, not proof of conventional athletics.

Config: {"character": "WuVarietyGame", "continues": "WuVarietyContinues", "level": "WuVarietyLevelOne", "difficulty": "WuVarietyLevelOneDiff", "script": "ForestDSScriptThree"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_FOREST", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_DELETED", "CombatRule": "COMBAT_RULE COMBAT_RULE_TAKES", "OpponentOne": "Characters PLAYER_NINJA", "OpponentTwo": "Characters PLAYER_LAM", "OpponentThree": "Characters PLAYER_CHIKI", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_THREE", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_FOUR", "DifficultySettings": "WuVarietyLevelOneDiff", "AttackWaveIndex": "0", "SuppressBossAlert": "false", "ScriptName": "ForestDSScriptThree"}

Difficulty: {"CharacterLives": "5", "CharacterScoreTarget": "6", "OpponentNumbers": "3", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_MEDIUM", "OpponentLives": "2"}

French title: Saut à la perche\n(DIFFICILE)
German title: Stabsprung\n(SCHWER)

### miniseries:SHAO_2

TITLE [global_en:IDS_VARIETY_SHAO_TITLE_2]: Ninja Bunnies\n(HARD )

DESC [global_en:IDS_VARIETY_SHAO_DESC_2]: The Best Party Ever

LOCK [global_en:LOCK_VARIETY_WU_2]: Complete All Other Miniseries To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_WU_2]: Shao learned to fight in 1950 when he was invited to\na party in a Playboy penthouse only to find\nthat there was no penthouse or bunny girls,\nonly hordes of Bunny Ninjas!\n\nYou and Captain have 3 minutes\nto destroy all Bunny Ninjas!\nNo taunting allowed as Bunny Ninjas\nare impervious to humiliation!

Context: The instruction recounts Shao's 1950 Playboy-penthouse party that actually had Bunny Ninjas. Captain is a teammate. Preserve HARD-space-close-parenthesis in the original identity; do not normalize it.

Config: {"character": "WuVarietyGame", "continues": "WuVarietyContinues", "level": "WuVarietyLevelTwo", "difficulty": "WuVarietyLevelTwoDiff", "script": "WarehouseScriptNewThree"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_DOJO", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_DELETED", "CombatRule": "COMBAT_RULE COMBAT_RULE_NINJA_QUOTA", "OpponentOne": "Characters PLAYER_CAPTAIN", "OpponentTwo": "Characters PLAYER_XUITAN", "OpponentThree": "Characters PLAYER_LUCY", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_ONE", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "WuVarietyLevelTwoDiff", "AttackWaveIndex": "2", "SuppressBossAlert": "false", "ScriptName": "WarehouseScriptNewThree"}

Difficulty: {"CharacterLives": "1000", "CharacterScoreTarget": "5", "OpponentNumbers": "1", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_HARD", "OpponentLives": "1000"}

French title: Lapins ninjas\n(DIFFICILE)
German title: Bunny-Ninjas\n(SCHWER)

### miniseries:SHAO_3

TITLE [global_en:IDS_VARIETY_SHAO_TITLE_3]: Nightmare Monkeys\n(HARD)

DESC [global_en:IDS_VARIETY_SHAO_DESC_3]: The Worst Nightmare Ever

LOCK [global_en:LOCK_VARIETY_WU_3]: Complete All Other Miniseries To Unlock

INSTRUCT [global_en:IDS_INSTRUCT_VAR_WU_3]: What is Shao Ting's worst nightmare?\nIt's the Clown Monkeys!!! In his mind, he sees\nhimself fighting evil Clown Monkeys in a dark\njungle filled with Ninja spectres!\n\nDefeat 5 Clown Monkeys to retain your sanity!\nYou have 9 lives but the ghosts\nare out to take them away from you!

Context: Shao Ting's nightmare explicitly consists of evil Clown Monkeys in a dark jungle with Ninja spectres. The selected wave file repeatedly specifies chi2, documented in that file as an alternate outfit. The plural nightmare creatures should not be flattened into the ordinary actor name.

Config: {"character": "WuVarietyGame", "continues": "WuVarietyContinues", "level": "WuVarietyLevelThree", "difficulty": "WuVarietyLevelThreeDiff", "script": "DinoMFScriptTwo"}

Fields: {"MovieSet": "MOVIE_SET MOVIE_SET_DINOSAUR", "MovieScene": "MOVIE_SCENE MOVIE_SCENE_MAIN", "CombatRule": "COMBAT_RULE COMBAT_RULE_NINJA_QUOTA", "OpponentOne": "Characters PLAYER_CHIKI", "OpponentTwo": "Characters PLAYER_NINJA", "OpponentThree": "Characters PLAYER_NULL", "OpponentOneTeam": "PLAYER_TEAM PLAYER_TEAM_ONE", "OpponentTwoTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "OpponentThreeTeam": "PLAYER_TEAM PLAYER_TEAM_TWO", "DifficultySettings": "WuVarietyLevelThreeDiff", "AttackWaveIndex": "1", "SuppressBossAlert": "true", "ScriptName": "DinoMFScriptTwo"}

Difficulty: {"CharacterLives": "9", "CharacterScoreTarget": "5", "OpponentNumbers": "0", "OpponentAIDifficulty": "PLAYER_DIFFICULTY PLAYER_DIFFICULTY_HARD", "OpponentLives": "5"}

French title: <0.9>Singes\ncauchemardesques\n(DIFFICILE)
German title: Alptraum-Affen\n(SCHWER)

## Ambiguities and source conflicts

- mystic_chop: Target instruction and PLAYER_CHOP opponent establish actor relevance. German Karateschlag supports a strike reading instead. Preserve potential wordplay rather than declaring actor-only or noun-only intent proved.
- monkey_names: Jumping Monkey identifies one PLAYER_CHIKI opponent but uses an epithet. Dojo Monkeys and Nightmare Monkeys explicitly narrate plural creatures, including Clown Monkeys. Shared actor templates do not authorize global personal-name substitution.
- mystic_candis: English plural Candis, two configured PLAYER_SPANKY opponents, and pair-of-girls instruction align. French/German singular Candi differ. Exact adaptation awaits author/reviewer judgment.
- shotgun_hare: Two women with shotguns arise from a rabbit/bunny double meaning. The precise title pun/adaptation is unresolved; not a literal new hare actor.
- supporting_language_conflict: German XUI_DESC_3 says what cannot be seen cannot hurt, opposing target English can hurt. French CHIKI_DESC_2 says lead the team, whereas target says take on the team and full instructions describe fighting hooligans. Supporting translations are not authoritative corrections.
- source_rule_timing: Do not normalize apparent instruction/config differences. NINJA_1 says 90 seconds but MysticScriptTwo sets 95; SPANKY_2 says 3 minutes but MysticScriptThree sets 195; SPANKY_1 says less than 1 minute while KungFuCSScriptThree sets 72. Effective timing and later overrides are not proven here.
- config_naming: Legacy source names such as DOJO versus WAREHOUSE and script comments are not user-facing meaning. Full target instructions take precedence for story interpretation; raw config labels remain unchanged.

## Consumer findings

- List mode owner+0x134==1 calls 0x156820. It copies 15 dwords from 0x35F520 + 60*(3*game_state(+0x30)+episode). The loop enumerates exactly episodes 0..2. Title +8, description +44, lock +48 are preserved from source bytes.
- The shared selected-record title path reads payload+8 at 0x159997 and calls 0x137FD0 with style 14, context 4. The prior identified style14 and slash+n factory evidence is pinned by hash; this is a static route, not layout or runtime verification.
- At 0x140605 the instruction branch uses 3*game_state(+0x30)+game_state(+0x0C), then indexes 0x360050. Every one of the 27 pointers exactly names the instruction grouped here.
- At 0x165EC0 the game setup switches actor indices 0..8 through the exact Lam/Ninja/Chop/Spanky/Lucy/Chiki/Captain/Xui/Wu template names, stores the object at +0x26C, then selects level reference +0x28/+0x2C/+0x30 for episodes 0/1/2.
- The source objects.txt character templates connect LevelOne/Two/Three to explicit level definitions, difficulty definitions, opponent/team values, and ScriptName. Corresponding script blocks are reproduced completely, including comments and disabled commands.
- The XBE contains an objects.txt name reference and a variety.txt loader call. The bounded excerpts do not prove all resource initialization, effective overwrites, success of object lookup, or gameplay execution.

## Limits

- Only local files were read. No UI, emulator, focus, window, input, process inspection, source writing, translation rewriting, font work, ISO modification or product build.
- This artifact preserves English and supporting source text. It contains no drafted Korean prose, wording approvals, semantic adoption, or release eligibility.
- The complete intended authoring unit is TITLE + DESC plus mandatory full INSTRUCT and LOCK context, not isolated name strings. All 27 groups stay intact.
- Actual runtime layout, glyph supply, clipping and title/description geometry remain unverified. Source title length is not a capacity limit.
- Descriptions and locks are linked by exact stored fields; their complete rendering paths are not separately traced in this report.
- Source config fields, scripts and wave files are static evidence. No claim that every raw Opponent slot is active: OpponentNumbers, combat rule, wave spawning and scripts can change actual participation.
- Candidate level/wave links are source-name correlations, not a complete movie-set enum-to-runtime-resource proof. They supplement, rather than replace, target instructions and exact character/level template links.
