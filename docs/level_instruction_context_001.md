# Level instruction context 001

Evidence only. No Korean prose was drafted. No canonical source/translation ledger, old report, README/STATUS, ISO or font was changed. No UI or runtime operation was performed.

## Coverage

{
  "functional_units": 23,
  "instruction_records": 37,
  "ordinary_instructions": 20,
  "ninja_instructions": 17,
  "description_records": 88,
  "title_candidate_records": 46,
  "records_with_full_EN_FR_DE": 325,
  "source_empty_value_records": 4,
  "pointer_empty_cstrings": 154,
  "missing_named_keys": 9,
  "level_blocks": 23,
  "configuration_blocks": 32,
  "wave_files": 30,
  "progression_nodes": 27,
  "canonical_roundtrip_records": 1115,
  "translation_written": false,
  "runtime_operations": false
}

All 37 instruction records form 23 complete level units with source titles, the existing title drafts, ordinary/BAT/CHAMP descriptions, 3-/4-star description variants and exact lock keys. Missing keys are not invented; empty C strings and nulls remain explicit in JSON.

## Important findings

- closing_difficulty_thresholds: The text 3/5-star pairs match every Hard template. Easy/Med contain different pairs. No runtime selection has been inferred.
- warehouse_asset_names: Exact title tables pair WAREHOUSE_MAIN with dojo_deleted_scene and WAREHOUSE_DELETED with warehouse. Do not swap display names to match folders.
- warehouse_gate_distinction: Main instructions require 4 Stars to pass, but LOCK_LEVEL_7_DELETED and MAIN_DESC_4 require 5 Stars to unlock the final scene. The final NC instruction requires 5 Stars to complete Ninja Challenge. These are different gates.
- missing_keys: Missing named keys, empty C strings, null pointers and present canonical records are distinct. No absent record was synthesized.
- forest_protect_attack: Description says protect the princess from invincible Ninja. The instruction uses the princess as a thrown object to knock Ninjas off the platform. Preserve protection objective, thrown princess and knock-off mechanic; do not rewrite as defeating the princess or normally damaging invincible foes.
- adventure_traps: Mouths of Doom and floor buttons are level traps. Co-stars in ordinary instructions become Ninjas in NC. Floor buttons are not controller buttons. Burning pots are projectiles and the NC hint locates them inside the mouths.
- rescue_and_capture_roles: Drowning actors and falling stuntmen are rescue victims; the seal and falling large objects are hazards. Alien experiments are captured and tossed into a crate. The kidnapped princess is rescued from Flying Ninjas. These objectives must not become attack targets.
- physical_words_vs_action_tokens: Literal Directional Pad, Left thumbstick, all buttons and floor buttons are source words. Backslash action tokens denote actions, not fixed physical buttons. Ordinary KUNGFU_DS and FOREST_DS spell action names without tokens; preserve that distinction.
- named_boss_and_mode_rules: Boss names appear in NC text: Xui Tan Sour, Ninja Fu Hiya, Master Sho-Yu, Chop & Styx, Monkey and Lucy Cannon. Ordinary instructions omit these pass clauses. KUNGFU_MF alone explicitly states the two-star penalty for not defeating Xui and five lives plus award extra lives; do not copy that penalty to all units.
- battle_champ_rule_composition: The instruction consumer composes an independently selected combat-rule string with the ordinary level instruction. Those rule texts are included as support. A level instruction is not proof of the active kill/lives/time/team rule.
- title_spelling_discrepancy: Title uses Close Encounter of the Worst Kind; LOCK_GAME_CHAMPIONSHIP uses Close Encounters Of The Worst Kind. The source discrepancy is retained.

## Static consumers

- Ordinary instruction table 0x35FD90 and NC table 0x35FE30 each preserve 40 slots including empty C strings and null sentinel. NC shares the six ordinary closing keys. The two index inputs are combined as 3*first+second.
- At 0x1405F0..0x140603 the NC-family branch selects from 0x35FE30; at 0x1402FD..0x14031E and 0x1403C8..0x1403EF the ordinary-family paths select 0x35FD90. Dispatch mode values are not assigned guessed enum names.
- 0x140280 passes the selected key to factory 0x137FD0 with context 4 and a slot-specific style. Instruction dispatch initializes style fields to numeric 25,25,24,23 when pause flag is false. Dimensions/capacity are not established.
- The 27 source list nodes at 0x35EEC8 are copied in 60-byte steps until 0x35F51C. Four specialized training nodes retain their own exact title/description/lock keys; the remaining 23 nodes match the functional units.
- When the value returned by 0x160BF0 equals 3, list construction uses description table 0x35ED88; when 4 it uses 0x35EE28; otherwise it calls a virtual description method. Source strings explicitly associate these descriptions with unlock advice.
- Description methods 0x1620C0 and 0x163FE0 select ordinary and BAT descriptions using 3*first+second. Championship descriptions form a distinct 13-slot table; only its six named source keys are joined, without forcing a 40-slot layout.
- Combat-rule table 0x35FED0 is selected separately using state(+0x14)+2*state(+0x24) before a level instruction is displayed. Supporting full rule strings preserve score, kills, lives, teams and training distinctions.
- objects.txt template names and XBE exact pointer occurrences are recorded, but this bounded pass does not prove which Easy/Med/Hard/Bat template wins at runtime. Numbered AttackWaves fields likewise remain source references, not inferred mode enums.

## Reproduce

`python workspace/scripts/analyze_level_instruction_context_001.py --verify` re-derives both artifacts and requires byte equality. Default audits without writing. `--write` only creates new files or accepts identical files; it refuses different existing content.

The script checks all 1,115 English records against original UTF-16LE bytes, source pins, XBE pointers, complete source blocks and disassembly coverage. ISO verification is explicitly bounded to size and the guarded objects.txt extent; the previous full-image hash is not represented as freshly computed.

Objects extent: offset 388517888, size 298937, SHA-256 8be292d919b3c98227e216a89ed28146df0a6fcac36a3ed2d2e73a56fda40406.
XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.

## Full logical units

### level-unit:KUNGFU_MAIN

- Source table slot 0; numeric coordinates [0, 0]; asset `kungfu`.
- Existing draft global_en:IDS_KUNGFU_MAIN_TITLE: <0.9>어느\n주정뱅이의\n전설
- Existing draft global_en:TIT_KUNGFU_MAIN_TITLE: 어느 주정뱅이의 전설

**formatted_title · IDS_KUNGFU_MAIN_TITLE**

<0.9>Legend of the\nDrunken\nBastards

**plain_title · TIT_KUNGFU_MAIN_TITLE**

Legend of the Drunken Bastards

**ordinary_instruction · IDS_INSTRUCT_LEVEL_KUNGFU_MF**

Big brawl on the riverfront! Throw everything!\nRun up closing canopies! Punch on junkboats!\nDuke it out on the docks!

**ninja_instruction · IDS_INSTRUCT_NC_KUNGFU_MF**

Big brawl on the riverfront! Throw everything!\nRun up closing canopies! Punch on junkboats!\nDuke it out on the docks!\n\nTO PASS THIS LEVEL:\nDefeat Ninjas to score at least 3 Stars!!\nDefeat the boss Xui Tan Sour!!\nYou will lose 2 Stars if you do not defeat Xui!\n\nHINT: You have 5 lives but collect\ngolden awards for extra lives!

**description · IDS_KUNGFU_MF_DESC**

