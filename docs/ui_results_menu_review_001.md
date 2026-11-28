# Results and Championship menu independent review 001

## Outcome

Reviewed all 48 candidates. Mechanical checks: 679/679 passed; 0 failed. Independent source scan: 23 referenced FES files and 127 references.

No confirmed high-impact mistranslation was found. The useful human-review candidates are the softened dismissal in 이제 나가 봐!, the heavy replay phrase 보며 만끽해라, generic 동작 for fighting moves, and the new 오직 자신 versus the earlier 나 자신 for the identical free-for-all subtitle. These are not automatically selected corrections.

**Human approvals: 0. Runtime: NOT_RUN. Distribution eligible: false.** Draft and canonical ledger remain unchanged.

## Consequential navigation distinctions

- Choose Round: Story -> storydetails.fes; Miniseries -> varietylevel.fes. Both destinations contain the corresponding LEVELSELECT, not an unconditional next-round jump.
- Next Round: Battle ordinary -> battlelevel.fes, sudden-death-named variants -> battleinstructions.fes. Championship closing/main -> champinstructions.fes; deleted -> champlevel.fes, with INITIALISE_LEVEL.
- Continue: championship firstquit -> champlevel.fes without that command on the OPTION. Do not replace the label with Next Round or saved-game resume.
- Finish: Battle/Championship -> battleslydeath.fes/champslydeath.fes with INITIALISE_PAYOFF; these are transition/load screens, not direct main-menu or application exits.
- Quit: Story/Training/Miniseries direct to mainmenu.fes; Battle/Championship first to gamequitconfirm.fes. That confirmation pairs Yes with mainmenu.fes and No with backbutton=true.
- Delete Final Cuts: opens finalcutsmenudelete.fes containing FINALCUTLOAD with deleteonly=true. No all-recordings deletion or automatic worst-film choice is established. View is separately paired with LEVEL_TO_LAST and finalcutoptions.fes.
- Internal WIN/FAIL/CONTINUE/CONTI names are protected identifiers, not substitute source meaning. Retry and Choose Round also occur on success/failure variants contrary to a literal reading of suffixes.

## Evidence and reproducibility

The independent script reads original INF slices, verifies all 1,115 canonical extraction records, then checks the selected 48 records, exact tokens/prefix positions, digit payloads, raw FES tags/attributes, and full reference equality. It searches English/shared FES namespaces rather than trusting the supplied reference list. It does not import the drafting/preparation script.

Run from the project root: `python workspace/scripts/review_ui_results_menu_001.py`. Add `--json` for full audit output. The frozen input hashes prevent reusing semantic conclusions after the draft, context, source, related drafts or ledger change. `--write` creates the two new artifacts exclusively and refuses existing targets.

Digit comparison has no prose numbers in this batch; seven exact scale-prefix occurrences are protected separately. Meaning-bearing quantifiers and idioms were considered per entry. Source framing includes keys, quote syntax and CRLF; no JSON re-escaping or source normalization is used.

## Cross-batch candidates, not approvals

- Final Cut -> 파이널 컷: Same candidate; approval absent. Prior scope/link: `ui-finalcut-menu-draft-001:global_en:IDS_FINALCUT_OPTIONS_TITLE`.
- Free for All -> 개인전; Team Play -> 팀전: Labels agree; earlier candidate scope was Battle, so extension is not an approval. Prior scope/link: `candidate.mode.free_for_all.001 / candidate.mode.team_play.001`.
- Fight For Your Own Self: Earlier 나 자신을 위해 싸워라!; new 오직 자신을 위해 싸워라!; explicit cross-batch voice selection still needed. Prior scope/link: `ui-battle-flow-draft-001:global_en:IDS_BATTLE_MODE_SUBTITLE_FREE`.
- Fight For People You Maybe Like / Like A Little: Different source meanings correctly remain different. No bulk unification. Prior scope/link: `ui-battle-flow-draft-001:global_en:IDS_BATTLE_MODE_SUBTITLE_TEAM`.
- Championship / Miniseries / Rehearsal: 챔피언십 / 미니시리즈 / 리허설 agree as candidates. Training -> 훈련 is a separately sourced generic heading. Prior scope/link: `ui-title-menu-draft-001:global_en:IDS_MAIN_MENU_BUTTON_CHAMP / VARIETY / TRAIN`.
- Quit to Main Menu -> <0.7>메인 메뉴로 나가기: Exact expression agrees; result modes differ between direct menu and confirmation. Prior scope/link: `ui-pause-confirm-draft-001:global_en:IDS_PAUSE_BUTTON_QUIT`.
- Continue -> 계속: Candidate agrees. Does not imply saved-game resume, next round or identical callback. Prior scope/link: `ui-battle-flow-draft-001:global_en:IDS_BUTTON_CONTINUE`.
- Get On With It / Get Out Of Here / This Is The End: Within-batch repeats agree. 해 / 해라 / 이다 variation and exclamation additions are human voice choices, not an approved global normalization rule. Prior scope/link: `candidate.results.tone.001 and current batch`.

## Per-entry review

### global_en:IDS_STORY_RES_TITLE

- Source: Results
- Draft: 결과
- Finding: **supported_candidate**. Results is a neutral result-screen heading, not a win claim. 결과 preserves that neutrality across ordinary, win and finish variants.
- Actual evidence: `extracted/jam/front_end_en/storyresults.fes:2` SCREEN.title, `extracted/jam/front_end_en/storyresultsfinish.fes:2` SCREEN.title, `extracted/jam/front_end_en/storyresultswin.fes:2` SCREEN.title

### global_en:IDS_STORY_RES_BUTTON_AGAIN

- Source: Try Again
- Draft: 다시 도전
- Finding: **supported_candidate**. Try Again is another attempt. storyinitial.fes plus STORY_TRY_AGAIN supports 다시 도전, not next-round selection. The same retry exists on all three result variants, not only defeat.
- Actual evidence: `extracted/jam/front_end_en/storyresults.fes:6` OPTION.text, `extracted/jam/front_end_en/storyresultsfinish.fes:6` OPTION.text, `extracted/jam/front_end_en/storyresultswin.fes:6` OPTION.text

