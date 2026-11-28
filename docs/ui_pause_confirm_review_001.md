# Pause and confirmation independent review 001

## Result

38 stable IDs independently compared with immutable English records and raw INF. All 268 static identity/reference/prefix/reuse checks pass. Human wording decisions remain open; nothing selected for build or distribution. No game action was executed.

## Priority findings

The current-game progress-loss scope should be explicit enough to avoid implying deletion of all saved records. Main-menu exit, level concession and level restart remain correctly distinguished. Film/Scene and teasing voice are unapproved choices. Already has different senses in the quit and restart subtitles.

## Baseline

- workspace/text/translation/ui_pause_confirm_draft_001.json: 8d1e1c412c859157849812f26b59ea709b6af2dda647ee3c073406800186644f
- workspace/text/reports/ui_pause_confirm_001/context.json: 6e6eb975c4a048d518ab8a7900887b5bf924252d3875ad93a902e53378a5bca3
- workspace/text/source/global_en_strings.json: 96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149
- extracted/jam/global_en/strings.inf: 7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441

## Per-decision alternatives

### pause-review.progress.001

IDs: global_en:IDS_CONFIRM_GAME_QUIT_SUB_YES

Leave This Game And Lose Your Progress warns about the current game. Draft preserves loss but 현재 진행 상황 leaves its scope implicit. Neither source sentence nor FES proves deletion of all saved records or an autosave boundary.

- Candidate: 이 게임을 끝내면 현재 진행 상황을 잃는다
- Candidate: 이번 게임을 끝내고 이번 게임의 진행 상황을 잃는다

Recommendation: Prefer explicitly binding progress to 이번 게임 if clarity outweighs repetition. Do not add 모든 저장 데이터, 저장되지 않은, or an autosave guarantee.

### pause-review.exit.001

IDs: global_en:IDS_PAUSE_BUTTON_QUIT, global_en:IDS_CONFIRM_GAME_QUIT_TITLE

Pause label explicitly names Main Menu and preserves <0.7>; confirmation title is less explicit. FES Yes references mainmenu.fes, not an app-exit command.

- Candidate: <0.7>메인 메뉴로 나가기 / 게임을 그만둘까?
- Candidate: <0.7>메인 메뉴로 나가기 / 게임을 그만두고 메인 메뉴로 나갈까?

Recommendation: Current pair is defensible in context. Expanded confirmation title is an optional clarity choice requiring layout verification, not a required correction.

### pause-review.forfeit.001

IDs: global_en:IDS_PAUSE_BUTTON_QUIT_LEVEL, global_en:IDS_CONFIRM_LEVEL_QUIT_TITLE, global_en:IDS_CONFIRM_LEVEL_QUIT_SUB_YES

Give Up And Concede This Level expresses abandonment/concession, not restarting. Draft preserves concession. ZERO_GAME_SCORES is a static command name, not proof of exact persistence or loss outcomes.

- Candidate: 이 스테이지는 포기하고 패배를 인정한다
- Candidate: 이 스테이지를 포기하고 패배를 인정한다

Recommendation: Second option is a slightly more direct action description; preserve concession. Do not promise saved score deletion or invent an exit destination.

### pause-review.restart.001

IDs: global_en:IDS_PAUSE_BUTTON_RESTART_LEVEL, global_en:IDS_CONFIRM_LEVEL_RESTART_TITLE, global_en:IDS_CONFIRM_LEVEL_RESTART_SUB_Y

Return To The Beginning Of This Level is accurately distinguished from forfeit. LEVEL_RESTART supports route intent only.

- Candidate: 이 스테이지의 처음으로 돌아간다
- Candidate: 이 스테이지를 처음부터 다시 시작한다

Recommendation: Both are semantically plausible; latter emphasizes action. Neither claims loss beyond the level or reload from a saved checkpoint.

### pause-review.level.001