Big Showdown On The Waterfront!

**description_at_3 · IDS_KUNGFU_MF_DESC_3**

Get 4 Stars Here To Unlock Exciting New Way To Play!

**description_at_4 · IDS_KUNGFU_MF_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

**battle_description · IDS_BAT_KUNGFU_MF_DESC**

Big Showdown On The Waterfront!

**lock · LOCK_LEVEL_1_MAIN**

Finish The Way Of The Basic Combo To Unlock

**unlock success text · LOCK_LEVEL_1_MAIN_S**

Go Play This Main Feature On The Docks!

**championship_description · IDS_CHAMP_KUNGFU_MF_DESC**

Big Showdown on the Waterfront!


Source level configuration: LevelTime=303, TimerTime=33, ActivationTime=5.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=kungfu_waves.txt, AttackWaves1=kungfu_waves1.txt, AttackWaves2=none, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:KUNGFU_CLOSING

- Source table slot 1; numeric coordinates [0, 1]; asset `kungfu_closing_scene`.
- Existing draft global_en:IDS_KUNGFU_CLOSING_TITLE: 소수의 훌륭한\n스턴트맨들
- Existing draft global_en:TIT_KUNGFU_CLOSING_TITLE: 소수의 훌륭한 스턴트맨들

**formatted_title · IDS_KUNGFU_CLOSING_TITLE**

A Few Good\nStuntmen

**plain_title · TIT_KUNGFU_CLOSING_TITLE**

A Few Good Stuntmen

**ordinary_instruction · IDS_INSTRUCT_LEVEL_KUNGFU_CS**

Stuntmen are falling out the window! Save them!\nLarge objects are falling out the window! Avoid them!\n\nBounce 40 stuntmen for 3 Stars!\nBounce 65 stuntmen for 5 Stars!\n\nPress \j to jump quickly from side to side!

**ninja_instruction · IDS_INSTRUCT_LEVEL_KUNGFU_CS**

Stuntmen are falling out the window! Save them!\nLarge objects are falling out the window! Avoid them!\n\nBounce 40 stuntmen for 3 Stars!\nBounce 65 stuntmen for 5 Stars!\n\nPress \j to jump quickly from side to side!

**description · IDS_KUNGFU_CS_DESC**

Rescue The Falling Stuntmen!

**description_at_3 · IDS_KUNGFU_CS_DESC_3**

Get 5 Stars Here To Unlock A Miniseries Game!

**description_at_4 · IDS_KUNGFU_CS_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

- battle_description: no named source record at this pointer/role.
**lock · LOCK_LEVEL_1_CLOSING**

Get 3 Stars On Legend Of The Drunken Bastards To Unlock

**unlock success text · LOCK_LEVEL_1_CLOSING_S**

Go Play This Short Film Of Falling Stuntmen!

- championship_description: no named source record at this pointer/role.

Source level configuration: LevelTime=68, TimerTime=13, ActivationTime=5.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=none, AttackWaves1=none, AttackWaves2=none, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Closing source/template thresholds:
- KungFuCSTemplate_Hard: 3 Stars=40, 5 Stars=65; matches instruction=True.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:KUNGFU_DELETED

- Source table slot 2; numeric coordinates [0, 2]; asset `kungfu_deleted_scene`.
- Existing draft global_en:IDS_KUNGFU_DELETED_TITLE: 물소용돌이
- Existing draft global_en:TIT_KUNGFU_DELETED_TITLE: 물소용돌이

**formatted_title · IDS_KUNGFU_DELETED_TITLE**

Waterwhirl

**plain_title · TIT_KUNGFU_DELETED_TITLE**

Waterwhirl

**ordinary_instruction · IDS_INSTRUCT_LEVEL_KUNGFU_DS**

Leap over the rotating pole!\nPunch the pole to change its direction!\nPress JUMP to leap! Press SPIN ATTACK to punch!

**ninja_instruction · IDS_INSTRUCT_NC_KUNGFU_DS**

Leap over the rotating pole!\nPunch the pole to change its direction!\n\nPress \j to jump!\nPress \s to knock the pole back!\n\nHINT: When surrounded by enemies in main levels\nuse SPIN ATTACK \s to make some space!

**description · IDS_KUNGFU_DS_DESC**

Kung Fu With Rotating Pole!

**description_at_3 · IDS_KUNGFU_DS_DESC_3**

Get 5 Stars Here To Unlock A Miniseries Game!

**description_at_4 · IDS_KUNGFU_DS_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

**battle_description · IDS_BAT_KUNGFU_DS_DESC**

Kung Fu With Rotating Pole!

**lock · LOCK_LEVEL_1_DELETED**

Get 3 Stars On A Few Good Stuntmen To Unlock

**unlock success text · LOCK_LEVEL_1_DELETED_S**

Go Play This Short Film Of Spectacular Whirling!

- championship_description: no named source record at this pointer/role.

Source level configuration: LevelTime=90, TimerTime=13, ActivationTime=5.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=kungfu_deleted_scene_waves.txt, AttackWaves1=none, AttackWaves2=none, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:FOREST_MAIN

- Source table slot 3; numeric coordinates [1, 0]; asset `forest`.
- Existing draft global_en:IDS_FOREST_MAIN_TITLE: <0.9>좋은 것과 나쁜 것,\n그리고\n못생긴 공주
- Existing draft global_en:TIT_FOREST_MAIN_TITLE: 좋은 것과 나쁜 것, 그리고 못생긴 공주

**formatted_title · IDS_FOREST_MAIN_TITLE**

<0.9>The Good, The Bad,\nand the\nUgly Princess

**plain_title · TIT_FOREST_MAIN_TITLE**

The Good, The Bad, and the Ugly Princess

**ordinary_instruction · IDS_INSTRUCT_LEVEL_FOREST_MF**

The princess has been kidnapped by the Flying Ninjas!\nRescue her from the treetop Ninja Fortress!\nFight on collapsing platforms! Avoid Flying Ninjas!

**ninja_instruction · IDS_INSTRUCT_NC_FOREST_MF**

The princess has been kidnapped by the Flying Ninjas!\nRescue her from the treetop Ninja Fortress!\nFight on collapsing platforms! Avoid Flying Ninjas!\n\nTO PASS THIS LEVEL:\nScore at least 3 Stars and defeat Ninja Fu Hiya!\n\nHINT: Get double points by defeating\nenemies with Super Attacks \x, so \nremember to TAUNT\t to power up!

**description · IDS_FOREST_MF_DESC**

Rescue The Princess From Kidnapping Ninja!

**description_at_3 · IDS_FOREST_MF_DESC_3**

Get 4 Stars Here To Unlock Exciting New Way To Play!

**description_at_4 · IDS_FOREST_MF_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

**battle_description · IDS_BAT_FOREST_MF_DESC**

Rescue The Princess From Kidnapping Ninja!

**lock · LOCK_LEVEL_2_MAIN**

Finish The Way Of The Terrible Taunt To Unlock

**unlock success text · LOCK_LEVEL_2_MAIN_S**

Go Play This Main Feature Of Treetop Mayhem!

**championship_description · IDS_CHAMP_FOREST_MF_DESC**

Rescue The Princess From Kidnapping Ninja!


Source level configuration: LevelTime=323, TimerTime=33, ActivationTime=8.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=forest_waves.txt, AttackWaves1=forest_waves1.txt, AttackWaves2=forest_waves2.txt, AttackWaves3=forest_waves3.txt, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:FOREST_CLOSING

