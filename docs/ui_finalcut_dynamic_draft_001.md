# 파이널 컷 동적 문구 초안 001

소비 경로가 확인된 11개 후보를 추가했습니다. 이름 삽입과 저장 성공 메시지를 구별하며 파일명 접두사로 쓰이지 않는 것으로 관찰된 IDS_FC_SAVE_NAME는 번역하지 않았습니다. 초안은 미승인·미반영입니다.

## IDS_FC_SPACE_REMAINING

- 원문: Blocks Remaining:
- 초안: 남은 블록:
- 검토: 숫자 표시 객체와 별개인 라벨이다. 원문 콜론을 유지하고 변수를 추가하지 않았다.

## IDS_FC_SAVED_AS

- 원문: Your Final Cut\nhas been saved.
- 초안: 파이널 컷이\n저장되었습니다.
- 검토: 첫 구간은 대상, 둘째 구간은 저장 완료라는 원래 구간 의미를 보존했다. 저장 이름 삽입 템플릿이 아니므로 이름 변수나 콜론을 만들지 않았다.

## IDS_FINALCUT_NONE

- 원문: <0.9>\nYou do not have any Final Cuts\nsaved. Play a Battle Game, then\nselect Save Final Cut when done.
- 초안: <0.9>\n파이널 컷이 하나도\n저장되어 있지 않습니다. 대전을 플레이하고\n끝나면 파이널 컷 저장을 선택하세요.
- 검토: 배율 접두사와 첫 빈 구간, 세 줄바꿈을 정확히 보존했다. 각 원문 구간의 의미를 지키기 위한 후보이며 한국어 줄 너비와 자연스러움은 미검증이다.

## IDS_FINALCUT_SUB_PICK

- 원문: Watch Or Wipe A Final Cut
- 초안: 파이널 컷을 보거나 지워라
- 검토: Watch/Wipe의 같은 소리 말장난보다 보기와 삭제의 두 기능을 명확히 하는 후보다. 말장난 손실은 사람 판단 대상으로 남긴다.

## IDS_FINALCUT_SUB_NONE

- 원문: Make Fight Films In The Battle Game
- 초안: 대전에서 싸움 영화를 찍어라
- 검토: 게임 플레이를 영화 촬영으로 빗대는 원문의 Fight Films를 유지했다. 기능 명칭 대전은 앞선 미승인 후보와 일치한다.

## IDS_BUTTON_DELETE

- 원문: Delete
- 초안: 삭제
- 검토: 동적 파이널 컷 목록 버튼에서 실제 소비가 확인된다. 다른 공유 소비 경로를 전부 검증했다는 뜻은 아니다.

## IDS_REPLAY_PAUSE_BUTTON_GO

- 원문: Resume Final Cut
- 초안: 파이널 컷 계속 보기
- 검토: 전투 재개가 아니라 재생 재개다.

## IDS_REPLAY_PAUSE_SUBTITLE_GO

- 원문: Return To Basking In Glorious Playback Of Last Battle
- 초안: 지난 대전의 영광스러운 재생 화면을 다시 만끽해라!
- 검토: Glorious를 진심의 칭찬인지 반어인지 확정하지 않고 과장된 원문을 유지했다. 구체 화자 신원은 단정하지 않는다.

## IDS_REPLAY_PAUSE_BUTTON_QUIT

- 원문: Quit Final Cut
- 초안: 파이널 컷 끝내기
- 검토: 현재 재생을 끝내는 동작이며 저장된 파이널 컷 삭제와 구분한다.

## IDS_REPLAY_PAUSE_SUBTITLE_QUIT

- 원문: Enough Of Wallowing In The Past
- 초안: 지난 일에 빠져 지내는 건 이제 그만!
- 검토: Wallowing In The Past의 놀리는 어조를 옮겼다. 기록 삭제나 진행 취소를 뜻하는 표현을 추가하지 않았다.

## IDS_B_RESULTS_SUBTITLE_SAVE_FC

- 원문: This Magnificent Scene Is For Keeping
- 초안: 이 멋진 장면은 두고두고 간직해야지!
- 검토: Magnificent의 과장된 어조와 보관의 뜻을 유지한 후보다. 실제 저장 성공이나 영구 보존을 보증하는 문구가 아니다.

실제 LF로 바꾸지 않고 줄바꿈 표기와 배율·첫 빈 구간을 보존했습니다. 기계적 구간 일치는 의미·줄 너비·실행 검증을 대체하지 않습니다.
