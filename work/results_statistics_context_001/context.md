# Results and statistics: source-only context001

Exact scope: 70 unselected English source records; no Korean drafting. Frozen catalog014 has753 drafts.

## Findings

### scope
Exactly70 unselected source records:46 STAT,5 film ratings,5 life-delta labels,14 other keys. Numeric STORY_SCORE1..5 and bare VARIETY_FAIL/WIN are request shorthands, not source IDs.


### championship_rules
Full EN/FR/DE introduction describes up to4 actors,6 sets, highest person/team score wins; Scene1 Main Feature awards5/3/1 points for places1/2/3; Scene2 winner plays alone to gain lives for Scene3; Scene3 Short Film awards3/1. This is source instruction meaning, not a fresh gameplay scoring verification.
champintro.fes STATIC STYLE_INSTRUCTION_LEVEL plus IDS_CHAMP_INTRO in all3 source languages

### film_ratings
Stored star ratings1..5 map to Straight-to-Video, Turkey, Break-Even, Sleeper Hit, Colossal Hit. These are film-success labels: do not translate Turkey as the animal. FR Modeste succes simplifies English Sleeper Hit; DE Geheimtipp is a cult/word-of-mouth recommendation. English remains the requested source.
selection_star_rank and both5-entry jump tables

### base_rank_deleted
CCRESULT calls base0x1425E0, which temporarily constructs the film rank, then CCRESULT deletes and zeros slot+0x9C at0x142CFE..D22. Do not count the temporary base film label as a visible final closing-results consumer.
CCRESULT_deletes_base_film_rank

### closing_life_delta
Closing star values0/1 select Lose Two Lives;2 Lose One;3 No Bonus;4 One Bonus;5 Two Bonus. >5 selects no new label. This proves label selection; actual gameplay life mutation is a separate claim.
CCRESULT_replace_name_with_life_delta and6-entry jump table

### variety_level
VRESULT type property LEVEL_WIN sets+0x8C=0, LEVEL_FAIL sets1. Initializer selects Pass for0 and Fail otherwise using style16. Thus level win/fail screens are direct proven consumers.
VRESULT_type_values and VRESULT_initialization

### variety_final_inconsistency
Source final-result FES use GAME_WIN/GAME_FAIL. The bounded VRESULT type parser only recognizes LEVEL_WIN/LEVEL_FAIL; constructor defaults1. On this source path both unknown GAME_* values retain failure. Do not silently reinterpret GAME_WIN as a proved win mapping; runtime behavior and any upstream bypass remain unverified.
VRESULT_factory, VRESULT_type_values and varietyfinalresultswin/fail.fes

### single_stats
SINGLESTAT loops at most6 selected stat rows. Labels use STYLE_SINGLE_STAT_HEADER28 (ORNATE0.60); numeric/value formatter is called with STYLE_STAT_SINGLE_RESULT30 (ORNATE0.60). Therefore a STAT key does not imply numeric FONT_NUMBER.
SINGLESTAT_stat_labels_and_no_stat_failure and style_stat_enums/load plus source fontstyle

### multi_stats
MULTISTAT keyed labels use style29 STYLE_MULTI_STAT_HEADER (SIMPLE0.85); separately formatted numeric values use style27 STYLE_STAT_RESULT (SIMPLE1.0). Numeric FONT_NUMBER is not implied by these statistic rows. STYLE_STATISTIC19 is a distinct NUMBER style, not the proven caller here.
value_trace/adjunct_001.json:0x144C5B and0x144CFB

### percentage_suffix
IDS_PERCENTAGE is a separate unlock-completion suffix in two proven consumers, not appended by generic stat-ratio formatter. Unlock-screen progress uses ORNATE42; selector progress uses ORNATE41. The complete numeric string also contains IDS_UNLOCKED. Exact conditions and delimiters are in the adjunct.
value_trace/adjunct_001.json:0x1457C0 and0x1522A0

### training_fallback
NC_TRAINING_FAILURE occurs when the first selectable stat lookup returns sentinel47 and stage field[global0x38D9F8+0x1F8]==7. It is rendered with style28 in SINGLESTAT, not inferred from ordinary trainresultfail.fes, which uses the separate INSTRUCTION_TYPE_TRAIN_FAILURE route.
SINGLESTAT_stat_labels_and_no_stat_failure

### finish_option
Finish/Get Out Of Here is the active third option in storyresultsfinish.fes, nextscreen mainmenu.fes. Retry and continue remain alongside it. thisscreen attribute remains storyresults.fes in this source; the filename identifies this variant.
full storyresultsfinish.fes EN/FR/DE

### unlinked_literal_keys
IDS_INSTRUCT_TITLE and IDS_C_RESULTS_LIFE_STAR exist in all3 strings files, but no exact ASCII-NUL XBE occurrence or exact token reference exists in all extracted EN/FR/DE FES. Unresolved consumer, not proven unused.


### nasty_deaths
STAT_SUICIDE_DEATHS source is Nasty Deaths; FR Morts horribles and DE Uble Niederlage do not establish intentional self-killing. One bounded event route increments it if no credited actor resolves via flag+0x7C4, pointer+0x7BC and virtual+8. A resolved credited actor instead receives STAT_LIVES_TAKEN. Thus this route counts unattributed deaths; it does not prove intent, all possible causes or all other writers.
value_trace/adjunct_001.json

### ninja_bash_denominator
This inspected Ninja Bash% denominator is the Hard template five-star threshold25, not the NumberKillsForPass5, NumberKillsForPerfect9 or number of attempts. Later overrides and all execution routes are not ruled out.
ForestClosingSceneTemplate_StarFive_field plus exact objects.txt block and value_trace producer

### preservation
All source bytes, canonical translations and frozen catalog/helper are preserved; only this new context directory is written. No translated prose, font, asset, ISO, live README/STATUS, runtime or layout approval.


## Precise unresolved decisions
- Two literal keys lack an established consumer: IDS_INSTRUCT_TITLE, IDS_C_RESULTS_LIFE_STAR. Keep out of font/layout or release claims until a producer is found.
- Nasty Deaths must not be called intentional suicide based solely on its internal key. Value trace distinguishes proven counter increment conditions from player-facing terminology.
- Film-rank wording needs human judgment for English Sleeper Hit, Turkey and Straight-to-Video. Other source languages provide evidence, not approval.
- Source VRESULT final GAME_WIN/GAME_FAIL attribute mismatch must not silently become a Korean correction. Runtime/source-path investigation and a human product choice are separate.
- The exact gameplay descriptions of percentage denominators are only as strong as value_trace writer evidence; generic ratio formatting alone cannot name a denominator.
- All style/geometry evidence is source static. No Korean width, glyph completeness, wrapping, runtime residency or full playthrough is proved.

## All70 source units in source order

### IDS_STORY_SCORE_FIVE
EN: Colossal Hit
FR: Immense succès
DE: Megahit
Routes: [{"kind": "selection_star_rank", "star_value": 5, "style": 15, "font": "FONT_ORNATE", "excluded_visible_claim": "CCRESULT base temporary rank is deleted"}]
Source: extracted/jam/global_en/strings.inf byte25374 / lineSHAb76798e782f2ce16bd8e472e0147ad68750fc698b2b4670a0c561b304903000c

### IDS_STORY_SCORE_FOUR
EN: Sleeper Hit
FR: Modeste succès
DE: Geheimtipp
Routes: [{"kind": "selection_star_rank", "star_value": 4, "style": 15, "font": "FONT_ORNATE", "excluded_visible_claim": "CCRESULT base temporary rank is deleted"}]
Source: extracted/jam/global_en/strings.inf byte25452 / lineSHAb10d55121750ad1d256d56a742c59b0de4d6a39496ebfc07de71bc8df185344c

### IDS_STORY_SCORE_THREE
EN: Break-Even
FR: Ni pertes, ni profits
DE: Kosten eingespielt
Routes: [{"kind": "selection_star_rank", "star_value": 3, "style": 15, "font": "FONT_ORNATE", "excluded_visible_claim": "CCRESULT base temporary rank is deleted"}]
Source: extracted/jam/global_en/strings.inf byte25528 / lineSHA42b762c3c02dc5ed87ae42fe2eb5c868635ae784596faebd5a4f154d7e8b7924

### IDS_STORY_SCORE_TWO
EN: Turkey
FR: Navet
DE: Flop
Routes: [{"kind": "selection_star_rank", "star_value": 2, "style": 15, "font": "FONT_ORNATE", "excluded_visible_claim": "CCRESULT base temporary rank is deleted"}]
Source: extracted/jam/global_en/strings.inf byte25604 / lineSHAedf1111ec73a17195ddb26722bd9182dded5d1706ea689efa814588b6c1b1987

