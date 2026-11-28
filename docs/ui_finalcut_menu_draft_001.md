# 파이널 컷 메뉴 초안 001

새 후보 21개. 원본 및 확정 번역 원장은 그대로이며 게임에 반영하지 않았습니다. 원문 사실과 어조를 옮긴 미승인 후보로, 사람의 판단이나 실행 검증을 대체하지 않습니다.

실제 FES 36개에 직접 연결했습니다. 음악 재생 목록과 개별 곡을 구분하고, 삭제 확인의 예/아니요 및 영구 삭제 의미를 분리했습니다.

## IDS_FINALCUT_VOLUME_MUSIC

- 원문: Music Volume
- 초안: 음악 음량
- 연결: finalcutoptions.fes:4

## IDS_FINALCUT_VOLUME_EFFECTS

- 원문: Sound Effects Volume
- 초안: 효과음 음량
- 연결: finalcutoptions.fes:6

## IDS_FINALCUT_VOLUME_CHAR

- 원문: Character Voice Volume
- 초안: 캐릭터 목소리 음량
- 연결: finalcutoptions.fes:8

## IDS_FINALCUT_SUBTITLE_CHAR

- 원문: Power Voice Or Puny Voice
- 초안: 우렁찬 목소리? 가냘픈 목소리?
- 연결: finalcutoptions.fes:8

## IDS_FINALCUT_SUBTITLE_DIRECTOR

- 원문: Director Whisper Or Scream
- 초안: 감독의 속삭임? 아니면 고함?
- 연결: finalcutoptions.fes:10

## IDS_FINALCUT_OPTION_STRACK

- 원문: Soundtrack
- 초안: 사운드트랙
- 연결: finalcutoptions.fes:12

## IDS_FINALCUT_SUBTITLE_STRACK

- 원문: Choose Music Playlist For Backgrounds
- 초안: 배경 음악 재생 목록을 골라라!
- 연결: finalcutoptions.fes:12
- 검토: Playlist와 song이 별도 조절 항목이므로 재생 목록을 한 곡과 구별했다. 실제 목록 이름은 이 초안에 포함하지 않는다.

## IDS_FINALCUT_OPTION_TUNE

- 원문: Soundtrack Tune
- 초안: 사운드트랙 곡
- 연결: finalcutoptions.fes:14

## IDS_FINALCUT_SUBTITLE_TUNE

- 원문: Choose Music Song For Backgrounds
- 초안: 배경에 깔 음악 한 곡을 골라라!
- 연결: finalcutoptions.fes:14

## IDS_FINALCUT_OPTIONS_TITLE

- 원문: Final Cut
- 초안: 파이널 컷
- 연결: finalcutoptions.fes:2

## IDS_FC_SAVE_TITLE

- 원문: Final Cut Saved
- 초안: 파이널 컷 저장 완료
- 연결: finalcutsave.fes:2
- 검토: 화면 제목 Saved의 완료 상태만 옮겼다. 실패 분기나 실제 저장 성공을 검증했다는 뜻은 아니다.

## IDS_SPECAIL_BUTTON_FIANL_CUT

- 원문: Final Cuts
- 초안: 파이널 컷
- 연결: specialfeatures.fes:6
- 검토: 원본 키의 SPECAIL/FIANL 철자는 수정하지 않는다. 복수형 Cuts는 한국어 메뉴의 집합 명칭으로 옮겼다.

## IDS_SPECIAL_SUBTITLE_FINAL_CUT

- 원문: Watch Editing Room Footage Of Your Lousy Performances
- 초안: 네 형편없는 활약을 담은 편집실 영상을 감상해라!
- 연결: specialfeatures.fes:6
- 검토: 원작의 플레이어를 놀리는 어조를 유지한 후보이며 별도 화자 신원은 단정하지 않는다. 편집실 영상이라는 영화 제작 비유의 자연스러움은 사람 검토가 필요하다.

## IDS_FINALCUT_TITLE

- 원문: Final Cuts
- 초안: 파이널 컷
- 연결: finalcutsmenudelete.fes:3, specialfinalcutsmenu.fes:3

## IDS_CONFIRM_FC_DELETE_TITLE

- 원문: Delete Final Cut?
- 초안: 파이널 컷을 삭제할까?
- 연결: confirmdeletefc.fes:2

## IDS_CONFIRM_FC_DELETE_YES

- 원문: Yes
- 초안: 예
- 연결: confirmdeletefc.fes:4

## IDS_CONFIRM_FC_DELETE_NO

- 원문: No
- 초안: 아니요
- 연결: confirmdeletefc.fes:6

## IDS_CONFIRM_FC_DELETE_SUB_YES

- 원문: Permanently Delete This Final Cut Forever
- 초안: 이 파이널 컷을 완전히, 영원히 삭제한다!
- 연결: confirmdeletefc.fes:4
- 검토: Permanently와 Forever의 강조 및 이 파이널 컷이라는 대상을 유지했다. 실제 복원 가능성을 별도로 주장하지 않는다.

## IDS_CONFIRM_FC_DELETE_SUB_NO

- 원문: Leave This Final Cut Alone
- 초안: 이 파이널 컷은 그대로 둔다
- 연결: confirmdeletefc.fes:6

## IDS_B_RESULTS_BUTTON_SAVE_FC

- 원문: Save Final Cut
- 초안: 파이널 컷 저장
- 연결: battlefinalresults.fes:11, battlefinalresultsdel.fes:11, battleresults.fes:11, battleresultsdel.fes:11, battleresultsdelsd.fes:11, battleresultssd.fes:11

## LOCK_FINALCUTS

- 원문: You Already Save It, Dummy
- 초안: 이미 저장했잖아, 바보야!
- 연결: battlefinalresults.fes:11, battlefinalresultsdel.fes:11, battleresults.fes:11, battleresultsdel.fes:11, battleresultsdelsd.fes:11, battleresultssd.fes:11
- 검토: 원문의 Dummy를 포함한 놀림을 유지했다. 인물의 말투로 확정하지 않는다. lock 속성의 실제 표시 분기는 별도 소비자 분석 대상으로 남긴다.

Good Or Bad의 해석과 Shao Ting 이름은 앞선 음향 묶음과 함께 검토하며 보류했습니다. 동적으로 표시되는 파일명·빈 목록·재생 메뉴는 별도로 소비 경로를 조사 중입니다.
