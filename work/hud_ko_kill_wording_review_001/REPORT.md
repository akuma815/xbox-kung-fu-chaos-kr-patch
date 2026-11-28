# Independent KO / KILL wording review 001

## Result

The three exact authored proposals were reviewed individually against source pixels, native TXD identities, protected selectors/formats and bounded consumer evidence. No concrete semantic contradiction was found for generic category labels. This is an independent working-proposal review, not human approval, terminology adoption, layout clearance, build selection or distribution eligibility. No alternative wording was drafted and no authored entry was edited.

- **KO → KO:** Retention preserves the action-score category rather than inventing a lost-life definition. It is not newly Koreanized pixel text. The statistics wording K.O. 점수 does not require adding source-absent punctuation to the graphic. Whether retained Latin lettering is the intended localization style remains a human choice.
- **KILL → 킬:** The loanword keeps the credited-outcome category distinct from KO. Both event11 and event12 use K; it correctly avoids inventing a name for the indirect-credit subtype. It is recognizable as a category but does not explain the exact physical life-loss rule. Whether 킬 should coexist with 처치 점수 and 죽인 수 remains a human terminology/style decision, not a mechanically established consistency approval.
- **SUPER KILL!!! → 슈퍼 킬!!!:** The special-category distinction and three exclamation marks are retained. The proposal does not equate it with the manual command 필살기. The shared texture serves S in the alphabet and enum6 in feedback; wording judgment must cover both. It does not establish a particular attack input, fixed points, victim count or feedback recipient.

Current draft_worklist_017 rows were directly checked: STAT_NUM_KNOCKDOWN_POINTS = K.O. 점수, STAT_NUM_KILLS_POINTS = 처치 점수, STAT_LIVES_TAKEN and COMBAT_RULE_SCORE = 죽인 수. These are existing working vocabulary, not newly approved terminology. Their text was not changed. The authored source metadata status decoded_not_visually_inspected was preserved verbatim; this review separately records actually viewing all three exact decoded PNGs. They visibly read KO, KILL and SUPER KILL!!!.

## Semantic evidence and separate scope

1. KO: action producer1AF750 awards causing-actor events, with adapters19D600 supplying1..9 into19D240. The group record is independent of credited-outcome records. A local absence of life/energy checks is not a universal upstream eligibility proof. DOUBLE is count2; TRIPLE is count>2, not exactly three simultaneous victims. Numbered KO COMBO uses cumulative increments crossing multiples of five, separately from a pending action group and from action-history combo. Keeping KO does not collapse these scopes.
2. KILL:19D360 resolves credited actor and group eligibility, prioritizes +7F1/event10, then +7F2/event11, else event12. Producer1AA850 supplies indirect actor credit through event-associated current state. Its source-facing subtype name remains unknown.19CED0 maps11/12 to K; no subtype name is needed to retain their shared generic label. Exact universal life loss/final elimination remains unjoined.
3. SUPER KILL alphabet: event10 maps to S in19CED0 and feeds the credited-score channel. +7F1 is transient, set by several state entries, not a boss/actor class. KILL-family count bonuses do not prove every outcome is a manual Super Attack.
4. SUPER KILL feedback:198850's special-target branch alone performs the described energy subtraction/zero check. At1988AC the ordinary-target branch bypasses that check, passes credit/group eligibility and rejoins198942. +7F1, non-special identity and inactive-feedback guards lead to enum6. The event-controller+18 feedback owner is not proven identical to the credited actor or recipient. Conditional points doubling is not an unconditional meaning of the graphic.

The new semantics report supersedes the generalized depleted-target explanation in addendum001 and repeated in addendum002. Those older reports are historical evidence, not competing current conclusions. The new branch does not itself prove an ordinary target was alive: upstream caller conditions remain unknown. None of these gaps requires inventing an expanded meaning for these generic category names; explanatory or mechanism-specific localization would require further context.

## Mechanical evidence and limits

verify.py pins the exact authored SHA256 1383ed674ce4cc839d907f7d2bbffe2dc305add731d3312ddfeac16d820c0511 and every one of its seven context inputs. review.json records all exact input hashes. It checks original XBE SHA256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635 and original TXD SHA256 07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194. Three native structs and compressed pixel payloads, decoded PNG/RGBA hashes, source dimensions and all four selector records are checked directly. Width units2/4/8 are layout units, not points or counts. Native dimensions64/128/256 by32 are source geometry, not a demonstrated Hangul-fit limit.

All exact protected source format strings are rechecked against XBE bytes, including case-sensitive k/K/S, d/D, numeric %d substitutions, LF, p and C. These remain untouched; Korean words are proposed texture contents, not substitutions for selector bytes. The latest 11 bounded semantic code units/data are regenerated from original XBE via the existing make() function with bytecode writes disabled. Mechanical checks cannot judge naturalness or human style acceptance.

No Korean raster, glyph layout, rendering or runtime verification exists for these proposals. Sharing one texture means a future pixel edit affects both SUPER KILL consumers, but no such edit was made. Retained KO contributes zero new Koreanized assets; neither of the two changed word proposals is already a Koreanized pixel asset.

## Reproduction and tests

From the project directory run: python work/hud_ko_kill_wording_review_001/verify.py

PASS obtained. Default checker is read-only with no write/freeze mode. Seven in-memory negative tests reject category collapse, removed exclamation marks, false approval, treating retained KO as changed, wrong selector case, modified native geometry and omission of the SUPER KILL feedback consumer. Boundary fixtures cover counts0/1/2/3/4/99, cumulative4/5/9/10 and all +7F1/+7F2 combinations including simultaneous flags. These fixtures are explicitly models of reviewed source rules, not runtime traces or additional disassembly proof.

Only this new directory was created after an absence check. No source/game/build/prior-artifact changes, UI, focus/input, emulator, media playback or process inspection occurred. One initial text inspection used the host's wrong default codec and was repeated explicitly as UTF-8; no data was altered. No denied action or permission blocker occurred.
