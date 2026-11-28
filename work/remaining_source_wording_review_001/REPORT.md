# Remaining source wording: independent review 001

Seven frozen proposals independently reviewed. No confirmed semantic defect was found; none is human-approved, build-selected, or distribution-eligible.

## Per-unit findings

### global_en:IDS_TRAIN_WOOD_SUB
Press Buttons That Appear Over Wooden Man! → 목각 인형 위에 나타나는 버튼을 눌러라!

Preserves pressing the displayed buttons and their location above the dummy. 목각 인형 matches the current Wooden Man draft and related training role. No sequence/timing or button token has been invented.
Retain current proposal for review, or ask the author to adjust imperative register if a project-wide training voice is approved. No rewrite proposed here.
Current 목각 인형 is a working term, not human-approved. Generic key route is unresolved; WOOD1/WOOD2 style4 cannot be inherited.

Consumer/font/style/width: unresolved; left null.

### global_en:IDS_ACTION_TITLE
Actions → 동작

동작 is a plausible action-list heading and does not confuse Actions with the cinematic ACTION countdown. Source does not itself specify a control-button heading.
Retain concise heading, or reassess after observing the actual heading and companion labels. Do not expand to a controls-only meaning based on the key.
Exact heading consumer and font unresolved. No confirmed semantic defect.

Consumer/font/style/width: unresolved; left null.

### global_en:IDS_INSTRUCT_TITLE
Get Ready → 준비

준비 preserves the general Get Ready heading without adding a start input or claiming a player is ready. It compresses the exhortation into a nominal heading.
Retain short heading, or ask the author for a more explicit exhortation if actual screen voice calls for it.
A human style choice, not a mechanical defect. Exact heading consumer and font unresolved.

Consumer/font/style/width: unresolved; left null.

### global_en:IDS_C_RESULTS_LIFE_STAR
Stars Mean Lives → 별이 곧 목숨

별이 곧 목숨 preserves the source slogan relating stars to lives, and retains current 목숨 terminology. 곧 is rhetorically strong and can sound like direct equivalence; it states no explicit one-star/one-life rate. Adjacent gain/loss messages must remain separate.
Retain the source-like slogan, or ask the author for a less equivalential explanatory wording if the screen risks implying a universal exchange rate.
Human wording judgment: source itself says Stars Mean Lives, so the stronger reading is a risk candidate, not a confirmed mistranslation. No generic caption font is established.

Consumer/font/style/width: unresolved; left null.

### global_en:STAT_TOTAL_TIME_STINKY
Stinky Time → 악취 상태였던 시간

악취 상태였던 시간 distinguishes cumulative duration from acquisition count and treats Stinky as an adverse actor state, consistent with the native owner-state and timed score decrement. Past-tense stat wording fits historical statistics.
Retain the state-oriented proposal pending noun approval, or postpone the noun until visual/session evidence exists. Do not recast it as an item, named character, Mojo, or a beneficial charm.
악취 is not an official Korean name. Stat32 formatter4 establishes minutes:seconds, not a complete session or winner rule.

Conditional style 28 FONT_ORNATE: missing {"characters": "였", "codepoints": ["U+C600"], "count": 1, "hangul_count": 1}; advance width None.
Conditional style 29 FONT_SIMPLE: missing {"characters": "", "codepoints": [], "count": 0, "hangul_count": 0}; advance width [132.60000610351562, 132.60000610351562].

### global_en:STAT_NUM_TIMES_STINKY
Times with Stinky → 악취 상태가 된 횟수

악취 상태가 된 횟수 preserves the integer acquisition/transfer counter, rather than duration or number of attacks. It does not invent an input or specific hit/death trigger.
Retain pending the same noun decision as the duration and subtitle; revisit only if actual callback/event evidence changes the counted event interpretation.
Native callbacks increment stat33 on acquisition/transfer, formatter0 integer. Exact callback senders remain unresolved.

Conditional style 28 FONT_ORNATE: missing {"characters": "된", "codepoints": ["U+B41C"], "count": 1, "hangul_count": 1}; advance width None.
Conditional style 29 FONT_SIMPLE: missing {"characters": "", "codepoints": [], "count": 0, "hangul_count": 0}; advance width [137.6999969482422, 137.6999969482422].

### global_en:COMBAT_RULE_STINKY_SUB
Actor With Least Stink Wins → 악취가 가장 적은 배우가 승리한다

악취가 가장 적은 배우가 승리한다 preserves least-stink and actor-as-배우 consistently with the other rule subtitles. It avoids replacing the source with shortest time, fewest transfers, greatest score, or longest possession.
Retain source-level least-stink wording pending noun approval, or defer final wording until complete winner/session context is established. Do not invent a numeric winner formula.
High-impact rule context remains incomplete. No complete winner predicate, selectable-session acceptance, exact event trigger, or particle appearance is established. English free/team instructions remain empty.

Conditional style 3 FONT_SIMPLE: missing {"characters": "", "codepoints": [], "count": 0, "hangul_count": 0}; advance width [220.8000030517578, 220.8000030517578].

## Protected context and limits

363 multilingual source records checked against exact extracted INF bytes, framing and lexical controls. Both empty English Stinky instruction values remain empty. Ninja Team placeholder, Final Cut significant space and saved aliases are not translated by this review.

No human approval or build selection.
Manual pp24-25 omits Stinky and does not establish a Korean Stinky name; revision identity remains unproven.
Do not backfill German lucky-charm/longest-possession/10-point death rules into empty English instructions.
Metric profiles are conditional ABC advances on accepted006 files, not actual visibility, fit, clipping, alpha-support or runtime tests.
Missing glyphs leave widths null, with no substitution. Four unjoined entries have null styles/profiles/widths.
Semantic review found no confirmed mistranslation; human authority still governs noun, register, slogan strength and rule-context acceptance.

## Reproduction

Run python -B work/remaining_source_wording_review_001/verify_review.py. By default it verifies frozen report bytes; --write creates missing outputs only and refuses replacement. All writes are confined to this isolated review folder. No UI, emulator, windows or input was used.
