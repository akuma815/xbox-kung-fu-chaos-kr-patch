# Combat and training context 001

File-only source research. No Korean prose, canonical ledger, old evidence, fonts, game assets or ISO were changed. No UI or runtime operations.

## Coverage

{
  "source_language_records_each": 1115,
  "context_keys": 199,
  "requested_source_keys": 138,
  "combat_rules": 13,
  "round_labels": 3,
  "training_units": 15,
  "nc_training_nodes": 4,
  "existing_catalog_support": 39,
  "empty_source_records": 23,
  "new_authoring_nonempty_candidates": 58,
  "pending_combat_records": 16,
  "subtitle_direct_call_sites": 15,
  "new_bounded_disassemblies": 23
}

The JSON preserves all complete EN/FR/DE rows, source bytes and framing, table slots, aliases, empty rows, source order, screen definitions and source-bound bounded disassembly.

## Next units

- Round labels + 13 finished combat rules: exact 16-entry pending draft bound, not rewritten. Independently confirmed 25 literal line tokens and 20 internal quotes. TAKES_TEAM final space and MOJO_TEAM first-row final space are preserved in source.
- 15 co-indexed training units join initial/failure/success help and related HUD subtitles. Menu options and four specialized NC title/description/lock nodes are included as context.
- Existing eight NC title records and all authored WOOD1/2 subtitles remain supporting context only. Empty WOOD2 slots retain their source positions.
- New nonempty candidates are listed exactly below. They are candidates for drafting, not release-eligible text. Generic IDS_TRAIN_WOOD_SUB remains held because no direct target-XBE key occurrence was found.

- LOCK_NC_TRAINING_1
- LOCK_NC_TRAINING_2
- LOCK_NC_TRAINING_3
- LOCK_NC_TRAINING_4
- IDS_NC_TRAINING_1_DESC
- IDS_NC_TRAINING_2_DESC
- IDS_NC_TRAINING_3_DESC
- IDS_NC_TRAINING_4_DESC
- IDS_INSTRUCT_COMBAT_BLOCK_TRAIN
- IDS_INSTRUCT_COMBAT_COUNT_TRAIN
- IDS_INSTRUCT_COMBAT_FAST
- IDS_INSTRUCT_COMBAT_RECOVER
- IDS_INSTRUCT_COMBAT_TRIP_TRAIN
- IDS_INSTRUCT_COMBAT_MED_TRAIN
- IDS_INSTRUCT_COMBAT_FAST_TRAIN
- IDS_INSTRUCT_COMBAT_TAUNT_TRAIN
- IDS_INSTRUCT_COMBAT_RUN_SPEC
- IDS_INSTRUCT_COMBAT_WIDE
- IDS_INSTRUCT_COMBAT_WOOD_TRAIN
- IDS_INSTRUCT_COMBAT_WOOD_ADV
- IDS_INSTRUCT_COMBAT_FREE_TRAIN
- IDS_FAIL_COMBAT_BLOCK_TRAIN
- IDS_FAIL_COMBAT_COUNT_TRAIN
- IDS_FAIL_COMBAT_FAST
- IDS_FAIL_COMBAT_RECOVER
- IDS_FAIL_COMBAT_TRIP_TRAIN
- IDS_FAIL_COMBAT_TAUNT_TRAIN
- IDS_FAIL_COMBAT_RUN_SPEC
- IDS_FAIL_COMBAT_WIDE
- IDS_FAIL_COMBAT_WOOD_TRAIN
- IDS_FAIL_COMBAT_WOOD_TRAIN_ADV
- IDS_WIN_COMBAT_BLOCK_TRAIN
- IDS_WIN_COMBAT_COUNT_TRAIN
- IDS_WIN_COMBAT_FAST
- IDS_WIN_COMBAT_RECOVER
- IDS_WIN_COMBAT_TRIP_TRAIN
- IDS_WIN_COMBAT_TAUNT_TRAIN
- IDS_WIN_COMBAT_RUN_SPEC
- IDS_WIN_COMBAT_WIDE
- IDS_WIN_COMBAT_WOOD_TRAIN
- IDS_WIN_COMBAT_WOOD_TRAIN_ADV
- IDS_TRAIN_BLOCK_SUB
- IDS_TRAIN_COUNT_SUB
- IDS_TRAIN_FAST_COUNT_SUB
- IDS_TRAIN_RECOVER_SUB
- IDS_TRAIN_TRIP_SUB
- IDS_TRAIN_MED_SUB
- IDS_TRAIN_FAST_SUB
- IDS_TRAIN_UNBLOCK_SUB
- IDS_TRAIN_TAUNT_SUB
- IDS_TRAIN_TAUNT_SIG_SUB
- IDS_TRAIN_RUN_SUB
- IDS_TRAIN_WIDE_SUB
- IDS_TRAIN_FIGHT_SUB
- LOCK_TRAINING_COMBO1_NC_S
- LOCK_TRAINING_COMBO2_NC_S
- LOCK_TRAINING_FAST_COUNTER_NC_S
- LOCK_TRAINING_TAUNT_NC_S

