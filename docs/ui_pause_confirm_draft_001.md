# 일시정지·종료 확인 초안001

38개 새로운 문구 후보입니다. 게임 계속하기·영화/장면 건너뛰기·스테이지 재시작·게임 종료를 구분하고 진행 상황 손실을 명시했습니다. 기존 설정·리플레이 공통 문구는 중복 집계하지 않습니다.

실제 영어 또는 공통 FES 21개, 참조 155개에 연결했습니다. 단순 화면 구조를 실행 동작 검증으로 간주하지 않습니다.

## IDS_PAUSE_TITLE

- 원문: Paused
- 초안: 일시 정지

## IDS_PAUSE_BUTTON_RESUME

- 원문: Resume Game
- 초안: 게임 계속하기

## IDS_PAUSE_SUBTITLE_RESUME

- 원문: Get On With It
- 초안: 자, 계속해!

## IDS_PAUSE_BUTTON_SOUND

- 원문: Sound Options
- 초안: 음향 설정

## IDS_PAUSE_SUBTITLE_SOUND

- 원문: Make Your Sound Better Sound For You
- 초안: 내 귀에 더 잘 맞는 소리로!

## IDS_PAUSE_BUTTON_CONTROL

- 원문: <0.8>Controller Options
- 초안: <0.8>컨트롤러 설정
- 검토: 원문 배율 접두사0.8을 그대로 보존했다. 한국어가 더 짧다는 이유로 배율을 임의로 변경하지 않는다.

## IDS_PAUSE_SUBTITLE_CONTROL

- 원문: Take Control Of Your Controller
- 초안: 컨트롤러의 주도권을 잡아라!

## IDS_PAUSE_BUTTON_QUIT

- 원문: <0.7>Quit To Main Menu
- 초안: <0.7>메인 메뉴로 나가기
- 검토: 배율0.7과 목적지 메인 메뉴를 보존했다. 앱 종료·콘솔 종료가 아니다.

## IDS_PAUSE_SUBTITLE_QUIT

- 원문: You're All Fed Up Already?
- 초안: 벌써 질려 버렸나?

## IDS_PAUSE_BUTTON_RESTART_LEVEL

- 원문: Restart Level
- 초안: 스테이지 다시 시작

## IDS_PAUSE_SUB_RESTART_LEVEL

- 원문: Try Again Already
- 초안: 다시 해 봐, 어서!
- 검토: Try Again Already의 Already를 재촉하는 어조로 옮긴 후보다. 원문의 장난스러운 표현에 대한 사람 검토가 필요하다.

## IDS_PAUSE_BUTTON_INSTRUCT

- 원문: Instructions
- 초안: 게임 방법

## IDS_PAUSE_SUBTITLE_INSTRUCT

- 원문: What Are You Up To?
- 초안: 뭘 하는 거지?
- 검토: What Are You Up To?의 질문을 유지했다. 확정된 특정 화자나 임무 목표 설명을 추가하지 않았다.

## IDS_PAUSE_BUTTON_QUIT_LEVEL

- 원문: Quit Level
- 초안: 스테이지 나가기

## IDS_PAUSE_SUBTITLE_QUIT_LEVEL

- 원문: Don't You Want To Film Here?
- 초안: 여기서 촬영하기 싫은가?

## IDS_PAUSE_NON_BUTTON_RESUME

- 원문: Continue Film
- 초안: 영화 계속 보기

## IDS_PAUSE_NON_SUBTITLE_RESUME

- 원문: Continue Watching
- 초안: 계속 감상해라

## IDS_PAUSE_NON_BUTTON_SKIP

- 원문: Skip Film
- 초안: 영화 건너뛰기

## IDS_PAUSE_NON_SUBTITLE_SKIP

- 원문: Let's Get It Over With
- 초안: 이쯤에서 끝내자!

## IDS_PAUSE_PAY_BUTTON_RESUME

- 원문: Continue Scene
- 초안: 장면 계속 보기

## IDS_PAUSE_PAY_SUBTITLE_RESUME

- 원문: Continue Watching
- 초안: 계속 감상해라

## IDS_PAUSE_PAY_BUTTON_SKIP

- 원문: Skip Scene
- 초안: 장면 건너뛰기

## IDS_PAUSE_PAY_SUBTITLE_SKIP

- 원문: Let's Get It Over With
- 초안: 이쯤에서 끝내자!

## IDS_CONFIRM_GAME_QUIT_TITLE

- 원문: Quit Game?
- 초안: 게임을 그만둘까?

## IDS_CONFIRM_GAME_QUIT_YES

- 원문: Yes
- 초안: 예

## IDS_CONFIRM_GAME_QUIT_NO

- 원문: No
- 초안: 아니요

## IDS_CONFIRM_GAME_QUIT_SUB_YES

- 원문: Leave This Game And Lose Your Progress
- 초안: 이 게임을 끝내면 현재 진행 상황을 잃는다
- 검토: 진행 손실을 명시했다. 기존 저장 데이터 전부의 영구 삭제나 자동 저장·복원을 주장하지 않는다.

## IDS_CONFIRM_GAME_QUIT_SUB_NO

- 원문: Return To The Game In Hand
- 초안: 진행 중인 게임으로 돌아간다

## IDS_CONFIRM_LEVEL_QUIT_TITLE

- 원문: Quit Level?
- 초안: 스테이지에서 나갈까?

## IDS_CONFIRM_LEVEL_QUIT_YES

- 원문: Yes
- 초안: 예

## IDS_CONFIRM_LEVEL_QUIT_NO

- 원문: No
- 초안: 아니요

## IDS_CONFIRM_LEVEL_QUIT_SUB_YES

- 원문: Give Up And Concede This Level
- 초안: 이 스테이지는 포기하고 패배를 인정한다
- 검토: Give Up And Concede의 포기 의미를 유지했다. FES의 ZERO_GAME_SCORES와 연결되지만 모든 점수·저장 처리의 런타임 동작을 검증한 것은 아니다.

## IDS_CONFIRM_LEVEL_QUIT_SUB_NO

- 원문: Return And Finish The Level
- 초안: 돌아가서 스테이지를 끝내라!

## IDS_CONFIRM_LEVEL_RESTART_TITLE

- 원문: Restart Level?
- 초안: 스테이지를 다시 시작할까?

## IDS_CONFIRM_LEVEL_RESTART_YES

- 원문: Yes
- 초안: 예

## IDS_CONFIRM_LEVEL_RESTART_NO

- 원문: No
- 초안: 아니요

## IDS_CONFIRM_LEVEL_RESTART_SUB_Y

- 원문: Return To The Beginning Of This Level
- 초안: 이 스테이지의 처음으로 돌아간다

## IDS_CONFIRM_LEVEL_RESTART_SUB_N

- 원문: Return And Finish The Level
- 초안: 돌아가서 스테이지를 끝내라!

문구·스테이지/영화/장면 용어·어조는 미승인입니다. 원본과 빈 정식 번역 원장, ISO002는 그대로입니다. 실제 일시정지·진행 손실·재시작·입력 또는 게임 실행은 하지 않았습니다.