### global_en:IDS_STORY_RES_SUBTITLE_AGAIN

- Source: Have Another Go
- Draft: 한 번 더 해 봐!
- Finding: **human_voice_decision**. Have Another Go is idiomatic retry encouragement, not an instruction to move elsewhere. 한 번 더 해 봐 preserves it. Informal imperative and added exclamation remain voice choices without a named speaker.
- Actual evidence: `extracted/jam/front_end_en/storyresults.fes:6` OPTION.subtitle, `extracted/jam/front_end_en/storyresultsfinish.fes:6` OPTION.subtitle, `extracted/jam/front_end_en/storyresultswin.fes:6` OPTION.subtitle

### global_en:IDS_STORY_RES_BUTTON_CONTINUE

- Source: Choose Round
- Draft: 라운드 선택
- Finding: **supported_candidate**. The protected key says CONTINUE but source says Choose Round. storydetails.fes contains LEVELSELECT/SELECT_TYPE_STORY. 라운드 선택 preserves selection rather than inventing automatic next-round progress.
- Actual evidence: `extracted/jam/front_end_en/storyresults.fes:8` OPTION.text, `extracted/jam/front_end_en/storyresultsfinish.fes:8` OPTION.text, `extracted/jam/front_end_en/storyresultswin.fes:8` OPTION.text

### global_en:IDS_STORY_RES_SUBTITLE_CONTINUE

- Source: Get On With It
- Draft: 어서 계속해!
- Finding: **human_voice_decision**. Get On With It is an impatient prompt to proceed. 어서 계속해 keeps that pragmatic function. Paired 라운드 선택 supplies the action; subtitle alone is not a promise of resuming the exact same fight.
- Actual evidence: `extracted/jam/front_end_en/storyresults.fes:8` OPTION.subtitle, `extracted/jam/front_end_en/storyresultsfinish.fes:8` OPTION.subtitle, `extracted/jam/front_end_en/storyresultswin.fes:8` OPTION.subtitle

### global_en:IDS_STORY_RES_BUTTON_QUIT

- Source: <0.7>Quit to Main Menu
- Draft: <0.7>메인 메뉴로 나가기
- Finding: **supported_candidate**. Quit to Main Menu names the destination and not application/console shutdown. <0.7>메인 메뉴로 나가기 preserves both scale and destination. This pair goes directly to mainmenu.fes in the two referenced variants.
- Actual evidence: `extracted/jam/front_end_en/storyresults.fes:10` OPTION.text, `extracted/jam/front_end_en/storyresultswin.fes:10` OPTION.text

### global_en:IDS_STORY_RES_SUBTITLE_QUIT

- Source: Get Out Of Here
- Draft: 이제 나가 봐!
- Finding: **human_voice_decision**. Get Out Of Here is a dismissal in this quit-menu context, not an expression of disbelief. 이제 나가 봐 keeps leaving but adds now/try and softens the brusque dismissal. Decide intended mocking force with all five identical subtitles.
- Unselected alternative `results.review.001:global_en:IDS_STORY_RES_SUBTITLE_QUIT:alt1`: 여기서 나가!
- Actual evidence: `extracted/jam/front_end_en/storyresults.fes:10` OPTION.subtitle, `extracted/jam/front_end_en/storyresultswin.fes:10` OPTION.subtitle

### global_en:IDS_B_RESULTS_TITLE

- Source: Results
- Draft: 결과
- Finding: **supported_candidate**. Results remains neutral for six Battle result variants, including final and deletion variants. 결과 does not claim victory or completion.
- Actual evidence: `extracted/jam/front_end_en/battlefinalresults.fes:2` SCREEN.title, `extracted/jam/front_end_en/battlefinalresultsdel.fes:2` SCREEN.title, `extracted/jam/front_end_en/battleresults.fes:2` SCREEN.title, `extracted/jam/front_end_en/battleresultsdel.fes:2` SCREEN.title, `extracted/jam/front_end_en/battleresultsdelsd.fes:2` SCREEN.title, `extracted/jam/front_end_en/battleresultssd.fes:2` SCREEN.title

### global_en:IDS_B_RESULTS_BUTTON_CONTINUE

- Source: Next Round
- Draft: 다음 라운드
- Finding: **supported_candidate**. Next Round is distinct from Choose Round and generic Continue. 다음 라운드 preserves it. Ordinary variants first open battlelevel.fes; sudden-death-named variants open battleinstructions.fes. The label describes progression, not immediate gameplay or identical routes.
- Actual evidence: `extracted/jam/front_end_en/battleresults.fes:7` OPTION.text, `extracted/jam/front_end_en/battleresultsdel.fes:7` OPTION.text, `extracted/jam/front_end_en/battleresultsdelsd.fes:7` OPTION.text, `extracted/jam/front_end_en/battleresultssd.fes:7` OPTION.text

### global_en:IDS_B_RESULTS_SUBTITLE_CONTINUE

- Source: Get On With It
- Draft: 어서 계속해!
- Finding: **human_voice_decision**. Get On With It prompts forward progress on both next-round routes. 어서 계속해 does not add a new combat condition. The same source/subtitle candidate is reused consistently within this batch, still unapproved.
- Actual evidence: `extracted/jam/front_end_en/battleresults.fes:7` OPTION.subtitle, `extracted/jam/front_end_en/battleresultsdel.fes:7` OPTION.subtitle, `extracted/jam/front_end_en/battleresultsdelsd.fes:7` OPTION.subtitle, `extracted/jam/front_end_en/battleresultssd.fes:7` OPTION.subtitle

### global_en:IDS_B_RESULTS_BUTTON_FINISH

