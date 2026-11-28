# Battle-flow Korean candidate review 001

## Outcome

Independent review of 14 bounded candidates, with the previous draft’s Select reused by reference. No translation, source, approval state, or build input was modified. All terms and alternatives remain unapproved.

- Mechanical checks: PASS (85 checks).
- Clear semantic errors confirmed: 0.
- Recommended semantic clarification: make required **round wins** explicit in IDS_NUMBER_WINS_TITLE. The current candidate can be understood correctly but also leaves rounds played/won ambiguous.
- The Maybe joke and Free for All / Team Play distinction are preserved. Which Scene has legitimate style alternatives. Taunt power-up wording must not acquire unproved mechanics.

## Method and fixed evidence

Read create-kr-patch translation workflow. Compared the English baseline and actual seven FES sources independently before treating draft rationale as a proposed justification. Verified complete baseline/source/draft hashes, all 14 original byte slices and line hashes, actual reference tags and attributes, counts, whitespace, stored UTF-16 counts, state flags and Select ownership. These static checks do not establish rendering capacity or approval.

### Input SHA-256

- `workspace/text/reports/ui_battle_flow_001/context.json`: `682ee53d67f77d0153f1cbac91407068efa17f2e388f0869f7ec5209d0480343`
- `workspace/text/translation/ui_battle_flow_draft_001.json`: `497ae3ff1083b69b576b8715facb9b0d857a3ed8e61c407589760782ed1463b3`
- `workspace/text/source/global_en_strings.json`: `96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149`
- `extracted/jam/global_en/strings.inf`: `7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441`
- `workspace/text/translation/ui_title_menu_draft_001.json`: `7cc4181ae2601cc9f3ca75fa7e7426a83168f13566f73871026333ac7e192b5f`
- `extracted/jam/front_end_en/battlemode.fes`: `de3c8479967bb46419bf653335c9b9a6145616f327d88de5076b23613c0d8da5`
- `extracted/jam/front_end_en/battlecharacters.fes`: `eabc0a17870b115511c9825357849c0db95844421fc847aff40fec54ea1d256f`
- `extracted/jam/front_end_en/battlecharactersteam.fes`: `7862a696d9d22a6e440e16d96ef08a324674d24fe6af85011a6ea38e7bac1b17`
- `extracted/jam/front_end_en/battlelevelinitial.fes`: `9276efab800901816a727125411fefeae4385c2b8be754ec29d6af5834c69bea`
- `extracted/jam/front_end_en/battledetailsinitial.fes`: `bc96e5c94dd537ff10174010dec4bdf228294d182536fc0c93901925285943de`
- `extracted/jam/front_end_en/battlelevel.fes`: `f04cfb9564b307ca656b5607457d0a35c94991dafcd5db560482494bdb77c39e`
- `extracted/jam/front_end_en/battledetails.fes`: `f8ff3dd2f89b8c114f16a5da0367595b6e224a9beed98ae4b87069f5758ca011`

## Unit-level review

### global_en:IDS_BATTLE_MODE_TITLE

- Source: "Battle Game"
- Candidate: "대전"
- Finding: **supported_candidate**. Battle Game is the enclosing screen for the two versus modes, not a particular combat rule. 대전 gives the appropriate category. Battle is shared with the prior main-menu candidate; retain one scoped decision.
- Unapproved options: "대전 모드"
- Actual evidence: `extracted/jam/front_end_en/battlemode.fes:2` (title)

### global_en:IDS_BUTTON_BACK

- Source: "Back"
- Candidate: "뒤로"
- Finding: **supported_candidate**. The seven screens use this key as the B negative-button label. 뒤로 expresses navigation back without promising cancellation, save loss, or exit to title.
- Actual evidence: `extracted/jam/front_end_en/battlemode.fes:2` (negativebuttontext), `extracted/jam/front_end_en/battlecharacters.fes:2` (negativebuttontext), `extracted/jam/front_end_en/battlecharactersteam.fes:2` (negativebuttontext), `extracted/jam/front_end_en/battlelevelinitial.fes:2` (negativebuttontext), `extracted/jam/front_end_en/battledetailsinitial.fes:2` (negativebuttontext), `extracted/jam/front_end_en/battlelevel.fes:2` (negativebuttontext), `extracted/jam/front_end_en/battledetails.fes:2` (negativebuttontext)

