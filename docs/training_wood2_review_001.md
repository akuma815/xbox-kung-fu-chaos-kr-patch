# WOOD2 independent subtitle review 001

## Result

Reviewed all 16 nonempty drafts against protected context, consumer evidence, extraction, and direct raw INF bytes. All source/hash/order/token checks passed. Eleven empty slots remain protected and receive no translation credit. No confirmed high-impact mistranslation was found; this is not human approval or distribution eligibility.

The important open judgment is SUB14: “콤보는 최대 네 번까지 이어진다!” preserves Four but may be heard as four follow-ons after the first attack. The count unit is unresolved. Do not silently replace it with four hits, four inputs, or four follow-ons. A human wording decision needs the unit evidence.

## Baselines

- `workspace/text/translation/training_wood2_draft_001.json`: `c960bda8ac1ee50cd892c85990d1a538bdc6f944dc0f5fdc238a46cfa83a138f`
- `workspace/text/reports/training_wood2_001/context.json`: `ed96b349be48d5f0fb47f022f01a396adb93d93c39cf1a1c0e989cde9d06d957`
- `work/analysis/training_text_consumers_002.json`: `b9ccb6d6ce90210f7d028abacbd7c445765acebe6bf0ac87bcc1e729f1fd4749`
- `workspace/text/source/global_en_strings.json`: `96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149`
- `extracted/jam/global_en/strings.inf`: `7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441`

## Per-entry review

### SUB0 — global_en:IDS_TRAIN_WOOD2_SUB0
- Source: Follow A Counter With A Knock-Down Attack!
- Draft: 반격 다음에는 적을 쓰러뜨리는 공격을 이어라!
- Review: Counter precedes knock-down attack. 쓰러뜨리는 may be read as defeating rather than knocking down; 넘어뜨리는 is an optional precision candidate, not an adopted term.
- Unselected proposal `wood2.review.001.sub0.alt1`: 반격 뒤에 적을 넘어뜨리는 공격을 이어라! Make knock-down less liable to mean defeat; requires wording approval.

### SUB1 — global_en:IDS_TRAIN_WOOD2_SUB1
- Source: Always Try And Follow A Counter With An Attack!
- Draft: 반격 뒤에는 언제나 공격을 이어 보라!
- Review: Always and try retained. No hit guarantee imported from SUB2.

### SUB2 — global_en:IDS_TRAIN_WOOD2_SUB2
- Source: If The Counter Lands, The Follow-on Will Hit Too!
- Draft: 반격이 맞으면, 이어지는 공격도 맞는다!
- Review: If-counter-lands condition and follow-on-hit consequence both retained; this reviews the source claim, not combat correctness.

### SUB3 — global_en:IDS_TRAIN_WOOD2_SUB3
- Source: Follow A Counter With An Unblockable Attack!
- Draft: 반격 뒤에 막을 수 없는 공격을 이어라!
- Review: Counter then unblockable attack retained. No fixed controller label or guaranteed knockdown added.

### SUB4 — global_en:IDS_TRAIN_WOOD2_SUB4
- Source: This Is One Of The Most Powerful Combos!
- Draft: 이건 가장 강력한 콤보 중 하나다!
- Review: One of the strongest retained; no unique strongest assertion.

### SUB5 — global_en:IDS_TRAIN_WOOD2_SUB5
- Source: Always Follow A Counter With A Powerful Attack!
- Draft: 반격 뒤에는 언제나 강력한 공격을 이어라!
- Review: Always plus powerful follow-on after counter retained. Powerful is not automatically a named heavy-attack command.

### SUB6 — global_en:IDS_TRAIN_WOOD2_SUB6
- Source: Longer Combos Are Useful For Multiple Enemies!
- Draft: 긴 콤보는 여러 적을 상대할 때 유용하다!
- Review: Multiple enemies retained without adding simultaneous hits or guaranteed defeat. Longer is rendered categorically as 긴; 더 긴 is a closer optional comparative.
- Unselected proposal `wood2.review.001.sub6.alt1`: 더 긴 콤보는 여러 적을 상대할 때 유용하다! Retain explicit comparative; optional, review together with SUB7.

### SUB7 — global_en:IDS_TRAIN_WOOD2_SUB7
- Source: Longer Combos Are Also Good Against Blocking Enemies!
- Draft: 긴 콤보는 방어하는 적을 상대할 때도 좋다!
- Review: Blocking enemies and also retained. Longer is rendered 긴; 더 긴 is optional and should be considered with SUB6.
- Unselected proposal `wood2.review.001.sub7.alt1`: 더 긴 콤보는 방어하는 적을 상대할 때도 좋다! Retain explicit comparative; optional, review together with SUB6.