- Source: Finish
- Draft: 마치기
- Finding: **supported_candidate**. Finish leads to battleslydeath.fes with INITIALISE_PAYOFF. That destination has SCREEN_TYPE_TRANSITION and LOAD/SHELL_MODE_GAME/sly=true. 마치기 is supportable; 종료 or 메인 메뉴 could wrongly promise app termination or direct navigation.
- Actual evidence: `extracted/jam/front_end_en/battlefinalresults.fes:7` OPTION.text, `extracted/jam/front_end_en/battlefinalresultsdel.fes:7` OPTION.text

### global_en:IDS_B_RESULTS_SUBTITLE_FINISH

- Source: This Is The End
- Draft: 이제 끝이다!
- Finding: **human_voice_decision**. This Is The End announces the end; 이제 끝이다 retains that and adds temporal now plus emphasis. A payoff transition still follows. It must not be read as proof that the app or all subsequent presentation ends immediately.
- Actual evidence: `extracted/jam/front_end_en/battlefinalresults.fes:7` OPTION.subtitle, `extracted/jam/front_end_en/battlefinalresultsdel.fes:7` OPTION.subtitle

### global_en:IDS_B_RESULTS_BUTTON_VIEW_FC

- Source: View Final Cut
- Draft: 파이널 컷 보기
- Finding: **term_choice_unapproved**. View Final Cut opens finalcutoptions.fes with LEVEL_TO_LAST. 파이널 컷 보기 agrees with the earlier feature-name candidate and distinguishes watching from saving and deleting. The route begins at options, not necessarily immediate playback.
- Actual evidence: `extracted/jam/front_end_en/battlefinalresults.fes:9` OPTION.text, `extracted/jam/front_end_en/battlefinalresultsdel.fes:9` OPTION.text, `extracted/jam/front_end_en/battleresults.fes:9` OPTION.text, `extracted/jam/front_end_en/battleresultsdel.fes:9` OPTION.text, `extracted/jam/front_end_en/battleresultsdelsd.fes:9` OPTION.text, `extracted/jam/front_end_en/battleresultssd.fes:9` OPTION.text

### global_en:IDS_B_RESULTS_SUBTITLE_VIEW_FC

- Source: Bask In Glorious Playback Of Last Battle
- Draft: 지난 대전의 영광스러운 장면을 다시 보며 만끽해라!
- Finding: **clarity_style_candidate**. Last Battle is the most recent battle, not exclusively the final championship battle. 지난 대전 is appropriate. The draft preserves replay/glory/pleasure but 영광스러운 장면 adds a footage-like noun and 보며 만끽해라 has an implicit object and heavy phrasing. This is a naturalness candidate, not a demonstrated functional mistranslation.
- Unselected alternative `results.review.001:global_en:IDS_B_RESULTS_SUBTITLE_VIEW_FC:alt1`: 지난 대전을 다시 보며 그 영광을 만끽해라!
- Actual evidence: `extracted/jam/front_end_en/battlefinalresults.fes:9` OPTION.subtitle, `extracted/jam/front_end_en/battlefinalresultsdel.fes:9` OPTION.subtitle, `extracted/jam/front_end_en/battleresults.fes:9` OPTION.subtitle, `extracted/jam/front_end_en/battleresultsdel.fes:9` OPTION.subtitle, `extracted/jam/front_end_en/battleresultsdelsd.fes:9` OPTION.subtitle, `extracted/jam/front_end_en/battleresultssd.fes:9` OPTION.subtitle

### global_en:IDS_B_RESULTS_BUTTON_QUIT

- Source: <0.7>Quit to Main Menu
- Draft: <0.7>메인 메뉴로 나가기
- Finding: **supported_candidate**. The final destination Main Menu is retained with exact <0.7>. Unlike Story/Training/Miniseries, the immediate destination is gamequitconfirm.fes. Its Yes option targets mainmenu.fes; No uses backbutton=true. Do not claim this click directly quits or deletes saves.
- Actual evidence: `extracted/jam/front_end_en/battleresults.fes:13` OPTION.text, `extracted/jam/front_end_en/battleresultsdel.fes:15` OPTION.text, `extracted/jam/front_end_en/battleresultsdelsd.fes:15` OPTION.text, `extracted/jam/front_end_en/battleresultssd.fes:13` OPTION.text

### global_en:IDS_B_RESULTS_SUBTITLE_QUIT

- Source: Get Out Of Here
- Draft: 이제 나가 봐!
- Finding: **human_voice_decision**. Get Out Of Here is the quit dismissal. 이제 나가 봐 softens the source and adds now/try; its force needs joint review with the identical Story/Training/Championship/Miniseries wording. Here the next screen is confirmation, not completed departure.
- Unselected alternative `results.review.001:global_en:IDS_B_RESULTS_SUBTITLE_QUIT:alt1`: 여기서 나가!
- Actual evidence: `extracted/jam/front_end_en/battleresults.fes:13` OPTION.subtitle, `extracted/jam/front_end_en/battleresultsdel.fes:15` OPTION.subtitle, `extracted/jam/front_end_en/battleresultsdelsd.fes:15` OPTION.subtitle, `extracted/jam/front_end_en/battleresultssd.fes:13` OPTION.subtitle

### global_en:IDS_B_RESULTS_BUTTON_DEL_FC

- Source: <0.8>Delete Final Cuts
- Draft: <0.8>파이널 컷 삭제
- Finding: **term_choice_unapproved**. Delete Final Cuts opens finalcutsmenudelete.fes, containing FINALCUTLOAD with deleteonly=true. Korean category 파이널 컷 need not mark the English plural. 삭제 is distinct from replay stop, save and delete-all. Preserve <0.8>; this label is not evidence that selection itself irreversibly deletes anything.
- Actual evidence: `extracted/jam/front_end_en/battlefinalresultsdel.fes:13` OPTION.text, `extracted/jam/front_end_en/battleresultsdel.fes:13` OPTION.text, `extracted/jam/front_end_en/battleresultsdelsd.fes:13` OPTION.text

### global_en:IDS_B_RESULTS_SUBTITLE_DEL_FC

