# Results/statistics independent review 001

65 exact authored proposals reviewed. No confirmed semantic mistranslation was identified; 10 human decision groups remain open. Review is not wording, layout or release approval.

## Static verification

- Reparsed all 1,115 EN, 1,115 FR and 1,115 DE records independently. All 1,115 English protected records match the extraction baseline.
- Exact 1,115-row no-op roundtrip. Memory-only proposed text reparses to 1,115 rows with exactly 1,050 untouched raw lines and all non-record bytes preserved.
- 70 target records, 65 proposals, 5 source-only rows. New proposals are disjoint from catalog014 753, pending settings 53 and pending rewards 93. No catalog was changed.
- Verified 987 multilingual context-record instances, complete raw identity of 141 FES files and 57 bounded XBE instruction ranges. The source context contains 23 gameplay units.
- 26 in-memory negative checks reject source/protected structure, scope, formula, terminal-blank, approval, release-exclusion and package drift.
- Championship keeps 4 actors/6 sets, 11 logical segments, exact 5/3/1 and 3/1 point columns with seven-space separators, and the second-scene solo winner gaining lives for the third scene.
- NC fallback retains four text segments and its terminal blank segment. Six literal percentage label glyphs remain; IDS_PERCENTAGE stays source-only and separate from generic stat formatting.
- SINGLESTAT label28/value30 are separate ORNATE objects. MULTISTAT label29/value27 are separate SIMPLE objects. Neither numeric route is inferred to be FONT_NUMBER.
- Wooden Men remains an integer label; Nasty Deaths is not intentional suicide; Life Up retains current terminology; closing negative/zero/positive life labels and appended 5.0 rating phrase retain their distinctions.
- Original final VRESULT GAME_* versus LEVEL_* mismatch remains unmodified and unresolved. No runtime path is claimed.
- Source, canonical translations, catalog, fonts, ISO and live README/STATUS received no writes. ISO checks are size/mtime plus the declared source objects slice, not fresh whole-disc hashing.

## Human decisions

### H01 Film-rank idiom and voice

All five source ranks are film-success labels, selected by star values 1..5. CCRESULT deletes the temporary base film rank. EN is the baseline; FR/DE are comparison evidence.

- Retain the five colloquial draft labels after human review.
- Consider a more explicit film-industry register, especially Sleeper Hit unexpected/gradual discovery and Turkey bad-film/box-office emphasis. Do not auto-rewrite.

### H02 Nasty Deaths causal precision

Source EN Nasty Deaths, FR Morts horribles; bounded handler 0x196B20..0x196E3E increments when no credited actor resolves, with other writers unresolved.

- Retain 처참한 죽음 as a source-label adaptation.
- If a mechanically descriptive category is preferred, first trace remaining causes/writers. Do not change to 자살 based on the key.

### H03 Percentage-label precision

Inspected Ninja Bash denominator is Hard StarFive=25, not attempts or NumberKillsForPass/Perfect. Other failure counter and gold denominator origins remain partly unresolved. Generic type 2 does not append IDS_PERCENTAGE.

- Retain source-like labels with literal %.
- Review whether 닌자 타격 % should name knocking-off more clearly beside 때려낸 닌자; do not label it per-throw accuracy.
- Trace unresolved denominator event classes before adding explicit success-rate explanations.

### H04 Count-label and kill terminology consistency

Source differentiates integer counts from points. Current drafts mix 죽인 수/처치 but do not invert those quantities.

- Keep terse labels beside numeric values.
- Human-review whether explicit 횟수/수 or a consistent kill verb improves clarity. No capacity-based shortening or automated replacement is authorized.

### H05 Mojo count event specificity

Source Times With Mojo and format type 0 establish a count distinct from type-4 Mojo Time, but supplied targeted trace does not prove every increment means acquisition.

- Trace all relevant writer/event joins before approving 획득 횟수.
- Consider a less specific possession-occasion label through human review. The present draft is a plausible candidate, not a confirmed error.

### H06 Life Up and system terms

Current catalog IDS_INSTRUCT_VAR_CHIKI_3 uses 라이프 업 and explains health increase. Current Super Attack and Mojo terms are 필살기 and 모조. These remain contextual candidates, not universal approval.

- Retain current term lineage pending human terminology approval.
- If choosing different terms, revalidate affected current batches rather than silently changing only these labels.

### H07 Appended rating phrase and register

Rating suffix follows a value and literal space; Finish exits to main menu; fallback has a final blank line; current related quit subtitle differs slightly in tone.

- Retain provisional wording after human voice and full-string review.
- Review 점 versus 별점 wording in the composed rating and the direct-command voice. Keep numeric 5.0 and established line controls.