- Source table slot 4; numeric coordinates [1, 1]; asset `forest_closing_scene`.
- Existing draft global_en:IDS_FOREST_CLOSING_TITLE: 공주를\n잡아라
- Existing draft global_en:TIT_FOREST_CLOSING_TITLE: 공주를 잡아라

**formatted_title · IDS_FOREST_CLOSING_TITLE**

To Catch\na Princess

**plain_title · TIT_FOREST_CLOSING_TITLE**

To Catch a Princess

**ordinary_instruction · IDS_INSTRUCT_LEVEL_FOREST_CS**

Throw princess to knock Ninjas off the platform!\nPress \g to pick up princess and \g again to throw her!\nTry and catch the princess by pressing \g just before\nshe hits the ground if you can!!\n\nKnock 16 Ninjas off the platform for 3 Stars!\nKnock 25 Ninjas off the platform for 5 Stars!\n\nHINT: Use the same techniques to pick up and\nthrow knocked-down enemies in other levels too!

**ninja_instruction · IDS_INSTRUCT_LEVEL_FOREST_CS**

Throw princess to knock Ninjas off the platform!\nPress \g to pick up princess and \g again to throw her!\nTry and catch the princess by pressing \g just before\nshe hits the ground if you can!!\n\nKnock 16 Ninjas off the platform for 3 Stars!\nKnock 25 Ninjas off the platform for 5 Stars!\n\nHINT: Use the same techniques to pick up and\nthrow knocked-down enemies in other levels too!

**description · IDS_FOREST_CS_DESC**

Protect The Princess From Invincible Ninja!

**description_at_3 · IDS_FOREST_CS_DESC_3**

Get 5 Stars Here To Unlock A Miniseries Game!

**description_at_4 · IDS_FOREST_CS_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

- battle_description: no named source record at this pointer/role.
**lock · LOCK_LEVEL_2_CLOSING**

Get 3 Stars On The Good, The Bad, And The Ugly Princess To Unlock

**unlock success text · LOCK_LEVEL_2_CLOSING_S**

Go Play This Short Film Of Royal Treatment!

- championship_description: no named source record at this pointer/role.

Source level configuration: LevelTime=68, TimerTime=13, ActivationTime=6.15, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=none, AttackWaves1=none, AttackWaves2=none, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Closing source/template thresholds:
- ForestCSTemplate_Med: 3 Stars=9, 5 Stars=33; matches instruction=False.
- ForestCSTemplate_Easy: 3 Stars=7, 5 Stars=14; matches instruction=False.
- ForestCSTemplate_Hard: 3 Stars=16, 5 Stars=25; matches instruction=True.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:FOREST_DELETED

- Source table slot 5; numeric coordinates [1, 2]; asset `forest_deleted_scene`.
- Existing draft global_en:IDS_FOREST_DELETED_TITLE: <0.9>장대 넷과\n공주\n하나
- Existing draft global_en:TIT_FOREST_DELETED_TITLE: 장대 넷과 공주 하나

**formatted_title · IDS_FOREST_DELETED_TITLE**

<0.9>Four Poles\nand a\nPrincess

**plain_title · TIT_FOREST_DELETED_TITLE**

Four Poles and a Princess

**ordinary_instruction · IDS_INSTRUCT_LEVEL_FOREST_DS**

Toss the princess before she tosses you!\nToss her at actors to knock them off their poles!\nWhen thrown at you, catch her or you will fall too!\n\nPress GRAB to catch and toss the princess!

**ninja_instruction · IDS_INSTRUCT_NC_FOREST_DS**

Toss the princess before she tosses you!\nToss her at actors to knock them off their poles!\nWhen thrown at you, catch her or you will fall too!\n\nPress \g to toss the princess!\nPress \g to catch the princess!\n\nHINT: Catch objects and enemies thrown at you\nin other levels with \g just before they hit you!

**description · IDS_FOREST_DS_DESC**

Throw The Hot Potato Princess!

**description_at_3 · IDS_FOREST_DS_DESC_3**

Get 5 Stars Here To Unlock A Miniseries Game!

**description_at_4 · IDS_FOREST_DS_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

**battle_description · IDS_BAT_FOREST_DS_DESC**

Throw The Hot Potato Princess!

**lock · LOCK_LEVEL_2_DELETED**

Get 3 Stars On To Catch A Princess To Unlock

**unlock success text · LOCK_LEVEL_2_DELETED_S**

Go Play This Short Film Of Pole-ar Opposites!

- championship_description: no named source record at this pointer/role.

Source level configuration: LevelTime=90, TimerTime=13, ActivationTime=5.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=forest_deleted_scene_waves.txt, AttackWaves1=forest_deleted_scene_waves1.txt, AttackWaves2=none, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:ADVENTURE_MAIN

- Source table slot 6; numeric coordinates [2, 0]; asset `adventure`.
- Existing draft global_en:IDS_ADVENTURE_MAIN_TITLE: 안개 짙은\n밤의 결투
- Existing draft global_en:TIT_ADVENTURE_MAIN_TITLE: 안개 짙은 밤의 결투

**formatted_title · IDS_ADVENTURE_MAIN_TITLE**

Night of the\nLiving Fog

**plain_title · TIT_ADVENTURE_MAIN_TITLE**

Night of the Living Fog

**ordinary_instruction · IDS_INSTRUCT_LEVEL_ADVENTURE_MF**

Follow the magic lantern through the haunted tomb!\nKeep away from the deadly fog!\nAvoid protruding spikes and invincible vampires!

**ninja_instruction · IDS_INSTRUCT_NC_ADVENTURE_MF**

Follow the magic lantern through the haunted tomb!\nKeep away from the deadly fog!\nAvoid protruding spikes and invincible vampires!\n\nTO PASS THIS LEVEL:\nScore at least 3 Stars and defeat Master Sho-Yu!\n\nHINT: Taunt \t and use Super Attacks \x\nagainst bosses for extra damage!

**description · IDS_ADVENTURE_MF_DESC**

Haunted Kung Fu In Tomb Of Terror!

**description_at_3 · IDS_ADVENTURE_MF_DESC_3**

Get 4 Stars Here To Unlock Exciting New Way To Play!

**description_at_4 · IDS_ADVENTURE_MF_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

**battle_description · IDS_BAT_ADVENTURE_MF_DESC**

Haunted Kung Fu In Tomb Of Terror!

**lock · LOCK_LEVEL_3_MAIN**

Get 3 Stars On Lights! Camera! Attack! To Unlock

**unlock success text · LOCK_LEVEL_3_MAIN_S**

Go Play This Spine-Tingling Main Feature!

**championship_description · IDS_CHAMP_ADVENTURE_MF_DESC**

Haunted Kung Fu In Tomb Of Terror!


Source level configuration: LevelTime=362, TimerTime=33, ActivationTime=6.0, SuddenDeathTime=999999.0.
Wave references (selector semantics unproved): AttackWaves0=adventure_waves.txt, AttackWaves1=adventure_waves1.txt, AttackWaves2=none, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:ADVENTURE_CLOSING

- Source table slot 7; numeric coordinates [2, 1]; asset `adventure_closing_scene`.
- Existing draft global_en:IDS_ADVENTURE_CLOSING_TITLE: 도굴꾼
- Existing draft global_en:TIT_ADVENTURE_CLOSING_TITLE: 도굴꾼

