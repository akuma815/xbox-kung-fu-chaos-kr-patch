# training_lessons_review_002

Independent file-only review of 58 exact current Korean candidates. No confirmed Korean semantic or protected-information defect was found. This is not human approval or build/runtime eligibility.

## Exact bindings

- draft: `work/training_lessons_package_001/draft.json` SHA256 `7994020bf415a2b2f0e9b94ae8403654ca53031a681f203fce4ee37c19fccb12`.
- context: `work/training_lessons_package_001/context.json` SHA256 `3900d570e455f3555ebbd154ef27d072d5caf8c8a9d1bc96a6333b0cc488cf09`.
- authored: `workspace/text/translation/training_lessons_authored_002.json` SHA256 `0d2f066fe957a12a4d0de5559ff97f7df954e3d3f9a0d45352d5f58fda9e35b3`.
- serializer: `work/training_lessons_package_001/serialize_package.py` SHA256 `6f75681297acff8d89601f11b9258b95decac8424408ce5525e92041b5805842`.
- tests: `work/training_lessons_package_001/test_package.py` SHA256 `b09dc2d7820fc7cce9a417d67c18d5f12a0f700b071d8164e14d3cfbadc9bd48`.
- Source context: `work/combat_training_context_001/combat_training_context_001.json` SHA256 `ddd7b8515cd512d6b04d19e0c0c8f2c5a919cac0c3dd3b056633f6a6872686b6`.
- Required context erratum: `work/combat_training_context_erratum_001/erratum.json` SHA256 `c346e8fd514fd2849bcb81d319ea5bfd20935d3684f3009f394af0b59d725778`.

## Confirmed evidence correction

Frozen context001 miscites LAM_3 as the five-taunt miniseries. The correct source is NINJA_3. LAM_3 specifies ten lives and supercharged KOs. Current Korean candidates need no change for this correction.

## Mechanical verification

- All EN/FR/DE source INF files independently parsed at 1115 records each.
- Candidate in-memory reparse: 58 replacements, 1057 byte-identical untouched records.
- Ordered controls, same-row action icons, blank rows, decimals, ASCII quotes, NBSP and significant trailing spaces retained.
- Code evidence: 23 independently redecoded ranges / 596 instructions; 91 inherited byte ranges, 95 pointer rows and four NC nodes verified.
- No INF, font, game, canonical or ISO output.

## Editorial choices

- sink_block_pun: Kitchen-sink blockage wordplay is individually adapted; FR/DE also adapt the joke. Practical START, 컨트롤러 설정 and 자동 방어 instructions remain. Human tone/pun choice open.
- power_balls: 힘의 구슬 follows EN balls and DE spheres; FR drains power. Taunt power theft is preserved. Visual identity and innuendo are not proven; human choice open.
- casual_profanity: 꼴리는 대로 renders casual profanity; acceptable intensity/voice requires human judgment.
- arsenal_metaphor: Current authored_002 uses breadth of techniques, avoiding a false physical-weapons instruction. Exact metaphor/voice remains a human choice.
- knocked_out_context: Here KO is recoverable downed/incapacitated state, not loss of life. 기절 is a contextual candidate and not a universal adopted KO translation.

## Consumer scope

- training_units: 15
- nc_nodes: 4
- initial_fail_win: Slot3 FONT_SIMPLE, styles23/26; distinct initial/result centers.
- hud: FONT_SIMPLE style4,0.9 scale; nominal640x200 rectangle, no safe-area proof.
- nc_description_lock: FONT_SIMPLE style3,0.8 scale from bounded selected-node getter; current state/selection not proven.
- nc_unlock_success: Four success-string consumers not independently closed. Do not inherit ornate-title style39.
- existing_titles: Eight formatted/plain titles are supporting context only; four exact names referenced by success strings match catalog012.
- source_empty_exclusions: ["IDS_INSTRUCT_COMBAT_STINKY_FREE", "IDS_INSTRUCT_COMBAT_STINKY_TEAM", "IDS_INSTRUCT_COMBAT_UNBLO_TRAIN", "IDS_INSTRUCT_COMBAT_FIGHT_TRAIN", "IDS_FAIL_COMBAT_MED_TRAIN", "IDS_FAIL_COMBAT_FAST_TRAIN", "IDS_FAIL_COMBAT_UNBLO_TRAIN", "IDS_FAIL_COMBAT_FIGHT_TRAIN", "IDS_WIN_COMBAT_MED_TRAIN", "IDS_WIN_COMBAT_FAST_TRAIN", "IDS_WIN_COMBAT_UNBLO_TRAIN", "IDS_WIN_COMBAT_FIGHT_TRAIN", "IDS_TRAIN_WOOD2_SUB16", "IDS_TRAIN_WOOD2_SUB17", "IDS_TRAIN_WOOD2_SUB18", "IDS_TRAIN_WOOD2_SUB19", "IDS_TRAIN_WOOD2_SUB20", "IDS_TRAIN_WOOD2_SUB21", "IDS_TRAIN_WOOD2_SUB22", "IDS_TRAIN_WOOD2_SUB23", "IDS_TRAIN_WOOD2_SUB24", "IDS_TRAIN_WOOD2_SUB25", "IDS_TRAIN_WOOD2_SUB26"]
- held_generic_wood_sub: IDS_TRAIN_WOOD_SUB has no direct exact-key consumer established and was not authored.
- historic_authored_001: Not current and not reviewed as current; authored_002 is the exact binding.