### global_en:IDS_BATTLE_MODE_BUTTON_FREE

- Source: "Free for All"
- Candidate: "개인전"
- Finding: **supported_candidate**. battlemode.fes:4 binds GAME_MODE_FREE_FOR_ALL to battlecharacters.fes; the paired subtitle explicitly says to fight for yourself. 개인전 contrasts individual competition with 팀전. It must not be rendered as free practice or solo campaign.
- Unapproved options: "자유 대전"
- Decision/limit: Alternative 자유 대전 is less explicit about lack of teams; no reason to prefer it over 개인전 on this evidence.
- Actual evidence: `extracted/jam/front_end_en/battlemode.fes:4` (text)

### global_en:IDS_BATTLE_MODE_SUBTITLE_FREE

- Source: "Fight For Your Own Self"
- Candidate: "나 자신을 위해 싸워라!"
- Finding: **style_alternative**. Fight For Your Own Self describes self-interest in the free-for-all option. 나 자신을 위해 싸워라! retains that idea but switches second-person your to first-person 나 within an imperative. This can read as the player speaking a slogan; not a demonstrated functional mistranslation.
- Unapproved options: "자신을 위해 싸워라!"
- Decision/limit: Human voice choice: keep the slogan perspective or use neutral 자신. Exclamation adds energetic tone not present as punctuation in the source.
- Actual evidence: `extracted/jam/front_end_en/battlemode.fes:4` (subtitle)

### global_en:IDS_BATTLE_MODE_BUTTON_TEAM

- Source: "Team Play"
- Candidate: "팀전"
- Finding: **supported_candidate**. battlemode.fes:6 binds GAME_MODE_TEAM to battlecharactersteam.fes. That actual screen contains PLAYER_1_TEAM through PLAYER_4_TEAM toggles with SPECIAL_TEAM. 팀전 conveys team opposition without inventing a fixed two-player or cooperative campaign rule.
- Actual evidence: `extracted/jam/front_end_en/battlemode.fes:6` (text)

### global_en:IDS_BATTLE_MODE_SUBTITLE_TEAM

- Source: "Fight For People You Maybe Like"
- Candidate: "어쩌면 마음에 드는 사람들을 위해 싸워라!"
- Finding: **style_alternative**. The source is Fight For People You Maybe Like. Maybe qualifies liking the people, not whether a team is randomly assigned or whether they will like you back. 어쩌면 마음에 드는 사람들을 위해 싸워라! preserves uncertain affection and the joke. It is a somewhat long literal sentence, not a clear semantic error.
- Unapproved options: "좋아할지도 모르는 사람들을 위해 싸워라!"
- Decision/limit: Human voice decision; do not replace with 좋아하는 사람들, which drops the uncertainty, or 친구들, which asserts a relationship. No width failure is established.
- Actual evidence: `extracted/jam/front_end_en/battlemode.fes:6` (subtitle)

### global_en:IDS_BUTTON_CONTINUE

- Source: "Continue"
- Candidate: "계속"
- Finding: **supported_candidate**. A positive-button label on character selection and battle settings advances to the next setup/instruction screen. 계속 is suitable; no evidence supports 다시 시작 or saved-game 이어하기 in this consumer.
- Actual evidence: `extracted/jam/front_end_en/battlecharacters.fes:2` (positivebuttontext), `extracted/jam/front_end_en/battlecharactersteam.fes:2` (positivebuttontext), `extracted/jam/front_end_en/battledetailsinitial.fes:2` (positivebuttontext), `extracted/jam/front_end_en/battledetails.fes:2` (positivebuttontext)

