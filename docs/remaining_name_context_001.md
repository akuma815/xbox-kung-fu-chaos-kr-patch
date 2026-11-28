# Remaining character and level-name context 001

## Result

113 unhandled source-table name records: 18 character labels, 54 paired level titles, 27 miniseries titles and 14 save aliases. All are absent from draft_worklist_005 (170 authored records). No translation was written.

The strongest next bounded package is 26 records: nine full/short character-name pairs and four formatted/plain training-title pairs. This is a proposal, not wording approval or permission to merge.

The JSON companion preserves all raw source lines, exact IDs, language offsets/hashes, FES tags, TXT contexts and rechecked XBE key/pointer byte coordinates. Complete strings below keep literal \n and scale tokens.

## Findings and uncertainties

- All nine full names and all short labels retain the same spelling in EN/FR/DE. FES biography titles explicitly reference PLAYER_* names; selection cursortext references IDS_PLAYER_*_SHORT. Do not count gamevalue enum selectors as proof of text display.
- Internal LAM/SPANKY/CHIKI/ANG_WU are not alternate on-screen names. The source names are Master Sho-Yu/Candi Roll/Monkey/Shao Ting. XUITAN player keys use XUI miniseries keys; ANG_WU player keys use SHAO miniseries keys and WU locks. Their pointer neighborhoods are recorded, but the dispatch has not been executed.
- Xui is spelled Xui, not Xiu. Source text does not settle Korean pronunciation. Captain Won Ton is spaced exactly this way; pronunciation/loanword choice and the food-name joke are human decisions. Chop & Styx is the paired full name, with only Chop in the short field. The earlier character-name report documents bio/role distinctions and the limited Korean press evidence for Shao Ting.
- All 27 IDS_/TIT_ pairs match after removing only scale tokens and replacing literal newline escapes with spaces. This proves a textual pairing, not a shared layout or a license to copy scale/newlines between consumers.
- The XBE has parallel 40-slot observations at file offsets 0x34F978 (asset strings), 0x34FA18 (IDS titles), 0x34FAB8 (TIT titles), with a null sentinel at slot39. Slot18 pairs dojo_deleted_scene with WAREHOUSE_MAIN. Slot20 pairs warehouse with WAREHOUSE_DELETED. Do not derive display names from asset folders.
- Slot23 points to IDS_DOJO_DELETED_TITLE and TIT_DOJO_DELETED_TITLE with mystic. Neither key exists in the canonical English table. They remain unresolved, not dead, excluded, or new authored translation rows. The 27 title pairs are not an all-level denominator.
- Seal of Destiny is animal-related in the same-disc FR Phoque du destin / DE Robbe des Schicksals comparison. The English closing-scene description says Rescue The Drowning Actors! This supports the animal sense over a stamp/seal, but does not settle Korean title/joke wording.
- Close Encounter of the Worst Kind is singular in the title pair, while LOCK_GAME_CHAMPIONSHIP says Close Encounters Of The Worst Kind. Keep the original discrepancy visible when coordinating an adopted title; do not edit protected source strings.
- The film-title spoofs (Fry Hard, Enter the Dino, Tomb Robber and others) need consistent title adaptation decisions. FR/DE demonstrate different adaptations, not an authorized Korean film-title mapping.
- The Way of the Swift Strike has description Learn To "Counter" Attacks With Quickness! Do not equate it automatically to the generic fast-attack action. Basic/Advanced Combo title pairs should align with existing training draft terminology.
- Miniseries titles encode difficulty in parentheses and literal newline tokens. IDS_VARIETY_SHAO_TITLE_2 contains (HARD ) with a trailing space inside the parentheses. Preserve that source evidence and separately review target layout.
- The compact UI appendix covers 28 common remaining candidates. Start/Play Reel/Select a Character have direct text-facing FES links; Play, game-speed and difficulty labels lack exact XBE/FES keys in the scanned catalog. They remain candidates requiring dynamic consumer tracing, not unused strings.

## Recommended next package: 26 exact originals