## Selection and aliases

- Combat table 0x35FED0 has 50 preserved slots. Index is state(+0x14)+2*state(+0x24); active enum meanings are not guessed. Slots10/11 alias NINJA_FREE. Slots18/19 alias missing NINJA_TRAIN. STINKY4/5 are named but empty. Slots22/23/48/49 are empty C strings.
- TBD NINJA_TEAM exists in all three language files but its key is absent from the target XBE. It is not the key used by either Ninja table alias. It remains excluded, without claiming global unreachability.
- Training initial/fail/win tables are 0x35FF98/0x35FFD4/0x360010, 15 slots each. Initial uses state+8. Failure uses state+8 in pause, state+0x250 otherwise. Win uses state+0x250. A row joins related stages; it is not a proof of all state transitions.
- Unlike combat enum guesses, TRAINING_MODE names are bound to numeric values by exact parser comparisons and stores at0x1636F9..0x1638BF. Four NC node fields identify1,2,7,10. No current runtime selection is claimed.
- Round numeric mode0: BATTLE plus decimal(global0x38D728 +0x54 +1). Numeric mode3: CHAMP plus decimal(state+0x1EC); when state+0x20==1 use CHAMP_CLOSING and skip decimal and combat rule.

## Consumer constraints

- Initial/fail/win instruction slot3 uses SIMPLE, style23 (scale1/spacing1.2); pause retains style26. A640x480 metric rectangle is not a safe visual budget. Explicit backslash-n controls set rows; no auto-wrap or character-count limit is established.
- Composed rounds/rules/level use styles25/25/24/23 (pause26), 15-unit gaps. Conditional whole-stack fit matters, not each string in isolation.
- HUD subtitles directly queue to0x16FFE0; shared style4 HUD_SUBTITLE uses SIMPLE0.9, spacing1, nominal rectangle x0..640/y284..484. Runtime visibility, timing, clipping and Korean coverage remain unverified.
- Formatted NC titles retain established ORNATE styles14/39. Description/lock subtitle path is SIMPLE style3, scale0.8. These are consumer requirements, not new font coverage claims.

## Semantic findings and open decisions

- **counter_timing**: COUNT counters BEFORE a red unblockable hit. FAST counters DURING a simple combo with fast attack. RECOVER attacks JUST AFTER the enemy three-hit combo. EN/FR/DE preserve the distinction. Open: Exact gameplay timing windows and trigger predicates were not verified. Do not merge all three into one generic counter instruction.
- **taunt_threshold**: Training explicitly requires THREE successful taunts, simultaneous with knocking enemies down. Miniseries LAM_3 explicitly requires FIVE. Bounded target code compares object+0x3C to3 immediately before queuing TAUNT_SIG_SUB. Open: The compared field event ownership and all rule overrides are not exhaustively traced. Preserve per-unit3/5, do not globally normalize. Target configuration fields alone are not proof of the selected rule.
- **combo_openers**: English and German list alternative openers: a,a OR f OR a,f. Commas denote sequential action tokens; a token may itself render as a simultaneous physical-button chord. French punctuation is less explicit and must not collapse the alternatives. Open: Existing combo_length_unit_001 leaves concrete target attack-table lengths unresolved. Manual recipes support total action groups including opener, but are not binary-revision proof. Existing WOOD1/2 wording is support only, not redrafted here.
- **sink_block_joke**: English BLOCK/kitchen-sink obstruction joke becomes a psychological blockage in French and a writing pad in German. This is intentional language-specific wordplay, not a literal plumbing instruction. Open: Choose Korean adaptation with human judgment while preserving the practical START > Controller Options > AUTOBLOCK directions. START is literal source wording, not an action token.
- **power_balls**: English steal their balls of power; German spheres of power; French drains power. Preserve taunting as power theft rather than describing an ordinary attack. Open: Whether to retain innuendo or use orb terminology needs contextual judgment; target visuals were not observed.
- **menu_idiom**: Cows return to roost mixes idioms; Add Injury To Insult reverses a familiar saying; free practice has deliberately casual profanity. Open: These tones require individual judgment. Menu records are supporting context, not silently added to the requested next authoring scope.
- **source_misleading_shorthand**: The menu subtitle says Hit Back When You Getting Hit; the complete recover lesson and live subtitle specify blocking first and attacking after recovery begins. Open: Do not let a short menu summary override the detailed lesson timing.
- **remapping**: Backslash action controls are configuration-dependent icons. Literal START, ATTACK, BLOCK and other words remain text. Preserve token order, line breaks, NBSP, quotes and significant spaces. Open: Current controller configuration, resource residency and Korean glyph/layout fit remain unverified; no fixed X/Y/A/B replacement is authorized.
- **ninja_placeholder**: Combat table slots10/11 both alias NINJA_FREE. NINJA_TEAM is TBD in all three source languages and has no exact ASCII key in target XBE. Slots18/19 instead reference missing key NINJA_TRAIN. Open: Absence in this static route is not proof of global impossibility; do not translate the placeholder as finished game content or synthesize the missing key.