## Reviewed entries

- `global_en:LOCK_NC_TRAINING_1`: Three-star prerequisite and current exact stage-title candidate match. Not the separate four/five-star gates.
- `global_en:LOCK_NC_TRAINING_2`: Three-star prerequisite and current exact stage-title candidate match. Not the separate four/five-star gates.
- `global_en:LOCK_NC_TRAINING_3`: Three-star prerequisite and current exact stage-title candidate match. Not the separate four/five-star gates.
- `global_en:LOCK_NC_TRAINING_4`: Three-star prerequisite and current exact stage-title candidate match. Not the separate four/five-star gates.
- `global_en:IDS_NC_TRAINING_1_DESC`: NC node description matches its co-indexed lesson. Arsenal denotes breadth of techniques, not physical weapons.
- `global_en:IDS_NC_TRAINING_2_DESC`: NC node description matches its co-indexed lesson. Arsenal denotes breadth of techniques, not physical weapons.
- `global_en:IDS_NC_TRAINING_3_DESC`: NC node description matches its co-indexed lesson. Arsenal denotes breadth of techniques, not physical weapons.
- `global_en:IDS_NC_TRAINING_4_DESC`: NC node description matches its co-indexed lesson. Arsenal denotes breadth of techniques, not physical weapons.
- `global_en:IDS_INSTRUCT_COMBAT_BLOCK_TRAIN`: Weak-attack defense preserved. Success joke remains an editorial adaptation; practical START > controller options > autoblock route and exact UI labels remain.
- `global_en:IDS_FAIL_COMBAT_BLOCK_TRAIN`: Weak-attack defense preserved. Success joke remains an editorial adaptation; practical START > controller options > autoblock route and exact UI labels remain.
- `global_en:IDS_WIN_COMBAT_BLOCK_TRAIN`: Weak-attack defense preserved. Success joke remains an editorial adaptation; practical START > controller options > autoblock route and exact UI labels remain.
- `global_en:IDS_TRAIN_BLOCK_SUB`: Weak-attack defense preserved. Success joke remains an editorial adaptation; practical START > controller options > autoblock route and exact UI labels remain.
- `global_en:IDS_INSTRUCT_COMBAT_COUNT_TRAIN`: COUNT counters BEFORE the red unblockable hit. Attack/fast-attack alternatives and blocking-until-red condition remain distinct from FAST/RECOVER.
- `global_en:IDS_FAIL_COMBAT_COUNT_TRAIN`: COUNT counters BEFORE the red unblockable hit. Attack/fast-attack alternatives and blocking-until-red condition remain distinct from FAST/RECOVER.
- `global_en:IDS_WIN_COMBAT_COUNT_TRAIN`: COUNT counters BEFORE the red unblockable hit. Attack/fast-attack alternatives and blocking-until-red condition remain distinct from FAST/RECOVER.
- `global_en:IDS_TRAIN_COUNT_SUB`: COUNT counters BEFORE the red unblockable hit. Attack/fast-attack alternatives and blocking-until-red condition remain distinct from FAST/RECOVER.
- `global_en:IDS_INSTRUCT_COMBAT_FAST`: FAST counter occurs DURING the opponent combo, and uses fast attack. Success text preserves enemy counter-baiting and action-token row.
- `global_en:IDS_FAIL_COMBAT_FAST`: FAST counter occurs DURING the opponent combo, and uses fast attack. Success text preserves enemy counter-baiting and action-token row.
- `global_en:IDS_WIN_COMBAT_FAST`: FAST counter occurs DURING the opponent combo, and uses fast attack. Success text preserves enemy counter-baiting and action-token row.
- `global_en:IDS_TRAIN_FAST_COUNT_SUB`: FAST counter occurs DURING the opponent combo, and uses fast attack. Success text preserves enemy counter-baiting and action-token row.
- `global_en:IDS_INSTRUCT_COMBAT_RECOVER`: RECOVER blocks first, then counters after the opponent combo while recovery prevents blocking; HUD explicitly says JUST AFTER the three-hit combo.
- `global_en:IDS_FAIL_COMBAT_RECOVER`: RECOVER blocks first, then counters after the opponent combo while recovery prevents blocking; HUD explicitly says JUST AFTER the three-hit combo.
- `global_en:IDS_WIN_COMBAT_RECOVER`: RECOVER blocks first, then counters after the opponent combo while recovery prevents blocking; HUD explicitly says JUST AFTER the three-hit combo.
- `global_en:IDS_TRAIN_RECOVER_SUB`: RECOVER blocks first, then counters after the opponent combo while recovery prevents blocking; HUD explicitly says JUST AFTER the three-hit combo.
- `global_en:IDS_INSTRUCT_COMBAT_TRIP_TRAIN`: Unblockable trip, lift, then throw off-platform sequence retained; three action icons retain order. Success teaches a separate attack-button kick.
- `global_en:IDS_FAIL_COMBAT_TRIP_TRAIN`: Unblockable trip, lift, then throw off-platform sequence retained; three action icons retain order. Success teaches a separate attack-button kick.
- `global_en:IDS_WIN_COMBAT_TRIP_TRAIN`: Unblockable trip, lift, then throw off-platform sequence retained; three action icons retain order. Success teaches a separate attack-button kick.
- `global_en:IDS_TRAIN_TRIP_SUB`: Unblockable trip, lift, then throw off-platform sequence retained; three action icons retain order. Success teaches a separate attack-button kick.
- `global_en:IDS_INSTRUCT_COMBAT_MED_TRAIN`: Medium power/speed and attack icon retained; empty alternative stages were not filled.
- `global_en:IDS_TRAIN_MED_SUB`: Medium power/speed and attack icon retained; empty alternative stages were not filled.
- `global_en:IDS_INSTRUCT_COMBAT_FAST_TRAIN`: Fast attack remains quick but weak, distinct from the FAST_COUNTER lesson.
- `global_en:IDS_TRAIN_FAST_SUB`: Fast attack remains quick but weak, distinct from the FAST_COUNTER lesson.
- `global_en:IDS_TRAIN_UNBLOCK_SUB`: Heavy-attack HUD instruction preserved; source-empty initial/fail/win records remain excluded.
- `global_en:IDS_INSTRUCT_COMBAT_TAUNT_TRAIN`: Taunt and knockdown are simultaneous; three successful taunts, extended down time and Super Attack preserved. Power-ball wording remains editorial, not observed artwork.
- `global_en:IDS_FAIL_COMBAT_TAUNT_TRAIN`: Taunt and knockdown are simultaneous; three successful taunts, extended down time and Super Attack preserved. Power-ball wording remains editorial, not observed artwork.
- `global_en:IDS_WIN_COMBAT_TAUNT_TRAIN`: Taunt and knockdown are simultaneous; three successful taunts, extended down time and Super Attack preserved. Power-ball wording remains editorial, not observed artwork.
- `global_en:IDS_TRAIN_TAUNT_SUB`: Taunt and knockdown are simultaneous; three successful taunts, extended down time and Super Attack preserved. Power-ball wording remains editorial, not observed artwork.
- `global_en:IDS_TRAIN_TAUNT_SIG_SUB`: Taunt and knockdown are simultaneous; three successful taunts, extended down time and Super Attack preserved. Power-ball wording remains editorial, not observed artwork.
- `global_en:IDS_INSTRUCT_COMBAT_RUN_SPEC`: Brief run precedes running attack; aiming during the attack, crowd use and less-blocking targets are preserved as applicable.
- `global_en:IDS_FAIL_COMBAT_RUN_SPEC`: Brief run precedes running attack; aiming during the attack, crowd use and less-blocking targets are preserved as applicable.
- `global_en:IDS_WIN_COMBAT_RUN_SPEC`: Brief run precedes running attack; aiming during the attack, crowd use and less-blocking targets are preserved as applicable.
- `global_en:IDS_TRAIN_RUN_SUB`: Brief run precedes running attack; aiming during the attack, crowd use and less-blocking targets are preserved as applicable.
- `global_en:IDS_INSTRUCT_COMBAT_WIDE`: Spin attack makes room against surrounding enemies; weakness and use during combos retained as applicable.
- `global_en:IDS_FAIL_COMBAT_WIDE`: Spin attack makes room against surrounding enemies; weakness and use during combos retained as applicable.
- `global_en:IDS_WIN_COMBAT_WIDE`: Spin attack makes room against surrounding enemies; weakness and use during combos retained as applicable.
- `global_en:IDS_TRAIN_WIDE_SUB`: Spin attack makes room against surrounding enemies; weakness and use during combos retained as applicable.
- `global_en:IDS_INSTRUCT_COMBAT_WOOD_TRAIN`: Dummy destruction, displayed input sequence/timing and subtitle hints retained. Approximately forty remains approximate; advanced openers remain a,a OR f OR a,f, not one long sequence.
- `global_en:IDS_FAIL_COMBAT_WOOD_TRAIN`: Dummy destruction, displayed input sequence/timing and subtitle hints retained. Approximately forty remains approximate; advanced openers remain a,a OR f OR a,f, not one long sequence.
- `global_en:IDS_WIN_COMBAT_WOOD_TRAIN`: Dummy destruction, displayed input sequence/timing and subtitle hints retained. Approximately forty remains approximate; advanced openers remain a,a OR f OR a,f, not one long sequence.
- `global_en:IDS_INSTRUCT_COMBAT_WOOD_ADV`: Dummy destruction, displayed input sequence/timing and subtitle hints retained. Approximately forty remains approximate; advanced openers remain a,a OR f OR a,f, not one long sequence.
- `global_en:IDS_FAIL_COMBAT_WOOD_TRAIN_ADV`: Dummy destruction, displayed input sequence/timing and subtitle hints retained. Approximately forty remains approximate; advanced openers remain a,a OR f OR a,f, not one long sequence.
- `global_en:IDS_WIN_COMBAT_WOOD_TRAIN_ADV`: Dummy destruction, displayed input sequence/timing and subtitle hints retained. Approximately forty remains approximate; advanced openers remain a,a OR f OR a,f, not one long sequence.
- `global_en:IDS_INSTRUCT_COMBAT_FREE_TRAIN`: Free practice retains deliberately casual profanity; tone/intensity needs human judgment.
- `global_en:IDS_TRAIN_FIGHT_SUB`: Recovery by button presses while knocked out is temporary incapacity, not death/life restoration; exact Korean term remains editorial.
- `global_en:LOCK_TRAINING_COMBO1_NC_S`: Current exact NC title candidate matches. Display consumer for the success string remains unclosed.
- `global_en:LOCK_TRAINING_COMBO2_NC_S`: Current exact NC title candidate matches. Display consumer for the success string remains unclosed.
- `global_en:LOCK_TRAINING_FAST_COUNTER_NC_S`: Current exact NC title candidate matches. Display consumer for the success string remains unclosed.
- `global_en:LOCK_TRAINING_TAUNT_NC_S`: Current exact NC title candidate matches. Display consumer for the success string remains unclosed.

## Limits

- Independent review is not human approval. No source, Korean draft, canonical ledger, font, asset, XBE, JAM or ISO was edited.
- All 1115 source records parsed in EN/FR/DE; no-op byte equality and in-memory candidate reparses do not prove target runtime parsing.
- Action icons remain controller-configuration dependent. No fixed physical-button substitution was approved.
- FONT_SIMPLE glyph coverage, actual widths, assembled layout, shadows, safe area, animation, active resource residency and runtime are unverified. No automatic wrap/shrink or character-count cap is assumed.
- Training initial/fail/win rows are co-indexed alternatives, not a guaranteed linear temporal sequence. Complete upstream state-writer closure remains open.
- Current catalog012, names, menu labels, manual terms, WOOD1/2 and eight NC titles are supporting unapproved development wording, not new human terminology decisions.
- Original whole ISO hash is recorded provenance, not recomputed by this reviewer. Source-context reproduction rechecks its bounded ISO evidence.
- This review applies only to the exact per-package, authored, source, code and erratum hashes; changed wording or evidence requires affected review again.

Reproduce all reports without modifying inputs: `python -B qa/verify_combat_training_review_001.py --check`.