- `global_en:PLAYER_LAM` = `Master Sho-Yu`
- `global_en:IDS_PLAYER_LAM_SHORT` = `Sho-Yu`
- `global_en:PLAYER_NINJA` = `Ninja Fu Hiya`
- `global_en:IDS_PLAYER_NINJA_SHORT` = `Ninja`
- `global_en:PLAYER_CHOP` = `Chop & Styx`
- `global_en:IDS_PLAYER_CHOP_SHORT` = `Chop`
- `global_en:PLAYER_SPANKY` = `Candi Roll`
- `global_en:IDS_PLAYER_SPANKY_SHORT` = `Candi`
- `global_en:PLAYER_LUCY` = `Lucy Cannon`
- `global_en:IDS_PLAYER_LUCY_SHORT` = `Lucy`
- `global_en:PLAYER_CHIKI` = `Monkey`
- `global_en:IDS_PLAYER_CHIKI_SHORT` = `Monkey`
- `global_en:PLAYER_CAPTAIN` = `Captain Won Ton`
- `global_en:IDS_PLAYER_CAPTAIN_SHORT` = `Captain`
- `global_en:PLAYER_XUITAN` = `Xui Tan Sour`
- `global_en:IDS_PLAYER_XUITAN_SHORT` = `Xui`
- `global_en:PLAYER_ANG_WU` = `Shao Ting`
- `global_en:IDS_PLAYER_ANG_WU_SHORT` = `Ting`
- `global_en:IDS_NC_TRAIN_1_TITLE` = `<0.9>The Way of the\nBasic\nCombo`
- `global_en:TIT_NC_TRAIN_1_TITLE` = `The Way of the Basic Combo`
- `global_en:IDS_NC_TRAIN_2_TITLE` = `<0.9>The Way of the\nTerrible\nTaunt`
- `global_en:TIT_NC_TRAIN_2_TITLE` = `The Way of the Terrible Taunt`
- `global_en:IDS_NC_TRAIN_3_TITLE` = `<0.9>The Way of the\nSwift\nStrike`
- `global_en:TIT_NC_TRAIN_3_TITLE` = `The Way of the Swift Strike`
- `global_en:IDS_NC_TRAIN_4_TITLE` = `<0.9>The Way of the\nAdvanced\nCombo`
- `global_en:TIT_NC_TRAIN_4_TITLE` = `The Way of the Advanced Combo`

## All character labels

### global_en:PLAYER_LAM

- EN: `Master Sho-Yu`
- FR: `Master Sho-Yu`
- DE: `Master Sho-Yu`
- Evidence: display FES 1, enum/other FES 20, TXT lexical 0, XBE exact-key occurrences 1. Examples: extracted/jam/front_end_en/specialcasttextlam.fes:2 SCREEN.title

### global_en:IDS_PLAYER_LAM_SHORT

- EN: `Sho-Yu`
- FR: `Sho-Yu`
- DE: `Sho-Yu`
- Evidence: display FES 20, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0. Examples: extracted/jam/front_end_en/battlecharacters.fes:5 OPTION.cursortext; extracted/jam/front_end_en/battlecharacters.fes:26 OPTION.cursortext

### global_en:PLAYER_NINJA

- EN: `Ninja Fu Hiya`
- FR: `Ninja Fu Hiya`
- DE: `Ninja Fu Hiya`
- Evidence: display FES 1, enum/other FES 20, TXT lexical 0, XBE exact-key occurrences 1. Examples: extracted/jam/front_end_en/specialcasttextninja.fes:2 SCREEN.title

### global_en:IDS_PLAYER_NINJA_SHORT

- EN: `Ninja`
- FR: `Ninja`
- DE: `Ninja`
- Evidence: display FES 20, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0. Examples: extracted/jam/front_end_en/battlecharacters.fes:7 OPTION.cursortext; extracted/jam/front_end_en/battlecharacters.fes:28 OPTION.cursortext

### global_en:PLAYER_CHOP

- EN: `Chop & Styx`
- FR: `Chop & Styx`
- DE: `Chop & Styx`
- Evidence: display FES 1, enum/other FES 20, TXT lexical 0, XBE exact-key occurrences 1. Examples: extracted/jam/front_end_en/specialcasttextchop.fes:2 SCREEN.title

### global_en:IDS_PLAYER_CHOP_SHORT

- EN: `Chop`
- FR: `Chop`
- DE: `Chop`
- Evidence: display FES 20, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0. Examples: extracted/jam/front_end_en/battlecharacters.fes:11 OPTION.cursortext; extracted/jam/front_end_en/battlecharacters.fes:32 OPTION.cursortext

### global_en:PLAYER_SPANKY

- EN: `Candi Roll`
- FR: `Candi Roll`
- DE: `Candi Roll`
- Evidence: display FES 1, enum/other FES 20, TXT lexical 0, XBE exact-key occurrences 1. Examples: extracted/jam/front_end_en/specialcasttextspanky.fes:2 SCREEN.title

### global_en:IDS_PLAYER_SPANKY_SHORT

- EN: `Candi`
- FR: `Candi`
- DE: `Candi`
- Evidence: display FES 20, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0. Examples: extracted/jam/front_end_en/battlecharacters.fes:17 OPTION.cursortext; extracted/jam/front_end_en/battlecharacters.fes:38 OPTION.cursortext

### global_en:PLAYER_LUCY

- EN: `Lucy Cannon`
- FR: `Lucy Cannon`
- DE: `Lucy Cannon`
- Evidence: display FES 1, enum/other FES 20, TXT lexical 0, XBE exact-key occurrences 1. Examples: extracted/jam/front_end_en/specialcasttextlucy.fes:2 SCREEN.title

### global_en:IDS_PLAYER_LUCY_SHORT