- Source: Delete Your Most Rubbish Film
- Draft: 네 영화 중 가장 형편없는 걸 지워라!
- Finding: **human_voice_decision**. Your Most Rubbish Film targets the player and uses a superlative insult. 네 영화 중 가장 형편없는 걸 retains all three, without changing the target into all films. 지워라 fits delete but is a voice choice. No automatic choice of the allegedly worst recording is implied.
- Actual evidence: `extracted/jam/front_end_en/battlefinalresultsdel.fes:13` OPTION.subtitle, `extracted/jam/front_end_en/battleresultsdel.fes:13` OPTION.subtitle, `extracted/jam/front_end_en/battleresultsdelsd.fes:13` OPTION.subtitle

### global_en:IDS_A_RESULTS_TITLE

- Source: Training Result
- Draft: 훈련 결과
- Finding: **term_choice_unapproved**. Training Result becomes 훈련 결과, whereas the related source mode name Rehearsal remains 리허설. Both source terms are real, so this is not an established inconsistency. Decide the title/mode terminology jointly rather than silently replacing one.
- Actual evidence: `extracted/jam/front_end_en/trainresultfail.fes:2` SCREEN.title, `extracted/jam/front_end_en/trainresultfinalwin.fes:2` SCREEN.title, `extracted/jam/front_end_en/trainresultwin.fes:2` SCREEN.title

### global_en:IDS_A_RESULTS_NEXT

- Source: <0.8>Next Rehearsal
- Draft: <0.8>다음 리허설
- Finding: **term_choice_unapproved**. Next Rehearsal opens trainingintrocombat.fes with NEXT_TRAINING. <0.8>다음 리허설 preserves the next-step instruction and earlier Rehearsal candidate. It is not the retry or rehearsal-menu button.
- Actual evidence: `extracted/jam/front_end_en/trainresultwin.fes:7` OPTION.text

### global_en:IDS_A_RESULTS_NEXT_SUB

- Source: Well Done, Now Try This
- Draft: 잘했다, 이제 이것도 해 봐!
- Finding: **human_voice_decision**. Well Done praises success and Now Try This invites the next exercise. 잘했다, 이제 이것도 해 봐 preserves both; 도 lightly adds also but is reasonable in a sequence. Actual exercise contents are not asserted.
- Unselected alternative `results.review.001:global_en:IDS_A_RESULTS_NEXT_SUB:alt1`: 잘했다, 이제 이걸 해 봐!
- Actual evidence: `extracted/jam/front_end_en/trainresultwin.fes:7` OPTION.subtitle

### global_en:IDS_A_RESULTS_AGAIN

- Source: Try Again
- Draft: 다시 도전
- Finding: **supported_candidate**. Try Again on trainresultfail.fes returns to trainingintrocombat.fes without NEXT_TRAINING. 다시 도전 does not falsely promise the next exercise. Full retry callback semantics are not proven by absence of a command attribute.
- Actual evidence: `extracted/jam/front_end_en/trainresultfail.fes:7` OPTION.text

### global_en:IDS_A_RESULTS_AGAIN_SUB

- Source: You Failed, Stick At It
- Draft: 실패했지만 포기하지 마!
- Finding: **supported_candidate**. You Failed states failure and Stick At It urges perseverance. 실패했지만 포기하지 마 preserves both with a natural contrast. It does not replace failure with success or promise automatic improvement.
- Actual evidence: `extracted/jam/front_end_en/trainresultfail.fes:7` OPTION.subtitle

### global_en:IDS_A_RESULTS_CHOOSE

- Source: <0.8>Rehearsal Menu
- Draft: <0.8>리허설 메뉴
- Finding: **term_choice_unapproved**. Rehearsal Menu opens traininggame.fes, which has multiple training-mode options. <0.8>리허설 메뉴 correctly names the selection menu rather than starting the next exercise. Earlier 리허설 is a candidate, not approved terminology.
- Actual evidence: `extracted/jam/front_end_en/trainresultfail.fes:9` OPTION.text, `extracted/jam/front_end_en/trainresultfinalwin.fes:8` OPTION.text, `extracted/jam/front_end_en/trainresultwin.fes:9` OPTION.text

### global_en:IDS_A_RESULTS_CHOOSE_SUB

- Source: Try More Moves
- Draft: 다른 동작도 해 봐!
- Finding: **clarity_style_candidate**. Try More Moves refers to additional fighting moves. 다른 동작도 해 봐 is understandable with the training menu, but changes more to other and 동작 can sound like generic physical motion. 기술 is a possible game-mechanics term, not an approved replacement. No fixed move count is present.
- Unselected alternative `results.review.001:global_en:IDS_A_RESULTS_CHOOSE_SUB:alt1`: 다른 기술도 해 봐!
- Unselected alternative `results.review.001:global_en:IDS_A_RESULTS_CHOOSE_SUB:alt2`: 더 많은 기술에 도전해 봐!
- Actual evidence: `extracted/jam/front_end_en/trainresultfail.fes:9` OPTION.subtitle, `extracted/jam/front_end_en/trainresultfinalwin.fes:8` OPTION.subtitle, `extracted/jam/front_end_en/trainresultwin.fes:9` OPTION.subtitle

### global_en:IDS_A_RESULTS_BUTTON_QUIT

- Source: Main Menu
- Draft: 메인 메뉴
- Finding: **supported_candidate**. Main Menu, unlike the longer Quit to Main Menu strings, is a destination-only label. 메인 메뉴 retains that. All three variants target mainmenu.fes; the final-win variant alone marks this option active=true.
- Actual evidence: `extracted/jam/front_end_en/trainresultfail.fes:11` OPTION.text, `extracted/jam/front_end_en/trainresultfinalwin.fes:10` OPTION.text, `extracted/jam/front_end_en/trainresultwin.fes:11` OPTION.text

### global_en:IDS_A_RESULTS_SUBTITLE_QUIT

