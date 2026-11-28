# LIFE UP terminology consistency audit 001

Status: bounded static verification passed. Runtime NOT_RUN. No translation, native, ISO, or live state was modified.

## Finding

The selected1010 text contains two formal Life Up references, both spelled **라이프 업** with a space, not 라이프업. Both are present exactly in current012. The shared HUD 생명 증가 differs from the award/system name used in these strings. No examined instruction promises an extra stock where the source says energy restoration. This is a real cross-surface terminology mismatch and possible recognition ambiguity, not an established contradictory gameplay instruction. The accepted broad HUD wording must not erase the energy meaning in Poison Lair.

## Exact primary entries

### global_en:IDS_INSTRUCT_NC_KUNGFU_MF
Classification: ordinary_stock_gain_from_golden_awards_not_explicit_Life_Up_name
Source: Big brawl on the riverfront! Throw everything!\nRun up closing canopies! Punch on junkboats!\nDuke it out on the docks!\n\nTO PASS THIS LEVEL:\nDefeat Ninjas to score at least 3 Stars!!\nDefeat the boss Xui Tan Sour!!\nYou will lose 2 Stars if you do not defeat Xui!\n\nHINT: You have 5 lives but collect\ngolden awards for extra lives!
Selected Korean and exact current012: 강변의 대난투다! 뭐든 던져라!\n닫히는 차양을 달려 올라가라! 정크선 위에서 싸워라!\n부두에서 주먹으로 승부를 내라!\n\n이 스테이지의 통과 조건:\n닌자들을 물리쳐 별 3개 이상을 받아라!!\n보스 쉬탄 사우어를 물리쳐라!!\n쉬탄을 물리치지 못하면 별 2개를 잃는다!\n\n힌트: 목숨은 5개지만 황금 보상을\n모으면 목숨을 더 얻을 수 있다!
Authority: workspace/text/translation/level_kungfu_studio_survival_instructions_draft_001.json; level-kungfu-studio-survival-instructions-draft-001:global_en:IDS_INSTRUCT_NC_KUNGFU_MF
Context: workspace/text/reports/level_kungfu_studio_survival_instructions_001/context.json; styles [23, 26]

### global_en:IDS_INSTRUCT_VAR_CHIKI_3
Classification: named_award_with_energy_restoration_instruction
Source: A terrible wizard has been sending ghosts\nto scare your friends!\nYou travel to his poisonous otherworldly\nlair to teach him a lesson!\n\nDefeat 5 ghosts and the wizard will materialize!\nDefeat the wizard to win!\nYour energy drains fast in the poison air!\nCollect Life Up awards to increase your energy!
Selected Korean and exact current012: 끔찍한 마법사가 유령들을 보내\n네 친구들을 겁주고 있다!\n혼쭐을 내 주려고 너는 독이 가득한\n이세계의 소굴로 찾아간다!\n\n유령 5명을 물리치면 마법사가 모습을 드러낸다!\n마법사를 물리치면 승리한다!\n독기 때문에 체력이 빠르게 줄어든다!\n라이프 업 보상을 모아 체력을 늘려라!
Authority: workspace/text/translation/miniseries_candi_lucy_monkey_instructions_draft_002.json; miniseries-candi-lucy-monkey-instructions-draft-002:global_en:IDS_INSTRUCT_VAR_CHIKI_3
Context: workspace/text/reports/miniseries_candi_lucy_monkey_instructions_002/context.json; styles [23, 26]

### global_en:STAT_LIVES_GAINED
Classification: named_award_statistics_label
Source: Life Ups
Selected Korean and exact current012: 라이프 업
Authority: work/results_statistics_package_001/draft.json; results-statistics-draft-001:global_en:STAT_LIVES_GAINED
Context: work/results_statistics_package_001/context.json; styles [28, 29]

## Routes and interpretation

- IDS_INSTRUCT_VAR_CHIKI_3: Chiki Mini-Series episode 3, Poison Lair (EASY). Existing source-backed rule-scope evidence joins ChikiVarietyGame.LevelThree -> ChikiVarietyLevelThree -> AdventureMFScriptTwo, ADVENTURE MAIN, NINJA_QUOTA wave 1, UseLongEnergyBar=true. The instruction explicitly retains 체력 and says to collect the named award. Route/code context is inherited from pinned prior source analysis, not a newly executed runtime test.
- STAT_LIVES_GAINED: dynamic statistics key table, stat index 41, table VA 0x346698; SINGLESTAT/MULTISTAT label consumers, styles 28/29. The label names Life Ups and does not itself claim a stock-versus-energy outcome.
- IDS_INSTRUCT_NC_KUNGFU_MF: Ninja Challenge Kung Fu main-feature instruction. Golden awards grant extra lives; Korean explicitly says 목숨. This ordinary stock-gain wording is compatible with the shared HUD. It does not use the formal name Life Up.

## Scope/exclusions

All 1115 source/current INF rows were parsed; every selected1010 row matches its selected Korean exactly. All 105 unselected rows retain source text and are excluded from the selected terminology population. The catalog flags alone are historical; actual selection is reconstructed from the frozen font-route selection and verified against the current INF.
entries.json also separates other selected life/lives/energy mentions: ordinary stock counts, combat Lives rules, championship bonuses/penalties, life-ring rescue, life stories, and tomb-fume energy maintenance. Those are not evidence that every occurrence should be renamed. No automatic replacement is authorized or proposed.

## Review recommendation

If cross-surface consistency is desired, review IDS_INSTRUCT_VAR_CHIKI_3 and STAT_LIVES_GAINED individually against the user-selected shared HUD. Preserve the energy-restoration instruction, distinguish the award name from its contextual effect, and reassess layout/glyph needs after any separately approved wording. No replacement sentence has been authored here. No change is necessary to the ordinary golden-award stock-gain sentence merely to match the HUD name.

## Identity and limits

Current012 SHA256: dd057f72c341a6f55a7c6aaffb0d0164eb2789caf004d1a165ddcff167b6d4d4 (fresh full-file read verified).
Source ISO SHA256: 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2 (fresh full-file read verified).
Current/source group and INF identities, exact text line hashes, authority hashes and routes are in evidence.json and entries.json. Current group was read directly from current012; source group directly from immutable original ISO.
This audit establishes stored text presence and static context, not actual display, award collection, unlock/cache identity, human wording acceptance, or release readiness. No UI/input/emulator/HDD/EEPROM, upload, installation, or title work. No permission denial or blocker.
