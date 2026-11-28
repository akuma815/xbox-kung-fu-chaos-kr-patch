# WOOD1 basic-combo subtitle independent review 001

Review of 15 existing drafts, IDs 0..14. All wording remains unapproved and outside ISO002. No source, draft, ledger or game changes.

## Main findings

- SUB3: getting up is plausible after knockdown, not independently established from Recover. Keep interpretation open.
- SUB6: 한꺼번에 strengthens multiple enemies into simultaneity; a narrower candidate removes it.
- SUB10: current text keeps f then b while requiring block first. Alternative removes the added fast-attack label without changing token order.
- 목인, 반격, 콤보 and the commanding voice require human decisions. Five individual alternatives are proposals only.
- All 15 reviewed entries and five alternatives preserve controls and exact combo groups. Total original action tokens: 17.

## Consumer and review limits

HUD_SUBTITLE uses SIMPLE at nominal scale 0.9 with tokens enabled. Icons depend on controller configuration. The nominal 640×200 rectangle is not proven capacity. Overflow fallback/opacity is not proven automatic wrapping. No character-count limit or fit claim is made. Glyphs, metrics, timing and runtime remain unverified.

No UI or emulator was used, and no aggregate tests were added or run. The existing 174-test snapshot is not relabeled or extended by this review. Source context raw lines were hash/decode checked, not re-extracted from disc.

## Pinned evidence

- workspace/text/translation/training_wood1_draft_001.json: 1f123e3ad54fb6fc76cbc0c1ce57bbb59666e21f1a62a6839ff18b2797a5832c
- workspace/text/reports/training_wood1_001/context.json: 3023499eb0038e45c1d61627c3865e329b9136eabe5ba60a77c2837460120536
- work/analysis/training_text_consumers_002.json: b9ccb6d6ce90210f7d028abacbd7c445765acebe6bf0ac87bcc1e729f1fd4749

## Per-entry independent findings

### SUB0 · terminology_judgment

ID: global_en:IDS_TRAIN_WOOD1_SUB0
Reviewed wording: training-wood1-draft-001:global_en:IDS_TRAIN_WOOD1_SUB0
Source (read-only display): Hit Wooden Man By Pressing The Button Shown!
Draft (read-only display): 표시된 버튼을 눌러 목인을 때려라!

Shown button, press action and practice target are retained. 목인 is a plausible martial-arts dummy term but may be less immediately clear than a descriptive label. No official Korean term or speaker identity has been established.

Decision/evidence needed: Human choice of 목인 versus a descriptive practice-target name; do not silently globalize this term.

Unselected alternative training-wood1-review-001:SUB0:alternative-01: 표시된 버튼을 눌러 나무 수련 인형을 때려라!
Descriptive alternative to the unapproved 목인 term; longer, and neither fit nor preference is claimed.

### SUB1 · no_specific_semantic_issue_found

ID: global_en:IDS_TRAIN_WOOD1_SUB1
Reviewed wording: training-wood1-draft-001:global_en:IDS_TRAIN_WOOD1_SUB1
Source (read-only display): Your Last Combo Is Shown Top Left Of Screen!
Draft (read-only display): 방금 쓴 콤보는 화면 왼쪽 위에 표시된다!

방금 쓴 preserves the most recent combo, not a final combo. Left and top are both retained. This is source instruction fidelity, not verification of Korean HUD position.

Decision/evidence needed: Verify actual HUD position when runtime checks are permitted.

### SUB2 · wording_judgment

ID: global_en:IDS_TRAIN_WOOD1_SUB2
Reviewed wording: training-wood1-draft-001:global_en:IDS_TRAIN_WOOD1_SUB2
Source (read-only display): Simple But Weak Combo That Will Knock Down Enemy!
Draft (read-only display): 간단하지만 약한 콤보로 적을 쓰러뜨린다!

Ease/simple, low power and knockdown are retained. 쓰러뜨린다 can also suggest defeat in Korean, but the following quick recovery narrows it to knockdown; 넘어뜨린다 would disambiguate without changing the weak/simple contrast.

Decision/evidence needed: Human judgment on knockdown clarity and the tutorial voice.

Unselected alternative training-wood1-review-001:SUB2:alternative-01: 간단하지만 위력이 약한 콤보로 적을 넘어뜨린다!
Makes low power and temporary knockdown explicit; not an approved replacement.

### SUB3 · context_unresolved_high_impact

ID: global_en:IDS_TRAIN_WOOD1_SUB3
Reviewed wording: training-wood1-draft-001:global_en:IDS_TRAIN_WOOD1_SUB3
Source (read-only display): Enemies Will Recover Quickly From This Combo!
Draft (read-only display): 이 콤보에 맞은 적은 금방 일어난다!