## Complete training group order

- 0 TRAINING_MODE_FREESTYLE: initial=IDS_INSTRUCT_COMBAT_FREE_TRAIN [present_nonempty], fail=<empty pointer> [no_named_key], win=<empty pointer> [no_named_key]
  Subtitles: 
- 1 TRAINING_MODE_WOODEN_COMBO1: initial=IDS_INSTRUCT_COMBAT_WOOD_TRAIN [present_nonempty], fail=IDS_FAIL_COMBAT_WOOD_TRAIN [present_nonempty], win=IDS_WIN_COMBAT_WOOD_TRAIN [present_nonempty]
  Subtitles: IDS_TRAIN_WOOD_SUB, IDS_TRAIN_WOOD1_SUB0, IDS_TRAIN_WOOD1_SUB1, IDS_TRAIN_WOOD1_SUB2, IDS_TRAIN_WOOD1_SUB3, IDS_TRAIN_WOOD1_SUB4, IDS_TRAIN_WOOD1_SUB5, IDS_TRAIN_WOOD1_SUB6, IDS_TRAIN_WOOD1_SUB7, IDS_TRAIN_WOOD1_SUB8, IDS_TRAIN_WOOD1_SUB9, IDS_TRAIN_WOOD1_SUB10, IDS_TRAIN_WOOD1_SUB11, IDS_TRAIN_WOOD1_SUB12, IDS_TRAIN_WOOD1_SUB13, IDS_TRAIN_WOOD1_SUB14
- 2 TRAINING_MODE_TAUNT: initial=IDS_INSTRUCT_COMBAT_TAUNT_TRAIN [present_nonempty], fail=IDS_FAIL_COMBAT_TAUNT_TRAIN [present_nonempty], win=IDS_WIN_COMBAT_TAUNT_TRAIN [present_nonempty]
  Subtitles: IDS_TRAIN_TAUNT_SUB, IDS_TRAIN_TAUNT_SIG_SUB
- 3 TRAINING_MODE_BLOCK: initial=IDS_INSTRUCT_COMBAT_BLOCK_TRAIN [present_nonempty], fail=IDS_FAIL_COMBAT_BLOCK_TRAIN [present_nonempty], win=IDS_WIN_COMBAT_BLOCK_TRAIN [present_nonempty]
  Subtitles: IDS_TRAIN_BLOCK_SUB
- 4 TRAINING_MODE_TRIP: initial=IDS_INSTRUCT_COMBAT_TRIP_TRAIN [present_nonempty], fail=IDS_FAIL_COMBAT_TRIP_TRAIN [present_nonempty], win=IDS_WIN_COMBAT_TRIP_TRAIN [present_nonempty]
  Subtitles: IDS_TRAIN_TRIP_SUB
- 5 TRAINING_MODE_RECOVER_COUNTER: initial=IDS_INSTRUCT_COMBAT_RECOVER [present_nonempty], fail=IDS_FAIL_COMBAT_RECOVER [present_nonempty], win=IDS_WIN_COMBAT_RECOVER [present_nonempty]
  Subtitles: IDS_TRAIN_RECOVER_SUB
- 6 TRAINING_MODE_COUNTER: initial=IDS_INSTRUCT_COMBAT_COUNT_TRAIN [present_nonempty], fail=IDS_FAIL_COMBAT_COUNT_TRAIN [present_nonempty], win=IDS_WIN_COMBAT_COUNT_TRAIN [present_nonempty]
  Subtitles: IDS_TRAIN_COUNT_SUB
- 7 TRAINING_MODE_FAST_COUNTER: initial=IDS_INSTRUCT_COMBAT_FAST [present_nonempty], fail=IDS_FAIL_COMBAT_FAST [present_nonempty], win=IDS_WIN_COMBAT_FAST [present_nonempty]
  Subtitles: IDS_TRAIN_FAST_COUNT_SUB