### IDS_STORY_SCORE_ONE
EN: Straight-to-Video
FR: Directement en vidéo
DE: <0.9>Gleich auf\nVideo herausbringen
Routes: [{"kind": "selection_star_rank", "star_value": 1, "style": 15, "font": "FONT_ORNATE", "excluded_visible_claim": "CCRESULT base temporary rank is deleted"}]
Source: extracted/jam/global_en/strings.inf byte25668 / lineSHA6532d93b54640d2bc3079cff208fdeee4d45fd247817922446e675535803b2a3

### STAT_POINTS_FOR_ROUND
EN: ROUND POINTS
FR: POINTS DU TOUR
DE: PUNKTE/RUNDE
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 0, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte90150 / lineSHA2b5cbf3760354222c906084d1f9fccab2946bc514a9766a5f7302567b886030a

### STAT_POLE_JUMPS
EN: Pole Jumps
FR: Mâts sautés
DE: Ausgewichen
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 8, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte90230 / lineSHA8077d7721bdf9608626addaed2448d0743af72cd40bbe1876d41dffbc8348630

### STAT_POLE_HITS
EN: Pole Hits
FR: Mâts frappés
DE: Stange getroffen
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 9, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte90294 / lineSHA867a8b5b495bbcfb550d34af4717998de1cd7d409c9b91a5aa4b092b9cfab105

### STAT_PRINCESS_CATCH_SUCCESS
EN: Princess Caught
FR: Princesse capturée
DE: Gefangen
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 10, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte90354 / lineSHA966e102e2d6652753611a689c6bb460ffe9868fb1cf944a9a780ab4e83cf22b0

### STAT_ENEMIES_INCINERATED
EN: Enemies Burnt
FR: Ennemis brûlés
DE: Gegner verbrannt
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 11, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte90452 / lineSHAc3bffff18aa630019c7bb6369dd46ad97d5e81afd6d8542f518308772e1e556d

### STAT_CLOSING_STAR_RATING
EN: STARS
FR: ÉTOILES
DE: STERNE
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 12, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte90540 / lineSHAcdc28dac7e273a4fa1ac65e602811c66b224501379e13b4e86c8caea1b4e76cb

### STAT_STUNTMEN_SAVED
EN: Stuntmen Saved
FR: Cascadeurs sauvés
DE: <0.9>Gerettete Stuntleute
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 13, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte90612 / lineSHAd17159f1b9acf6ee53d70ac059c7cd2041a25d2f3edeb3ad9205ded4ef586955

### STAT_STUNTMEN_ACCURACY
EN: Stuntmen %
FR: % cascadeurs
DE: Stuntleute %
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 14, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte90692 / lineSHAfb4ec63499ffc796a34457ceb6b44e7f84233ed8b58b80d6a03a9e8f1836bc63

### STAT_NINJAS_KNOCKED
EN: Ninjas Bashed
FR: Ninjas écrasés
DE: Getroffene Ninjas
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 15, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte90770 / lineSHAa2e871eb2baa6c57fa28b1b4dd5940487c41781c67dddb9ea4592194b2141a00

### STAT_NINJA_KNOCK_ACCURACY
EN: Ninja Bash %
FR: % ninjas écrasés
DE: Getroffene Ninjas %
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 16, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte90848 / lineSHA8cfdd9fde2ed24a67730f529adf371e5946bc10c6d462c818a235ef676e1bb26

### STAT_GOLD_STOLEN
EN: Gold %
FR: % or
DE: Gold %
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 17, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte90936 / lineSHAc45f5348ea927179392e22ac83be16b6999d373e3f714896f56f1bd76c5e8de3

### STAT_GOLD_STOLEN_NUM
EN: Gold Stolen
FR: Or volé
DE: Gestohlenes Gold
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 18, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte90994 / lineSHAdd72b4c759f6c3dab0d9381133ef118796ccc5e8d0fddd5c8f24e66168161b7a

### STAT_NINJAS_SAVED
EN: Ninjas Saved
FR: Ninjas sauvés
DE: Gerettete Ninjas
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 19, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte91070 / lineSHAfc427533e16d7371aad82086d55ed1c1ba8721c98f4540b1a926c284588e5c2b

### STAT_NINJA_SAVE_ACCURACY
EN: Ninja Save %
FR: % ninjas sauvés
DE: Ninjarettung %
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 20, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte91142 / lineSHAf54763dfe898ffdaccb6595039f28f742fec638a56da7d64aacfc8d3d400a307

### STAT_PIRANHA_HITS
EN: Piranha Hits
FR: Piranhas frappés
DE: Piranha-Treffer
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 21, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte91228 / lineSHA99cd438d351062bcc2643494eb10f363fd3e0139864dee8bb683d82fbdf4876e

### STAT_PIRANHA_HIT_ACCURACY
EN: Piranha Hit %
FR: <0.9>% piranhas frappés
DE: Piranha-Treffer %
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 22, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte91300 / lineSHA608fdd622044d6614a94a4d8d8ad07078c6bac80cfefb9d9ff1f622f1eb8dbbc

### STAT_ALIENS_SAVED
EN: Aliens Captured
FR: Martiens capturés
DE: Gefangene Aliens
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 23, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte91390 / lineSHA7f009343bdc54a9a4a6a38d74ec7ffbb0c5c883a8f3ab7c0f813635ec24f148c

### STAT_OPPONENTS_KILLED
EN: Opponents Killed
FR: Adversaires liquidés
DE: Besiegte Gegner
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 24, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte91468 / lineSHAb2f9abbb004d1da6a79d2a93d044c60c6dc5c2d48adf6d2bec6c5b52e626fd7d

### STAT_TOTAL_KILLS
EN: Total Kills
FR: Tués
DE: Siege gesamt
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 25, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte91556 / lineSHA87e2739ce0ca0c316ee8268c25163201e4682f7e126ddaefaffe3416b624d043

### STAT_TOTAL_BEEN_KILLED
EN: Times Killed
FR: Décès
DE: Tode gesamt
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 26, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte91624 / lineSHAc70f98a4eda7f850fb82824f531a08424b96f46c90ae41b61d4659a1e8602e0b

### STAT_SUICIDE_DEATHS
EN: Nasty Deaths
FR: Morts horribles
DE: Üble Niederlage
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 27, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte91706 / lineSHA352c41b15823dbe16138a4fcffac10eebe3a7dfa39340a97ddc8d494926fcbda

### STAT_TAUNT_SUCCESS
EN: Taunt Success %
FR: Persiflages (%)
DE: Verhöhnen %
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 29, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte91782 / lineSHAfbe3486c852008345a99401d38e6de25889d7ef6a1cf613a13a18d38edfb1af5

### STAT_SIGNITURE_ATTACKS
EN: Super Attacks
FR: Super attaques
DE: Extra Power
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 28, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte91862 / lineSHA427ab3d57da01211d7f916c7449703a6392d195923eb31acf7e39c112dd764b8

### STAT_LIVES_REMAIN
EN: Lives Remaining
FR: Vies restantes
DE: Übrige Leben
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 30, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte91946 / lineSHAa3f3269f754a7af41757c917dd2f68f34538a93060482068879433997a5ddf67

### STAT_LIVES_TAKEN
EN: Kills
FR: Tués
DE: Siege
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 31, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte92024 / lineSHA1faa3a202b503ea3bd258cf39403d1753b64908f260bd9679b7170d2c4f435e3

### STAT_TOTAL_TIME_STINKY
EN: Stinky Time
FR: Temps de poisse
DE: Stinkedauer
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 32, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte92080 / lineSHAa0b9560fcd7267cb0316eb67d37be6ab3d1b55cf27779e23967c3e6612720824

### STAT_NUM_TIMES_STINKY
EN: Times with Stinky
FR: Temps avec poisse
DE: Wie lange gestunken
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 33, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte92160 / lineSHA84afd63aa1d354c201079ddbb8726220d4f9d82248aab8eeea2b8668acd32e75

### STAT_TAUNT_POINTS
EN: Taunt Points
FR: Pts. persiflage
DE: Verhöhnen-Punkte
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 34, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte92250 / lineSHA6c9f74cdc4eeef4e8d7c4eb511d75d22936539a5259015360ec0dfcd2fc53d62

### STAT_NUM_KNOCKDOWN_POINTS
EN: K.O. Points
FR: Pts. pour K.O.
DE: K.O.-Punkte
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 35, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte92322 / lineSHA42beca70814b9d304a2e2934cdd8da788912dadcfb04c5e56cb52e6cc94ed90d