### SUB8 — global_en:IDS_TRAIN_WOOD2_SUB8
- Source: The Longer The Combo The More Powerful It Becomes!
- Draft: 콤보가 길어질수록 더 강력해진다!
- Review: Longer-to-more-powerful correlation preserved, not faster, more hits, or an invented damage multiplier.

### SUB9 — global_en:IDS_TRAIN_WOOD2_SUB9
- Source: Follow An Attack With A Fast Attack!
- Draft: 공격 뒤에 빠른 공격을 이어라!
- Review: Attack then fast attack retained, not replacing the first attack. 빠른 공격 remains unapproved terminology.

### SUB10 — global_en:IDS_TRAIN_WOOD2_SUB10
- Source: This Will Catch Out Enemies Who Try And Counter You!
- Draft: 그러면 반격하려는 적의 허를 찌를 수 있다!
- Review: This connects to the attack→fast attack sequence in the adjacent source context. 허를 찌르다 is idiomatic; 수 있다 softens will slightly, without asserting guaranteed hit.
- Unselected proposal `wood2.review.001.sub10.alt1`: 그러면 반격하려는 적의 허를 찌른다! Preserve declarative will more directly; do not infer guaranteed combat hit.

### SUB11 — global_en:IDS_TRAIN_WOOD2_SUB11
- Source: Use To Catch Out Enemies Who Like To Counter!
- Draft: 반격하기 좋아하는 적의 허를 찔러라!
- Review: Habitual countering and catching off guard retained. Imperative omits explicit Use [this]; an optional alternative can make the preceding technique link explicit.
- Unselected proposal `wood2.review.001.sub11.alt1`: 이 방법으로 반격을 즐겨 쓰는 적의 허를 찔러라! Restore Use link without introducing a specific physical control.

### SUB12 — global_en:IDS_TRAIN_WOOD2_SUB12
- Source: Tag On An Unblockable Attack If Enemy Is Blocking!
- Draft: 적이 방어하고 있다면, 막을 수 없는 공격을 덧붙여라!
- Review: Enemy-is-blocking condition and adding an unblockable attack retained.

### SUB13 — global_en:IDS_TRAIN_WOOD2_SUB13
- Source: All Unblockable Attacks Will End A Combo!
- Draft: 막을 수 없는 공격은 모두 콤보를 끝낸다!
- Review: Universal unblockable-attack→combo-end implication retained. Does not assert only unblockables can end combos or every combo must end with one.

### SUB14 — global_en:IDS_TRAIN_WOOD2_SUB14
- Source: The Maximum Combo Length Is Four!
- Draft: 콤보는 최대 네 번까지 이어진다!
- Review: Four and maximum retained, but 네 번까지 이어진다 can mean four extensions after an initial attack. Input/attack/hit unit remains unknown. Do not silently adopt 4-hit or four follow-ons.
- Unselected proposal `wood2.review.001.sub14.alt1`: 콤보 길이는 최대 4다! Unit-neutral but unnatural; diagnostic alternative only, not recommended for selection without a human decision.

### SUB15 — global_en:IDS_TRAIN_WOOD2_SUB15
- Source: Combine Attacks Together And Discover MANY More!
- Draft: 공격을 조합해 훨씬 더 많은 콤보를 찾아내라!
- Review: Combine attacks and discover many more retained, with combos supplied from local topic. Stored source exists; exposure is unresolved, not globally unused.

## Scope and remaining gates

- The conditional static index domain is 0..14 only under the inspected mystic data and control-flow assumptions. SUB15 remains unresolved, not globally unused. Storage adjacency supports interpreting “This” and “Use”, but is not proof of runtime occurrence or scene order.
- Counter/follow-on order, conditional hit, one-of strongest, multiple opponents, longer/stronger, and all-unblockable-attacks-end-combos were checked independently. The inverse of the last proposition is not asserted.
- Candidate terms 콤보 / 반격 / 방어 / 빠른 공격 and imperative voice are unapproved. No proposal is selected, and the draft stays unchanged.
- The consumer is STYLE_HUD_SUBTITLE / FONT_SIMPLE. The nominal 640×200 rectangle is not a confirmed safe area or character limit; Korean glyph metrics, fit, timing, and runtime visibility remain untested.
- No ISO, source, ledger, draft, UI, emulator, windows, input, preview, or aggregate tests were modified or used. Only this review Markdown and its companion JSON were written.
- Review follows create-kr-patch translation-workflow and translation-artifacts conventions. Mechanical pass is separate from semantic judgment and human approval. Distribution eligibility remains false.