IDs: global_en:IDS_PAUSE_BUTTON_RESTART_LEVEL, global_en:IDS_PAUSE_BUTTON_QUIT_LEVEL, global_en:IDS_CONFIRM_LEVEL_QUIT_TITLE, global_en:IDS_CONFIRM_LEVEL_QUIT_SUB_YES, global_en:IDS_CONFIRM_LEVEL_QUIT_SUB_NO, global_en:IDS_CONFIRM_LEVEL_RESTART_TITLE, global_en:IDS_CONFIRM_LEVEL_RESTART_SUB_Y, global_en:IDS_CONFIRM_LEVEL_RESTART_SUB_N

Level is a gameplay unit in quit/restart/completion prompts. 스테이지 is consistent locally but not approved terminology. Film and Scene are distinct source referents.

- Candidate: 스테이지
- Candidate: 레벨

Recommendation: Retain 스테이지 as a candidate only; seek one scope-specific terminology decision and revalidate all affected IDs. Do not silently global-replace other source referents.

### pause-review.film-scene.001

IDs: global_en:IDS_PAUSE_NON_BUTTON_RESUME, global_en:IDS_PAUSE_NON_BUTTON_SKIP, global_en:IDS_PAUSE_PAY_BUTTON_RESUME, global_en:IDS_PAUSE_PAY_BUTTON_SKIP

pausebio uses Film and pausepayoff uses Scene. Draft 영화/장면 preserves that distinction; 영상 would be a looser adaptation of Film. Static shell modes do not prove what plays next.

- Candidate: 영화 계속 보기 / 영화 건너뛰기; 장면 계속 보기 / 장면 건너뛰기
- Candidate: 영상 계속 보기 / 영상 건너뛰기; 장면 계속 보기 / 장면 건너뛰기

Recommendation: Prefer 영화/장면 for source fidelity pending human terminology approval. Do not infer actual next scene or whole movie duration.

### pause-review.already.001

IDs: global_en:IDS_PAUSE_SUB_RESTART_LEVEL, global_en:IDS_PAUSE_SUBTITLE_QUIT

Try Again Already is an impatient exhortation; You’re All Fed Up Already? is a teasing question using temporal 벌써. Their Already uses differ.

- Candidate: 다시 해 봐, 어서! / 벌써 질려 버렸나?
- Candidate: 어서 다시 해 봐! / 벌써 질렸나?

Recommendation: Both pairs preserve the distinction. Reject 벌써 다시 도전? for Try Again Already because it invents surprise at an early retry.

### pause-review.instructions.001

IDs: global_en:IDS_PAUSE_BUTTON_INSTRUCT, global_en:IDS_PAUSE_SUBTITLE_INSTRUCT

Instructions is a function label; What Are You Up To? can ask what the player is doing or be teasing. 뭘 하는 거지? can sound like a third-person/self-directed question rather than addressing the player. No named speaker is established.

- Candidate: 게임 방법 / 뭘 하는 거지?
- Candidate: 게임 방법 / 뭘 하고 있나?

Recommendation: Treat subtitle as a voice/source-interpretation choice. Do not change it to a specific mission objective or identify a director without evidence.

### pause-review.film-tease.001

IDs: global_en:IDS_PAUSE_SUBTITLE_QUIT_LEVEL

Don’t You Want To Film Here? is an invitation framed as a negative question. 여기서 촬영하기 싫은가? shifts toward stronger aversion, plausible teasing but not neutral equivalence.

- Candidate: 여기서 촬영하기 싫은가?
- Candidate: 여기서 촬영하고 싶지 않나?

Recommendation: Second option is closer to the source polarity and less accusatory. Human voice choice required.

### pause-review.watch-skip.001

IDs: global_en:IDS_PAUSE_NON_SUBTITLE_RESUME, global_en:IDS_PAUSE_PAY_SUBTITLE_RESUME, global_en:IDS_PAUSE_NON_SUBTITLE_SKIP, global_en:IDS_PAUSE_PAY_SUBTITLE_SKIP

Identical source phrases are paired consistently. 감상해라 is a more commanding register than neutral Continue Watching; 이쯤에서 adds a timing nuance to Let’s Get It Over With.

- Candidate: 계속 감상해라 / 이쯤에서 끝내자!
- Candidate: 계속 보자 / 어서 끝내자!

Recommendation: Current and alternative pairs are voice choices. Apply any approved change to both corresponding IDs, without inferring a skip command’s actual outcome.