### H08 Five source-only rows remain in scope

Percent suffix is protected literal for unlock progress, not a new translation. Two titles have no established XBE/FES consumer. Stinky referent remains unresolved.

- Keep source-only while investigating missing consumers and Stinky meaning.
- If narrowing a future release scope, obtain explicit human scope/exception approval; current source-only status is not an exclusion.

### H09 Original final-variety result mismatch

Final FES use GAME_WIN/GAME_FAIL; bounded VRESULT parser recognizes LEVEL_WIN/LEVEL_FAIL and constructor defaults to failure. Runtime paths/bypasses remain unverified.

- Investigate source/runtime paths when UI work is permitted, then present an explicit product choice.
- Do not silently change FES/code or declare final win behavior fixed by translating Pass.

### H10 Consumer layout and Hangul verification

SINGLESTAT labels28/values30 use separate ORNATE objects; MULTISTAT labels29/values27 use separate SIMPLE objects. Numeric FONT_NUMBER is not the applicable stat-route assumption. Source placement does not prove Korean capacity.

- Measure exact proposed strings with adopted fonts and verify real consumers when permitted.
- If constraints fail, compare wording, layout and font/rendering options; do not infer capacity from source maximum or auto-shorten.

## Individual review records

### global_en:IDS_STORY_SCORE_FIVE

Source: Colossal Hit

Draft (unchanged): 초대박

Colossal film success is preserved by 초대박. Informal strength and film-review voice require human choice.

### global_en:IDS_STORY_SCORE_FOUR

Source: Sleeper Hit

Draft (unchanged): 뜻밖의 흥행작

뜻밖의 흥행작 retains an unexpected film success, rather than literal sleep. Sleeper Hit may also suggest gradual discovery; that nuance is a human wording choice, not a proved omission here.

### global_en:IDS_STORY_SCORE_THREE

Source: Break-Even

Draft (unchanged): 본전

본전 retains the break-even financial joke without inventing profit. Decide whether the colloquial label fits the other ranks.

### global_en:IDS_STORY_SCORE_TWO

Source: Turkey

Draft (unchanged): 망작

망작 refers to a failed/bad film, not a turkey bird. Quality failure versus box-office failure emphasis is a human choice; FR Navet and DE Flop support this semantic range.

### global_en:IDS_STORY_SCORE_ONE

Source: Straight-to-Video

Draft (unchanged): 비디오 직행

비디오 직행 retains straight-to-video distribution and the low film rank without inventing DVDs, streaming or a real Korean release.

### global_en:STAT_POINTS_FOR_ROUND

Source: ROUND POINTS

Draft (unchanged): 라운드 점수

Round points remain a score label, not number of rounds.

### global_en:STAT_POLE_JUMPS

Source: Pole Jumps

Draft (unchanged): 장대 넘기

장대 넘기 matches jumping over the rotating pole in the Kungfu deleted scene. The adjacent type-0 value is a count; a count suffix could improve explicitness but is not required by source.

### global_en:STAT_POLE_HITS

Source: Pole Hits

Draft (unchanged): 장대 치기

장대 치기 denotes hitting the pole to change direction, not being hit by it. Source gameplay instruction supports the actor action.

### global_en:STAT_PRINCESS_CATCH_SUCCESS

Source: Princess Caught

Draft (unchanged): 공주 받기

공주 받기 is catching the thrown princess, not capturing or rescuing her. Forest closing/deleted instructions disambiguate the action.

### global_en:STAT_ENEMIES_INCINERATED

Source: Enemies Burnt

Draft (unchanged): 불태운 적

불태운 적 keeps enemies burnt rather than actor burns or damage points. Adventure deleted scene supports burning targets.

### global_en:STAT_CLOSING_STAR_RATING

Source: STARS

Draft (unchanged): 별점

별점 keeps the rating category. The separate type-5 value and its suffix remain a different text object.

### global_en:STAT_STUNTMEN_SAVED

Source: Stuntmen Saved

Draft (unchanged): 구한 스턴트맨

구한 스턴트맨 correctly labels rescued stuntmen. Kungfu closing instructions describe saving falling stuntmen.

### global_en:STAT_STUNTMEN_ACCURACY

Source: Stuntmen %

Draft (unchanged): 스턴트맨 %

스턴트맨 % preserves the deliberately terse source percentage label without naming unresolved denominator events.

### global_en:STAT_NINJAS_KNOCKED

Source: Ninjas Bashed

Draft (unchanged): 때려낸 닌자

때려낸 닌자 is compatible with knocking ninjas from the Forest platform. It does not call the value hit accuracy or attempts.

