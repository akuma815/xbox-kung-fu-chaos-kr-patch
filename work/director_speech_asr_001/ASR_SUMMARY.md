# 감독 대사 기계 전사 결과 요약 (2026-11-11)

이 파일의 모든 텍스트는 `machine_only_unreviewed` 상태입니다. 사람이 듣고 확인하기 전에는 번역 입력으로 쓰지 않습니다.

## 실행 경위
- `RUN_ASR_001.log` (17:04~17:33): prepare 765개 완료. large-v3 352개를 저장한 시점에 cmd 창이 닫히면서 중단됨(`window-CLOSE event`). 저장된 352개는 모두 JSON으로 정상 읽힘.
- `RUN_ASR_002.log` (17:35~18:09): large-v3 765/765개 완료(`INFER_DONE`). 스크립트가 종료 코드를 읽지 못해(프로세스 핸들 미확보) 정상 종료를 `STEP_FAILED`로 오판하고 멈춤.
- `RUN_ASR_003.log` (18:10~18:47): medium.en 765/765개 완료(2251초), summarize 완료(`SUMMARY 765 flagged 182`). 두 단계 모두 EXIT 0.
- 오류 파일(`asr/*/*.error.json`): 0개. 같은 이름인데 내용이 다른 변형: 0개.

## 확인 필요 표시

| 종류 | 대사 수 | 표시 | 분량(분) |
|---|---|---|---|
| outro | 251 | 44 | 15.2 |
| ui | 90 | 22 | 5.0 |
| ass | 77 | 18 | 4.3 |
| rep | 75 | 13 | 6.6 |
| intro | 66 | 7 | 7.1 |
| hud | 40 | 13 | 1.2 |
| unlock | 34 | 9 | 0.7 |
| bat | 31 | 14 | 1.8 |
| sto | 27 | 16 | 1.4 |
| pl | 16 | 5 | 0.5 |
| cha | 13 | 2 | 1.1 |
| boss | 13 | 7 | 0.6 |
| anm | 12 | 11 | 0.8 |
| var | 7 | 0 | 0.6 |
| audition | 7 | 0 | 0.3 |
| lastround | 6 | 1 | 0.3 |
| **합계** | **765** | **182** | **약 48** |

- 표시 조합: `models_disagree`만 155개, `models_disagree;low_confidence` 21개, `low_confidence`만 6개. `no_text`는 없음.
- 두 모델 일치도: 1.0이 451개, 0.9 이상이 589개.

## 판독할 때 주의할 점
- large-v3는 105개를 전부 대문자로 출력함. 대소문자만 다른 경우도 일치도 계산에는 영향이 없음(정규화함).
- 반복 환각: large-v3 3개(`ang_intro_flashback_04` 등), medium.en 7개. 실제 대사가 반복되는 것일 수도 있으므로(`ang_ui_statsc_cho_05`의 "Chop!") 들어서 확인해야 함.
- `anm` 계열(12개 중 11개 표시)에서 "Thanks for watching!" 같은 전형적인 무음·음악 환각이 나옴. 대사가 없거나 효과음 위주일 가능성이 있음.
- 고유명사와 감탄사는 두 모델이 다르게 적음(Xiao Ting / "a chow ting", Mannequin / MANAKIN, Kiai / HEEYAH).
- intro 표시 7개: `adv_13`, `dincs_11`, `din_13`, `forcs_10`, `kunds_11`, `kun_10`, `flashback_04`. 나머지 59개는 두 모델이 일치함.
