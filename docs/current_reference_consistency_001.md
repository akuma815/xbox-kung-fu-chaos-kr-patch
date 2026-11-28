# Current reference consistency audit001

426 current primary candidates = catalog009’s372 plus the exact54 new instruction/lock records. UI63 still selects63 historical wordings;363 are unselected. This is evidence-only, not a new draft, glossary approval, build or runtime test.

## Findings and priority

**Two consistency findings, four older whole records for individual review/reconciliation.** Two records are in UI63; two are unselected. Seven newer dependency records are not automatically defective. No confirmed character-name referent conflict was found.

### 1. Championship prerequisite title drift

The same source level is called 최악과의 조우 in the historical lock and 최악의 근접 조우 in the current title pair/new Lucy lock. Review the whole lock first. The newer title is not an approved glossary entry.

- ID: `global_en:LOCK_GAME_CHAMPIONSHIP`
- Exact source: `Get 3 Stars On Close Encounters Of The Worst Kind To Unlock`
- Exact current candidate: `‘최악과의 조우’에서 별 3개를 획득하면 해제`
- Wording: `ui-title-menu-draft-001:global_en:LOCK_GAME_CHAMPIONSHIP`
- File: `workspace/text/translation/ui_title_menu_draft_001.json`
- Selected in historical UI63: yes.
- References: `IDS_SCIFI_DELETED_TITLE` = `<0.9>최악의\n근접\n조우`; `TIT_SCIFI_DELETED_TITLE` = `최악의 근접 조우`; `LOCK_VARIETY_LUCY_3` = `최악의 근접 조우에서 별 5개를 받으면 해제`.
- English Championship lock has **Close Encounters** (plural); title pair and Lucy lock use **Close Encounter**. Source spelling is retained. Each lock retains its own three/five-star quantity.
- `mainmenu.fes` binds the Championship option to its lock. Static pointer row17 connects both title keys to `scifi_deleted_scene`. The exact English reference and earlier review resolve the title referent; the executable unlock predicate is not traced here.

### 2. Named Taunt mechanic: 도발 / 조롱

Confirmed same-action candidate split, **not an approved-term violation**. The four newer instruction records intentionally use manual-supported 조롱 in their own scope. They have not silently superseded the three old records below. Review full records and record the eventual term scope; no replacement is authored here.

#### global_en:IDS_POWER_UP_TITLE
- Exact source: `Power-up With Taunting`
- Exact current candidate: `도발로 파워업`
- Wording: `ui-battle-flow-draft-001:global_en:IDS_POWER_UP_TITLE`
- File: `workspace/text/translation/ui_battle_flow_draft_001.json`
- Historical UI63 selection: yes

#### global_en:IDS_NC_TRAIN_2_TITLE
- Exact source: `<0.9>The Way of the\nTerrible\nTaunt`
- Exact current candidate: `<0.9>수련의 길:\n지독한\n도발`
- Wording: `character-training-names-draft-001:global_en:IDS_NC_TRAIN_2_TITLE`
- File: `workspace/text/translation/character_training_names_draft_001.json`
- Historical UI63 selection: no

#### global_en:TIT_NC_TRAIN_2_TITLE
- Exact source: `The Way of the Terrible Taunt`
- Exact current candidate: `수련의 길: 지독한 도발`
- Wording: `character-training-names-draft-001:global_en:TIT_NC_TRAIN_2_TITLE`
- File: `workspace/text/translation/character_training_names_draft_001.json`
- Historical UI63 selection: no

Newer Taunt dependencies, all unselected:
- `global_en:IDS_INSTRUCT_VAR_NINJA_3`
- `global_en:IDS_INSTRUCT_VAR_CHOP_2`
- `global_en:IDS_INSTRUCT_VAR_SPANKY_3`
- `global_en:IDS_INSTRUCT_VAR_WU_2`

`IDS_ACTION_TAUNT` / `IDS_INSTRUCT_COMBAT_TAUNT_TRAIN` establish the action. `battledetails*.fes` binds the option to `BatAllowTauntMoves`; `champdetails.fes` uses `ChaAllowTauntMoves`. The exact training2 unlock record contains its title key and `LOCK_TRAINING_TAUNT_NC_S`. New instruction/config/script joins support the specific five-taunt, twenty-taunt and no-taunt contexts. Full source and candidate text for every dependency is in the JSON.

Manual pages14 and20–21 attest 조롱하기 in matching action context. This is prior visual evidence, rehashed here, not a printed bilingual pair or human-approved glossary. Preserve Ninja’s FIVE instead of replacing it with the normal manual THREE. Do not equate KO with 필살기 or add physical controller buttons.

## Consistent or explicitly scoped references

- All27 formatted/plain title pairs agree after removing only identified layout tokens.
- All27 new locks agree with current title/mode candidates:18 level titles, nine mode references. CHOP_1’s source `Revengance` versus title `Revengeance` remains recorded; not repaired.
- 쉬탄 사우어, short UI 쉬, and title/prose 쉬탄 have expressly different scopes. Human naming judgment remains, but no automatic rename is warranted.
- 손오공 does not replace plural disease-carrying or clown 원숭이 creatures. XUI_2’s single opponent is also an expressly scoped epithet judgment.
- 목각 인형 / 목각인형 is spacing; training 목인 is not an exact command to choose that menu rule. General synonyms are not promoted to referent defects.
- All14 old-save aliases stay excluded pending compatibility resolution. Persistence identities are not requested for renaming.
- Superseded names/title/instruction drafts are not counted twice. Nine biographies and unmerged alternative proposals remain outside scope. The concurrently authored37 ordinary/NC instruction records are also excluded and were not reviewed here.

## Verification and limits

- All426 exact source texts/raw INF ranges and bound draft texts match. Catalog009 draft/review and54 added draft/authored hashes match.
- Revalidated 72 source-disc object blocks, 27 full variety script blocks, 108 miniseries pointer fields/strings and both training2 records.
- 65 input files have equal before/after SHA-256 guards. The existing manual PDF hash was rechecked.
- No source, old file, canonical ledger, README, STATUS, font, build or ISO was edited. No UI/emulator/window/process/input activity.
- Full ISO hashes were not recomputed; only original objects.txt bytes were reread. No runtime predicate, layout, font or release claim.
- Existing timer/config differences and CHOP_3 poison-target ambiguity remain open in original reviews.
- Catalog010 cross-check: `present_exact_426_id_source_target_match`. This audit binds009 plus four explicit drafts rather than assuming a future catalog.

[Machine-readable exact records, reference joins, lineage and guards](../work/analysis/current_reference_consistency_001.json).
