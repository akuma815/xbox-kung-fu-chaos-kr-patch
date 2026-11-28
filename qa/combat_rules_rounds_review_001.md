# combat_rules_rounds_review_001

Independent file-only review of 16 exact current Korean candidates. No confirmed Korean semantic or protected-information defect was found. This is not human approval or build/runtime eligibility.

## Exact bindings

- draft: `work/combat_rules_rounds_package_001/draft.json` SHA256 `f642f73d4c6ebeacfbd6ce723c68215663e91be377712e83ac19aa86cd1a8706`.
- context: `work/combat_rules_rounds_package_001/context.json` SHA256 `68ef5af14b8625578ba7cbe58efaa16729946220bf714b1a05a4c066dc3bc1ae`.
- authored: `workspace/text/translation/combat_rules_rounds_authored_001.json` SHA256 `c79f7c5b4ef159f8cc2a4f37f23a9dc65c2070b819b242556e051440e0ae1c2a`.
- serializer: `work/combat_rules_rounds_package_001/serialize_package.py` SHA256 `af1a211a2c58f4cd6888c99be2d4db652f24e017512130e3d550b38968128cc9`.
- tests: `work/combat_rules_rounds_package_001/test_package.py` SHA256 `7b785068104451291c59305d4bd3ff27dcaed855db5801323e72cdbefb7e1fa7`.
- Source context: `work/combat_training_context_001/combat_training_context_001.json` SHA256 `ddd7b8515cd512d6b04d19e0c0c8f2c5a919cac0c3dd3b056633f6a6872686b6`.
- Required context erratum: `work/combat_training_context_erratum_001/erratum.json` SHA256 `c346e8fd514fd2849bcb81d319ea5bfd20935d3684f3009f394af0b59d725778`.

## Confirmed evidence correction

Frozen context001 miscites LAM_3 as the five-taunt miniseries. The correct source is NINJA_3. LAM_3 specifies ten lives and supercharged KOs. Current Korean candidates need no change for this correction.

## Mechanical verification

- All EN/FR/DE source INF files independently parsed at 1115 records each.
- Candidate in-memory reparse: 16 replacements, 1099 byte-identical untouched records.
- Ordered controls, same-row action icons, blank rows, decimals, ASCII quotes, NBSP and significant trailing spaces retained.
- Code evidence: 23 independently redecoded ranges / 596 instructions; 91 inherited byte ranges, 95 pointer rows and four NC nodes verified.
- No INF, font, game, canonical or ISO output.

## Editorial choices

- rule_labels: Current labels match COMBAT_RULE_SCORE/TAKES/POINTS candidates. 생명 뺏기 can suggest transfer and 멋진 장면 adapts STYLE; full rule prose preserves the actual mechanics. Human wording choice remains open; no confirmed gameplay error.
- film_take: 기회는 단 한 번 preserves one chance but reduces the film-take pun. Editorial choice, not a confirmed rule error.

## Consumer scope

- complete_unit: Round label + separate counter + independently selected combat block + level block when permitted by dispatch.
- adjacent_level_units: 23
- adjacent_instruction_comparison: All ordinary/NC instruction sources in EN/FR/DE reviewed as supporting context; this review does not reapprove the existing Korean level translations.
- mode0: All four slots; no arbitrary combat/level Cartesian pair is declared reachable.
- mode3_closing: Round label and level only; decimal/combat omitted.
- mode1: NC level only; generic three-star combat wording must not replace warehouse four-star or finale five-star gates.
- layout: No combined-fit safety in bounded composer; synthetic 568.2-unit example is not an observed reachable Korean overflow.

## Reviewed entries

- `global_en:IDS_ROUND_BATTLE`: Separate label and numeric object: required rounds, not rounds already won.
- `global_en:IDS_ROUND_CHAMP`: Separate remaining-round label and decimal object preserved.
- `global_en:IDS_ROUND_CHAMP_CLOSING`: Winner bonus label; closing branch omits the decimal and combat-rule objects.
- `global_en:IDS_INSTRUCT_COMBAT_SCORE_FREE`: Kill-count scoring stays separate from STYLE performance points; team subject remains team.
- `global_en:IDS_INSTRUCT_COMBAT_SCORE_TEAM`: Kill-count scoring stays separate from STYLE performance points; team subject remains team.
- `global_en:IDS_INSTRUCT_COMBAT_TAKES_FREE`: Most lives remaining at scene end wins, and a lost life cannot be regained. Existing menu label is a human-review candidate, not an authorization to infer life transfer.
- `global_en:IDS_INSTRUCT_COMBAT_TAKES_TEAM`: Most lives remaining at scene end wins, and a lost life cannot be regained. Existing menu label is a human-review candidate, not an authorization to infer life transfer.
- `global_en:IDS_INSTRUCT_COMBAT_MOJO_FREE`: Longest possession time and killing the holder to steal are preserved. First-kill acquisition occurs only in FREE wording.
- `global_en:IDS_INSTRUCT_COMBAT_MOJO_TEAM`: Longest possession time and killing the holder to steal are preserved. First-kill acquisition occurs only in FREE wording.
- `global_en:IDS_INSTRUCT_COMBAT_POINTS_FREE`: Fighting/performance score and highest-score victory preserved, not reduced to kill count.
- `global_en:IDS_INSTRUCT_COMBAT_POINTS_TEAM`: Fighting/performance score and highest-score victory preserved, not reduced to kill count.
- `global_en:IDS_INSTRUCT_COMBAT_NINJA_FREE`: Three-star advancement is preserved within this source record; warehouse four-star and finale five-star instructions remain distinct.
- `global_en:IDS_INSTRUCT_COMBAT_SUDDEN_FREE`: One chance and last surviving player/team preserved. Film-take metaphor is reduced and remains an editorial choice.
- `global_en:IDS_INSTRUCT_COMBAT_SUDDEN_TEAM`: One chance and last surviving player/team preserved. Film-take metaphor is reduced and remains an editorial choice.
- `global_en:IDS_INSTRUCT_COMBAT_WOODEN_FREE`: Destroy the most dummies; Super Attacks keep enemies away longer. No invented extra dummy-point reward.
- `global_en:IDS_INSTRUCT_COMBAT_WOODEN_TEAM`: Destroy the most dummies; Super Attacks keep enemies away longer. No invented extra dummy-point reward.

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