### global_en:STAT_NINJA_KNOCK_ACCURACY

Source: Ninja Bash %

Draft (unchanged): 닌자 타격 %

닌자 타격 % preserves a percentage label, but could suggest general strike accuracy beside 때려낸 닌자. This is a wording-precision candidate: the inspected denominator is StarFive=25, not attempts. No confirmed formula mistranslation is asserted.

### global_en:STAT_GOLD_STOLEN

Source: Gold %

Draft (unchanged): 황금 %

황금 % preserves source Gold % without asserting percent of all available gold. Exact initialization and scope of the denominator remain unresolved.

### global_en:STAT_GOLD_STOLEN_NUM

Source: Gold Stolen

Draft (unchanged): 훔친 황금

훔친 황금 keeps the count of stolen gold separate from the percentage. Adventure closing instructions identify golden rings; source label is generic Gold.

### global_en:STAT_NINJAS_SAVED

Source: Ninjas Saved

Draft (unchanged): 구한 닌자

구한 닌자 follows source Ninjas Saved, even though the Titanic instructions call the drowning people actors.

### global_en:STAT_NINJA_SAVE_ACCURACY

Source: Ninja Save %

Draft (unchanged): 닌자 구조 %

닌자 구조 % keeps the percentage literal and rescue referent. It does not claim success per thrown life ring.

### global_en:STAT_PIRANHA_HITS

Source: Piranha Hits

Draft (unchanged): 피라냐 명중 수

피라냐 명중 수 preserves hit count. Dinosaur closing instructions require hitting the fish with a turtle, not damage received from fish.

### global_en:STAT_PIRANHA_HIT_ACCURACY

Source: Piranha Hit %

Draft (unchanged): 피라냐 명중 %

피라냐 명중 % keeps the label and literal percent while leaving the exact miss/failure event unresolved.

### global_en:STAT_ALIENS_SAVED

Source: Aliens Captured

Draft (unchanged): 포획한 외계인

포획한 외계인 follows Aliens Captured and the capture-for-experiments instructions rather than the misleading SAVED key.

### global_en:STAT_OPPONENTS_KILLED

Source: Opponents Killed

Draft (unchanged): 죽인 상대

죽인 상대 preserves opponents killed. Possible preference for 처치한 상대 belongs to the common kill terminology decision.

### global_en:STAT_TOTAL_KILLS

Source: Total Kills

Draft (unchanged): 총 죽인 수

총 죽인 수 retains total kills. No time, points or ratio claim is added.

### global_en:STAT_TOTAL_BEEN_KILLED

Source: Times Killed

Draft (unchanged): 죽은 횟수

죽은 횟수 denotes deaths, not kills performed or lives remaining.

### global_en:STAT_SUICIDE_DEATHS

Source: Nasty Deaths

Draft (unchanged): 처참한 죽음

처참한 죽음 follows Nasty Deaths and FR Morts horribles without asserting intentional suicide. A bounded handler counts deaths without a resolved credited actor; it does not enumerate every cause.

### global_en:STAT_TAUNT_SUCCESS

Source: Taunt Success %

Draft (unchanged): 조롱 성공 %

조롱 성공 % follows the source success-percentage label. Inspected writes count successful events in both N and D and other events only in D; it is not successes divided by failures.

### global_en:STAT_SIGNITURE_ATTACKS

Source: Super Attacks

Draft (unchanged): 필살기

필살기 matches current Super Attack terminology; the type-0 adjacent value distinguishes it from 필살기 점수. Adding a count noun is optional wording, not a mechanical requirement.

### global_en:STAT_LIVES_REMAIN

Source: Lives Remaining

Draft (unchanged): 남은 목숨

남은 목숨 retains remaining lives, not health or gained lives.

### global_en:STAT_LIVES_TAKEN

Source: Kills

Draft (unchanged): 죽인 수

죽인 수 preserves the kill count credited to an actor. Do not substitute overall deaths.

### global_en:STAT_TAUNT_POINTS

Source: Taunt Points

Draft (unchanged): 조롱 점수

조롱 점수 is a point value, not successful taunt count.

### global_en:STAT_NUM_KNOCKDOWN_POINTS

Source: K.O. Points

Draft (unchanged): K.O. 점수

K.O. 점수 retains K.O. and points. Internal NUM does not override the player-facing point label.

### global_en:STAT_NUM_KILLS_POINTS

Source: Kill Points

Draft (unchanged): 처치 점수

처치 점수 is kill points, not kill count; its wording variation from 죽인 수 is a human consistency decision.

### global_en:STAT_SIGNITURE_POINTS

Source: Super Attack Pts