### STAT_NUM_KILLS_POINTS
EN: Kill Points
FR: Pts. pour tués
DE: Siegpunkte
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 36, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte92408 / lineSHA65078f0a5d9a6a0b454d37f6ac1e6c01b72c3150d89ee9aa1f79af5c268c6ce5

### STAT_SIGNITURE_POINTS
EN: Super Attack Pts
FR: Pts. super attaques
DE: Pkt.: Super-Angriff
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 37, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte92486 / lineSHAba425415e23915b79b1c38f951937834e36d50aef55eb63087c4468da297969d

### STAT_DEATH_POINTS_NEG
EN: Death Penalty
FR: Peine de mort
DE: Todesstrafe
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 38, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte92574 / lineSHA1df1b89e0e296bba583dd4af513e8049422f77416494be1519873611966a16f2

### STAT_WOODEN_MAN_PERCENTAGE
EN: WOODEN MEN
FR: HOMMES DE BOIS
DE: HOLZATTRAPPEN
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 2, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte92656 / lineSHAf170a264057e4dbee93cfad0b3654abefce47756bc13431254fe22f6eef8719f

### STAT_NINJAS_KILLED
EN: Ninja Kills
FR: Ninjas tués
DE: Siege über Ninja
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 39, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte92742 / lineSHA26ea82873e01391152846552c8ec7091da4952b5d2c14638f06691ab00d7ff50

### STAT_BEST_NINJAS_KILLED
EN: Best Ninja Kills
FR: <0.8>Meilleurs ninjas tués
DE: Meisten Ninjatode
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 40, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte92814 / lineSHA55d8e63c9e0e9fc02d5252ae1460402a966675077246d501be104a2ffeb21b71

### STAT_LIVES_GAINED
EN: Life Ups
FR: Vies gagnées
DE: Lebenserhöhung
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 41, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte92906 / lineSHA7de6dee01f14ce89a7916057f20611494e62b22c5637f69c2e00f8cd173a6811

### STAT_STAR_RATING
EN: STARS
FR: ÉTOILES
DE: STERNE
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 1, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte92970 / lineSHA09fd098bfe094e00ee07b429abdc762f42bb2c6ae8260627da2101e9590fe275

### STAT_TIME
EN: Time
FR: Temps
DE: Zeit
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 42, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte93026 / lineSHA93cef3f79b48afd2b0407191f354bbba873469aa6cf619e6ddf75c1a61ec1745

### STAT_BEST_TIME
EN: Best Time
FR: Meilleur temps
DE: Bestzeit
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 43, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte93066 / lineSHA15b7b7daf5cb458ce7162ac045f24eb76f5b1832ea1b513454b535d68f7854f7

### STAT_TIME_ALIVE
EN: TIME ALIVE
FR: TEMPS VIVANT
DE: WIE LANGE GELEBT
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 7, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte93126 / lineSHA0c51508684af4bf55c5d38008f02dc37a9f131f0b17bfccb3486c258892c9067

### STAT_TOTAL_POINTS
EN: TOTAL POINTS
FR: Total Des Points
DE: GESAMTPUNKTE
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 5, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte93190 / lineSHA9bea12137d829e2730bcd95b942ccf67c14b1064572972590bc665700b8b68ac

### STAT_TOTAL_TIME_WITH_MOJO
EN: Mojo Time
FR: Temps Mojo
DE: Talismanzeit
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 44, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte93262 / lineSHAb2394e75a150628b65562388323605528950640ce2abf5a7762f09b37510596d

### STAT_NUM_TIMES_HAD_MOJO
EN: Times With Mojo
FR: Temps avec Mojo
DE: Male mit Talisman
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 45, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte93344 / lineSHAff39b1240d55d45264e31d1bd1228c9cdfd0b2268f084058e73d1e9f2374d006

### STAT_MOJO_POINTS
EN: MOJO POINTS
FR: POINTS MOJO
DE: Talismanpunkte
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 6, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte93434 / lineSHA9daacb5ae669cbd9a24b2a4d8d7962ded21324c2b90805b273dd57db44aa0e04

### IDS_SUB_MULTISTAT
EN: Check Out Your Stats
FR: Consultez vos stats
DE: Statistik anzeigen
Routes: [{"kind": "direct_FES", "path": "extracted/jam/front_end_de/battlefinalstats.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battlefinalresults.fes", "active": "true"}, "source_offset": 364}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/battlefinalstatsdel.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battlefinalresultsdel.fes", "active": "true"}, "source_offset": 369}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/battlestats.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battleresults.fes", "active": "true"}, "source_offset": 359}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/battlestatsdel.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battleresultsdel.fes", "active": "true"}, "source_offset": 364}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/battlestatsdelsd.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battleresultsdelsd.fes", "active": "true"}, "source_offset": 366}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/battlestatssd.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battleresultssd.fes", "active": "true"}, "source_offset": 361}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/champskiptosuddendeath.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "champinstructions.fes", "active": "true"}, "source_offset": 375}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/champstatsdel.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "champresultsdeleted.fes", "active": "true"}, "source_offset": 339}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/champstatsfinal.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "champresultsfinal.fes", "active": "true"}, "source_offset": 341}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/champstatsmain.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "champresultsmain.fes", "active": "true"}, "source_offset": 340}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/battlefinalstats.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battlefinalresults.fes", "active": "true"}, "source_offset": 364}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/battlefinalstatsdel.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battlefinalresultsdel.fes", "active": "true"}, "source_offset": 369}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/battlestats.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battleresults.fes", "active": "true"}, "source_offset": 359}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/battlestatsdel.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battleresultsdel.fes", "active": "true"}, "source_offset": 364}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/battlestatsdelsd.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battleresultsdelsd.fes", "active": "true"}, "source_offset": 366}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/battlestatssd.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battleresultssd.fes", "active": "true"}, "source_offset": 361}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/champskiptosuddendeath.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "champinstructions.fes", "active": "true"}, "source_offset": 375}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/champstatsdel.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "champresultsdeleted.fes", "active": "true"}, "source_offset": 339}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/champstatsfinal.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "champresultsfinal.fes", "active": "true"}, "source_offset": 341}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/champstatsmain.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "champresultsmain.fes", "active": "true"}, "source_offset": 340}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/battlefinalstats.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battlefinalresults.fes", "active": "true"}, "source_offset": 364}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/battlefinalstatsdel.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battlefinalresultsdel.fes", "active": "true"}, "source_offset": 369}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/battlestats.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battleresults.fes", "active": "true"}, "source_offset": 359}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/battlestatsdel.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battleresultsdel.fes", "active": "true"}, "source_offset": 364}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/battlestatsdelsd.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battleresultsdelsd.fes", "active": "true"}, "source_offset": 366}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/battlestatssd.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "battleresultssd.fes", "active": "true"}, "source_offset": 361}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/champskiptosuddendeath.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "champinstructions.fes", "active": "true"}, "source_offset": 375}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/champstatsdel.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "champresultsdeleted.fes", "active": "true"}, "source_offset": 339}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/champstatsfinal.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "champresultsfinal.fes", "active": "true"}, "source_offset": 341}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/champstatsmain.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"verticalposition": "0.5", "horizontalposition": "0.5", "subtitle": "IDS_SUB_MULTISTAT", "nextscreen": "champresultsmain.fes", "active": "true"}, "source_offset": 340}]
Source: extracted/jam/global_en/strings.inf byte93502 / lineSHA79e80736e15a426e249f26d60f219b5aaa7e053acc66514951d2ac8ba3f0a1bc