- 8 TRAINING_MODE_THREESIXTY: initial=IDS_INSTRUCT_COMBAT_WIDE [present_nonempty], fail=IDS_FAIL_COMBAT_WIDE [present_nonempty], win=IDS_WIN_COMBAT_WIDE [present_nonempty]
  Subtitles: IDS_TRAIN_WIDE_SUB
- 9 TRAINING_MODE_RUNNING_SPECIAL: initial=IDS_INSTRUCT_COMBAT_RUN_SPEC [present_nonempty], fail=IDS_FAIL_COMBAT_RUN_SPEC [present_nonempty], win=IDS_WIN_COMBAT_RUN_SPEC [present_nonempty]
  Subtitles: IDS_TRAIN_RUN_SUB
- 10 TRAINING_MODE_WOODEN_COMBO2: initial=IDS_INSTRUCT_COMBAT_WOOD_ADV [present_nonempty], fail=IDS_FAIL_COMBAT_WOOD_TRAIN_ADV [present_nonempty], win=IDS_WIN_COMBAT_WOOD_TRAIN_ADV [present_nonempty]
  Subtitles: IDS_TRAIN_WOOD_SUB, IDS_TRAIN_WOOD2_SUB0, IDS_TRAIN_WOOD2_SUB1, IDS_TRAIN_WOOD2_SUB2, IDS_TRAIN_WOOD2_SUB3, IDS_TRAIN_WOOD2_SUB4, IDS_TRAIN_WOOD2_SUB5, IDS_TRAIN_WOOD2_SUB6, IDS_TRAIN_WOOD2_SUB7, IDS_TRAIN_WOOD2_SUB8, IDS_TRAIN_WOOD2_SUB9, IDS_TRAIN_WOOD2_SUB10, IDS_TRAIN_WOOD2_SUB11, IDS_TRAIN_WOOD2_SUB12, IDS_TRAIN_WOOD2_SUB13, IDS_TRAIN_WOOD2_SUB14, IDS_TRAIN_WOOD2_SUB15, IDS_TRAIN_WOOD2_SUB16, IDS_TRAIN_WOOD2_SUB17, IDS_TRAIN_WOOD2_SUB18, IDS_TRAIN_WOOD2_SUB19, IDS_TRAIN_WOOD2_SUB20, IDS_TRAIN_WOOD2_SUB21, IDS_TRAIN_WOOD2_SUB22, IDS_TRAIN_WOOD2_SUB23, IDS_TRAIN_WOOD2_SUB24, IDS_TRAIN_WOOD2_SUB25, IDS_TRAIN_WOOD2_SUB26
- 11 TRAINING_MODE_UNBLOCK: initial=IDS_INSTRUCT_COMBAT_UNBLO_TRAIN [present_empty], fail=IDS_FAIL_COMBAT_UNBLO_TRAIN [present_empty], win=IDS_WIN_COMBAT_UNBLO_TRAIN [present_empty]
  Subtitles: IDS_TRAIN_UNBLOCK_SUB
- 12 TRAINING_MODE_MEDIUM: initial=IDS_INSTRUCT_COMBAT_MED_TRAIN [present_nonempty], fail=IDS_FAIL_COMBAT_MED_TRAIN [present_empty], win=IDS_WIN_COMBAT_MED_TRAIN [present_empty]
  Subtitles: IDS_TRAIN_MED_SUB
- 13 TRAINING_MODE_FAST: initial=IDS_INSTRUCT_COMBAT_FAST_TRAIN [present_nonempty], fail=IDS_FAIL_COMBAT_FAST_TRAIN [present_empty], win=IDS_WIN_COMBAT_FAST_TRAIN [present_empty]
  Subtitles: IDS_TRAIN_FAST_SUB
- 14 TRAINING_MODE_FIGHT: initial=IDS_INSTRUCT_COMBAT_FIGHT_TRAIN [present_empty], fail=IDS_FAIL_COMBAT_FIGHT_TRAIN [present_empty], win=IDS_WIN_COMBAT_FIGHT_TRAIN [present_empty]
  Subtitles: IDS_TRAIN_FIGHT_SUB

## Reproduce

python -B work/combat_training_context_001/build_context.py --check
python -B work/combat_training_context_001/test_context.py

Default computes in memory. --write refuses existing outputs. --check regenerates and compares exact bytes. Tests must run with assertions enabled. All reads are local; source ISO checks cover the guarded object/entity extents and size, not a new full-image hash.