- EN: `Lucy`
- FR: `Lucy`
- DE: `Lucy`
- Evidence: display FES 20, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0. Examples: extracted/jam/front_end_en/battlecharacters.fes:15 OPTION.cursortext; extracted/jam/front_end_en/battlecharacters.fes:36 OPTION.cursortext

### global_en:PLAYER_CHIKI

- EN: `Monkey`
- FR: `Monkey`
- DE: `Monkey`
- Evidence: display FES 1, enum/other FES 20, TXT lexical 0, XBE exact-key occurrences 1. Examples: extracted/jam/front_end_en/specialcasttextchiki.fes:2 SCREEN.title

### global_en:IDS_PLAYER_CHIKI_SHORT

- EN: `Monkey`
- FR: `Monkey`
- DE: `Monkey`
- Evidence: display FES 20, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0. Examples: extracted/jam/front_end_en/battlecharacters.fes:9 OPTION.cursortext; extracted/jam/front_end_en/battlecharacters.fes:30 OPTION.cursortext

### global_en:PLAYER_CAPTAIN

- EN: `Captain Won Ton`
- FR: `Captain Won Ton`
- DE: `Captain Won Ton`
- Evidence: display FES 1, enum/other FES 20, TXT lexical 0, XBE exact-key occurrences 1. Examples: extracted/jam/front_end_en/specialcasttextcaptain.fes:2 SCREEN.title

### global_en:IDS_PLAYER_CAPTAIN_SHORT

- EN: `Captain`
- FR: `Captain`
- DE: `Captain`
- Evidence: display FES 20, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0. Examples: extracted/jam/front_end_en/battlecharacters.fes:19 OPTION.cursortext; extracted/jam/front_end_en/battlecharacters.fes:40 OPTION.cursortext

### global_en:PLAYER_XUITAN

- EN: `Xui Tan Sour`
- FR: `Xui Tan Sour`
- DE: `Xui Tan Sour`
- Evidence: display FES 1, enum/other FES 20, TXT lexical 0, XBE exact-key occurrences 1. Examples: extracted/jam/front_end_en/specialcasttextxui.fes:2 SCREEN.title

### global_en:IDS_PLAYER_XUITAN_SHORT

- EN: `Xui`
- FR: `Xui`
- DE: `Xui`
- Evidence: display FES 20, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0. Examples: extracted/jam/front_end_en/battlecharacters.fes:13 OPTION.cursortext; extracted/jam/front_end_en/battlecharacters.fes:34 OPTION.cursortext

### global_en:PLAYER_ANG_WU

- EN: `Shao Ting`
- FR: `Shao Ting`
- DE: `Shao Ting`
- Evidence: display FES 1, enum/other FES 20, TXT lexical 0, XBE exact-key occurrences 1. Examples: extracted/jam/front_end_en/specialcasttextwu.fes:2 SCREEN.title

### global_en:IDS_PLAYER_ANG_WU_SHORT

- EN: `Ting`
- FR: `Ting`
- DE: `Ting`
- Evidence: display FES 20, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0. Examples: extracted/jam/front_end_en/battlecharacters.fes:21 OPTION.cursortext; extracted/jam/front_end_en/battlecharacters.fes:42 OPTION.cursortext


## All formatted/plain level titles

### global_en:IDS_TITANIC_MAIN_TITLE

- EN: `Gigantic Crack`
- FR: `Naufrage\nTitanesque`
- DE: `Der ganz\ngroße Graben`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_TITANIC_MAIN_TITLE

- EN: `Gigantic Crack`
- FR: `Naufrage titanesque`
- DE: `Der ganz große Graben`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_TITANIC_CLOSING_TITLE

- EN: `Seal of Destiny`
- FR: `Phoque du destin`
- DE: `Robbe des\nSchicksals`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_TITANIC_CLOSING_TITLE

- EN: `Seal of Destiny`
- FR: `Phoque du destin`
- DE: `Robbe des Schicksals`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_TITANIC_DELETED_TITLE

- EN: `Big Trouble on\nLittle Iceberg`
- FR: `<0.7>Les aventures de\nJack la poisse dans\nles griffes de l'iceberg`
- DE: `Immer Ärger mit\nden Eisbergen`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_TITANIC_DELETED_TITLE

- EN: `Big Trouble on Little Iceberg`
- FR: `Les aventures de Jack la poisse dans les griffes de l'iceberg`
- DE: `Immer Ärger mit den Eisbergen`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_DINOSAUR_MAIN_TITLE

- EN: `Enter the Dino`
- FR: `Opération dino`
- DE: `Der Saurier mit\nder Todeskralle`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_DINOSAUR_MAIN_TITLE

- EN: `Enter the Dino`
- FR: `Opération dino`
- DE: `Der Saurier mit der Todeskralle`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_DINOSAUR_CLOSING_TITLE

- EN: `Climbing Fish,\nFalling Turtle`
- FR: `Poisson & Tortue`
- DE: `Fisch und\nSchildkröte`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_DINOSAUR_CLOSING_TITLE