### global_en:IDS_CHAR_TITLE

- Source: "Character Selection"
- Candidate: "캐릭터 선택"
- Finding: **supported_candidate**. The actual screens declare SCREEN_TYPE_CHAR_SELECT and character/outfit options. 캐릭터 선택 expresses the heading without naming individual characters or translating deferred dynamic labels.
- Actual evidence: `extracted/jam/front_end_en/battlecharacters.fes:2` (title), `extracted/jam/front_end_en/battlecharactersteam.fes:2` (title)

### global_en:IDS_LEVEL_SELECT_TITLE

- Source: "WHICH SCENE?"
- Candidate: "어느 장면?"
- Finding: **style_alternative**. WHICH SCENE? is the heading for LEVELSELECT with LEVEL_TYPE_MULTIPLAYER and SELECT_TYPE_BATTLE. 어느 장면? retains the source question and scene vocabulary. 장면 선택 is a functional alternative; 스테이지 선택 gives more explicit game navigation but discards scene wording. The FES proves level choice, not that a Korean film-set term is mandatory.
- Unapproved options: "장면 선택", "스테이지 선택"
- Decision/limit: Confirm human preference for question-style film wording versus conventional navigation. The shared key also occurs in champlevel.fes, storydetails.fes, and varietylevel.fes; do not adopt a battle-only reinterpretation globally.
- Actual evidence: `extracted/jam/front_end_en/battlelevelinitial.fes:2` (title), `extracted/jam/front_end_en/battlelevel.fes:2` (title)

### global_en:IDS_BATTLE_DETAILS_TITLE

- Source: "Battle Details"
- Candidate: "대전 설정"
- Finding: **supported_candidate**. This screen contains adjustable combat, taunt-power-up and speed toggles, plus initial win target. 대전 설정 is a justified functional translation of Battle Details; 세부 정보 could misleadingly suggest a read-only information page.
- Actual evidence: `extracted/jam/front_end_en/battledetailsinitial.fes:2` (title), `extracted/jam/front_end_en/battledetails.fes:2` (title)

### global_en:IDS_NUMBER_WINS_TITLE

- Source: "Number of Rounds to Win "
- Candidate: "승리에 필요한 라운드 수 "
- Finding: **semantic_clarity_revision_recommended**. Source Number of Rounds to Win and the actual NUMBER_OF_WINS binding establish a required round-win count, not a fixed total match length. 승리에 필요한 라운드 수 can be read correctly, but does not explicitly say those rounds must be won. This is an avoidable high-impact ambiguity rather than proof that the current wording explicitly states total rounds.
- Unapproved options: "필요한 라운드 승리 수 ", "승리에 필요한 라운드 승수 "
- Decision/limit: Recommend human choice of wording explicitly saying round wins. Preserve the one trailing U+0020 during any later authorized edit. Do not claim a numeric range, best-of formula, victory timing or reset behavior without value/consumer evidence.
- Actual evidence: `extracted/jam/front_end_en/battledetailsinitial.fes:4` (text)

### global_en:COMBAT_RULE_TITLE

- Source: "Combat Rule"
- Candidate: "전투 규칙"
- Finding: **supported_candidate**. A TOGGLE with gameproperty COMBAT_RULE supports 전투 규칙. The label alone does not establish which rule values are available. Do not fold individual victory conditions into this heading.
- Actual evidence: `extracted/jam/front_end_en/battledetailsinitial.fes:6` (text), `extracted/jam/front_end_en/battledetails.fes:4` (text)

### global_en:IDS_POWER_UP_TITLE