The preceding subtitle explicitly says knock down, making getting up a strong contextual hypothesis. Recover itself does not prove a get-up animation: regaining control or recovering from hit stun are still possible. Author commentary is not independent evidence. Do not translate this as health regeneration either.

Decision/evidence needed: Bind this subtitle to its combat state/animation or an applicable primary description. Until then neither the current narrow getting-up reading nor a broader alternative is approved.

Unselected alternative training-wood1-review-001:SUB3:alternative-01: 이 콤보에 맞아도 적은 금방 다시 움직인다!
Broader recovery-of-action candidate, conditional on that meaning; not an established solution and not a health-recovery claim.

### SUB4 · no_specific_semantic_issue_found

ID: global_en:IDS_TRAIN_WOOD1_SUB4
Reviewed wording: training-wood1-draft-001:global_en:IDS_TRAIN_WOOD1_SUB4
Source (read-only display): This Weak Combo Can Be Easily Blocked!
Draft (read-only display): 이 약한 콤보는 쉽게 막힌다!

Weak and easily blocked are both preserved. Passive 막힌다 correctly refers to the combo being stopped rather than instructing the player to block.

Decision/evidence needed: Approve terminology/voice and test display before eligibility.

### SUB5 · no_specific_semantic_issue_found

ID: global_en:IDS_TRAIN_WOOD1_SUB5
Reviewed wording: training-wood1-draft-001:global_en:IDS_TRAIN_WOOD1_SUB5
Source (read-only display): Powerful But Slow Attack That Cannot Be Blocked!
Draft (read-only display): 강력하지만 느리고, 막을 수 없는 공격이다!

Powerful, slow and cannot be blocked are distinct claims, all retained. This says unblockable, not invulnerable, unavoidable or impossible to interrupt.

Decision/evidence needed: Approve wording and test display; do not add dodge/counter rules not present here.

### SUB6 · context_unresolved_high_impact

ID: global_en:IDS_TRAIN_WOOD1_SUB6
Reviewed wording: training-wood1-draft-001:global_en:IDS_TRAIN_WOOD1_SUB6
Source (read-only display): You Can Take Out Multiple Enemies With This Attack!
Draft (read-only display): 이 공격으로 여러 적을 한꺼번에 제압할 수 있다!

여러 적 preserves plurality and 제압 avoids asserting death or permanent removal. 한꺼번에 adds simultaneous effect more explicitly than the source multiple enemies. It is plausible for a sweeping attack, but the supplied subtitle/consumer evidence does not establish simultaneous hits.

Decision/evidence needed: Prefer removing the added simultaneity if the intended attack behavior remains unverified; human wording judgment still required.

Unselected alternative training-wood1-review-001:SUB6:alternative-01: 이 공격으로 여러 적을 제압할 수 있다!
Removes the added simultaneous-effect claim while preserving plurality and non-lethal-neutral take out.

### SUB7 · no_specific_semantic_issue_found

ID: global_en:IDS_TRAIN_WOOD1_SUB7
Reviewed wording: training-wood1-draft-001:global_en:IDS_TRAIN_WOOD1_SUB7
Source (read-only display): Powerful Unblockable Combo! Use If Enemy Is Blocking!
Draft (read-only display): 막을 수 없는 강력한 콤보다! 적이 방어할 때 써라!

Power and unblockability are preserved, with the tactical condition enemy is blocking. It does not tell the player to block first; that separate condition belongs to SUB10.

Decision/evidence needed: Human approval of combat terminology and commanding tutorial voice.

### SUB8 · wording_judgment

ID: global_en:IDS_TRAIN_WOOD1_SUB8
Reviewed wording: training-wood1-draft-001:global_en:IDS_TRAIN_WOOD1_SUB8
Source (read-only display): You Flash RED When Performing An Unblockable Attack!
Draft (read-only display): 막을 수 없는 공격을 하면 네가 빨갛게 번쩍인다!

Red, flashing, the player as subject and the unblockable-attack condition are preserved. 네가 is explicit and slightly unnatural compared with 몸이, but substituting body would add a visual localization claim not established by text alone. Do not confuse this with yellow counter trails.

Decision/evidence needed: Choose voice/subject wording and verify the visual signal later; current sentence is not an observed rendering claim.

### SUB9 · no_specific_semantic_issue_found

ID: global_en:IDS_TRAIN_WOOD1_SUB9
Reviewed wording: training-wood1-draft-001:global_en:IDS_TRAIN_WOOD1_SUB9
Source (read-only display): If Enemies Flash RED, Hit Them Before They Hit You!
Draft (read-only display): 적이 빨갛게 번쩍이면, 맞기 전에 먼저 때려라!