- Source: Get Out Of Here
- Draft: 이제 나가 봐!
- Finding: **human_voice_decision**. Get Out Of Here again means leaving training for the menu. 이제 나가 봐 is softer and adds now/try. Review dismissal intensity jointly, not as a training-specific approved voice.
- Unselected alternative `results.review.001:global_en:IDS_A_RESULTS_SUBTITLE_QUIT:alt1`: 여기서 나가!
- Actual evidence: `extracted/jam/front_end_en/trainresultfail.fes:11` OPTION.subtitle, `extracted/jam/front_end_en/trainresultfinalwin.fes:10` OPTION.subtitle, `extracted/jam/front_end_en/trainresultwin.fes:11` OPTION.subtitle

### global_en:IDS_CHAMP_MODE_TITLE

- Source: Championship Game
- Draft: 챔피언십 경기
- Finding: **term_choice_unapproved**. Championship Game is the enclosing mode-choice heading. 챔피언십 경기 preserves both terms; 경기 versus 모드 is a presentation choice, not a proven error. Existing 챔피언십 main-menu wording is unapproved.
- Unselected alternative `results.review.001:global_en:IDS_CHAMP_MODE_TITLE:alt1`: 챔피언십 모드
- Actual evidence: `extracted/jam/front_end_en/champmode.fes:3` SCREEN.title

### global_en:IDS_CHAMP_MODE_BUTTON_FREE

- Source: Free for All
- Draft: 개인전
- Finding: **term_choice_unapproved**. Free for All binds GAME_MODE_FREE_FOR_ALL and opens champcharacters.fes. 개인전 agrees with the Battle candidate and distinguishes no-team competition from Team Play. Do not confuse it with Freestyle or a single-player-only campaign.
- Actual evidence: `extracted/jam/front_end_en/champmode.fes:5` OPTION.text

### global_en:IDS_CHAMP_MODE_SUBTITLE_FREE

- Source: Fight For Your Own Self
- Draft: 오직 자신을 위해 싸워라!
- Finding: **cross_batch_voice_decision**. Fight For Your Own Self expresses self-interest. 오직 자신을 위해 싸워라 avoids the earlier Battle draft first-person 나 but adds only, a plausible free-for-all emphasis. Identical English has a different Korean candidate: 나 자신을 위해 싸워라. Neither is approved; select scope/voice explicitly rather than merging by last writer.
- Unselected alternative `results.review.001:global_en:IDS_CHAMP_MODE_SUBTITLE_FREE:alt1`: 자신을 위해 싸워라!
- Actual evidence: `extracted/jam/front_end_en/champmode.fes:5` OPTION.subtitle

### global_en:IDS_CHAMP_MODE_BUTTON_TEAM

- Source: Team Play
- Draft: 팀전
- Finding: **term_choice_unapproved**. Team Play binds GAME_MODE_TEAM and opens champcharactersteam.fes, which has PLAYER_1_TEAM through PLAYER_4_TEAM toggles. 팀전 agrees with Battle and preserves the team distinction without asserting a fixed team size or cooperative campaign.
- Actual evidence: `extracted/jam/front_end_en/champmode.fes:7` OPTION.text

### global_en:IDS_CHAMP_MODE_SUBTITLE_TEAM

- Source: Fight For People You Like A Little
- Draft: 조금은 마음에 드는 사람들을 위해 싸워라!
- Finding: **human_voice_decision**. A Little qualifies how much the people are liked. 조금은 마음에 드는 사람들 retains limited affection and the joke. This deliberately differs from Battle Maybe Like, which expresses uncertainty, not degree. Do not unify the two English meanings.
- Unselected alternative `results.review.001:global_en:IDS_CHAMP_MODE_SUBTITLE_TEAM:alt1`: 조금쯤 좋아하는 사람들을 위해 싸워라!
- Actual evidence: `extracted/jam/front_end_en/champmode.fes:7` OPTION.subtitle

### global_en:IDS_CHAMP_TITLE

- Source: Championship Details
- Draft: 챔피언십 세부 설정
- Finding: **term_choice_unapproved**. Championship Details is an editable setup screen with combat-rule, taunt and speed controls. 챔피언십 세부 설정 is functionally accurate rather than read-only 세부 정보. Earlier Battle Details uses 대전 설정; shorter parallel wording is an option, not a required correction.
- Unselected alternative `results.review.001:global_en:IDS_CHAMP_TITLE:alt1`: 챔피언십 설정
- Actual evidence: `extracted/jam/front_end_en/champdetails.fes:3` SCREEN.title

### global_en:IDS_C_RESULTS_TITLE

- Source: Results
- Draft: 결과
- Finding: **supported_candidate**. Results is neutral across five championship result variants. 결과 does not add a win/loss or final-result claim.
- Actual evidence: `extracted/jam/front_end_en/champresultsclosing.fes:2` SCREEN.title, `extracted/jam/front_end_en/champresultsdeleted.fes:2` SCREEN.title, `extracted/jam/front_end_en/champresultsfinal.fes:2` SCREEN.title, `extracted/jam/front_end_en/champresultsfirstquit.fes:2` SCREEN.title, `extracted/jam/front_end_en/champresultsmain.fes:2` SCREEN.title

### global_en:IDS_C_RESULTS_BUTTON_CONTINUE

- Source: Next Round
- Draft: 다음 라운드
- Finding: **supported_candidate**. Next Round becomes 다음 라운드. closing/main variants target champinstructions.fes; deleted targets champlevel.fes. All three carry INITIALISE_LEVEL. This remains distinct from the firstquit Continue key, which has no command here.
- Actual evidence: `extracted/jam/front_end_en/champresultsclosing.fes:7` OPTION.text, `extracted/jam/front_end_en/champresultsdeleted.fes:7` OPTION.text, `extracted/jam/front_end_en/champresultsmain.fes:8` OPTION.text

### global_en:IDS_C_RESULTS_SUBTITLE_CONTINUE