- Source: "Power-up With Taunting"
- Candidate: "도발로 파워업"
- Finding: **context_needed_for_mechanic_specific_rewording**. The English label explicitly connects power-up with taunting; both battle detail files bind it to BatAllowTauntMoves. 도발로 파워업 stays within those facts. The property name alone does not prove damage bonuses, gauge filling, activation count, duration, healing, or a particular special attack. These mechanics must not be added.
- Unapproved options: "도발로 강화"
- Decision/limit: Current literal candidate is reviewable without inventing a mechanic. Any move-specific replacement needs code/manual/runtime evidence and cross-key terminology review. Shared championship consumer uses ChaAllowTauntMoves; do not assert battle-only property applicability for the global string. Power-up and taunt terminology remain unapproved.
- Actual evidence: `extracted/jam/front_end_en/battledetailsinitial.fes:8` (text), `extracted/jam/front_end_en/battledetails.fes:6` (text)

### global_en:GAME_SPEED_TITLE

- Source: "Game Speed"
- Candidate: "게임 속도"
- Finding: **supported_candidate**. The TOGGLE is bound to BatGameSpeed. 게임 속도 is direct and does not confuse speed with round duration or difficulty. Available values and their display are outside this batch.
- Actual evidence: `extracted/jam/front_end_en/battledetailsinitial.fes:10` (text), `extracted/jam/front_end_en/battledetails.fes:8` (text)

## Reused wording and scope

Select = 선택 remains owned by ui_title_menu_draft_001.json. Its baseline record index, raw-source hash and absence from the new draft entries passed. Actual positive A labels on battlemode and both battlelevel screens fit 선택. No duplicate wording entry or new approval was created.

The source route is battlemode -> either character screen -> battlelevelinitial -> battledetailsinitial -> battleinstructions. The separate battlelevel -> battledetails chain is also present; its incoming runtime route was not established. Only initial details includes NUMBER_OF_WINS. Team character selection adds PLAYER_n_TEAM toggles. These static links are not a runtime navigation test.

Additional file-only shared-key inspection found Which Scene in championship, story and variety screens; Character Selection in other character screens; and Power-up With Taunting in champdetails bound to ChaAllowTauntMoves. The JSON records exact lines and hashes. This review does not overwrite global wording based only on a battle-specific interpretation.

## Mechanical check ledger