**formatted_title · IDS_ADVENTURE_CLOSING_TITLE**

Tomb Robber

**plain_title · TIT_ADVENTURE_CLOSING_TITLE**

Tomb Robber

**ordinary_instruction · IDS_INSTRUCT_LEVEL_ADVENTURE_CS**

Steal the golden rings from the haunted tomb!\nInvincible vampires will try to stop you! Avoid them!\n\nSteal 75 golden rings for 3 Stars!\nSteal 94 golden rings for 5 Stars!\n\nHINT: You can use the Directional Pad to move!

**ninja_instruction · IDS_INSTRUCT_LEVEL_ADVENTURE_CS**

Steal the golden rings from the haunted tomb!\nInvincible vampires will try to stop you! Avoid them!\n\nSteal 75 golden rings for 3 Stars!\nSteal 94 golden rings for 5 Stars!\n\nHINT: You can use the Directional Pad to move!

**description · IDS_ADVENTURE_CS_DESC**

Thievery Of The Golden Rings!

**description_at_3 · IDS_ADVENTURE_CS_DESC_3**

Get 5 Stars Here To Unlock A Miniseries Game!

**description_at_4 · IDS_ADVENTURE_CS_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

- battle_description: no named source record at this pointer/role.
**lock · LOCK_LEVEL_3_CLOSING**

Get 3 Stars On Night Of The Living Fog To Unlock

**unlock success text · LOCK_LEVEL_3_CLOSING_S**

Go Play This Short Film Of Haunted A-Maze-Ment!

- championship_description: no named source record at this pointer/role.

Source level configuration: LevelTime=68, TimerTime=13, ActivationTime=6.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=none, AttackWaves1=none, AttackWaves2=none, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Closing source/template thresholds:
- AdventureCSTemplate_Med: 3 Stars=60, 5 Stars=94; matches instruction=False.
- AdventureCSTemplate_Easy: 3 Stars=60, 5 Stars=94; matches instruction=False.
- AdventureCSTemplate_Hard: 3 Stars=75, 5 Stars=94; matches instruction=True.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:ADVENTURE_DELETED

- Source table slot 8; numeric coordinates [2, 2]; asset `adventure_deleted_scene`.
- Existing draft global_en:IDS_ADVENTURE_DELETED_TITLE: 죽도록 튀겨라
- Existing draft global_en:TIT_ADVENTURE_DELETED_TITLE: 죽도록 튀겨라

**formatted_title · IDS_ADVENTURE_DELETED_TITLE**

Fry Hard

**plain_title · TIT_ADVENTURE_DELETED_TITLE**

Fry Hard

**ordinary_instruction · IDS_INSTRUCT_LEVEL_ADVENTURE_DS**

Throw your co-stars in the Mouths of Doom!\nStep on floor buttons to trap them inside!\nPick up and throw the burning pots if you dare!

**ninja_instruction · IDS_INSTRUCT_NC_ADVENTURE_DS**

Throw Ninjas in the Mouths of Doom!\nStep on floor buttons to trap them inside!\n\nYou must score 3 Stars or more to pass this level!!\n\nHINT: If you dare, pick up the burning pots\nfrom inside the Mouths of Doom and throw\nat enemies to blow them up!

**description · IDS_ADVENTURE_DS_DESC**

Angry Spirits Of Haunted Tomb Demand Human Sacrifice!

**description_at_3 · IDS_ADVENTURE_DS_DESC_3**

Get 5 Stars Here To Unlock A Miniseries Game!

**description_at_4 · IDS_ADVENTURE_DS_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

**battle_description · IDS_BAT_ADVENTURE_DS_DESC**

Angry Spirits Of Haunted Tomb Demand Human Sacrifice!

**lock · LOCK_LEVEL_3_DELETED**

Get 3 Stars On Tomb Robber To Unlock

**unlock success text · LOCK_LEVEL_3_DELETED_S**

Go Play This Short Film Of Monstrous Hunger!

- championship_description: no named source record at this pointer/role.

Source level configuration: LevelTime=120, TimerTime=13, ActivationTime=6.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=adventure_deleted_scene_waves.txt, AttackWaves1=none, AttackWaves2=none, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:TITANIC_MAIN

- Source table slot 9; numeric coordinates [3, 0]; asset `titanic`.
- Existing draft global_en:IDS_TITANIC_MAIN_TITLE: 타이타닉
- Existing draft global_en:TIT_TITANIC_MAIN_TITLE: 타이타닉

**formatted_title · IDS_TITANIC_MAIN_TITLE**

Gigantic Crack

**plain_title · TIT_TITANIC_MAIN_TITLE**

Gigantic Crack

**ordinary_instruction · IDS_INSTRUCT_LEVEL_TITANIC_MF**

Fight your way up the deck of a sinking ocean liner!\nAvoid sliding objects and stay out of the water!\nThrow objects at enemies! Fight in the last lifeboat!

**ninja_instruction · IDS_INSTRUCT_NC_TITANIC_MF**

Fight your way up the deck of a sinking ocean liner!\nAvoid sliding objects and stay out of the water!\nThrow objects at enemies! Fight in the last lifeboat!\n\nTO PASS THIS LEVEL:\nScore at least 3 Stars and defeat Chop & Styx!\n\nHINT: As bosses get harder, save your\nSuper Attack to help beat them!

**description · IDS_TITANIC_MF_DESC**

Attack Of The Icebergs!

**description_at_3 · IDS_TITANIC_MF_DESC_3**

Get 4 Stars Here To Unlock Exciting New Way To Play!

**description_at_4 · IDS_TITANIC_MF_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

**battle_description · IDS_BAT_TITANIC_MF_DESC**

Attack Of The Icebergs!

**lock · LOCK_LEVEL_4_MAIN**

Finish The Way Of The Advanced Combo To Unlock

**unlock success text · LOCK_LEVEL_4_MAIN_S**

Go Play This Ocean-Going Main Feature!

**championship_description · IDS_CHAMP_TITANIC_MF_DESC**

Attack Of The Icebergs!


Source level configuration: LevelTime=262, TimerTime=33, ActivationTime=9.0, SuddenDeathTime=228.0.
Wave references (selector semantics unproved): AttackWaves0=titanic_waves.txt, AttackWaves1=titanic_waves1.txt, AttackWaves2=none, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:TITANIC_CLOSING

- Source table slot 10; numeric coordinates [3, 1]; asset `titanic_closing_scene`.
- Existing draft global_en:IDS_TITANIC_CLOSING_TITLE: 운명의 물개
- Existing draft global_en:TIT_TITANIC_CLOSING_TITLE: 운명의 물개

**formatted_title · IDS_TITANIC_CLOSING_TITLE**

Seal of Destiny

**plain_title · TIT_TITANIC_CLOSING_TITLE**

Seal of Destiny

**ordinary_instruction · IDS_INSTRUCT_LEVEL_TITANIC_CS**

Save the drowning actors!\nToss them life rings!\nAvoid the mischievous seal!\n\nPress \g to toss life rings to drowning actors!\n\nSave 35 drowning actors for 3 Stars!\nSave 50 drowning actors for 5 Stars!

**ninja_instruction · IDS_INSTRUCT_LEVEL_TITANIC_CS**

Save the drowning actors!\nToss them life rings!\nAvoid the mischievous seal!\n\nPress \g to toss life rings to drowning actors!\n\nSave 35 drowning actors for 3 Stars!\nSave 50 drowning actors for 5 Stars!