- EN: `Climbing Fish, Falling Turtle`
- FR: `Poisson et tortue`
- DE: `Fisch & Schildkröte`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_DINOSAUR_DELETED_TITLE

- EN: `Fish of Fury`
- FR: `La fureur\ndu poisson`
- DE: `Todesfische\naus Schanghai`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_DINOSAUR_DELETED_TITLE

- EN: `Fish of Fury`
- FR: `La fureur du poisson`
- DE: `Todesfische aus Schanghai`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_SCIFI_MAIN_TITLE

- EN: `Revengeance Day`
- FR: `Vengeance Day`
- DE: `Revengeance Day`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_SCIFI_MAIN_TITLE

- EN: `Revengeance Day`
- FR: `Vengeance Day`
- DE: `Revengeance Day`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_SCIFI_CLOSING_TITLE

- EN: `<0.9>Invasion\nof the\nBrain Snatcher`
- FR: `<0.9>L'invasion\ndes pilleurs\nde cervelles`
- DE: `<0.9>Invasion\nder\nHirnfresser`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_SCIFI_CLOSING_TITLE

- EN: `Invasion of the Brain Snatcher`
- FR: `L'invasion des pilleurs de cervelles`
- DE: `Invasion der Hirnfresser`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_SCIFI_DELETED_TITLE

- EN: `<0.9>Close Encounter\nof the\nWorst Kind`
- FR: `<0.9>Rencontres\ndu\npire type`
- DE: `<0.9>Unheimliche\nBegegnung der\nübelsten Art`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_SCIFI_DELETED_TITLE

- EN: `Close Encounter of the Worst Kind`
- FR: `Rencontres du pire type`
- DE: `Unheimliche Begegnung der übelsten Art`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_ADVENTURE_MAIN_TITLE

- EN: `Night of the\nLiving Fog`
- FR: `La nuit du\nbrouillard vivant`
- DE: `Nacht des\nlebenden Nebels`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_ADVENTURE_MAIN_TITLE

- EN: `Night of the Living Fog`
- FR: `La nuit du brouillard vivant`
- DE: `Nacht des lebenden Nebels`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_ADVENTURE_CLOSING_TITLE

- EN: `Tomb Robber`
- FR: `Tombe pilleur`
- DE: `Grabräuber`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_ADVENTURE_CLOSING_TITLE

- EN: `Tomb Robber`
- FR: `Tombe pilleur`
- DE: `Grabräuber`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_ADVENTURE_DELETED_TITLE

- EN: `Fry Hard`
- FR: `Une minute en enfer`
- DE: `Schmor in\nder Hölle`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_ADVENTURE_DELETED_TITLE

- EN: `Fry Hard`
- FR: `Une minute en enfer`
- DE: `Schmor in der Hölle`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_FOREST_MAIN_TITLE

- EN: `<0.9>The Good, The Bad,\nand the\nUgly Princess`
- FR: `<0.9>Le bon, la brute\net\nl'horrible princesse`
- DE: `<0.9>Das Gute, das Böse\nund die\nhässliche Prinzessin`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_FOREST_MAIN_TITLE

- EN: `The Good, The Bad, and the Ugly Princess`
- FR: `Le bon, la brute et l'horrible princesse`
- DE: `Das Gute, das Böse und die hässliche Prinzessin`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_FOREST_CLOSING_TITLE

- EN: `To Catch\na Princess`
- FR: `Capturer une\nprincesse`
- DE: `<0.9>Eine\nPrinzessin\nfangen`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_FOREST_CLOSING_TITLE

- EN: `To Catch a Princess`
- FR: `Capturer une princesse`
- DE: `Eine Prinzessin fangen`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_FOREST_DELETED_TITLE

- EN: `<0.9>Four Poles\nand a\nPrincess`
- FR: `<0.9>Quatre mâts\net une\nprincesse`
- DE: `<0.9>Vier Stangen\nund eine\nPrinzessin`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_FOREST_DELETED_TITLE

- EN: `Four Poles and a Princess`
- FR: `Quatre mâts et une princesse`
- DE: `Vier Stangen und eine Prinzessin`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_KUNGFU_MAIN_TITLE

- EN: `<0.9>Legend of the\nDrunken\nBastards`
- FR: `<0.9>La légende des\nmaîtres\nivrognes`
- DE: `Legende der\nTrunkenbolde`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_KUNGFU_MAIN_TITLE

- EN: `Legend of the Drunken Bastards`
- FR: `La légende des maîtres ivrognes`
- DE: `Legende der Trunkenbolde`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_KUNGFU_CLOSING_TITLE

- EN: `A Few Good\nStuntmen`
- FR: `Les super\ncascadeurs`
- DE: `Eine Frage der\nStuntman-Ehre`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_KUNGFU_CLOSING_TITLE