The enemy is the red-flashing subject; hit first before receiving the enemy hit is preserved. It is not a command to wait, block, or counter after being struck.

Decision/evidence needed: Confirm readable timing and signal in runtime later.

### SUB10 · wording_judgment_high_impact

ID: global_en:IDS_TRAIN_WOOD1_SUB10
Reviewed wording: training-wood1-draft-001:global_en:IDS_TRAIN_WOOD1_SUB10
Source (read-only display): Use \f To Counter Enemy's Attacks, But Block \b First!
Draft (read-only display): 빠른 공격 \f로 반격하되, 먼저 방어 \b부터 해라!

Literal token order is f then b, as in source, while 먼저 and 부터 clearly require the BLOCK action before the counter. No physical button names are substituted. 빠른 공격 is an added action label absent from this source sentence; action index 1 alone does not prove that Korean label. A particle attached to a configurable icon also invites inconsistent spoken reading, avoidable with button phrasing.

Decision/evidence needed: Approve the action-label evidence or use an alternative without the extra fast-attack label. Preserve token order while keeping blocking-first explicit.

Unselected alternative training-wood1-review-001:SUB10:alternative-01: \f 버튼으로 적의 공격에 반격해라! 단, 먼저 \b 버튼으로 막아야 한다!
Preserves f-before-b text order, explicitly states blocking first, retains enemy attack target and avoids an unproven fast-attack label and icon-bound particle.

### SUB11 · no_specific_semantic_issue_found

ID: global_en:IDS_TRAIN_WOOD1_SUB11
Reviewed wording: training-wood1-draft-001:global_en:IDS_TRAIN_WOOD1_SUB11
Source (read-only display): Notice How Counters Have YELLOW Trails?
Draft (read-only display): 반격에 노란 궤적이 남는 게 보이나?

Counter attacks, yellow and trails are all retained. 궤적 is distinct from the red flashing condition; the question asks the learner to notice an effect. It does not promise that every yellow effect means a counter.

Decision/evidence needed: Human approval of 반격 and 궤적; visual-effect fidelity remains unverified.

### SUB12 · no_specific_semantic_issue_found

ID: global_en:IDS_TRAIN_WOOD1_SUB12
Reviewed wording: training-wood1-draft-001:global_en:IDS_TRAIN_WOOD1_SUB12
Source (read-only display): More Powerful Than The Simple \a,\a,\a Combo!
Draft (read-only display): 단순한 \a,\a,\a 콤보보다 강력하다!

The exact a,a,a combo is the comparison baseline, not the newly demonstrated combo. Greater power is preserved; no exact damage number is introduced. 단순한 versus SUB2 간단하지만 is a possible style choice, not a demonstrated semantic defect.

Decision/evidence needed: Keep the preceding demonstrated move context when displaying the sentence; do not invent its input array.

### SUB13 · no_specific_semantic_issue_found

ID: global_en:IDS_TRAIN_WOOD1_SUB13
Reviewed wording: training-wood1-draft-001:global_en:IDS_TRAIN_WOOD1_SUB13
Source (read-only display): And Faster Than The Simple \a,\a,\a Combo!
Draft (read-only display): 게다가 단순한 \a,\a,\a 콤보보다 빠르다!

게다가 preserves the additive relation to SUB12. Faster is compared with the same exact a,a,a baseline. This is attack/combo speed, not enemy recovery speed; no get-up claim is introduced.

Decision/evidence needed: Keep SUB12/SUB13 context and exact baseline tokens.

### SUB14 · no_specific_semantic_issue_found

ID: global_en:IDS_TRAIN_WOOD1_SUB14
Reviewed wording: training-wood1-draft-001:global_en:IDS_TRAIN_WOOD1_SUB14
Source (read-only display): The Basic Combos Are \a,\a,\a And \a,\a,\f And \a,\a,\h!
Draft (read-only display): 기본 콤보는 \a,\a,\a 그리고 \a,\a,\f 그리고 \a,\a,\h!

All three source combo arrays and their order are preserved: a,a,a; a,a,f; a,a,h. Repeated 그리고 is somewhat repetitive but clearly separates the three combos and does not collapse them into one nine-input sequence.

Decision/evidence needed: Keep each three-input group visually distinct without altering protected commas or controls. Layout remains unverified.

## Next steps

Resolve the indicated interpretation and terminology/voice choices against this pinned baseline. Do not auto-apply alternatives. Preserve draft lineage and protected data on any approved selection. Complete actual consumer/glyph/layout and runtime evidence before distribution eligibility. This review alone neither approves wider drafting nor authorizes release.