### IDS_CHAMP_INTRO_TITLE
EN: Championship
FR: Championnat
DE: Meisterschaft
Routes: [{"kind": "direct_FES", "path": "extracted/jam/front_end_de/champintro.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "champintro.fes", "title": "IDS_CHAMP_INTRO_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE", "negativebutton": "B", "negativebuttontext": "IDS_BUTTON_BACK"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/champintro.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "champintro.fes", "title": "IDS_CHAMP_INTRO_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE", "negativebutton": "B", "negativebuttontext": "IDS_BUTTON_BACK"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/champintro.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "champintro.fes", "title": "IDS_CHAMP_INTRO_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE", "negativebutton": "B", "negativebuttontext": "IDS_BUTTON_BACK"}, "source_offset": 0}]
Source: extracted/jam/global_en/strings.inf byte120140 / lineSHA83956a557af42c5da4c49a032dca6edb5caca8856ac270196de85cc4a1507dfa

### IDS_CHAMP_INTRO
EN: Up to 4 actors can battle across all 6 sets!\nfind the ultimate Kung Fu champion!\nAt the end, the person or team with highest score wins!!!\n\nSCENE 1: Scores for this Main Feature:\n1st = 5 pts       2nd = 3 pts       3rd = 1 pt\n\nSCENE 2: Winner plays alone to get lives for Scene 3!\n\nSCENE 3: Next is the Short Film! Scores are:\n1st = 3 pts       2nd = 1 pt
FR: <0.9>4 acteurs maximum peuvent se battre lors des 6 manches\npour désigner l'ultime champion de Kung Fu !\nÀ la fin, la personne ou l'équipe totalisant\nle meilleur score l'emporte !!!\n\nSCÈNE 1 : scores de ce long métrage :\n1er = 5 pts       2e = 3 pts       3e = 1 pt\n\nSCÈNE 2 : le vainqueur joue seul\npour obtenir des vies pour la scène 3 !\n\nSCÈNE 3 : le court métrage ! Les scores sont les suivants :\n1er = 3 pts       2e = 1 pt
DE: Bis zu 4 Darsteller können an allen 6 Drehorten kämpfen\nErmitteln Sie den ultimativen Kung-Fu-Champion!\nAm Ende gewinnt der Spieler oder das\nTeam mit der höchsten Punktzahl!!!\n\nSZENE 1: Punkte für diesen Hauptfilm:\n1. = 5 Pkt.       2. = 3 Pkt.       3. = 1 Pkt.\n\nSZENE 2: Gewinner spielt allein, um Leben für\nSzene 3 zu bekommen!\n\nSZENE 3: Als Nächstes folgt der Kurzfilm!\nPunkte wie folgt: 1. = 3 Pkt.       2. = 1 Pkt.
Routes: [{"kind": "direct_FES", "path": "extracted/jam/front_end_de/champintro.fes", "tag": "STATIC", "attribute": "text", "attributes": {"textstyle": "STYLE_INSTRUCTION_LEVEL", "text": "IDS_CHAMP_INTRO", "verticalposition": "0.5", "horizontalposition": "0.5", "entrancetotaltime": "0.30", "entrancedelay": "0.0", "entrancestyle": "SLIDE_DOWN", "exittotaltime": "0.30", "exitdelay": "0.0", "exitstyle": "SLIDE_DOWN"}, "source_offset": 187}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/champintro.fes", "tag": "STATIC", "attribute": "text", "attributes": {"textstyle": "STYLE_INSTRUCTION_LEVEL", "text": "IDS_CHAMP_INTRO", "verticalposition": "0.5", "horizontalposition": "0.5", "entrancetotaltime": "0.30", "entrancedelay": "0.0", "entrancestyle": "SLIDE_DOWN", "exittotaltime": "0.30", "exitdelay": "0.0", "exitstyle": "SLIDE_DOWN"}, "source_offset": 187}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/champintro.fes", "tag": "STATIC", "attribute": "text", "attributes": {"textstyle": "STYLE_INSTRUCTION_LEVEL", "text": "IDS_CHAMP_INTRO", "verticalposition": "0.5", "horizontalposition": "0.5", "entrancetotaltime": "0.30", "entrancedelay": "0.0", "entrancestyle": "SLIDE_DOWN", "exittotaltime": "0.30", "exitdelay": "0.0", "exitstyle": "SLIDE_DOWN"}, "source_offset": 187}]
Source: extracted/jam/global_en/strings.inf byte120220 / lineSHA05f9488e2e033e6396389959f6c95a6342d2bb784482be160eaf59ae067fddb9

### IDS_INSTRUCT_TITLE
EN: Get Ready
FR: Préparez-vous !
DE: Fertig machen
Routes: []
Source: extracted/jam/global_en/strings.inf byte122248 / lineSHAcc512e3af95e75fbada9685c73061dfc5fccf2a10aee25ae2ef19f8aeef085bf

### IDS_SUDDEN_DEATH_TITLE
EN: Sudden Death
FR: Mort subite
DE: Stichkampf
Routes: [{"kind": "direct_FES", "path": "extracted/jam/front_end_de/battleskiptosuddendeath.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battleskiptosuddendeath.fes", "selectablesheight": "1", "title": "IDS_SUDDEN_DEATH_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 2}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/champskiptosuddendeath.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "champskiptosuddendeath.fes", "selectablesheight": "1", "title": "IDS_SUDDEN_DEATH_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/battleskiptosuddendeath.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battleskiptosuddendeath.fes", "selectablesheight": "1", "title": "IDS_SUDDEN_DEATH_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 2}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/champskiptosuddendeath.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "champskiptosuddendeath.fes", "selectablesheight": "1", "title": "IDS_SUDDEN_DEATH_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/battleskiptosuddendeath.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battleskiptosuddendeath.fes", "selectablesheight": "1", "title": "IDS_SUDDEN_DEATH_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 2}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/champskiptosuddendeath.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "champskiptosuddendeath.fes", "selectablesheight": "1", "title": "IDS_SUDDEN_DEATH_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}]
Source: extracted/jam/global_en/strings.inf byte122316 / lineSHA070c1ade44ae1336646d94a3eea38666873f58a451a323a3079fc813beaead25

### IDS_B_STATS_TITLE
EN: Statistics
FR: Statistiques
DE: Statistik
Routes: [{"kind": "direct_FES", "path": "extracted/jam/front_end_de/battlefinalstats.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlefinalstats.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/battlefinalstatsdel.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlefinalstatsdel.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 2}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/battlestats.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlestats.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/battlestatsdel.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlestatsdel.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 2}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/battlestatsdelsd.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlestatsdelsd.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 2}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/battlestatssd.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlestatssd.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/champstatsdel.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "champstatsdel.fes", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/champstatsfinal.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "champstatsfinal.fes", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_de/champstatsmain.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "champstatsmain.fes", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/battlefinalstats.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlefinalstats.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/battlefinalstatsdel.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlefinalstatsdel.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 2}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/battlestats.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlestats.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/battlestatsdel.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlestatsdel.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 2}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/battlestatsdelsd.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlestatsdelsd.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 2}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/battlestatssd.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlestatssd.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/champstatsdel.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "champstatsdel.fes", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/champstatsfinal.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "champstatsfinal.fes", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/champstatsmain.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "champstatsmain.fes", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/battlefinalstats.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlefinalstats.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/battlefinalstatsdel.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlefinalstatsdel.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 2}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/battlestats.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlestats.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/battlestatsdel.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlestatsdel.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 2}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/battlestatsdelsd.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlestatsdelsd.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 2}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/battlestatssd.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "battlestatssd.fes", "selectablesheight": "1", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/champstatsdel.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "champstatsdel.fes", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/champstatsfinal.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "champstatsfinal.fes", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/champstatsmain.fes", "tag": "SCREEN", "attribute": "title", "attributes": {"thisscreen": "champstatsmain.fes", "title": "IDS_B_STATS_TITLE", "positivebutton": "A", "positivebuttontext": "IDS_BUTTON_CONTINUE"}, "source_offset": 0}]
Source: extracted/jam/global_en/strings.inf byte122398 / lineSHA0dc099f4b0844e942910ad4efc8dfd70ee2cfea26e6e20ebf0eb6020d9cb5f4f

### IDS_C_RESULTS_LIFE_STAR
EN: Stars Mean Lives
FR: Étoiles = Vies
DE: Sterne = Leben
Routes: []
Source: extracted/jam/global_en/strings.inf byte126552 / lineSHA885a3c679a6cea8d6ec1e9cdcf2795a7fe23972f07e86aac48b97b3582e03751

### IDS_VARIETY_FAIL_LEVEL
EN: Fail
FR: Échec
DE: Nicht beendet
Routes: [{"kind": "VRESULT", "type": "LEVEL_FAIL", "style": 16, "font": "FONT_ORNATE", "limit": "Do not extend LEVEL mapping to final GAME_WIN/GAME_FAIL source attributes."}]
Source: extracted/jam/global_en/strings.inf byte126814 / lineSHA7aad72e94156cc8def5524a20eed1cad22a6558a1e998c2cf667082afdd7372e

### IDS_VARIETY_WIN_LEVEL
EN: Pass
FR: Réussite
DE: Beendet
Routes: [{"kind": "VRESULT", "type": "LEVEL_WIN", "style": 16, "font": "FONT_ORNATE", "limit": "Do not extend LEVEL mapping to final GAME_WIN/GAME_FAIL source attributes."}]
Source: extracted/jam/global_en/strings.inf byte126880 / lineSHAd2be419592e5c1ab1d3d202a46fdb54eadfb66dc62099b967d0be66e2e2cf59e