### pause-review.reuse.001

IDs: global_en:IDS_PAUSE_BUTTON_SOUND, global_en:IDS_PAUSE_SUBTITLE_SOUND, global_en:IDS_PAUSE_SUBTITLE_CONTROL

Three explicit same_expression_as links exactly match existing settings candidates. Existing wordplay decisions remain unapproved; matching them is consistency, not approval.

- Candidate: Keep linked settings candidates unchanged
- Candidate: Reopen the shared settings wording decision and revalidate both contexts

Recommendation: Do not independently rewrite one copy or claim approval. Select/Back reuse is outside the 38 authored IDs.

## All 38 entries

- global_en:IDS_PAUSE_TITLE: Paused → 일시 정지. No additional semantic issue identified in static source review. This is not human wording or presentation approval.
- global_en:IDS_PAUSE_BUTTON_RESUME: Resume Game → 게임 계속하기. No additional semantic issue identified in static source review. This is not human wording or presentation approval.
- global_en:IDS_PAUSE_SUBTITLE_RESUME: Get On With It → 자, 계속해!. No additional semantic issue identified in static source review. This is not human wording or presentation approval.
- global_en:IDS_PAUSE_BUTTON_SOUND: Sound Options → 음향 설정. Decisions: pause-review.reuse.001
- global_en:IDS_PAUSE_SUBTITLE_SOUND: Make Your Sound Better Sound For You → 내 귀에 더 잘 맞는 소리로!. Decisions: pause-review.reuse.001
- global_en:IDS_PAUSE_BUTTON_CONTROL: <0.8>Controller Options → <0.8>컨트롤러 설정. No additional semantic issue identified in static source review. This is not human wording or presentation approval.
- global_en:IDS_PAUSE_SUBTITLE_CONTROL: Take Control Of Your Controller → 컨트롤러의 주도권을 잡아라!. Decisions: pause-review.reuse.001
- global_en:IDS_PAUSE_BUTTON_QUIT: <0.7>Quit To Main Menu → <0.7>메인 메뉴로 나가기. Decisions: pause-review.exit.001
- global_en:IDS_PAUSE_SUBTITLE_QUIT: You're All Fed Up Already? → 벌써 질려 버렸나?. Decisions: pause-review.already.001
- global_en:IDS_PAUSE_BUTTON_RESTART_LEVEL: Restart Level → 스테이지 다시 시작. Decisions: pause-review.restart.001, pause-review.level.001
- global_en:IDS_PAUSE_SUB_RESTART_LEVEL: Try Again Already → 다시 해 봐, 어서!. Decisions: pause-review.already.001
- global_en:IDS_PAUSE_BUTTON_INSTRUCT: Instructions → 게임 방법. Decisions: pause-review.instructions.001
- global_en:IDS_PAUSE_SUBTITLE_INSTRUCT: What Are You Up To? → 뭘 하는 거지?. Decisions: pause-review.instructions.001
- global_en:IDS_PAUSE_BUTTON_QUIT_LEVEL: Quit Level → 스테이지 나가기. Decisions: pause-review.forfeit.001, pause-review.level.001
- global_en:IDS_PAUSE_SUBTITLE_QUIT_LEVEL: Don't You Want To Film Here? → 여기서 촬영하기 싫은가?. Decisions: pause-review.film-tease.001
- global_en:IDS_PAUSE_NON_BUTTON_RESUME: Continue Film → 영화 계속 보기. Decisions: pause-review.film-scene.001
- global_en:IDS_PAUSE_NON_SUBTITLE_RESUME: Continue Watching → 계속 감상해라. Decisions: pause-review.watch-skip.001
- global_en:IDS_PAUSE_NON_BUTTON_SKIP: Skip Film → 영화 건너뛰기. Decisions: pause-review.film-scene.001
- global_en:IDS_PAUSE_NON_SUBTITLE_SKIP: Let's Get It Over With → 이쯤에서 끝내자!. Decisions: pause-review.watch-skip.001
- global_en:IDS_PAUSE_PAY_BUTTON_RESUME: Continue Scene → 장면 계속 보기. Decisions: pause-review.film-scene.001
- global_en:IDS_PAUSE_PAY_SUBTITLE_RESUME: Continue Watching → 계속 감상해라. Decisions: pause-review.watch-skip.001
- global_en:IDS_PAUSE_PAY_BUTTON_SKIP: Skip Scene → 장면 건너뛰기. Decisions: pause-review.film-scene.001
- global_en:IDS_PAUSE_PAY_SUBTITLE_SKIP: Let's Get It Over With → 이쯤에서 끝내자!. Decisions: pause-review.watch-skip.001
- global_en:IDS_CONFIRM_GAME_QUIT_TITLE: Quit Game? → 게임을 그만둘까?. Decisions: pause-review.exit.001
- global_en:IDS_CONFIRM_GAME_QUIT_YES: Yes → 예. No additional semantic issue identified in static source review. This is not human wording or presentation approval.
- global_en:IDS_CONFIRM_GAME_QUIT_NO: No → 아니요. No additional semantic issue identified in static source review. This is not human wording or presentation approval.
- global_en:IDS_CONFIRM_GAME_QUIT_SUB_YES: Leave This Game And Lose Your Progress → 이 게임을 끝내면 현재 진행 상황을 잃는다. Decisions: pause-review.progress.001
- global_en:IDS_CONFIRM_GAME_QUIT_SUB_NO: Return To The Game In Hand → 진행 중인 게임으로 돌아간다. No additional semantic issue identified in static source review. This is not human wording or presentation approval.
- global_en:IDS_CONFIRM_LEVEL_QUIT_TITLE: Quit Level? → 스테이지에서 나갈까?. Decisions: pause-review.forfeit.001, pause-review.level.001
- global_en:IDS_CONFIRM_LEVEL_QUIT_YES: Yes → 예. No additional semantic issue identified in static source review. This is not human wording or presentation approval.
- global_en:IDS_CONFIRM_LEVEL_QUIT_NO: No → 아니요. No additional semantic issue identified in static source review. This is not human wording or presentation approval.
- global_en:IDS_CONFIRM_LEVEL_QUIT_SUB_YES: Give Up And Concede This Level → 이 스테이지는 포기하고 패배를 인정한다. Decisions: pause-review.forfeit.001, pause-review.level.001
- global_en:IDS_CONFIRM_LEVEL_QUIT_SUB_NO: Return And Finish The Level → 돌아가서 스테이지를 끝내라!. Decisions: pause-review.level.001
- global_en:IDS_CONFIRM_LEVEL_RESTART_TITLE: Restart Level? → 스테이지를 다시 시작할까?. Decisions: pause-review.restart.001, pause-review.level.001
- global_en:IDS_CONFIRM_LEVEL_RESTART_YES: Yes → 예. No additional semantic issue identified in static source review. This is not human wording or presentation approval.
- global_en:IDS_CONFIRM_LEVEL_RESTART_NO: No → 아니요. No additional semantic issue identified in static source review. This is not human wording or presentation approval.
- global_en:IDS_CONFIRM_LEVEL_RESTART_SUB_Y: Return To The Beginning Of This Level → 이 스테이지의 처음으로 돌아간다. Decisions: pause-review.restart.001, pause-review.level.001
- global_en:IDS_CONFIRM_LEVEL_RESTART_SUB_N: Return And Finish The Level → 돌아가서 스테이지를 끝내라!. Decisions: pause-review.level.001

## Verification limits

- Source routes and active=true are authored intent, not executed behavior.
- No UI, emulator, input, window, process, configuration, source, ISO, ledger, draft or aggregate tests changed.
- No glyph coverage, geometry, automatic wrapping, presentation or persistence verification. Fixed 132 font scope excludes these 38.
- Review creates options; it neither approves wording nor edits prior decisions.

All three confirmation No choices are authored with active=true and backbutton=true. Actual initial focus and cancellation behavior have not been exercised. Yes routes: mainmenu.fes; SHELL_MODE_FRONT_END + ZERO_GAME_SCORES; SHELL_MODE_FRONT_END + LEVEL_RESTART. These names do not establish save-data effects.

The JSON companion records each check and raw-source binding. Future changes invalidate the corresponding hash-bound review.