**description · IDS_TITANIC_CS_DESC**

Rescue The Drowning Actors!

**description_at_3 · IDS_TITANIC_CS_DESC_3**

Get 5 Stars Here To Unlock A Miniseries Game!

**description_at_4 · IDS_TITANIC_CS_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

- battle_description: no named source record at this pointer/role.
**lock · LOCK_LEVEL_4_CLOSING**

Get 3 Stars On Gigantic Crack To Unlock

**unlock success text · LOCK_LEVEL_4_CLOSING_S**

Go Play This Short Film Of Brave Rescue!

- championship_description: no named source record at this pointer/role.

Source level configuration: LevelTime=68, TimerTime=13, ActivationTime=4.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=none, AttackWaves1=none, AttackWaves2=none, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Closing source/template thresholds:
- TitanicCSTemplate_Med: 3 Stars=30, 5 Stars=40; matches instruction=False.
- TitanicCSTemplate_Easy: 3 Stars=25, 5 Stars=35; matches instruction=False.
- TitanicCSTemplate_Hard: 3 Stars=35, 5 Stars=50; matches instruction=True.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:TITANIC_DELETED

- Source table slot 11; numeric coordinates [3, 2]; asset `titanic_deleted_scene`.
- Existing draft global_en:IDS_TITANIC_DELETED_TITLE: 작은 빙산의\n큰 소동
- Existing draft global_en:TIT_TITANIC_DELETED_TITLE: 작은 빙산의 큰 소동

**formatted_title · IDS_TITANIC_DELETED_TITLE**

Big Trouble on\nLittle Iceberg

**plain_title · TIT_TITANIC_DELETED_TITLE**

Big Trouble on Little Iceberg

**ordinary_instruction · IDS_INSTRUCT_LEVEL_TITANIC_DS**

Bump slippery co-stars off the edge of the iceberg!\nBump with skill or you might slip off the iceberg too!\nPress ATTACK \a to bump with extra power!

**ninja_instruction · IDS_INSTRUCT_NC_TITANIC_DS**

Bump slippery Ninjas off the edge of the iceberg!\nBump with skill or you might slip off the iceberg too!\nPress ATTACK \a to bump with extra power!\n\nYou must score 3 Stars or more to pass this level!\n\nHINT: You can also use \a to dodge\nenemies and stay on the iceberg!

**description · IDS_TITANIC_DS_DESC**

Bouncing Iceberg Action!

**description_at_3 · IDS_TITANIC_DS_DESC_3**

Get 5 Stars Here To Unlock A Miniseries Game!

**description_at_4 · IDS_TITANIC_DS_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

**battle_description · IDS_BAT_TITANIC_DS_DESC**

Bouncing Iceberg Action!

**lock · LOCK_LEVEL_4_DELETED**

Get 3 Stars On Seal Of Destiny To Unlock

**unlock success text · LOCK_LEVEL_4_DELETED_S**

Go Play This Short Film Of Bumping And Sliding!

- championship_description: no named source record at this pointer/role.

Source level configuration: LevelTime=90, TimerTime=13, ActivationTime=4.14, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=titanic_deleted_scene_waves.txt, AttackWaves1=tit_deleted_scene_waves1.txt, AttackWaves2=none, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:DINOSAUR_MAIN

- Source table slot 12; numeric coordinates [4, 0]; asset `dinosaur`.
- Existing draft global_en:IDS_DINOSAUR_MAIN_TITLE: 공룡의 습격
- Existing draft global_en:TIT_DINOSAUR_MAIN_TITLE: 공룡의 습격

**formatted_title · IDS_DINOSAUR_MAIN_TITLE**

Enter the Dino

**plain_title · TIT_DINOSAUR_MAIN_TITLE**

Enter the Dino

**ordinary_instruction · IDS_INSTRUCT_LEVEL_DINO_MF**

Fight on a runaway raft and stay out of the water!\nThe river is dangerous! Piranhas will eat your flesh!\nBeware of the angry Tyrannosaurus Rex guest star!

**ninja_instruction · IDS_INSTRUCT_NC_DINO_MF**

Fight on a runaway raft and stay out of the water!\nThe river is dangerous! Piranhas will eat your flesh!\nBeware of the angry Tyrannosaurus Rex guest star!\n\nTO PASS THIS LEVEL:\nScore at least 3 Stars and defeat Monkey!\n\nHINT: If you fall in the river, jump back\nonto the raft as quick as you can!\n

**description · IDS_DINOSAUR_MF_DESC**

Jurassic Ass Kicking!

**description_at_3 · IDS_DINOSAUR_MF_DESC_3**

Get 4 Stars Here To Unlock Way Cool Film Filters!

**description_at_4 · IDS_DINOSAUR_MF_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

**battle_description · IDS_BAT_DINOSAUR_MF_DESC**

Jurassic Ass Kicking!

**lock · LOCK_LEVEL_5_MAIN**

Get 3 Stars On Behind-The-Scenes Brawl To Unlock

**unlock success text · LOCK_LEVEL_5_MAIN_S**

Go Play This Main Feature Of Dino-Licious Excitement!

**championship_description · IDS_CHAMP_DINOSAUR_MF_DESC**

Jurassic Ass Kicking!


Source level configuration: LevelTime=316, TimerTime=33, ActivationTime=8.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=dinosaur_waves.txt, AttackWaves1=dinosaur_waves1.txt, AttackWaves2=none, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:DINOSAUR_CLOSING

- Source table slot 13; numeric coordinates [4, 1]; asset `dinosaur_closing_scene`.
- Existing draft global_en:IDS_DINOSAUR_CLOSING_TITLE: 기어오르는 물고기,\n떨어지는 거북이
- Existing draft global_en:TIT_DINOSAUR_CLOSING_TITLE: 기어오르는 물고기, 떨어지는 거북이

**formatted_title · IDS_DINOSAUR_CLOSING_TITLE**

Climbing Fish,\nFalling Turtle

**plain_title · TIT_DINOSAUR_CLOSING_TITLE**

Climbing Fish, Falling Turtle

**ordinary_instruction · IDS_INSTRUCT_LEVEL_DINO_CS**

Stop the giant climbing fish from eating you!\nThrow a turtle and hit the fish on the head!\n\nPress \g to pick up a turtle!\nPress \g again to throw the turtle!\nPress \j to jump over attacking turtles!\n\nHit the fish with the turtle 7 times for 3 Stars!\nHit the fish with the turtle 14 times for 5 Stars!

**ninja_instruction · IDS_INSTRUCT_LEVEL_DINO_CS**

Stop the giant climbing fish from eating you!\nThrow a turtle and hit the fish on the head!\n\nPress \g to pick up a turtle!\nPress \g again to throw the turtle!\nPress \j to jump over attacking turtles!\n\nHit the fish with the turtle 7 times for 3 Stars!\nHit the fish with the turtle 14 times for 5 Stars!

**description · IDS_DINOSAUR_CS_DESC**

Trouble On Bridge Over Troubled Waters!

**description_at_3 · IDS_DINOSAUR_CS_DESC_3**

Get 5 Stars Here To Unlock A Miniseries Game!

**description_at_4 · IDS_DINOSAUR_CS_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

- battle_description: no named source record at this pointer/role.
**lock · LOCK_LEVEL_5_CLOSING**

Get 3 Stars On Enter The Dino To Unlock

**unlock success text · LOCK_LEVEL_5_CLOSING_S**