- Source: Get On With It
- Draft: 어서 계속해!
- Finding: **human_voice_decision**. Get On With It is shared by Next Round in three screens and Continue in firstquit. 어서 계속해 remains broad enough for both, rather than saying 다음 라운드로. It does not imply the firstquit path increments the round.
- Actual evidence: `extracted/jam/front_end_en/champresultsclosing.fes:7` OPTION.subtitle, `extracted/jam/front_end_en/champresultsdeleted.fes:7` OPTION.subtitle, `extracted/jam/front_end_en/champresultsfirstquit.fes:7` OPTION.subtitle, `extracted/jam/front_end_en/champresultsmain.fes:8` OPTION.subtitle

### global_en:IDS_C_RESULTS_BUTTON_FINISH

- Source: Finish
- Draft: 마치기
- Finding: **supported_candidate**. Finish opens champslydeath.fes with INITIALISE_PAYOFF. The destination is a transition/load screen, not the main menu or app exit. 마치기 preserves the general end-of-match meaning without inventing what the payoff depicts.
- Actual evidence: `extracted/jam/front_end_en/champresultsfinal.fes:7` OPTION.text

### global_en:IDS_C_RESULTS_SUBTITLE_FINISH

- Source: This Is The End
- Draft: 이제 끝이다!
- Finding: **human_voice_decision**. This Is The End becomes 이제 끝이다. The ending declaration survives and is consistent with Battle; temporal 이제 and exclamation are unapproved tone choices. It does not prove there is no subsequent payoff presentation.
- Actual evidence: `extracted/jam/front_end_en/champresultsfinal.fes:7` OPTION.subtitle

### global_en:IDS_C_RESULTS_BUTTON_QUIT

- Source: <0.7>Quit to Main Menu
- Draft: <0.7>메인 메뉴로 나가기
- Finding: **supported_candidate**. Quit to Main Menu preserves <0.7> and the ultimate destination. All four references go to gamequitconfirm.fes first. That static confirmation route supports the label while preventing a false direct-quit claim.
- Actual evidence: `extracted/jam/front_end_en/champresultsclosing.fes:9` OPTION.text, `extracted/jam/front_end_en/champresultsdeleted.fes:9` OPTION.text, `extracted/jam/front_end_en/champresultsfirstquit.fes:9` OPTION.text, `extracted/jam/front_end_en/champresultsmain.fes:10` OPTION.text

### global_en:IDS_C_RESULTS_SUBTITLE_QUIT

- Source: Get Out Of Here
- Draft: 이제 나가 봐!
- Finding: **human_voice_decision**. Get Out Of Here is a departure/dismissal prompt paired with the quit confirmation route. 이제 나가 봐 weakens the brusque source and adds now/try, as in four other identical subtitles. No independent championship-specific speaker is established.
- Unselected alternative `results.review.001:global_en:IDS_C_RESULTS_SUBTITLE_QUIT:alt1`: 여기서 나가!
- Actual evidence: `extracted/jam/front_end_en/champresultsclosing.fes:9` OPTION.subtitle, `extracted/jam/front_end_en/champresultsdeleted.fes:9` OPTION.subtitle, `extracted/jam/front_end_en/champresultsfirstquit.fes:9` OPTION.subtitle, `extracted/jam/front_end_en/champresultsmain.fes:10` OPTION.subtitle

### global_en:IDS_C_RESULTS_BUTTON_CON_RES

- Source: Continue
- Draft: 계속
- Finding: **supported_candidate**. Continue in champresultsfirstquit.fes targets champlevel.fes without INITIALISE_LEVEL in this OPTION. 계속 preserves generic continuation. 다음 라운드 or 저장된 게임 이어하기 would add facts not established here. This is not the Next Round key even though both can eventually reach selection.
- Actual evidence: `extracted/jam/front_end_en/champresultsfirstquit.fes:7` OPTION.text

### global_en:IDS_VARIETY_TITLE

- Source: Miniseries Results
- Draft: 미니시리즈 결과
- Finding: **term_choice_unapproved**. Miniseries Results becomes 미니시리즈 결과, preserving the earlier mode-name candidate and neutral results across ordinary/final win/fail variants. Internal VARIETY does not authorize replacing it with a different game mode name.
- Actual evidence: `extracted/jam/front_end_en/varietyfinalresultsfail.fes:3` SCREEN.title, `extracted/jam/front_end_en/varietyfinalresultswin.fes:3` SCREEN.title, `extracted/jam/front_end_en/varietyresultsfail.fes:3` SCREEN.title, `extracted/jam/front_end_en/varietyresultswin.fes:3` SCREEN.title

### global_en:IDS_VARIETY_BUTTON_CONT_WIN

- Source: Choose Round
- Draft: 라운드 선택
- Finding: **supported_candidate**. Source Choose Round overrides the internal WIN name. Both fail and win screens reference it and open varietylevel.fes, whose LEVELSELECT uses SELECT_TYPE_VARIETY. 라운드 선택 is therefore not a success-only automatic-advance instruction.
- Actual evidence: `extracted/jam/front_end_en/varietyresultsfail.fes:10` OPTION.text, `extracted/jam/front_end_en/varietyresultswin.fes:10` OPTION.text

### global_en:IDS_VARIETY_SUBTITLE_CONTI_WIN

- Source: Try Another Episode
- Draft: 다른 에피소드에도 도전해라!
- Finding: **human_voice_decision**. Try Another Episode invites a different/additional episode. 다른 에피소드에도 도전해라 preserves episode and another; 도 adds also but does not invent a fixed order. Keep the protected CONTI spelling. Episode versus Round is the source television/game metaphor, not grounds to collapse both terms.
- Actual evidence: `extracted/jam/front_end_en/varietyresultsfail.fes:10` OPTION.subtitle, `extracted/jam/front_end_en/varietyresultswin.fes:10` OPTION.subtitle

### global_en:IDS_VARIETY_BUTTON_CONT_FAIL

- Source: Try Again
- Draft: 다시 도전
- Finding: **supported_candidate**. Try Again is used on both fail and win screens. varietyinitial.fes plus INITIALISE_LEVEL supports retry, and 다시 도전 does not incorrectly restrict it to failure. The active=true difference is static default intent only.
- Actual evidence: `extracted/jam/front_end_en/varietyresultsfail.fes:8` OPTION.text, `extracted/jam/front_end_en/varietyresultswin.fes:8` OPTION.text