### IDS_PERCENTAGE
EN: %
FR:  %
DE: %
Routes: [{"kind": "unlock_completion_suffix", "evidence": "value_trace/adjunct_001.json", "styles": [41, 42], "font": "FONT_ORNATE", "not_generic_stat_ratio_suffix": true}]
Source: extracted/jam/global_en/strings.inf byte154284 / lineSHA409922719a66d588d6f6e111d9a6ca1d1e649f5f8d30228f4a6d474120e593a6

### IDS_STARS_OUT_OF
EN: Out of 5.0
FR: Sur 5.0
DE: Von 5.0
Routes: [{"kind": "star_numeric_suffix", "evidence": "value_trace", "warning": "Not a normal printf placeholder. Generic value uses truncate(value*10)*0.1 then %.1f, space and localized Out of5.0. Preserve5.0 meaning."}]
Source: extracted/jam/global_en/strings.inf byte154382 / lineSHA8ddc4a857a9129948c7a93ba7aa23e15cb7a9df46eb10c013fd4d546a0c1fdbc

### IDS_STORY_RES_BUTTON_FIN
EN: Finish
FR: Terminer
DE: Beenden
Routes: [{"kind": "direct_FES", "path": "extracted/jam/front_end_de/storyresultsfinish.fes", "tag": "OPTION", "attribute": "text", "attributes": {"text": "IDS_STORY_RES_BUTTON_FIN", "subtitle": "IDS_STORY_RES_SUBTITLE_FIN", "verticalposition": "0.73", "horizontalposition": "0.5", "texture": "fe_rice_paper4", "width": "250", "height": "50", "entrancetotaltime": "0.20", "entrancedelay": "0.00", "entrancestyle": "SLIDE_UP", "exittotaltime": "0.20", "exitdelay": "0.00", "exitstyle": "SLIDE_DOWN", "nextscreen": "mainmenu.fes", "active": "true"}, "source_offset": 1177}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/storyresultsfinish.fes", "tag": "OPTION", "attribute": "text", "attributes": {"text": "IDS_STORY_RES_BUTTON_FIN", "subtitle": "IDS_STORY_RES_SUBTITLE_FIN", "verticalposition": "0.73", "horizontalposition": "0.5", "texture": "fe_rice_paper4", "width": "250", "height": "50", "entrancetotaltime": "0.20", "entrancedelay": "0.00", "entrancestyle": "SLIDE_UP", "exittotaltime": "0.20", "exitdelay": "0.00", "exitstyle": "SLIDE_DOWN", "nextscreen": "mainmenu.fes", "active": "true"}, "source_offset": 1177}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/storyresultsfinish.fes", "tag": "OPTION", "attribute": "text", "attributes": {"text": "IDS_STORY_RES_BUTTON_FIN", "subtitle": "IDS_STORY_RES_SUBTITLE_FIN", "verticalposition": "0.73", "horizontalposition": "0.5", "texture": "fe_rice_paper4", "width": "250", "height": "50", "entrancetotaltime": "0.20", "entrancedelay": "0.00", "entrancestyle": "SLIDE_UP", "exittotaltime": "0.20", "exitdelay": "0.00", "exitstyle": "SLIDE_DOWN", "nextscreen": "mainmenu.fes", "active": "true"}, "source_offset": 1177}]
Source: extracted/jam/global_en/strings.inf byte158446 / lineSHA07a7e7488e4634ea9b906f3765fd526f4314eee1dd58073205218af689882914

### IDS_STORY_RES_SUBTITLE_FIN
EN: Get Out Of Here
FR: Oust, du balai !
DE: Nichts wie weg
Routes: [{"kind": "direct_FES", "path": "extracted/jam/front_end_de/storyresultsfinish.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"text": "IDS_STORY_RES_BUTTON_FIN", "subtitle": "IDS_STORY_RES_SUBTITLE_FIN", "verticalposition": "0.73", "horizontalposition": "0.5", "texture": "fe_rice_paper4", "width": "250", "height": "50", "entrancetotaltime": "0.20", "entrancedelay": "0.00", "entrancestyle": "SLIDE_UP", "exittotaltime": "0.20", "exitdelay": "0.00", "exitstyle": "SLIDE_DOWN", "nextscreen": "mainmenu.fes", "active": "true"}, "source_offset": 1177}, {"kind": "direct_FES", "path": "extracted/jam/front_end_en/storyresultsfinish.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"text": "IDS_STORY_RES_BUTTON_FIN", "subtitle": "IDS_STORY_RES_SUBTITLE_FIN", "verticalposition": "0.73", "horizontalposition": "0.5", "texture": "fe_rice_paper4", "width": "250", "height": "50", "entrancetotaltime": "0.20", "entrancedelay": "0.00", "entrancestyle": "SLIDE_UP", "exittotaltime": "0.20", "exitdelay": "0.00", "exitstyle": "SLIDE_DOWN", "nextscreen": "mainmenu.fes", "active": "true"}, "source_offset": 1177}, {"kind": "direct_FES", "path": "extracted/jam/front_end_fr/storyresultsfinish.fes", "tag": "OPTION", "attribute": "subtitle", "attributes": {"text": "IDS_STORY_RES_BUTTON_FIN", "subtitle": "IDS_STORY_RES_SUBTITLE_FIN", "verticalposition": "0.73", "horizontalposition": "0.5", "texture": "fe_rice_paper4", "width": "250", "height": "50", "entrancetotaltime": "0.20", "entrancedelay": "0.00", "entrancestyle": "SLIDE_UP", "exittotaltime": "0.20", "exitdelay": "0.00", "exitstyle": "SLIDE_DOWN", "nextscreen": "mainmenu.fes", "active": "true"}, "source_offset": 1177}]
Source: extracted/jam/global_en/strings.inf byte158520 / lineSHAd48eef9955ddebacfd72a940bc43d8936a00ff9c466875b83aa52fdb00a25c3e

### STAT_LIVES_LIVES_REMAIN
EN: LIVES LEFT
FR: VIES RESTANTES
DE: LEBEN ÜBRIG
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 3, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte165834 / lineSHAe529237ab08afc2e370f74fd626f2213ffb2f3cb59f5f192296aafadaf985ad4

### STAT_KILLS_TOTAL_KILLS
EN: TOTAL KILLS
FR: TUÉS (TOTAL)
DE: SIEGE GESAMT
Routes: [{"kind": "dynamic_stat_key_table", "stat_index": 4, "table_va": "0x346698", "label_consumers": ["SINGLESTAT style28 ORNATE", "MULTISTAT see value_trace"], "value_consumer": "separate format producer, see value_trace"}]
Source: extracted/jam/global_en/strings.inf byte165914 / lineSHA72be0700670f0ff2a675e621f2d5073e075b22b81af26c53f2af5e7a24b1299a

### CHAMP_CLOSE_MINUS_TWO
EN: Lose Two Lives
FR: Perdre deux vies
DE: Zwei Leben verlieren
Routes: [{"kind": "CCRESULT_life_delta", "star_values": [0, 1], "style": 14, "font": "FONT_ORNATE"}]
Source: extracted/jam/global_en/strings.inf byte165994 / lineSHAc91f02875a9db030a25e5cc8f8ad4efdeba2c88d15f97291252a6c510130bca0

### CHAMP_CLOSE_MINUS_ONE
EN: Lose One Life
FR: Perdre une vie
DE: Ein Leben verlieren
Routes: [{"kind": "CCRESULT_life_delta", "star_values": [2], "style": 14, "font": "FONT_ORNATE"}]
Source: extracted/jam/global_en/strings.inf byte166078 / lineSHAc684f2cf52c63e755a61d108f3bd2985d41c3740803eb60887743ac32e7a1543

### CHAMP_CLOSE_NONE
EN: No Bonus Lives
FR: Pas de vies en bonus
DE: Keine Extraleben
Routes: [{"kind": "CCRESULT_life_delta", "star_values": [3], "style": 14, "font": "FONT_ORNATE"}]
Source: extracted/jam/global_en/strings.inf byte166160 / lineSHA29c28e97c536e340b2ccf5455b082485c1c86c7f6225a9abf0a25002050cfa90

### CHAMP_CLOSE_ONE
EN: One Bonus Life
FR: Une vie en bonus
DE: Ein Extraleben
Routes: [{"kind": "CCRESULT_life_delta", "star_values": [4], "style": 14, "font": "FONT_ORNATE"}]
Source: extracted/jam/global_en/strings.inf byte166234 / lineSHAaee590eb48c4af6d0f8f8eac8f913b16470cb207fdba861eca79ca2510fe7942