Go Play This Short Film Of Turtle Tossing!

- championship_description: no named source record at this pointer/role.

Source level configuration: LevelTime=68, TimerTime=13, ActivationTime=4.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=none, AttackWaves1=none, AttackWaves2=none, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Closing source/template thresholds:
- DinosaurCSTemplate_Med: 3 Stars=7, 5 Stars=10; matches instruction=False.
- DinosaurCSTemplate_Easy: 3 Stars=6, 5 Stars=9; matches instruction=False.
- DinosaurCSTemplate_Hard: 3 Stars=7, 5 Stars=14; matches instruction=True.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:DINOSAUR_DELETED

- Source table slot 14; numeric coordinates [4, 2]; asset `dinosaur_deleted_scene`.
- Existing draft global_en:IDS_DINOSAUR_DELETED_TITLE: 분노의 물고기
- Existing draft global_en:TIT_DINOSAUR_DELETED_TITLE: 분노의 물고기

**formatted_title · IDS_DINOSAUR_DELETED_TITLE**

Fish of Fury

**plain_title · TIT_DINOSAUR_DELETED_TITLE**

Fish of Fury

**ordinary_instruction · IDS_INSTRUCT_LEVEL_DINO_DS**

Fight on sinking lily pads and stay out of the water!\nThe little flesh-eating fish will nibble you quickly!\nThe big flesh-eating fish will swallow you whole!

**ninja_instruction · IDS_INSTRUCT_NC_DINO_DS**

Fight on sinking lily pads and stay out of the water!\nThe little flesh-eating fish will nibble you quickly!\nThe big flesh-eating fish will swallow you whole!\n\nYou must score 3 Stars or more to pass this level!!\n\nHINT: If you get knocked into the water, bash\nall buttons and wriggle Left thumbstick as fast you can!

**description · IDS_DINOSAUR_DS_DESC**

Lily Pad Kung Fu!

**description_at_3 · IDS_DINOSAUR_DS_DESC_3**

Get 5 Stars Here To Unlock A Miniseries Game!

**description_at_4 · IDS_DINOSAUR_DS_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

**battle_description · IDS_BAT_DINOSAUR_DS_DESC**

Lily Pad Kung Fu!

**lock · LOCK_LEVEL_5_DELETED**

Get 3 Stars On Climbing Fish, Falling Turtle To Unlock

**unlock success text · LOCK_LEVEL_5_DELETED_S**

Go Play This Short Film Of Hungry Fishy Fighting!

- championship_description: no named source record at this pointer/role.

Source level configuration: LevelTime=90, TimerTime=13, ActivationTime=4.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=dinosaur_deleted_scene_waves.txt, AttackWaves1=none, AttackWaves2=none, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:SCIFI_MAIN

- Source table slot 15; numeric coordinates [5, 0]; asset `scifi`.
- Existing draft global_en:IDS_SCIFI_MAIN_TITLE: 복수의 날
- Existing draft global_en:TIT_SCIFI_MAIN_TITLE: 복수의 날

**formatted_title · IDS_SCIFI_MAIN_TITLE**

Revengeance Day

**plain_title · TIT_SCIFI_MAIN_TITLE**

Revengeance Day

**ordinary_instruction · IDS_INSTRUCT_LEVEL_SCIFI_MF**

Aliens are attacking big city skyscrapers!\nThrow alien bombs before they explode!\nKeep away from the flying saucer death ray!

**ninja_instruction · IDS_INSTRUCT_NC_SCIFI_MF**

Aliens are attacking big city skyscrapers!\nThrow alien bombs before they explode!\nKeep away from the flying saucer death ray!\n\nTO PASS THIS LEVEL:\nScore at least 3 Stars and defeat Lucy Cannon!

**description · IDS_SCIFI_MF_DESC**

Skyscrapers Fighting With Expensive Special Effects!

**description_at_3 · IDS_SCIFI_MF_DESC_3**

Get 4 Stars Here To Unlock Game Speed!

**description_at_4 · IDS_SCIFI_MF_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

**battle_description · IDS_BAT_SCIFI_MF_DESC**

Skyscrapers Fighting With Expensive Special Effects!

**lock · LOCK_LEVEL_6_MAIN**

Get 3 Stars On Fish Of Fury To Unlock

**unlock success text · LOCK_LEVEL_6_MAIN_S**

Go Play This Main Feature From Outer Space!

**championship_description · IDS_CHAMP_SCIFI_MF_DESC**

Skyscrapers Fighting With Expensive Special Effects!


Source level configuration: LevelTime=292, TimerTime=33, ActivationTime=6.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=scifi_waves.txt, AttackWaves1=none, AttackWaves2=none, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:SCIFI_CLOSING

- Source table slot 16; numeric coordinates [5, 1]; asset `scifi_closing_scene`.
- Existing draft global_en:IDS_SCIFI_CLOSING_TITLE: <0.9>뇌를\n훔치는 자의\n침공
- Existing draft global_en:TIT_SCIFI_CLOSING_TITLE: 뇌를 훔치는 자의 침공

**formatted_title · IDS_SCIFI_CLOSING_TITLE**

<0.9>Invasion\nof the\nBrain Snatcher

**plain_title · TIT_SCIFI_CLOSING_TITLE**

Invasion of the Brain Snatcher

**ordinary_instruction · IDS_INSTRUCT_LEVEL_SCIFI_CS**

Aliens are escaping from their crashed UFO!\nThey need to be captured for experimentation!\nChase them! Don't let them get away!\n\nPress \g to pick up an alien experiment!\nPress \g to toss it into the crate!\n\nCollect 10 alien experiments for 3 Stars!\nCollect 14 alien experiments for 5 Stars!

**ninja_instruction · IDS_INSTRUCT_LEVEL_SCIFI_CS**

Aliens are escaping from their crashed UFO!\nThey need to be captured for experimentation!\nChase them! Don't let them get away!\n\nPress \g to pick up an alien experiment!\nPress \g to toss it into the crate!\n\nCollect 10 alien experiments for 3 Stars!\nCollect 14 alien experiments for 5 Stars!

**description · IDS_SCIFI_CS_DESC**

Escape Of The Alien Experiments!

**description_at_3 · IDS_SCIFI_CS_DESC_3**

Get 5 Stars Here To Unlock A Miniseries Game!

**description_at_4 · IDS_SCIFI_CS_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

- battle_description: no named source record at this pointer/role.
**lock · LOCK_LEVEL_6_CLOSING**

Get 3 Stars On Revengeance Day To Unlock

**unlock success text · LOCK_LEVEL_6_CLOSING_S**

Go Play This Short Film Of Mind Control!

- championship_description: no named source record at this pointer/role.

Source level configuration: LevelTime=68, TimerTime=13, ActivationTime=5.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=none, AttackWaves1=none, AttackWaves2=none, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Closing source/template thresholds:
- SciFiCSTemplate_Med: 3 Stars=9, 5 Stars=12; matches instruction=False.
- SciFiCSTemplate_Easy: 3 Stars=6, 5 Stars=10; matches instruction=False.
- SciFiCSTemplate_Hard: 3 Stars=10, 5 Stars=14; matches instruction=True.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:SCIFI_DELETED

- Source table slot 17; numeric coordinates [5, 2]; asset `scifi_deleted_scene`.
- Existing draft global_en:IDS_SCIFI_DELETED_TITLE: <0.9>최악의\n근접\n조우
- Existing draft global_en:TIT_SCIFI_DELETED_TITLE: 최악의 근접 조우