### global_en:IDS_VARIETY_SUBTITLE_CONT_FAIL

- Source: Have Another Crack
- Draft: 한 번 더 도전해 봐!
- Finding: **human_voice_decision**. Have Another Crack is another-attempt encouragement, not a literal crack or attack move. 한 번 더 도전해 봐 is idiomatic and preserves retry; exact informal force and exclamation remain human choices.
- Actual evidence: `extracted/jam/front_end_en/varietyresultsfail.fes:8` OPTION.subtitle, `extracted/jam/front_end_en/varietyresultswin.fes:8` OPTION.subtitle

### global_en:IDS_VARIETY_BUTTON_QUIT

- Source: <0.7>Quit to Main Menu
- Draft: <0.7>메인 메뉴로 나가기
- Finding: **supported_candidate**. Quit to Main Menu is rendered with exact <0.7> and destination. Both references directly target mainmenu.fes, unlike Battle/Championship confirmation routes. No save-loss or deletion statement is added.
- Actual evidence: `extracted/jam/front_end_en/varietyresultsfail.fes:12` OPTION.text, `extracted/jam/front_end_en/varietyresultswin.fes:12` OPTION.text

### global_en:IDS_VARIETY_SUBTITLE_QUIT

- Source: Get Out Of Here
- Draft: 이제 나가 봐!
- Finding: **human_voice_decision**. Get Out Of Here means leave the results/mode. 이제 나가 봐 retains departure while softening the dismissal and adding now/try. Decide jointly with the other four identical Korean subtitles; no named character voice is proven.
- Unselected alternative `results.review.001:global_en:IDS_VARIETY_SUBTITLE_QUIT:alt1`: 여기서 나가!
- Actual evidence: `extracted/jam/front_end_en/varietyresultsfail.fes:12` OPTION.subtitle, `extracted/jam/front_end_en/varietyresultswin.fes:12` OPTION.subtitle

## Frozen input SHA-256