Draft (unchanged): 필살기 점수

필살기 점수 retains Super Attack points and matches the current term.

### global_en:STAT_DEATH_POINTS_NEG

Source: Death Penalty

Draft (unchanged): 사망 벌점

사망 벌점 correctly reads Death Penalty as game score penalty rather than legal execution.

### global_en:STAT_WOODEN_MAN_PERCENTAGE

Source: WOODEN MEN

Draft (unchanged): 목각 인형

목각 인형 follows WOODEN MEN. The inspected producer increments raw N by one and formatter type 0 displays an integer. No percent or invented unit conversion is added.

### global_en:STAT_NINJAS_KILLED

Source: Ninja Kills

Draft (unchanged): 죽인 닌자 수

죽인 닌자 수 preserves ninja kill count.

### global_en:STAT_BEST_NINJAS_KILLED

Source: Best Ninja Kills

Draft (unchanged): 최다 닌자 처치

최다 닌자 처치 retains best/highest ninja kill record. It does not mean the best-quality ninja.

### global_en:STAT_LIVES_GAINED

Source: Life Ups

Draft (unchanged): 라이프 업

라이프 업 retains the named Life Ups item/system expression used in current IDS_INSTRUCT_VAR_CHIKI_3. That source can describe health increase; do not globally reinterpret it as exactly one extra life per pickup.

### global_en:STAT_STAR_RATING

Source: STARS

Draft (unchanged): 별점

별점 preserves the star-rating category. Source type 5 adds an independently localized Out of 5.0 phrase.

### global_en:STAT_TIME

Source: Time

Draft (unchanged): 시간

시간 is the generic time label. Its value uses truncated seconds in minutes:seconds; no hours or fractional-seconds interpretation is introduced.

### global_en:STAT_BEST_TIME

Source: Best Time

Draft (unchanged): 최고 시간 기록

최고 시간 기록 preserves Best Time without guessing whether lower or higher is better in every mode.

### global_en:STAT_TIME_ALIVE

Source: TIME ALIVE

Draft (unchanged): 생존 시간

생존 시간 distinguishes survival duration from best time and total score.

### global_en:STAT_TOTAL_POINTS

Source: TOTAL POINTS

Draft (unchanged): 총점

총점 retains total score, not total count.

### global_en:STAT_TOTAL_TIME_WITH_MOJO

Source: Mojo Time

Draft (unchanged): 모조 보유 시간

모조 보유 시간 preserves possession time and current 모조 spelling.

### global_en:STAT_NUM_TIMES_HAD_MOJO

Source: Times With Mojo

Draft (unchanged): 모조 획득 횟수

모조 획득 횟수 preserves a count distinct from possession duration. Acquisitions is more specific than literal Times With Mojo; exact counter-event origins have not been established by the supplied targeted trace. Keep for human review or trace the writer before approving that specificity.

### global_en:STAT_MOJO_POINTS

Source: MOJO POINTS

Draft (unchanged): 모조 점수

모조 점수 keeps Mojo points separate from possession time and count.

### global_en:IDS_SUB_MULTISTAT

Source: Check Out Your Stats

Draft (unchanged): 네 기록을 확인하라

네 기록을 확인하라 preserves the invitation to view statistics in a direct informal voice. Formality is an unapproved voice choice.

### global_en:IDS_CHAMP_INTRO_TITLE

Source: Championship

Draft (unchanged): 챔피언십

챔피언십 matches current championship menu terminology.

### global_en:IDS_CHAMP_INTRO

Source: Up to 4 actors can battle across all 6 sets!\nfind the ultimate Kung Fu champion!\nAt the end, the person or team with highest score wins!!!\n\nSCENE 1: Scores for this Main Feature:\n1st = 5 pts       2nd = 3 pts       3rd = 1 pt\n\nSCENE 2: Winner plays alone to get lives for Scene 3!\n\nSCENE 3: Next is the Short Film! Scores are:\n1st = 3 pts       2nd = 1 pt

Draft (unchanged): 최대 4명의 배우가 6개 촬영장을 모두 돌며 겨룬다!\n최강의 쿵푸 챔피언을 가려라!\n마지막에 점수가 가장 높은 개인이나 팀이 승리한다!!!\n\n장면 1: 본편의 점수:\n1위 = 5점       2위 = 3점       3위 = 1점\n\n장면 2: 승자가 혼자 플레이해 장면 3에 쓸 목숨을 얻는다!\n\n장면 3: 다음은 단편! 점수는 다음과 같다:\n1위 = 3점       2위 = 1점