**formatted_title · IDS_SCIFI_DELETED_TITLE**

<0.9>Close Encounter\nof the\nWorst Kind

**plain_title · TIT_SCIFI_DELETED_TITLE**

Close Encounter of the Worst Kind

**ordinary_instruction · IDS_INSTRUCT_LEVEL_SCIFI_DS**

Fight on a wobbly saucer from outer space!\nCareless Kung Fu will make you fall off the UFO!

**ninja_instruction · IDS_INSTRUCT_NC_SCIFI_DS**

Fight on a wobbly saucer from outer space!\nCareless Kung Fu will make you fall off the UFO!\n\nScore at least 3 Stars by knocking Ninjas off the UFO!

**description · IDS_SCIFI_DS_DESC**

Kung Fu Fighting On Wobbly Saucer From Outer Space!

**description_at_3 · IDS_SCIFI_DS_DESC_3**

Get 5 Stars Here To Unlock A Miniseries Game!

**description_at_4 · IDS_SCIFI_DS_DESC_4**

Get 5 Stars Here To Unlock A Miniseries Game!

**battle_description · IDS_BAT_SCIFI_DS_DESC**

Kung Fu Fighting On Wobbly Saucer From Outer Space!

**lock · LOCK_LEVEL_6_DELETED**

Get 3 Stars On Invasion Of The Brain Snatcher To Unlock

**unlock success text · LOCK_LEVEL_6_DELETED_S**

Go Play This Short Film Of Unidentified Fighting Objects!

- championship_description: no named source record at this pointer/role.

Source level configuration: LevelTime=90, TimerTime=13, ActivationTime=6.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=scifi_deleted_scene_waves.txt, AttackWaves1=scifi_deleted_scene_waves1.txt, AttackWaves2=scifi_deleted_scene_waves2.txt, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:WAREHOUSE_MAIN

- Source table slot 18; numeric coordinates [6, 0]; asset `dojo_deleted_scene`.
- Existing draft global_en:IDS_WAREHOUSE_MAIN_TITLE: 누구나\n평론가
- Existing draft global_en:TIT_WAREHOUSE_MAIN_TITLE: 누구나 평론가

**formatted_title · IDS_WAREHOUSE_MAIN_TITLE**

Everybody's\na Critic

**plain_title · TIT_WAREHOUSE_MAIN_TITLE**

Everybody's a Critic

**ordinary_instruction · IDS_INSTRUCT_LEVEL_WAREHOUSE_MF**

Your jealous co-stars want to upstage you\nand steal the starring part!\nFight them two at a time with all your skill!\n\nYou must receive 4 Stars to pass.\n

**ninja_instruction · IDS_INSTRUCT_NC_WAREHOUSE_MF**

Your jealous co-stars want to upstage you\nand steal the starring part!\nFight them two at a time with all your skill!\n\nTO PASS THIS LEVEL:\nScore at least 4 Stars to pass!\n\nHINT: To get a 5 Star rating use Super\nAttacks to score double points against co-stars!\n

**description · IDS_WAREHOUSE_MF_DESC**

Fight Against Your Co-Stars!

**description_at_3 · IDS_WAREHOUSE_MF_DESC_3**

Get 4 Stars Here To Unlock Captain Won Ton!

**description_at_4 · IDS_WAREHOUSE_MF_DESC_4**

Get 5 Stars Here To Unlock Shao Ting's Big End!

- battle_description: no named source record at this pointer/role.
**lock · LOCK_LEVEL_7_MAIN**

Get 4 Stars On All Previous Levels To Unlock

**unlock success text · LOCK_LEVEL_7_MAIN_S**

Go Play This Critical Smackdown!

- championship_description: no named source record at this pointer/role.

Source level configuration: LevelTime=600, TimerTime=13, ActivationTime=5.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=dojo_deleted_scene_waves.txt, AttackWaves1=dojo_deleted_scene_waves1.txt, AttackWaves2=dojo_deleted_scene_waves2.txt, AttackWaves3=dojo_deleted_scene_waves3.txt, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:WAREHOUSE_DELETED

- Source table slot 20; numeric coordinates [6, 2]; asset `warehouse`.
- Existing draft global_en:IDS_WAREHOUSE_DELETED_TITLE: 샤오 팅의\n대단원
- Existing draft global_en:TIT_WAREHOUSE_DELETED_TITLE: 샤오 팅의 대단원

**formatted_title · IDS_WAREHOUSE_DELETED_TITLE**

Shao Ting's\nBig End

**plain_title · TIT_WAREHOUSE_DELETED_TITLE**

Shao Ting's Big End

**ordinary_instruction · IDS_INSTRUCT_LEVEL_WAREHOUSE_DS**

The filming is over, but the fighting has just begun!\nFight your co-stars in a behind-the-scenes cage match!\nShow them you're the biggest star!

**ninja_instruction · IDS_INSTRUCT_NC_WAREHOUSE_DS**

Shao Ting is displeased with your performance!\nHe wants to kill you and play your part himself!\nBeat him at his game and save the movie!\n\nScore 5 Stars to complete Ninja Challenge!

**description · IDS_WAREHOUSE_DS_DESC**

Behind-The-Scenes Cage Match!

**description_at_3 · IDS_WAREHOUSE_DS_DESC_3**

Get 5 Stars Here To Unlock Lots Of Awesome Coolness!

**description_at_4 · IDS_WAREHOUSE_DS_DESC_4**

Get 5 Stars Here To Unlock Lots Of Awesome Coolness!

**battle_description · IDS_BAT_WAREHOUSE_DS_DESC**

Behind-The-Scenes Cage Match!

**lock · LOCK_LEVEL_7_DELETED**

Get 5 Stars On Everybody's a Critic To Unlock

**unlock success text · LOCK_LEVEL_7_DELETED_S**

Go Play Stupendous Climactic Scene!

- championship_description: no named source record at this pointer/role.

Source level configuration: LevelTime=300, TimerTime=13, ActivationTime=8.5, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=warehouse_waves.txt, AttackWaves1=warehouse_waves1.txt, AttackWaves2=warehouse_waves2.txt, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:NC_SURVIVAL_1

- Source table slot 30; numeric coordinates [10, 0]; asset `survival1`.
- Existing draft global_en:IDS_NC_SURVIVAL_1_TITLE: 촬영장\n대소동!
- Existing draft global_en:TIT_NC_SURVIVAL_1_TITLE: 촬영장 대소동!

**formatted_title · IDS_NC_SURVIVAL_1_TITLE**

Riot\non the Set!

**plain_title · TIT_NC_SURVIVAL_1_TITLE**

Riot on the Set!

- ordinary_instruction: no named source record at this pointer/role.
**ninja_instruction · IDS_INSTRUCT_NC_SURVIVAL1**

Performance is rated from 1 to 5 Stars!\nKill lots of Ninjas to get a better star rating!!\n\nScore at least 3 Stars to pass!!!\n\nHINT: Your basic moves are:\n\b - BLOCK\n\a - ATTACK\n\j - JUMP\n\g - TRIP/PICK UP/THROW

**description · IDS_NC_SURVIVAL_1_DESC**

Meet Your Enemies!

**description_at_3 · IDS_NC_SURVIVAL_1_DESC_3**

Get 4 Stars Everywhere To Unlock Everybody's A Critic!