- PASS: Baseline file SHA-256
- PASS: Draft file SHA-256
- PASS: Actual strings.inf SHA-256
- PASS: Actual FES SHA-256: extracted/jam/front_end_en/battlemode.fes
- PASS: Actual FES SHA-256: extracted/jam/front_end_en/battlecharacters.fes
- PASS: Actual FES SHA-256: extracted/jam/front_end_en/battlecharactersteam.fes
- PASS: Actual FES SHA-256: extracted/jam/front_end_en/battlelevelinitial.fes
- PASS: Actual FES SHA-256: extracted/jam/front_end_en/battledetailsinitial.fes
- PASS: Actual FES SHA-256: extracted/jam/front_end_en/battlelevel.fes
- PASS: Actual FES SHA-256: extracted/jam/front_end_en/battledetails.fes
- PASS: Exact bounded IDs and counts
- PASS: Unapproved non-build state
- PASS: global_en:IDS_BATTLE_MODE_TITLE protected identity
- PASS: global_en:IDS_BATTLE_MODE_TITLE stored UTF-16 lengths
- PASS: global_en:IDS_BATTLE_MODE_TITLE source/draft framing and trailing spaces
- PASS: global_en:IDS_BATTLE_MODE_TITLE actual reference extracted/jam/front_end_en/battlemode.fes:2
- PASS: global_en:IDS_BUTTON_BACK protected identity
- PASS: global_en:IDS_BUTTON_BACK stored UTF-16 lengths
- PASS: global_en:IDS_BUTTON_BACK source/draft framing and trailing spaces
- PASS: global_en:IDS_BUTTON_BACK actual reference extracted/jam/front_end_en/battlemode.fes:2
- PASS: global_en:IDS_BUTTON_BACK actual reference extracted/jam/front_end_en/battlecharacters.fes:2
- PASS: global_en:IDS_BUTTON_BACK actual reference extracted/jam/front_end_en/battlecharactersteam.fes:2
- PASS: global_en:IDS_BUTTON_BACK actual reference extracted/jam/front_end_en/battlelevelinitial.fes:2
- PASS: global_en:IDS_BUTTON_BACK actual reference extracted/jam/front_end_en/battledetailsinitial.fes:2
- PASS: global_en:IDS_BUTTON_BACK actual reference extracted/jam/front_end_en/battlelevel.fes:2
- PASS: global_en:IDS_BUTTON_BACK actual reference extracted/jam/front_end_en/battledetails.fes:2
- PASS: global_en:IDS_BATTLE_MODE_BUTTON_FREE protected identity
- PASS: global_en:IDS_BATTLE_MODE_BUTTON_FREE stored UTF-16 lengths
- PASS: global_en:IDS_BATTLE_MODE_BUTTON_FREE source/draft framing and trailing spaces
- PASS: global_en:IDS_BATTLE_MODE_BUTTON_FREE actual reference extracted/jam/front_end_en/battlemode.fes:4
- PASS: global_en:IDS_BATTLE_MODE_SUBTITLE_FREE protected identity
- PASS: global_en:IDS_BATTLE_MODE_SUBTITLE_FREE stored UTF-16 lengths
- PASS: global_en:IDS_BATTLE_MODE_SUBTITLE_FREE source/draft framing and trailing spaces
- PASS: global_en:IDS_BATTLE_MODE_SUBTITLE_FREE actual reference extracted/jam/front_end_en/battlemode.fes:4
- PASS: global_en:IDS_BATTLE_MODE_BUTTON_TEAM protected identity
- PASS: global_en:IDS_BATTLE_MODE_BUTTON_TEAM stored UTF-16 lengths
- PASS: global_en:IDS_BATTLE_MODE_BUTTON_TEAM source/draft framing and trailing spaces
- PASS: global_en:IDS_BATTLE_MODE_BUTTON_TEAM actual reference extracted/jam/front_end_en/battlemode.fes:6
- PASS: global_en:IDS_BATTLE_MODE_SUBTITLE_TEAM protected identity
- PASS: global_en:IDS_BATTLE_MODE_SUBTITLE_TEAM stored UTF-16 lengths
- PASS: global_en:IDS_BATTLE_MODE_SUBTITLE_TEAM source/draft framing and trailing spaces
- PASS: global_en:IDS_BATTLE_MODE_SUBTITLE_TEAM actual reference extracted/jam/front_end_en/battlemode.fes:6
- PASS: global_en:IDS_BUTTON_CONTINUE protected identity
- PASS: global_en:IDS_BUTTON_CONTINUE stored UTF-16 lengths
- PASS: global_en:IDS_BUTTON_CONTINUE source/draft framing and trailing spaces
- PASS: global_en:IDS_BUTTON_CONTINUE actual reference extracted/jam/front_end_en/battlecharacters.fes:2
- PASS: global_en:IDS_BUTTON_CONTINUE actual reference extracted/jam/front_end_en/battlecharactersteam.fes:2
- PASS: global_en:IDS_BUTTON_CONTINUE actual reference extracted/jam/front_end_en/battledetailsinitial.fes:2
- PASS: global_en:IDS_BUTTON_CONTINUE actual reference extracted/jam/front_end_en/battledetails.fes:2
- PASS: global_en:IDS_CHAR_TITLE protected identity
- PASS: global_en:IDS_CHAR_TITLE stored UTF-16 lengths
- PASS: global_en:IDS_CHAR_TITLE source/draft framing and trailing spaces
- PASS: global_en:IDS_CHAR_TITLE actual reference extracted/jam/front_end_en/battlecharacters.fes:2
- PASS: global_en:IDS_CHAR_TITLE actual reference extracted/jam/front_end_en/battlecharactersteam.fes:2
- PASS: global_en:IDS_LEVEL_SELECT_TITLE protected identity
- PASS: global_en:IDS_LEVEL_SELECT_TITLE stored UTF-16 lengths
- PASS: global_en:IDS_LEVEL_SELECT_TITLE source/draft framing and trailing spaces
- PASS: global_en:IDS_LEVEL_SELECT_TITLE actual reference extracted/jam/front_end_en/battlelevelinitial.fes:2
- PASS: global_en:IDS_LEVEL_SELECT_TITLE actual reference extracted/jam/front_end_en/battlelevel.fes:2
- PASS: global_en:IDS_BATTLE_DETAILS_TITLE protected identity
- PASS: global_en:IDS_BATTLE_DETAILS_TITLE stored UTF-16 lengths
- PASS: global_en:IDS_BATTLE_DETAILS_TITLE source/draft framing and trailing spaces
- PASS: global_en:IDS_BATTLE_DETAILS_TITLE actual reference extracted/jam/front_end_en/battledetailsinitial.fes:2
- PASS: global_en:IDS_BATTLE_DETAILS_TITLE actual reference extracted/jam/front_end_en/battledetails.fes:2
- PASS: global_en:IDS_NUMBER_WINS_TITLE protected identity
- PASS: global_en:IDS_NUMBER_WINS_TITLE stored UTF-16 lengths
- PASS: global_en:IDS_NUMBER_WINS_TITLE source/draft framing and trailing spaces
- PASS: global_en:IDS_NUMBER_WINS_TITLE actual reference extracted/jam/front_end_en/battledetailsinitial.fes:4
- PASS: global_en:COMBAT_RULE_TITLE protected identity
- PASS: global_en:COMBAT_RULE_TITLE stored UTF-16 lengths
- PASS: global_en:COMBAT_RULE_TITLE source/draft framing and trailing spaces
- PASS: global_en:COMBAT_RULE_TITLE actual reference extracted/jam/front_end_en/battledetailsinitial.fes:6
- PASS: global_en:COMBAT_RULE_TITLE actual reference extracted/jam/front_end_en/battledetails.fes:4
- PASS: global_en:IDS_POWER_UP_TITLE protected identity
- PASS: global_en:IDS_POWER_UP_TITLE stored UTF-16 lengths
- PASS: global_en:IDS_POWER_UP_TITLE source/draft framing and trailing spaces
- PASS: global_en:IDS_POWER_UP_TITLE actual reference extracted/jam/front_end_en/battledetailsinitial.fes:8
- PASS: global_en:IDS_POWER_UP_TITLE actual reference extracted/jam/front_end_en/battledetails.fes:6
- PASS: global_en:GAME_SPEED_TITLE protected identity
- PASS: global_en:GAME_SPEED_TITLE stored UTF-16 lengths
- PASS: global_en:GAME_SPEED_TITLE source/draft framing and trailing spaces
- PASS: global_en:GAME_SPEED_TITLE actual reference extracted/jam/front_end_en/battledetailsinitial.fes:10
- PASS: global_en:GAME_SPEED_TITLE actual reference extracted/jam/front_end_en/battledetails.fes:8
- PASS: Select previous-draft source hash and index
- PASS: Select reuse without duplicate ownership

## Remaining gates

1. Human terminology/voice choice, especially 대전, 개인전/팀전, the uncertain-affection joke, Scene wording, round-win clarity and 도발/파워업. No approved terminology was supplied for adoption.
2. If mechanic-specific power-up language is desired, establish the actual effect first. Current literal wording asserts no exact effect.
3. Confirm actual glyph mapping, Korean width/rows and dynamic label/value combinations on the eventual selected consumer/build. FES dimensions such as 512x64 and shorter stored strings cannot certify fit.
4. Runtime route, interaction, text readability and lock-state QA remain NOT_RUN. No visible activity was performed because the task is file-only.

The batch remains in_progress_unapproved, not selected for build and not distribution eligible. Review is not human approval. All original files were hashed again before writing this review.