Preserves up to 4 actors, all 6 sets, highest-scoring individual/team, Scene 1 Main Feature 5/3/1 points, Scene 2 winner playing alone to gain lives for Scene 3, and Scene 3 Short Film 3/1 points. The source instructions are not independent proof of gameplay scoring execution.

### global_en:IDS_SUDDEN_DEATH_TITLE

Source: Sudden Death

Draft (unchanged): 서든 데스

서든 데스 keeps the mode title without inventing one-hit or one-life rules. Korean wording preference remains a human decision.

### global_en:IDS_B_STATS_TITLE

Source: Statistics

Draft (unchanged): 통계

통계 retains the statistics-screen title.

### global_en:IDS_VARIETY_FAIL_LEVEL

Source: Fail

Draft (unchanged): 실패

실패 corresponds to LEVEL_FAIL. Final GAME_FAIL consumer discrepancy is a separate source-path issue, not fixed by the label.

### global_en:IDS_VARIETY_WIN_LEVEL

Source: Pass

Draft (unchanged): 통과

통과 corresponds to LEVEL_WIN and Pass. Final GAME_WIN is not recognized by the bounded source parser, so this does not establish a winning final screen.

### global_en:IDS_STARS_OUT_OF

Source: Out of 5.0

Draft (unchanged): (5.0점 만점)

(5.0점 만점) forms a readable suffix after the formatted value and space, e.g. 3.0 (5.0점 만점). Exact 5.0 survives. Parentheses and 점 are wording decisions; the source category is stars, not a new score formula.

### global_en:IDS_STORY_RES_BUTTON_FIN

Source: Finish

Draft (unchanged): 마침

마침 denotes Finish in the active third option of storyresultsfinish.fes, whose nextscreen is mainmenu.fes. It does not imply saving or a new confirmation.

### global_en:IDS_STORY_RES_SUBTITLE_FIN

Source: Get Out Of Here

Draft (unchanged): 이제 나가 봐라

이제 나가 봐라 retains the informal dismissal and does not add a gameplay instruction. Current related quit subtitle is 이제 나가 봐!; voice consistency is open.

### global_en:STAT_LIVES_LIVES_REMAIN

Source: LIVES LEFT

Draft (unchanged): 남은 목숨

남은 목숨 preserves LIVES LEFT and matches the other remaining-lives label.

### global_en:STAT_KILLS_TOTAL_KILLS

Source: TOTAL KILLS

Draft (unchanged): 총 죽인 수

총 죽인 수 preserves TOTAL KILLS and matches the other total-kills label.

### global_en:CHAMP_CLOSE_MINUS_TWO

Source: Lose Two Lives

Draft (unchanged): 목숨 두 개 감소

목숨 두 개 감소 correctly indicates negative two lives. Source label mapping is stars 0 or 1; actual mutation is not verified by label selection.

### global_en:CHAMP_CLOSE_MINUS_ONE

Source: Lose One Life

Draft (unchanged): 목숨 한 개 감소

목숨 한 개 감소 correctly indicates negative one life, selected for source star value 2.

### global_en:CHAMP_CLOSE_NONE

Source: No Bonus Lives

Draft (unchanged): 보너스 목숨 없음

보너스 목숨 없음 indicates no bonus, not losing all remaining lives. Source star value 3 selects it.

### global_en:CHAMP_CLOSE_ONE

Source: One Bonus Life

Draft (unchanged): 보너스 목숨 한 개

보너스 목숨 한 개 preserves positive one bonus life; source star value 4 selects it.

### global_en:CHAMP_CLOSE_TWO

Source: Two Bonus Lives

Draft (unchanged): 보너스 목숨 두 개

보너스 목숨 두 개 preserves positive two bonus lives; source star value 5 selects it.

### global_en:NC_TRAINING_FAILURE

Source: To move forward\nin the present,\nyou must learn\nfrom your past.\n

Draft (unchanged): 지금 앞으로\n나아가려면\n너의 과거에서\n배워야 한다.\n

The present/past maxim retains its meaning and four textual segments plus terminal blank segment. It is a stage-7 SINGLESTAT no-stat fallback, not the ordinary training-failure instruction panel. Korean line rhythm remains a human/layout question.

## Reproduce

From the project root: python -B work/results_statistics_review_001/verify_review.py
The verifier reads immutable pins, never imports the serializer, and compares both report outputs byte-for-byte. --write creates absent reports exclusively. --freeze creates pins only once after package outputs exist.
semantic_review.json contains authored reviewer judgments. Replay verifies their evidence/wording binding and report reproduction; it does not mechanically re-decide semantic fitness.
Capstone 5.0.7; Python 3.12.10. No UI, emulator, input, focus, app/process management, settings or save operations.