### CHAMP_CLOSE_TWO
EN: Two Bonus Lives
FR: Deux vies en bonus
DE: Zwei Extraleben
Routes: [{"kind": "CCRESULT_life_delta", "star_values": [5], "style": 14, "font": "FONT_ORNATE"}]
Source: extracted/jam/global_en/strings.inf byte166306 / lineSHAdc1ee4fc0a807b0d2d514768309b48caede1299e1229f12c285747364c8a01d7

### NC_TRAINING_FAILURE
EN: To move forward\nin the present,\nyou must learn\nfrom your past.\n
FR: Pour avancer\ndans le présent,\nvous devez apprendre\nde votre passé.\n
DE: Um in der Gegenwart\nweiterzukommen,\nmuss man aus der\nVergangenheit lernen.\n
Routes: [{"kind": "SINGLESTAT_no_first_stat_stage7", "style": 28, "font": "FONT_ORNATE"}]
Source: extracted/jam/global_en/strings.inf byte166380 / lineSHAfdcf155b7f0bf958b9c0fac36384dfd4aa06b398935e327078c7950dcd52b614

## Full functional screen inventory
- extracted/jam/front_end_de/aitestfinalresults.fes SHA 3796e0ddcfb9effeef1759694b72ebc610e38869d80605604bfcf7433041e8de
- extracted/jam/front_end_de/aitestresults.fes SHA a1b88ae3038fe15a7732274a0af4bec02cae0c205adaf061efdebcc71c2e9869
- extracted/jam/front_end_de/battlefinalresults.fes SHA 1394e8806bfe70a49d797e37a3febe9cbb2ea28b84f148df5385d69d6f2e0b71
- extracted/jam/front_end_de/battlefinalresultsdel.fes SHA 425dbbd07b7da9e1d9eab1f024f92af8508481a1cb3098207367544b5202980b
- extracted/jam/front_end_de/battlefinalstats.fes SHA 0bd306a5ceed97c18b06761ace60af064a016760406394a461f24a7967ccf8f0
- extracted/jam/front_end_de/battlefinalstatsdel.fes SHA 5f7b27e62d22d8f163fc6a37cd77720634ca70cd34d77887a47941fdb55b57d8
- extracted/jam/front_end_de/battleresults.fes SHA 10c0fd491ffdddd66433c189d189078c2d663539aac0be9a9d951a9b2842f582
- extracted/jam/front_end_de/battleresultsdel.fes SHA 0a63c46d7a6ed1e51b1b7916ba1732942c16ff690dd1ef72b8c71a844b8d19ba
- extracted/jam/front_end_de/battleresultsdelsd.fes SHA 88e4dd466e0b24895a8fbc7416eb50549849518c929e36f62694eaad634fb432
- extracted/jam/front_end_de/battleresultssd.fes SHA 6923c8f071482c51ef398e476b868fc0d5d84b054068c8b8b6f0f5f7f3fd5b33
- extracted/jam/front_end_de/battleskiptosuddendeath.fes SHA eaf69cfdc67c9a7f158ab899d27c9d0739bd8a35546931656476101369b20cc1
- extracted/jam/front_end_de/battlestats.fes SHA bc75416479a5c1a72a54e44a6da0e8498099a99e839bd2d8dd46dbc369559ef6
- extracted/jam/front_end_de/battlestatsdel.fes SHA 2842a833dcfa4e6be5361217d647af95c7e7a7f4f6140d3320ecbe4dbd507c9e
- extracted/jam/front_end_de/battlestatsdelsd.fes SHA e4496d26e58634b871590b356da0f0e722d86d45f698a229bf898f67b79f3d30
- extracted/jam/front_end_de/battlestatssd.fes SHA 69303027cec41f34c71862b5a74b6fbf2d2d9d0bc6bd1f95c2f41fd53532d708
- extracted/jam/front_end_de/champintro.fes SHA 56f987809ca01183df063b3907bc0cda9c194ee1e17c82f84e62ac13735dafde
- extracted/jam/front_end_de/champlevel.fes SHA 85b6607c64c03cbe79761cd2fe4e36e12ba296b4f07bc6d0fb679376901b0a61
- extracted/jam/front_end_de/champresultsclosing.fes SHA bbb83783ee54f3a9ef29f03932fdec821c75fd0e78c06417ed5f8c59930fe2f6
- extracted/jam/front_end_de/champresultsdeleted.fes SHA c54efe4a2147478b6b2ce024b4f2362e3310073b308c47eb80f25b6a85feaec2
- extracted/jam/front_end_de/champresultsfinal.fes SHA 450583b624a48b28dc7e04f271bd8f2418cc36922cdc987677206945abe0c3ce
- extracted/jam/front_end_de/champresultsfirstquit.fes SHA dc6cf03a7e7f4303411d46434f0fa142bc61a840f848d4931aa8084450e92547
- extracted/jam/front_end_de/champresultsmain.fes SHA 7a95550144df8f5120dfc6946917a4dc51afcfa3d3aa402289a59fb9546989d9
- extracted/jam/front_end_de/champskiptosuddendeath.fes SHA 56a9d0a84a66ece7fc779ac89ced56deaaef4595072a73b625e080bce82d4ce2
- extracted/jam/front_end_de/champstatsdel.fes SHA 08b4e094740b46fea2cf3a23083dc87b844f52b2ef00ef61fa3efacc7ecb80f1
- extracted/jam/front_end_de/champstatsfinal.fes SHA 7aeff5e49b3c9f458932ff78b35fc77a7b0581be2b29c11cd416ce109a24fc06
- extracted/jam/front_end_de/champstatsmain.fes SHA e0878d05f879c78c38c6739590348dd45173a62456997e8b6673e987b40841dd
- extracted/jam/front_end_de/storydetails.fes SHA 46427f1a50a930197fc57b0dda130c46084832c3bd680578e87e56a6dc15ffd2
- extracted/jam/front_end_de/storyresults.fes SHA 14084f116eb99980f633d23c31fcbc2105fba96aedfb262a138b5da73f2660ef
- extracted/jam/front_end_de/storyresultsfinish.fes SHA 59fddf62a501ad7ea03d413cba8ce38557eaf6f37f7b583e7c9462d9fc07d210
- extracted/jam/front_end_de/storyresultswin.fes SHA ce10c07f0806301f41b82b46215594f683f022d055438e20cbeef787a33587d1
- extracted/jam/front_end_de/testresults.fes SHA 14d0e3e68b6007ad9a0e540da48136f30a438334c6fb49a481f74caf13880570
- extracted/jam/front_end_de/trainresultfail.fes SHA 9acd72c1c45c78a8f5ea6cc621bce02f4cfbf1bd7a3cae3c1451229b690c340d
- extracted/jam/front_end_de/trainresultfinalwin.fes SHA 3670125f3e030fb2b1a6c76f27fe561549bc7dad87824d6a65f5adcefb844e5d
- extracted/jam/front_end_de/trainresultwin.fes SHA f6879e792f169a97ee25be4c8ba60baacaa8366e2e611c5143dda88f1afd1998
- extracted/jam/front_end_de/varietyfinalresultsfail.fes SHA 519b485269dd474e1d171a897888310b23d25b0515d7250554dbb922ca49f4a9
- extracted/jam/front_end_de/varietyfinalresultswin.fes SHA 9760d315fb9ffceedde60e30debae341a24a55864d5a3418c83a83f83c1e1ccc
- extracted/jam/front_end_de/varietylevel.fes SHA 5c7b29d9ad52f8a71012dc5e0d7792ddef2aeb8f2167dd4c177118f39e97ba8a
- extracted/jam/front_end_de/varietyresultsfail.fes SHA 979995b82c1aa3afb7c24b862a2de5b82d33ae0d6d815d3697fe8855c7becaaf
- extracted/jam/front_end_de/varietyresultswin.fes SHA 4088e0c08e312c65fda71513ce7d77f6c014723f9e1dfccfbe5e8c720e5aa919
- extracted/jam/front_end_en/aitestfinalresults.fes SHA 3796e0ddcfb9effeef1759694b72ebc610e38869d80605604bfcf7433041e8de
- extracted/jam/front_end_en/aitestresults.fes SHA a1b88ae3038fe15a7732274a0af4bec02cae0c205adaf061efdebcc71c2e9869
- extracted/jam/front_end_en/battlefinalresults.fes SHA 1394e8806bfe70a49d797e37a3febe9cbb2ea28b84f148df5385d69d6f2e0b71
- extracted/jam/front_end_en/battlefinalresultsdel.fes SHA 425dbbd07b7da9e1d9eab1f024f92af8508481a1cb3098207367544b5202980b
- extracted/jam/front_end_en/battlefinalstats.fes SHA 0bd306a5ceed97c18b06761ace60af064a016760406394a461f24a7967ccf8f0
- extracted/jam/front_end_en/battlefinalstatsdel.fes SHA 5f7b27e62d22d8f163fc6a37cd77720634ca70cd34d77887a47941fdb55b57d8
- extracted/jam/front_end_en/battleresults.fes SHA 10c0fd491ffdddd66433c189d189078c2d663539aac0be9a9d951a9b2842f582
- extracted/jam/front_end_en/battleresultsdel.fes SHA 0a63c46d7a6ed1e51b1b7916ba1732942c16ff690dd1ef72b8c71a844b8d19ba
- extracted/jam/front_end_en/battleresultsdelsd.fes SHA 88e4dd466e0b24895a8fbc7416eb50549849518c929e36f62694eaad634fb432
- extracted/jam/front_end_en/battleresultssd.fes SHA 6923c8f071482c51ef398e476b868fc0d5d84b054068c8b8b6f0f5f7f3fd5b33
- extracted/jam/front_end_en/battleskiptosuddendeath.fes SHA eaf69cfdc67c9a7f158ab899d27c9d0739bd8a35546931656476101369b20cc1
- extracted/jam/front_end_en/battlestats.fes SHA bc75416479a5c1a72a54e44a6da0e8498099a99e839bd2d8dd46dbc369559ef6
- extracted/jam/front_end_en/battlestatsdel.fes SHA 2842a833dcfa4e6be5361217d647af95c7e7a7f4f6140d3320ecbe4dbd507c9e
- extracted/jam/front_end_en/battlestatsdelsd.fes SHA e4496d26e58634b871590b356da0f0e722d86d45f698a229bf898f67b79f3d30
- extracted/jam/front_end_en/battlestatssd.fes SHA 69303027cec41f34c71862b5a74b6fbf2d2d9d0bc6bd1f95c2f41fd53532d708
- extracted/jam/front_end_en/champintro.fes SHA 56f987809ca01183df063b3907bc0cda9c194ee1e17c82f84e62ac13735dafde
- extracted/jam/front_end_en/champlevel.fes SHA 85b6607c64c03cbe79761cd2fe4e36e12ba296b4f07bc6d0fb679376901b0a61
- extracted/jam/front_end_en/champresultsclosing.fes SHA bbb83783ee54f3a9ef29f03932fdec821c75fd0e78c06417ed5f8c59930fe2f6
- extracted/jam/front_end_en/champresultsdeleted.fes SHA c54efe4a2147478b6b2ce024b4f2362e3310073b308c47eb80f25b6a85feaec2
- extracted/jam/front_end_en/champresultsfinal.fes SHA 450583b624a48b28dc7e04f271bd8f2418cc36922cdc987677206945abe0c3ce
- extracted/jam/front_end_en/champresultsfirstquit.fes SHA dc6cf03a7e7f4303411d46434f0fa142bc61a840f848d4931aa8084450e92547
- extracted/jam/front_end_en/champresultsmain.fes SHA 7a95550144df8f5120dfc6946917a4dc51afcfa3d3aa402289a59fb9546989d9
- extracted/jam/front_end_en/champskiptosuddendeath.fes SHA 56a9d0a84a66ece7fc779ac89ced56deaaef4595072a73b625e080bce82d4ce2
- extracted/jam/front_end_en/champstatsdel.fes SHA 08b4e094740b46fea2cf3a23083dc87b844f52b2ef00ef61fa3efacc7ecb80f1
- extracted/jam/front_end_en/champstatsfinal.fes SHA 7aeff5e49b3c9f458932ff78b35fc77a7b0581be2b29c11cd416ce109a24fc06
- extracted/jam/front_end_en/champstatsmain.fes SHA e0878d05f879c78c38c6739590348dd45173a62456997e8b6673e987b40841dd
- extracted/jam/front_end_en/storydetails.fes SHA 46427f1a50a930197fc57b0dda130c46084832c3bd680578e87e56a6dc15ffd2
- extracted/jam/front_end_en/storyresults.fes SHA 14084f116eb99980f633d23c31fcbc2105fba96aedfb262a138b5da73f2660ef
- extracted/jam/front_end_en/storyresultsfinish.fes SHA 59fddf62a501ad7ea03d413cba8ce38557eaf6f37f7b583e7c9462d9fc07d210
- extracted/jam/front_end_en/storyresultswin.fes SHA ce10c07f0806301f41b82b46215594f683f022d055438e20cbeef787a33587d1
- extracted/jam/front_end_en/testresults.fes SHA 14d0e3e68b6007ad9a0e540da48136f30a438334c6fb49a481f74caf13880570
- extracted/jam/front_end_en/trainresultfail.fes SHA 9acd72c1c45c78a8f5ea6cc621bce02f4cfbf1bd7a3cae3c1451229b690c340d
- extracted/jam/front_end_en/trainresultfinalwin.fes SHA 3670125f3e030fb2b1a6c76f27fe561549bc7dad87824d6a65f5adcefb844e5d
- extracted/jam/front_end_en/trainresultwin.fes SHA f6879e792f169a97ee25be4c8ba60baacaa8366e2e611c5143dda88f1afd1998
- extracted/jam/front_end_en/varietyfinalresultsfail.fes SHA 519b485269dd474e1d171a897888310b23d25b0515d7250554dbb922ca49f4a9
- extracted/jam/front_end_en/varietyfinalresultswin.fes SHA 9760d315fb9ffceedde60e30debae341a24a55864d5a3418c83a83f83c1e1ccc
- extracted/jam/front_end_en/varietylevel.fes SHA 5c7b29d9ad52f8a71012dc5e0d7792ddef2aeb8f2167dd4c177118f39e97ba8a
- extracted/jam/front_end_en/varietyresultsfail.fes SHA 979995b82c1aa3afb7c24b862a2de5b82d33ae0d6d815d3697fe8855c7becaaf
- extracted/jam/front_end_en/varietyresultswin.fes SHA 4088e0c08e312c65fda71513ce7d77f6c014723f9e1dfccfbe5e8c720e5aa919
- extracted/jam/front_end_fr/aitestfinalresults.fes SHA 3796e0ddcfb9effeef1759694b72ebc610e38869d80605604bfcf7433041e8de
- extracted/jam/front_end_fr/aitestresults.fes SHA a1b88ae3038fe15a7732274a0af4bec02cae0c205adaf061efdebcc71c2e9869
- extracted/jam/front_end_fr/battlefinalresults.fes SHA 1394e8806bfe70a49d797e37a3febe9cbb2ea28b84f148df5385d69d6f2e0b71
- extracted/jam/front_end_fr/battlefinalresultsdel.fes SHA 425dbbd07b7da9e1d9eab1f024f92af8508481a1cb3098207367544b5202980b
- extracted/jam/front_end_fr/battlefinalstats.fes SHA 0bd306a5ceed97c18b06761ace60af064a016760406394a461f24a7967ccf8f0
- extracted/jam/front_end_fr/battlefinalstatsdel.fes SHA 5f7b27e62d22d8f163fc6a37cd77720634ca70cd34d77887a47941fdb55b57d8
- extracted/jam/front_end_fr/battleresults.fes SHA 10c0fd491ffdddd66433c189d189078c2d663539aac0be9a9d951a9b2842f582
- extracted/jam/front_end_fr/battleresultsdel.fes SHA 0a63c46d7a6ed1e51b1b7916ba1732942c16ff690dd1ef72b8c71a844b8d19ba
- extracted/jam/front_end_fr/battleresultsdelsd.fes SHA 88e4dd466e0b24895a8fbc7416eb50549849518c929e36f62694eaad634fb432
- extracted/jam/front_end_fr/battleresultssd.fes SHA 6923c8f071482c51ef398e476b868fc0d5d84b054068c8b8b6f0f5f7f3fd5b33
- extracted/jam/front_end_fr/battleskiptosuddendeath.fes SHA eaf69cfdc67c9a7f158ab899d27c9d0739bd8a35546931656476101369b20cc1
- extracted/jam/front_end_fr/battlestats.fes SHA bc75416479a5c1a72a54e44a6da0e8498099a99e839bd2d8dd46dbc369559ef6
- extracted/jam/front_end_fr/battlestatsdel.fes SHA 2842a833dcfa4e6be5361217d647af95c7e7a7f4f6140d3320ecbe4dbd507c9e
- extracted/jam/front_end_fr/battlestatsdelsd.fes SHA e4496d26e58634b871590b356da0f0e722d86d45f698a229bf898f67b79f3d30
- extracted/jam/front_end_fr/battlestatssd.fes SHA 69303027cec41f34c71862b5a74b6fbf2d2d9d0bc6bd1f95c2f41fd53532d708
- extracted/jam/front_end_fr/champintro.fes SHA 56f987809ca01183df063b3907bc0cda9c194ee1e17c82f84e62ac13735dafde
- extracted/jam/front_end_fr/champlevel.fes SHA 85b6607c64c03cbe79761cd2fe4e36e12ba296b4f07bc6d0fb679376901b0a61
- extracted/jam/front_end_fr/champresultsclosing.fes SHA bbb83783ee54f3a9ef29f03932fdec821c75fd0e78c06417ed5f8c59930fe2f6
- extracted/jam/front_end_fr/champresultsdeleted.fes SHA c54efe4a2147478b6b2ce024b4f2362e3310073b308c47eb80f25b6a85feaec2
- extracted/jam/front_end_fr/champresultsfinal.fes SHA 450583b624a48b28dc7e04f271bd8f2418cc36922cdc987677206945abe0c3ce
- extracted/jam/front_end_fr/champresultsfirstquit.fes SHA dc6cf03a7e7f4303411d46434f0fa142bc61a840f848d4931aa8084450e92547
- extracted/jam/front_end_fr/champresultsmain.fes SHA 7a95550144df8f5120dfc6946917a4dc51afcfa3d3aa402289a59fb9546989d9
- extracted/jam/front_end_fr/champskiptosuddendeath.fes SHA 56a9d0a84a66ece7fc779ac89ced56deaaef4595072a73b625e080bce82d4ce2
- extracted/jam/front_end_fr/champstatsdel.fes SHA 08b4e094740b46fea2cf3a23083dc87b844f52b2ef00ef61fa3efacc7ecb80f1
- extracted/jam/front_end_fr/champstatsfinal.fes SHA 7aeff5e49b3c9f458932ff78b35fc77a7b0581be2b29c11cd416ce109a24fc06
- extracted/jam/front_end_fr/champstatsmain.fes SHA e0878d05f879c78c38c6739590348dd45173a62456997e8b6673e987b40841dd
- extracted/jam/front_end_fr/storydetails.fes SHA 46427f1a50a930197fc57b0dda130c46084832c3bd680578e87e56a6dc15ffd2
- extracted/jam/front_end_fr/storyresults.fes SHA 14084f116eb99980f633d23c31fcbc2105fba96aedfb262a138b5da73f2660ef
- extracted/jam/front_end_fr/storyresultsfinish.fes SHA 59fddf62a501ad7ea03d413cba8ce38557eaf6f37f7b583e7c9462d9fc07d210
- extracted/jam/front_end_fr/storyresultswin.fes SHA ce10c07f0806301f41b82b46215594f683f022d055438e20cbeef787a33587d1
- extracted/jam/front_end_fr/testresults.fes SHA 14d0e3e68b6007ad9a0e540da48136f30a438334c6fb49a481f74caf13880570
- extracted/jam/front_end_fr/trainresultfail.fes SHA 9acd72c1c45c78a8f5ea6cc621bce02f4cfbf1bd7a3cae3c1451229b690c340d
- extracted/jam/front_end_fr/trainresultfinalwin.fes SHA 3670125f3e030fb2b1a6c76f27fe561549bc7dad87824d6a65f5adcefb844e5d
- extracted/jam/front_end_fr/trainresultwin.fes SHA f6879e792f169a97ee25be4c8ba60baacaa8366e2e611c5143dda88f1afd1998
- extracted/jam/front_end_fr/varietyfinalresultsfail.fes SHA 519b485269dd474e1d171a897888310b23d25b0515d7250554dbb922ca49f4a9
- extracted/jam/front_end_fr/varietyfinalresultswin.fes SHA 9760d315fb9ffceedde60e30debae341a24a55864d5a3418c83a83f83c1e1ccc
- extracted/jam/front_end_fr/varietylevel.fes SHA 5c7b29d9ad52f8a71012dc5e0d7792ddef2aeb8f2167dd4c177118f39e97ba8a
- extracted/jam/front_end_fr/varietyresultsfail.fes SHA 979995b82c1aa3afb7c24b862a2de5b82d33ae0d6d815d3697fe8855c7becaaf
- extracted/jam/front_end_fr/varietyresultswin.fes SHA 4088e0c08e312c65fda71513ce7d77f6c014723f9e1dfccfbe5e8c720e5aa919
- extracted/jam/global_de/battleinstructions.fes SHA f36838271b7da9e76f2950ddf830b67491940f622706064a2aa57f4f17fda613
- extracted/jam/global_de/battleslydeath.fes SHA a4693ed0da900c315ebd0fb9189ebd8583e036c672596e0b3bf16609244a0d4f
- extracted/jam/global_de/champinstructions.fes SHA 943545d64e09b9e4600680cbdb8c154f43bdee629440b4eee1a2de748511ad90
- extracted/jam/global_de/champslydeath.fes SHA 606839cb6ac7866a50b66ef1c76b56ec52dcbb1fde8dcc5c34c9da06db851542
- extracted/jam/global_de/storyinitial.fes SHA 342d62d3fae17db72799574c26586727980b3a2929f8f79a0efabd27f82dfb9a
- extracted/jam/global_de/trainingintrocombat.fes SHA 763256441b033aabdfa48854f597a0b1a5ecb3bafaad1837cac5b51a6183fdcb
- extracted/jam/global_de/trainingintrofree.fes SHA 2ba226a79826f1aec9729bd5d13b44c7afd4a1059e4d55d013ac78a46f86baec
- extracted/jam/global_de/varietyinitial.fes SHA b48926376f01c9241f58cbbf4d5b27977e3bed397beafeb2de2db869976ce03e
- extracted/jam/global_en/battleinstructions.fes SHA f36838271b7da9e76f2950ddf830b67491940f622706064a2aa57f4f17fda613
- extracted/jam/global_en/battleslydeath.fes SHA a4693ed0da900c315ebd0fb9189ebd8583e036c672596e0b3bf16609244a0d4f
- extracted/jam/global_en/champinstructions.fes SHA 943545d64e09b9e4600680cbdb8c154f43bdee629440b4eee1a2de748511ad90
- extracted/jam/global_en/champslydeath.fes SHA 606839cb6ac7866a50b66ef1c76b56ec52dcbb1fde8dcc5c34c9da06db851542
- extracted/jam/global_en/storyinitial.fes SHA 342d62d3fae17db72799574c26586727980b3a2929f8f79a0efabd27f82dfb9a
- extracted/jam/global_en/trainingintrocombat.fes SHA 763256441b033aabdfa48854f597a0b1a5ecb3bafaad1837cac5b51a6183fdcb
- extracted/jam/global_en/trainingintrofree.fes SHA 2ba226a79826f1aec9729bd5d13b44c7afd4a1059e4d55d013ac78a46f86baec
- extracted/jam/global_en/varietyinitial.fes SHA b48926376f01c9241f58cbbf4d5b27977e3bed397beafeb2de2db869976ce03e
- extracted/jam/global_fr/battleinstructions.fes SHA f36838271b7da9e76f2950ddf830b67491940f622706064a2aa57f4f17fda613
- extracted/jam/global_fr/battleslydeath.fes SHA a4693ed0da900c315ebd0fb9189ebd8583e036c672596e0b3bf16609244a0d4f
- extracted/jam/global_fr/champinstructions.fes SHA 943545d64e09b9e4600680cbdb8c154f43bdee629440b4eee1a2de748511ad90
- extracted/jam/global_fr/champslydeath.fes SHA 606839cb6ac7866a50b66ef1c76b56ec52dcbb1fde8dcc5c34c9da06db851542
- extracted/jam/global_fr/storyinitial.fes SHA 342d62d3fae17db72799574c26586727980b3a2929f8f79a0efabd27f82dfb9a
- extracted/jam/global_fr/trainingintrocombat.fes SHA 763256441b033aabdfa48854f597a0b1a5ecb3bafaad1837cac5b51a6183fdcb
- extracted/jam/global_fr/trainingintrofree.fes SHA 2ba226a79826f1aec9729bd5d13b44c7afd4a1059e4d55d013ac78a46f86baec
- extracted/jam/global_fr/varietyinitial.fes SHA b48926376f01c9241f58cbbf4d5b27977e3bed397beafeb2de2db869976ce03e

Full EN/FR/DE screen bytes, attributes, neighboring strings, style templates, stat table, bounded instructions, jump tables and source guards are in context.json. Numeric/counter evidence is in value_trace/value_context.json and its readable report. This package does not authorize source correction or select a translation.