- `workspace/text/translation/ui_results_menu_draft_001.json`: `e02e5c53552a1906a67d4cb56cd62d7052c942d5bfe0cecd86d2ccff5b76823f`
- `workspace/text/reports/ui_results_menu_001/context.json`: `3dc7af837ad3fb04d9396d7fa4e5c91fa6b27f8eaa07e48b6dcd5048ba33db71`
- `workspace/text/source/global_en_strings.json`: `96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149`
- `extracted/jam/global_en/strings.inf`: `7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441`
- `workspace/text/translation/ko_strings.json`: `d6086bbbfb8faa237c444ddcff95614c8f287e06523537d1f231b1f1e7045c24`
- `workspace/text/translation/ui_battle_flow_draft_001.json`: `497ae3ff1083b69b576b8715facb9b0d857a3ed8e61c407589760782ed1463b3`
- `workspace/text/translation/ui_finalcut_menu_draft_001.json`: `2d5deff99e7266a1e5aeb887747d0b29deeda2f1a6d04f2f866182dd44868446`
- `workspace/text/translation/ui_title_menu_draft_001.json`: `7cc4181ae2601cc9f3ca75fa7e7426a83168f13566f73871026333ac7e192b5f`
- `workspace/text/translation/ui_pause_confirm_draft_001.json`: `8d1e1c412c859157849812f26b59ea709b6af2dda647ee3c073406800186644f`
- `docs/inf_escape_policy_001.md`: `56e848fbc2bfc0bea840bdfe813c4e7365f8898a3b77390dcf8b40deb0d9c46e`
- `extracted/jam/front_end_en/storydetails.fes`: `46427f1a50a930197fc57b0dda130c46084832c3bd680578e87e56a6dc15ffd2`
- `extracted/jam/global_en/storyinitial.fes`: `342d62d3fae17db72799574c26586727980b3a2929f8f79a0efabd27f82dfb9a`
- `extracted/jam/front_end_en/battlelevel.fes`: `f04cfb9564b307ca656b5607457d0a35c94991dafcd5db560482494bdb77c39e`
- `extracted/jam/global_en/battleinstructions.fes`: `f36838271b7da9e76f2950ddf830b67491940f622706064a2aa57f4f17fda613`
- `extracted/jam/global_en/battleslydeath.fes`: `a4693ed0da900c315ebd0fb9189ebd8583e036c672596e0b3bf16609244a0d4f`
- `extracted/jam/front_end_en/champcharacters.fes`: `8ebb078bf8e8502f66d94ef2082be109b9f5d58c836cff742bc672e746b5c173`
- `extracted/jam/front_end_en/champcharactersteam.fes`: `0d148919a766ba09993f18981ec8c6b8768ee35c61894ab4e6d0c1efd6273459`
- `extracted/jam/front_end_en/champlevel.fes`: `85b6607c64c03cbe79761cd2fe4e36e12ba296b4f07bc6d0fb679376901b0a61`
- `extracted/jam/global_en/champinstructions.fes`: `943545d64e09b9e4600680cbdb8c154f43bdee629440b4eee1a2de748511ad90`
- `extracted/jam/global_en/champslydeath.fes`: `606839cb6ac7866a50b66ef1c76b56ec52dcbb1fde8dcc5c34c9da06db851542`
- `extracted/jam/global_en/gamequitconfirm.fes`: `8d7e08576d1fdbef81290f888eebe2656947b3236e4ccb4481ce6a9a709707a9`
- `extracted/jam/front_end_en/finalcutoptions.fes`: `12991901fb66e75d1acce1fced4b21100572560b6af293062e6529bd2d8ae22f`
- `extracted/jam/front_end_en/finalcutsmenudelete.fes`: `751e5400ba1d7ad6213742511bf3cb01945f913ef51f8714b7b3c803df501d86`
- `extracted/jam/front_end_en/confirmdeletefc.fes`: `497738984b72e5ea6b82631e60732777df6ae0b1098dd7d1c3349c48d133342b`
- `extracted/jam/front_end_en/traininggame.fes`: `518994ac80ceffa95a32825750864c0f36029c295daa08d1b7cf40d5fac556c0`
- `extracted/jam/global_en/trainingintrocombat.fes`: `763256441b033aabdfa48854f597a0b1a5ecb3bafaad1837cac5b51a6183fdcb`
- `extracted/jam/front_end_en/varietylevel.fes`: `5c7b29d9ad52f8a71012dc5e0d7792ddef2aeb8f2167dd4c177118f39e97ba8a`
- `extracted/jam/global_en/varietyinitial.fes`: `b48926376f01c9241f58cbbf4d5b27977e3bed397beafeb2de2db869976ce03e`
- `extracted/jam/front_end_en/battlefinalresults.fes`: `1394e8806bfe70a49d797e37a3febe9cbb2ea28b84f148df5385d69d6f2e0b71`
- `extracted/jam/front_end_en/battlefinalresultsdel.fes`: `425dbbd07b7da9e1d9eab1f024f92af8508481a1cb3098207367544b5202980b`
- `extracted/jam/front_end_en/battleresults.fes`: `10c0fd491ffdddd66433c189d189078c2d663539aac0be9a9d951a9b2842f582`
- `extracted/jam/front_end_en/battleresultsdel.fes`: `0a63c46d7a6ed1e51b1b7916ba1732942c16ff690dd1ef72b8c71a844b8d19ba`
- `extracted/jam/front_end_en/battleresultsdelsd.fes`: `88e4dd466e0b24895a8fbc7416eb50549849518c929e36f62694eaad634fb432`
- `extracted/jam/front_end_en/battleresultssd.fes`: `6923c8f071482c51ef398e476b868fc0d5d84b054068c8b8b6f0f5f7f3fd5b33`
- `extracted/jam/front_end_en/champdetails.fes`: `e34298c2d0aaaf1bfcd8e975b61aab427b97c4c7e5e51b55af09d22540ebea15`
- `extracted/jam/front_end_en/champmode.fes`: `ffe932e5d3d8f78692adefa50e8353d79bd5f8a66a9a2e34ee163acc9f97388d`
- `extracted/jam/front_end_en/champresultsclosing.fes`: `bbb83783ee54f3a9ef29f03932fdec821c75fd0e78c06417ed5f8c59930fe2f6`
- `extracted/jam/front_end_en/champresultsdeleted.fes`: `c54efe4a2147478b6b2ce024b4f2362e3310073b308c47eb80f25b6a85feaec2`
- `extracted/jam/front_end_en/champresultsfinal.fes`: `450583b624a48b28dc7e04f271bd8f2418cc36922cdc987677206945abe0c3ce`
- `extracted/jam/front_end_en/champresultsfirstquit.fes`: `dc6cf03a7e7f4303411d46434f0fa142bc61a840f848d4931aa8084450e92547`
- `extracted/jam/front_end_en/champresultsmain.fes`: `7a95550144df8f5120dfc6946917a4dc51afcfa3d3aa402289a59fb9546989d9`
- `extracted/jam/front_end_en/storyresults.fes`: `14084f116eb99980f633d23c31fcbc2105fba96aedfb262a138b5da73f2660ef`
- `extracted/jam/front_end_en/storyresultsfinish.fes`: `59fddf62a501ad7ea03d413cba8ce38557eaf6f37f7b583e7c9462d9fc07d210`
- `extracted/jam/front_end_en/storyresultswin.fes`: `ce10c07f0806301f41b82b46215594f683f022d055438e20cbeef787a33587d1`
- `extracted/jam/front_end_en/trainresultfail.fes`: `9acd72c1c45c78a8f5ea6cc621bce02f4cfbf1bd7a3cae3c1451229b690c340d`
- `extracted/jam/front_end_en/trainresultfinalwin.fes`: `3670125f3e030fb2b1a6c76f27fe561549bc7dad87824d6a65f5adcefb844e5d`
- `extracted/jam/front_end_en/trainresultwin.fes`: `f6879e792f169a97ee25be4c8ba60baacaa8366e2e611c5143dda88f1afd1998`
- `extracted/jam/front_end_en/varietyfinalresultsfail.fes`: `519b485269dd474e1d171a897888310b23d25b0515d7250554dbb922ca49f4a9`
- `extracted/jam/front_end_en/varietyfinalresultswin.fes`: `9760d315fb9ffceedde60e30debae341a24a55864d5a3418c83a83f83c1e1ccc`
- `extracted/jam/front_end_en/varietyresultsfail.fes`: `979995b82c1aa3afb7c24b862a2de5b82d33ae0d6d815d3697fe8855c7becaaf`
- `extracted/jam/front_end_en/varietyresultswin.fes`: `4088e0c08e312c65fda71513ce7d77f6c014723f9e1dfccfbe5e8c720e5aa919`

## Limits and remaining gates

- All wording, names, terminology, informal voice and alternatives remain unapproved. Semantic review is not approval.
- No source, canonical ledger, existing draft, existing report, font, build configuration or ISO was edited. Only two new reports may be created with --write.
- The executable reviewer script is new. No UI, emulator, screenshot, focus, window, keyboard or mouse operation occurred.
- FES destinations/commands/active flags are static configuration evidence, not executed callback or focus proof.
- 23 files and 127 references cover these 48 identities, not all result text, all paths or the full localization corpus. Unresolved dynamic labels and absent source keys are not filled.
- FES width/height, source length and UTF-16 counts are not confirmed Korean capacity. Glyph coverage, line fit, subtitle timing and runtime presentation remain unverified.
- No numbers outside protected scaling prefixes occur in these 48 source/draft strings. Semantic quantifiers such as Most, Another, Own and A Little were reviewed separately.
- No rule-based prose normalization or alternative selection was performed. Repeated strings and prior terms require scoped human choices, not last-writer-wins merging.

Machine-readable report: `work/analysis/ui_results_menu_review_001.json`. Consumer supplementary raw tags and all independent checks are recorded there.
