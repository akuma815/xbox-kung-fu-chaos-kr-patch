# Independent HUD action-score review 001

14/14 source identities and mechanical checks pass; no mechanical violations found. The 14 unchanged proposals preserve the supported action distinctions and are candidates for human wording choice, not approved or release-eligible text.

## Source and semantic findings

- hud-action-score-001:hud_attack: ATTACK → 공격. Generic attack preserved. Does not confuse ATTACK with the separate film ACTION banner or add a fixed button.
- hud-action-score-001:hud_heavy: HEAVY → 강한 공격. Heavy action remains distinct from Super Attack. Matches working 강한 공격; manual 헤비 어택 is a contextual alternative, not an adopted replacement. Human terminology choice remains.
- hud-action-score-001:hud_trip: TRIP → 넘어뜨리기. Trip is rendered as the combat action of toppling, distinct from grabbing and throwing. Manual contextual 넘어뜨리기 supports it; the broader catalog slash-list is not a requirement to merge these separate HUD selectors.
- hud-action-score-001:hud_fast: FAST → 빠른 공격. Fast attack preserved and distinct from COUNTER. Matches working 빠른 공격. Shared controller context does not collapse distinct feedback.
- hud-action-score-001:hud_throw: THROW → 던지기. Throw action preserved, not trip or grab. Manual contextual 던지기 supports it. Uppercase T selector remains distinct from lowercase t.
- hud-action-score-001:hud_kick: KICK → 발차기. Kick action preserved. Does not import the jump qualifier from the separate jump-kick selector.
- hud-action-score-001:hud_jumpkick: JUMP KICK → 점프 발차기. Jump qualifier and kick preserved. No specific input mapping added.
- hud-action-score-001:hud_running: RUNNING!!! → 달리기 공격!!!. RUNNING!!! has a running-action score consumer, supporting 달리기 공격!!! rather than a generic movement status. Matches current working 달리기 공격; manual 러닝 어택 remains an alternative requiring human choice. Three exclamation marks retained.
- hud-action-score-001:hud_taunt: TAUNT → 조롱하기. Taunting preserved. Matches working and manual contextual 조롱하기. Does not claim a guaranteed successful taunt, star award, or Super Attack.
- hud-action-score-001:hud_double: DOUBLE → 더블. DOUBLE remains a twofold modifier, without adding kills, KO, hit count or point multiplier. It composes d k, d K and dw, so must also work with SPIN ATTACK. 더블 is semantically plausible; human preference still required.
- hud-action-score-001:hud_triple: TRIPLE → 트리플. TRIPLE remains a threefold modifier, distinct from DOUBLE, without restricting it to KO/KILL. D k, D K and Dw are all retained. 트리플 is semantically plausible; human preference still required.
- hud-action-score-001:hud_combo: COMBO → 콤보. Combo preserved as a compositional label in numbered KO and KILL templates. Does not invent successful-hit counting or a four-action cap. Manual 콤보 supports the term but does not settle every binary event producer.
- hud-action-score-001:hud_counter: COUNTER → 반격. Counter action preserved as 반격, distinct from fast attack and general attack. I newline space %dp is preserved literally; no button or score amount inserted in the wording.
- hud-action-score-001:hud_spin_attack: SPIN ATTACK → 스핀 어택. Spin Attack preserved. Matches working 스핀 어택 and the contextual manual term. w composes standalone as well as dw/Dw; no claim that every spin label represents a Super Attack.

## Composition and invariants

The exact original XBE has nine action-score cases in 19C9D0–19CE9E mapped to m/s/t/f/w/T/c/j/r and the format %c LF %dp. The second score unit 19CED0–19D234 handles distinct KILL-family outcomes. The 47-entry, 40-byte alphabet performs first-match byte selection. Table width/height floats are geometry. Native pointer names and file/VA joins are checked independently from XBE headers. Bound code units for loading, selecting, layout, popup splitting and both scoring consumers are rechecked for exact bytes and gap-free instruction coverage.

Thirteen exact formats are protected, including spaces, case, percent argument types and LF. I and i are COUNTER and TAUNT; K and k are KILL and KO. dw and Dw select DOUBLE/TRIPLE plus SPIN ATTACK (pushes at 19CB9D and 19CC87); neither modifier can be reviewed only as a kill count. The numbered KO/KILL COMBO templates preserve count and points as separate insertions. Physical controller bindings, score values and event producers are not inferred from token letters.

## Reproduction and controls

Run python work/hud_action_score_review_001/verify.py from the project. It checks the exact authored-input hash, all declared inputs, 14 native structs/BC3 pixel hashes and PNG decoded-byte equivalence, selectors and pointer names, source formats, review pins, and 22 controls. Controls reject ID/source/width/token/case/duplicate/missing/role/multiplicity/approval changes. Score values -1, 0, 1, 2, 3, 4, 99 and 2147483647 exercise composition only, not gameplay reachability. A changed-prose control deliberately passes the structural validator but invalidates the full input pin and requires fresh semantic review.

All 14 PNGs were directly viewed as individual original-source images. No replacement textures or inferred Korean preview was made. The prior review was read as a format reference, not reused as evidence of this review.

## Limits

- Independent model review is not human wording acceptance. No input was promoted or edited.
- Native PNG visual inspection and BC3 re-decode are static source evidence, not translated rendering or runtime screenshots.
- Glyph supply, translated pixel geometry, display fit, renderer reachability, language-container residency and normal-play runtime are unverified.
- Source 4/8 width units are geometry, not action counts or awarded points. No Korean length limit is inferred from English texture width.
- Manual is an archival Korean reproduction with unproven regional/revision equivalence; terms are contextual matches rather than printed bilingual pairs. The printed black-button/control discrepancy remains unresolved and no fixed controls were introduced.
- Exact code/data bytes were checked; this review does not execute the XBE or exhaust all event producers or alternate consumers.
- Working catalog terms are not approved terminology. The production ko_strings ledger action rows are empty; catalog 017 provides the actual working terms.
- No free-prose validator is claimed. Mutation controls distinguish structural violations from human semantic judgments. Exact input SHA binds all wording reviewed.

## Hashes

Input: 67d9bc0373fb319948cad997823a7245b16e13c82e3f23975ff1aa0ebc53fc45

See review.json fixed_inputs for exact per-file input hashes and OUTPUT_SHA256.json for output hashes. The manifest excludes itself to avoid a circular hash.