- EN: `A Few Good Stuntmen`
- FR: `Les super cascadeurs`
- DE: `Eine Frage der Stuntman-Ehre`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_KUNGFU_DELETED_TITLE

- EN: `Waterwhirl`
- FR: `Tourbillon\naquatique`
- DE: `Wasserwirbel`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_KUNGFU_DELETED_TITLE

- EN: `Waterwhirl`
- FR: `Tourbillon aquatique`
- DE: `Wasserwirbel`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_WAREHOUSE_MAIN_TITLE

- EN: `Everybody's\na Critic`
- FR: `Tout le monde\nest un critique`
- DE: `Filmkritik für\nJedermann`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_WAREHOUSE_MAIN_TITLE

- EN: `Everybody's a Critic`
- FR: `Tout le monde est un critique`
- DE: `Filmkritik für Jedermann`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_WAREHOUSE_DELETED_TITLE

- EN: `Shao Ting's\nBig End`
- FR: `La main de\nfer de Shao`
- DE: `Das dicke Ende\nvon Shao Ting`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_WAREHOUSE_DELETED_TITLE

- EN: `Shao Ting's Big End`
- FR: `La main de fer de Shao`
- DE: `Das dicke Ende von Shao Ting`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_NC_SURVIVAL_1_TITLE

- EN: `Riot\non the Set!`
- FR: `Émeute sur\nle plateau`
- DE: `Krawall\nam Drehort!`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_NC_SURVIVAL_1_TITLE

- EN: `Riot on the Set!`
- FR: `Émeute sur le plateau !`
- DE: `Krawall am Drehort!`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_NC_SURVIVAL_2_TITLE

- EN: `<0.9>Lights!\nCamera!\nAttack!`
- FR: `<0.9>Lumières !\nCaméra !\nÀ l'attaque !`
- DE: `<0.9>Licht!\nKamera!\nAngriff!`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_NC_SURVIVAL_2_TITLE

- EN: `Lights! Camera! Attack!`
- FR: `Lumières ! Caméra ! À l'attaque !`
- DE: `Licht! Kamera! Angriff!`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_NC_SURVIVAL_3_TITLE

- EN: `Behind-The-Scenes\nBrawl`
- FR: `Bagarre en\ncoulisses`
- DE: `Keilerei hinter\nden Kulissen`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_NC_SURVIVAL_3_TITLE

- EN: `Behind-The-Scenes Brawl`
- FR: `Bagarre en coulisses`
- DE: `Keilerei hinter den Kulissen`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_NC_TRAIN_1_TITLE

- EN: `<0.9>The Way of the\nBasic\nCombo`
- FR: `<0.9>La voie du\ncombiné\nde base`
- DE: `<0.9>Die Kunst der\neinfachen\nKombination`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_NC_TRAIN_1_TITLE

- EN: `The Way of the Basic Combo`
- FR: `La voie du combiné de base`
- DE: `Die Kunst der einfachen Kombination`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_NC_TRAIN_2_TITLE

- EN: `<0.9>The Way of the\nTerrible\nTaunt`
- FR: `<0.9>La voie du\nterrible\npersiflage`
- DE: `<0.9>Die Kunst der\nschrecklichen\nVerhöhnung`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_NC_TRAIN_2_TITLE

- EN: `The Way of the Terrible Taunt`
- FR: `La voie du terrible persiflage`
- DE: `Die Kunst der schrecklichen Verhöhnung`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_NC_TRAIN_3_TITLE

- EN: `<0.9>The Way of the\nSwift\nStrike`
- FR: `<0.9>La voie de la\nfrappe\néclair`
- DE: `<0.9>Die Kunst des\nschnellen\nHiebs`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_NC_TRAIN_3_TITLE

- EN: `The Way of the Swift Strike`
- FR: `La voie de la frappe éclair`
- DE: `Die Kunst des schnellen Hiebs`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_NC_TRAIN_4_TITLE

- EN: `<0.9>The Way of the\nAdvanced\nCombo`
- FR: `<0.9>La voie du\ncombiné\navancé`
- DE: `<0.9>Die Kunst der\nschwierigen\nKombination`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:TIT_NC_TRAIN_4_TITLE

- EN: `The Way of the Advanced Combo`
- FR: `La voie du combiné avancé`
- DE: `Die Kunst der schwierigen Kombination`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.


## All miniseries titles

### global_en:IDS_VARIETY_LAM_TITLE_1

- EN: `Drunken Safety\n(EASY)`
- FR: `Sécurité d'ivrognes\n(FACILE)`
- DE: `<0.9>Betrunkene\nSicherheit\n(EINFACH)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_LAM_TITLE_2

- EN: `Icy Ninjas\n(EASY)`
- FR: `Ninjas de glace\n(FACILE)`
- DE: `Eisige Ninja\n(EINFACH)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_LAM_TITLE_3

