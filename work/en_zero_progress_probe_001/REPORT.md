# EN probe zero-progress 재-step 후보 001

2026-11-11 · **FILE_ONLY_CANDIDATE** · xemu·게임·소켓 실행 없음. 실행 승인이 아니며, 소비된 002 패키지나 승인 마커를 바꾸지 않는다.

## 목적

실제 시험002는 16번째 reader에서 `s` 뒤 같은 PC·같은 레지스터로 `STEP_WRONG_PC` 종료했다. `work/en_step_zero_progress_review_001/REPORT.md`의 소스 검토에서, xemu `fc24584`의 single-step TB가 첫 명령 전에 빠져나오면 명령 retire 없이 debug 정지를 보고할 수 있음을 확인했다. 이 후보는 그 경우에만 같은 `s`를 제한적으로 다시 보내는 probe 수정이다.

## 기준과 변경

- 기준: `work/isolated_en_trial_002/probe.py` SHA-256 `d949be25cab3a38403b57574bec0c84d37d4bf1310518fefc30667cdec7d554b`(실제002가 쓴 바이트)
- 후보: `probe.py`, 차이는 `probe.diff`(CRLF 유지)

판정 규칙:

1. reader 정지 직후 이미 요청하는 `g`의 344 bytes 전체를 메모리에만 보존한다. 결과 기록에는 남기지 않고, step event마다 `full_register_packet_identical_to_stop` 불리언만 남긴다.
2. `s` 뒤 EIP가 같은 pc이고 344 bytes가 바이트 동일하면 `zero_progress_step`이다. trap을 제거한 상태 그대로 같은 `s`만 다시 보낸다. `c`나 trap 재삽입은 하지 않는다.
3. 상한은 rearm당 연속 3회와 run 전체 8회다. 각각 4번째·9번째 zero-progress에서 `ZERO_PROGRESS_SITE_LIMIT`·`ZERO_PROGRESS_RUN_LIMIT`로 terminal 처리한다.
4. 그 밖의 결과는 기존 검사(`STEP_WRONG_PC`, `STEP_WRONG_ESP`, 보존 레지스터)로 그대로 terminal이다. 같은 EIP라도 EFLAGS 등 한 바이트라도 다르면 terminal이다.
5. 새 명령 종류와 메모리 읽기는 없다. 재시도마다 기존 deadline 검사, vCPU token 검사, 불확실한 reply 즉시 중단을 그대로 거친다. `MAX_EVENTS`만 130에서 138로(+8) 늘렸다.

## 시험

`python3 -B -m unittest -v test_probe test_diagnostics test_zero_progress` 실행 결과는 **42개 PASS**다(`TEST_RESULTS.txt`).

- 기존 27개(`test_probe.py` 22, `test_diagnostics.py` 5)는 002 파일과 바이트 동일한 사본이며, 후보에 대해 수정 없이 통과했다.
- 신규 15개(`test_zero_progress.py`)는 다음을 다룬다.
  - 1회 zero-progress 후 성공
  - site 상한 3회 통과와 4회 terminal
  - run 상한 8회 통과와 9회 terminal
  - 같은 EIP·EFLAGS만 다른 경우 terminal
  - 핸들러 진입 terminal
  - zero-progress 후 상태 변화 terminal
  - 재-step 중 deadline terminal
  - vCPU 변경 terminal
  - 불확실 reply 재시도 금지
  - 명령 종류 확대 없음
  - 레지스터 패킷 미기록
  - EFLAGS offset 36과 annex 일치
  - 002 형태 재현(16번째 hit zero-progress) 후 정상 진행

모든 시험은 가짜 채널을 쓴 합성 시험이다. 실제 xemu에서 이 경로가 동작한다는 증거가 아니다.

## 독립 검토

`work/en_zero_progress_review_001`(REVIEW.md, REVIEW_RESULT.json, RESULTS.txt, test_review.py)의 판정은 **PASS_WITH_NOTES**다. 후보 probe.py SHA-256 `01d379c6…11377be92`에 대해 결함은 없었다.

- 독립 시험 20개가 PASS했다. 그중 zero-progress가 없는 151개 시나리오와 기준 Fake 13개 경우에서 명령열과 결과가 002와 동일했다(새 불리언 제외).
- 일부러 고장 낸 변형 10개는 모두 검출됐다. 상한 off-by-one, EIP만 비교, 부분 패킷 비교, trap 조기 재삽입 등이 포함된다.
- 최악의 경우 event는 137/138이다. wire·메모리 예산은 기준과 같다.

통합 전 반영할 사항:

- **F2:** zero-progress 정지는 새 kind `zero_progress_step`으로 남는다. 상한 초과로 끝난 마지막 event도 이 kind다. owner·outcome 도구가 `kind=='stop'`만 세면 안 된다.
- **F3:** `MAX_EVENTS`는 최악의 경우보다 1 여유만 있다. `MAX_HITS`와 수식으로 묶지 않았다.
- **F7:** 저자 시험의 Fake는 344 bytes 대부분을 0으로 채운다. 이 부족한 범위는 독립 시험이 보완한다.
- **소스 인용:** cpu-interrupt.h 인용 범위를 61–68로 정정했고, kick 경쟁 구간이 898행 이후라는 설명을 반영했다(`en_step_zero_progress_review_001`).

## 남은 일

- 이 후보를 쓰는 새 owner 패키지(launch·transport·정리·고정 pin)를 구성하고 검토해야 한다. 002 패키지는 소비 상태이므로 재사용하지 않는다.
- 실제 실행은 범위·창 표시 가능성을 알리고 사용자 동의를 받은 뒤, 새 일회용 입력과 저장 상태로만 한다.
- 실제 kick 출처, 001 실패 PC, EN 선택·dictionary 성공은 미확인이다.