**description_at_4 · IDS_NC_SURVIVAL_1_DESC_4**

Get 5 Stars Here Just Because...

- battle_description: no named source record at this pointer/role.
- championship_description: no named source record at this pointer/role.

Source level configuration: LevelTime=150, TimerTime=33, ActivationTime=5.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=dojo_deleted_scene_waves.txt, AttackWaves1=dojo_deleted_scene_waves1.txt, AttackWaves2=dojo_deleted_scene_waves2.txt, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:NC_SURVIVAL_2

- Source table slot 33; numeric coordinates [11, 0]; asset `survival2`.
- Existing draft global_en:IDS_NC_SURVIVAL_2_TITLE: <0.9>조명!\n카메라!\n공격!
- Existing draft global_en:TIT_NC_SURVIVAL_2_TITLE: 조명! 카메라! 공격!

**formatted_title · IDS_NC_SURVIVAL_2_TITLE**

<0.9>Lights!\nCamera!\nAttack!

**plain_title · TIT_NC_SURVIVAL_2_TITLE**

Lights! Camera! Attack!

- ordinary_instruction: no named source record at this pointer/role.
**ninja_instruction · IDS_INSTRUCT_NC_SURVIVAL2**

Kill as many Ninjas as you can before\nthe clock runs out!\n\nScore at least 3 Stars to pass!\n\nHINT: Remember to use BLOCK \b\nand COUNTER \f on the harder enemies!

**description · IDS_NC_SURVIVAL_2_DESC**

Meet More Of Your Enemies!

**description_at_3 · IDS_NC_SURVIVAL_2_DESC_3**

Get 4 Stars Everywhere To Unlock Everybody's A Critic!

**description_at_4 · IDS_NC_SURVIVAL_2_DESC_4**

Get 5 Stars Here To Look Really Good

- battle_description: no named source record at this pointer/role.
**lock · LOCK_LEVEL_SURVIVAL2**

Finish The Way Of The Swift Strike To Unlock

**unlock success text · LOCK_LEVEL_SURVIVAL2_S**

Go Take On More Ninjas On Soundstage Of Pain!

- championship_description: no named source record at this pointer/role.

Source level configuration: LevelTime=180, TimerTime=33, ActivationTime=5.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=dojo_deleted_scene_waves.txt, AttackWaves1=dojo_deleted_scene_waves1.txt, AttackWaves2=dojo_deleted_scene_waves2.txt, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

### level-unit:NC_SURVIVAL_3

- Source table slot 36; numeric coordinates [12, 0]; asset `survival3`.
- Existing draft global_en:IDS_NC_SURVIVAL_3_TITLE: 촬영 막후의\n난투극
- Existing draft global_en:TIT_NC_SURVIVAL_3_TITLE: 촬영 막후의 난투극

**formatted_title · IDS_NC_SURVIVAL_3_TITLE**

Behind-The-Scenes\nBrawl

**plain_title · TIT_NC_SURVIVAL_3_TITLE**

Behind-The-Scenes Brawl

- ordinary_instruction: no named source record at this pointer/role.
**ninja_instruction · IDS_INSTRUCT_NC_SURVIVAL3**

Kill as many Ninja as you can before\nthe clock runs out!\n\nScore at least 3 Stars to pass!\n\nHINT: The harder the enemy, the more\npoints you score for defeating them!

**description · IDS_NC_SURVIVAL_3_DESC**

Meet Even More Of Your Enemies!

**description_at_3 · IDS_NC_SURVIVAL_3_DESC_3**

Get 4 Stars Everywhere To Unlock Everybody's A Critic!

**description_at_4 · IDS_NC_SURVIVAL_3_DESC_4**

Get 5 Stars Here For The Hell Of It

- battle_description: no named source record at this pointer/role.
**lock · LOCK_LEVEL_SURVIVAL3**

Get 3 Stars On Big Trouble On Little Iceberg To Unlock

**unlock success text · LOCK_LEVEL_SURVIVAL3_S**

Go Take On More Ninjas On Soundstage Of Pain!

- championship_description: no named source record at this pointer/role.

Source level configuration: LevelTime=240, TimerTime=33, ActivationTime=5.0, SuddenDeathTime=99999.0.
Wave references (selector semantics unproved): AttackWaves0=dojo_deleted_scene_waves.txt, AttackWaves1=dojo_deleted_scene_waves1.txt, AttackWaves2=dojo_deleted_scene_waves2.txt, AttackWaves3=none, AttackWaves4=none, AttackWaves5=none, AttackWaves6=none, AttackWaves7=none, AttackWaves8=none, AttackWaves9=none.

Complete byte-preserved level/config/wave blocks and EN/FR/DE records are in the JSON, not sampled excerpts.

## Source progression order

1. level-unit:NC_SURVIVAL_1
2. IDS_NC_TRAIN_1_TITLE
3. level-unit:KUNGFU_MAIN
4. level-unit:KUNGFU_CLOSING
5. level-unit:KUNGFU_DELETED
6. IDS_NC_TRAIN_2_TITLE
7. level-unit:FOREST_MAIN
8. level-unit:FOREST_CLOSING
9. level-unit:FOREST_DELETED
10. IDS_NC_TRAIN_3_TITLE
11. level-unit:NC_SURVIVAL_2
12. level-unit:ADVENTURE_MAIN
13. level-unit:ADVENTURE_CLOSING
14. level-unit:ADVENTURE_DELETED
15. IDS_NC_TRAIN_4_TITLE
16. level-unit:TITANIC_MAIN
17. level-unit:TITANIC_CLOSING
18. level-unit:TITANIC_DELETED
19. level-unit:NC_SURVIVAL_3
20. level-unit:DINOSAUR_MAIN
21. level-unit:DINOSAUR_CLOSING
22. level-unit:DINOSAUR_DELETED
23. level-unit:SCIFI_MAIN
24. level-unit:SCIFI_CLOSING
25. level-unit:SCIFI_DELETED
26. level-unit:WAREHOUSE_MAIN
27. level-unit:WAREHOUSE_DELETED

## Missing named table keys

- IDS_DOJO_DELETED_TITLE
- IDS_INSTRUCT_LEVEL_DOJO_CS
- IDS_INSTRUCT_LEVEL_DOJO_DS
- IDS_INSTRUCT_LEVEL_DOJO_MF
- IDS_INSTRUCT_LEVEL_WAREHOUSE_CS
- IDS_INSTRUCT_NC_DOJO_DS
- IDS_INSTRUCT_NC_DOJO_MF
- LOCK_LEVEL_SURVIVAL1
- TIT_DOJO_DELETED_TITLE

## Boundaries and unknowns

- No UI, emulator, process/window inspection, input, build, ISO/font modification or runtime action occurred.
- Full instruction and description units are present, but no new Korean wording is supplied or approved.
- Source threshold values are not silent fixes. Runtime selection, score-to-star computation, penalty implementation, wave dispatch and effective overrides remain bounded unknowns.
- All current title candidates retain their prior draft status; source English remains authoritative evidence, with FR/DE comparisons as same-disc supporting evidence.
- No layout capacity or Hangul rendering/fit claim follows from static source or disassembly evidence.
- Raw source-disc objects.txt contains CR CR LF; original bytes and byte offsets are retained without newline normalization.

Full byte coordinates, line hashes, raw UTF-16LE bytes, input hashes, pointer rows and bounded instructions are in `work/analysis/level_instruction_context_001.json`.