- EN: `Mystic Chop\n(EASY)`
- FR: `Chop mystique\n(FACILE)`
- DE: `<0.9>Mystischer\nKarateschlag\n(EINFACH)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_NINJA_TITLE_1

- EN: `Mystic Shadows\n(EASY)`
- FR: `Ombres mystiques\n(FACILE)`
- DE: `<0.9>Geheimnisvolle\nSchatten\n(EINFACH)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_NINJA_TITLE_2

- EN: `Lunar Ninjas\n(EASY)`
- FR: `Ninjas lunaires\n(FACILE)`
- DE: `<0.9>Ninjas auf\ndem Mond\n(EINFACH)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_NINJA_TITLE_3

- EN: `Xui Barfight\n(EASY)`
- FR: `Bagarres de Xui\n(FACILE)`
- DE: `Xui-Kneipenkampf\n(EINFACH)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_CHOP_TITLE_1

- EN: `Quick Aliens\n(MEDIUM)`
- FR: `<0.9>Extraterrestres\nrapides\n(MOYEN)`
- DE: `Flinke Aliens\n(MITTEL)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_CHOP_TITLE_2

- EN: `Brotherly Tomb\n(MEDIUM)`
- FR: `Tombeau fraternel\n(MOYEN)`
- DE: `<0.9>Brüderliche\nGrabkammer\n(MITTEL)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_CHOP_TITLE_3

- EN: `Poison Duel\n(MEDIUM)`
- FR: `Duel empoisonné\n(MOYEN)`
- DE: `Giftiges Duell\n(MITTEL)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_SPANKY_TITLE_1

- EN: `Community Brawl\n(HARD)`
- FR: `Querelle locale\n(DIFFICILE)`
- DE: `Gruppenkeilerei\n(SCHWER)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_SPANKY_TITLE_2

- EN: `Mystic Captain\n(HARD)`
- FR: `Captain mystique\n(DIFFICILE)`
- DE: `<0.9>Geheimnisvoller\nCaptain\n(SCHWER)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_SPANKY_TITLE_3

- EN: `Shouting Lesson\n(HARD)`
- FR: `Leçon de cri\n(DIFFICILE)`
- DE: `<0.9>Nachhilfe im\nBrüllen\n(SCHWER)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_CHIKI_TITLE_1

- EN: `Ancient Gold\n(EASY)`
- FR: `Or ancien\n(FACILE)`
- DE: `Antikes Gold\n(EINFACH)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_CHIKI_TITLE_2

- EN: `Football Survival\n(EASY)`
- FR: `<0.9>Survie\nfootballistique\n(FACILE)`
- DE: `<0.9>Lebensgefährlicher\nFußball\n(EINFACH)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_CHIKI_TITLE_3

- EN: `Poison Lair\n(EASY)`
- FR: `Antre toxique\n(FACILE)`
- DE: `<0.9>Giftiger\nUnterschlupf\n(EINFACH)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_CAPTAIN_TITLE_1

- EN: `Mystic Candis\n(HARD)`
- FR: `Candi mystique\n(DIFFICILE)`
- DE: `<0.9>Geheimnisvolle\nCandi\n(SCHWER)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_CAPTAIN_TITLE_2

- EN: `Shotgun Hare\n(HARD)`
- FR: `Chasse au lièvre\n(DIFFICILE)`
- DE: `<0.9>Schrotgewehrhäschen\n(SCHWER)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_CAPTAIN_TITLE_3

- EN: `Ghost Town\n(HARD)`
- FR: `Ville hantée\n(DIFFICILE)`
- DE: `Geisterstadt\n(SCHWER)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_XUI_TITLE_1

- EN: `Hungry Fever\n(MEDIUM)`
- FR: `Fièvre affamante\n(MOYEN)`
- DE: `Hungriges Fieber\n(MITTEL)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_XUI_TITLE_2

- EN: `Jumping Monkey\n(MEDIUM)`
- FR: `Singe sauteur\n(MOYEN)`
- DE: `Springender Affe\n(MITTEL)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_XUI_TITLE_3

- EN: `Invisible Ninjas\n(MEDIUM)`
- FR: `Ninjas invisibles\n(MOYEN)`
- DE: `Unsichtbare Ninja\n(MITTEL)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_SHAO_TITLE_1

- EN: `Pole Vault\n(HARD)`
- FR: `Saut à la perche\n(DIFFICILE)`
- DE: `Stabsprung\n(SCHWER)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_SHAO_TITLE_2

- EN: `Ninja Bunnies\n(HARD )`
- FR: `Lapins ninjas\n(DIFFICILE)`
- DE: `Bunny-Ninjas\n(SCHWER)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_SHAO_TITLE_3

- EN: `Nightmare Monkeys\n(HARD)`
- FR: `<0.9>Singes\ncauchemardesques\n(DIFFICILE)`
- DE: `Alptraum-Affen\n(SCHWER)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_LUCY_TITLE_1

- EN: `Forest Cannons\n(MEDIUM)`
- FR: `Canons forestiers\n(MOYEN)`
- DE: `Waldkanonen\n(MITTEL)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_LUCY_TITLE_2

- EN: `Dojo Monkeys\n(MEDIUM)`
- FR: `Singes du dojo\n(MOYEN)`
- DE: `Dojo-Affen\n(MITTEL)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_VARIETY_LUCY_TITLE_3

- EN: `Ghostly Cage\n(MEDIUM)`
- FR: `Cage fantomatique\n(MOYEN)`
- DE: `<0.9>Gespenstischer\nKäfig\n(MITTEL)`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.


## All save aliases

### global_en:IDS_TITANIC_MF_SAVE

- EN: `Gigantic Crack Shoot`
- FR: `Tournage de\n"Naufrage titanesque"`
- DE: `Der ganz große Graben`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_TITANIC_DS_SAVE

- EN: `Big Trouble Shoot`
- FR: `Tournage\n"Les aventures de Jack la Poisse"`
- DE: `Ärger mit den Eisbergen`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_DINOSAUR_MF_SAVE

- EN: `Enter the Dino Shoot`
- FR: `Tournage de\n"Opération dino"`
- DE: `Der Saurier`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_DINOSAUR_DS_SAVE

- EN: `Fish of Fury Shoot`
- FR: `Tournage de\n"La fureur du poisson"`
- DE: `Todesfische`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_SCIFI_MF_SAVE

- EN: `Revengeance Day Shoot`
- FR: `Tournage du\n"Vengeance Day" `
- DE: `Revengeance Day`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_SCIFI_DS_SAVE

- EN: `Close Encounter Shoot`
- FR: `Tournage de\n"Rencontres du pire type"`
- DE: `Unheimliche Begegnung`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_ADVENTURE_MF_SAVE

- EN: `Living Fog Shoot`
- FR: `Tournage de\n"Brouillard vivant"`
- DE: `Lebender Nebel`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_ADVENTURE_DS_SAVE

- EN: `Fry Hard Shoot`
- FR: `Tournage de\n"Une minute en enfer"`
- DE: `Schmor in der Hölle`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_FOREST_MF_SAVE

- EN: `Ugly Princess Shoot`
- FR: `Tournage de\n"Horrible princesse"`
- DE: `Die hässliche Prinzessin`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_FOREST_DS_SAVE

- EN: `Four Poles Shoot`
- FR: `Tournage de\n"Quatre mâts"`
- DE: `Vier Stangen`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_KUNGFU_MF_SAVE

- EN: `Drunken Bastards Shoot`
- FR: `Tournage\n"Maîtres ivrognes"`
- DE: `Trunkenbolde`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_KUNGFU_DS_SAVE

- EN: `Waterwhirl Shoot`
- FR: `Tournage\n"Tourbillon aquatique"`
- DE: `Wasserwirbel`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_WAREHOUSE_MF_SAVE

- EN: `Critic Shoot`
- FR: `Tournage de\n"Critique"`
- DE: `Filmkritik für Jedermann`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_WAREHOUSE_DS_SAVE

- EN: `Big End Shoot`
- FR: `Tournage de\n"La main de fer"`
- DE: `Ende von Shao Ting`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.


## Compact UI triage candidates

### global_en:IDS_BUTTON_START

- EN: `Start`
- FR: `Démarrer`
- DE: `Start`
- Evidence: display FES 8, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0. Examples: extracted/jam/global_en/battleinstructions.fes:2 SCREEN.positivebuttontext; extracted/jam/global_en/champinstructions.fes:2 SCREEN.positivebuttontext

### global_en:IDS_BUTTON_PLAY

- EN: `Play`
- FR: `Jouer`
- DE: `Spielen`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0.

### global_en:IDS_BUTTON_PLAY_FILM

- EN: `Play Reel`
- FR: `Film`
- DE: `Film spielen`
- Evidence: display FES 9, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0. Examples: extracted/jam/front_end_en/specialcasttextcaptain.fes:2 SCREEN.positivebuttontext; extracted/jam/front_end_en/specialcasttextchiki.fes:2 SCREEN.positivebuttontext

### global_en:IDS_CHAR_TITLE_SINGLE

- EN: `Select a Character`
- FR: `Sélectionnez un personnage`
- DE: `Darsteller wählen`
- Evidence: display FES 2, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0. Examples: extracted/jam/front_end_en/payoffcharacter.fes:2 SCREEN.title; extracted/jam/front_end_en/storycharacter.fes:2 SCREEN.title

### global_en:IDS_CHAR_TITLE_CPU

- EN: `CPU Selection`
- FR: `Sélection de l'UC`
- DE: `CPU-Auswahl`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_BOOL_TRUE

- EN: `Yes`
- FR: `Oui`
- DE: `Ja`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_BOOL_FALSE

- EN: `No`
- FR: `Non`
- DE: `Nein`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:COMBAT_RULE_SCORE

- EN: `Kills`
- FR: `Morts`
- DE: `Siege`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:COMBAT_RULE_TAKES

- EN: `Lives`
- FR: `Vies`
- DE: `Leben`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0.

### global_en:COMBAT_RULE_MOJO

- EN: `Mojo`
- FR: `Mojo`
- DE: `<0.9>Glücksbringer`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:COMBAT_RULE_POINTS

- EN: `Style`
- FR: `Style`
- DE: `Stil`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:COMBAT_RULE_WOODEN_MAN

- EN: `Wooden Man`
- FR: `<0.8>L'homme de bois`
- DE: `<0.9>Holzattrappe`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:COMBAT_RULE_SUDDEN_DEATH

- EN: `Sudden Death`
- FR: `Mort subite`
- DE: `Stichkampf`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0.

### global_en:GAME_SPEED_VV_SLOW

- EN: `Dead Slow`
- FR: `Très lente`
- DE: `<0.7>Wahnsinnig langsam`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 2, XBE exact-key occurrences 0.

### global_en:GAME_SPEED_V_SLOW

- EN: `Slow`
- FR: `Lente`
- DE: `Langsam`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 1, XBE exact-key occurrences 0.

### global_en:GAME_SPEED_SLOW

- EN: `Bit Slow`
- FR: `Un peu lente`
- DE: `<0.9>Etwas langsam`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 1, XBE exact-key occurrences 0.

### global_en:GAME_SPEED_NORMAL

- EN: `Normal`
- FR: `Normale`
- DE: `Normal`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 32, XBE exact-key occurrences 0.

### global_en:GAME_SPEED_FAST

- EN: `Bit Fast`
- FR: `<0.9>Un peu rapide`
- DE: `<0.9>Etwas schnell`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 1, XBE exact-key occurrences 0.

### global_en:GAME_SPEED_V_FAST

- EN: `Fast`
- FR: `Rapide`
- DE: `Schnell`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 1, XBE exact-key occurrences 0.

### global_en:GAME_SPEED_VV_FAST

- EN: `Super Fast`
- FR: `Super rapide`
- DE: `Superschnell`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 3, XBE exact-key occurrences 0.

### global_en:PLAYER_DIFFICULTY_EASY

- EN: `<0.8>Easy`
- FR: `<0.8>Facile`
- DE: `<0.8>Einfach`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0.

### global_en:PLAYER_DIFFICULTY_MEDIUM

- EN: `<0.8>Medium`
- FR: `<0.8>Moyenne`
- DE: `<0.8>Mittel`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0.

### global_en:PLAYER_DIFFICULTY_HARD

- EN: `<0.8>Hard`
- FR: `<0.8>Difficile`
- DE: `<0.8>Schwer`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0.

### global_en:IDS_LOADING

- EN: `Loading, Make Ready`
- FR: `Chargement, préparation`
- DE: `Laden, bereit werden`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_LOADING_READY

- EN: `Ready, Make Fighting`
- FR: `Prêt, ... Combattez !`
- DE: `Bereit, Kampf losmachen`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_LOADING_READY_REPLAY

- EN: `Ready, Watch Fighting`
- FR: `Observez votre combat`
- DE: `Bereit, Kampf zugucken`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_LOADING_UNLOAD

- EN: `Unloading, Make Unready`
- FR: `Déchargement, indisponible`
- DE: `Entladen, Sichern`
- Evidence: display FES 0, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 1.

### global_en:IDS_LOADING_TITLE

- EN: `Get Ready`
- FR: `Préparez-vous !`
- DE: `Fertig machen`
- Evidence: display FES 6, enum/other FES 0, TXT lexical 0, XBE exact-key occurrences 0. Examples: extracted/jam/global_en/battleinstructions.fes:2 SCREEN.title; extracted/jam/global_en/champinstructions.fes:2 SCREEN.title

## Scope and verification limits

- This is a versioned research inventory, not a translation draft or a product-build input.
- 113 names are a declared source-table subset, not the entire game, all levels, or a completion percentage.
- FES gamevalue references select enums/state; only text-facing attributes are classified as display references.
- Exact XBE keys and matching pointer bytes do not prove executed localization lookups. Aligned arrays remain static observations.
- TXT scans retain comments and enum uses; lexical hits cannot prove screen display.
- French and German can adapt jokes differently; they are comparison evidence and cannot override English automatically.
- All Korean wording, pronunciation choices, token policy applicability, font coverage and rendered layout still require their own review.
- Source ISO hash is recorded from source_profile, not rehashed in this task. Extracted INF/FES/TXT hashes and XBE bytes were revalidated.
- No UI, input, emulator, translation draft, source asset, font, ISO or previous report was changed.

Reproduce with `python -B work/analysis/build_remaining_name_context_001.py` only in a clean versioned destination. Existing outputs intentionally stop the script before writes.
No source or prior evidence files were changed. Product-build selection and worklist_005 stay unchanged.
