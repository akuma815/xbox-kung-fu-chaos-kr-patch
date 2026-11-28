# 쿵푸 카오스 진행 기록 072

2026-11-10 UTC. **승인된 EN 시험을 실제 1회 실행했으나 세 번째 single-step의 예상 PC 불일치로 안전 중단했습니다. 상태는 RUN_CONSUMED_UNRESOLVED입니다.** EN 대상과 dictionary 완료·자막 표시는 확인하지 못했습니다. 재실행은 없고 현재는 저장된 결과와 소스를 이용한 파일 전용 원인 분석 중입니다.

## 승인과 실제 결과

사용자 승인 ID는 Sentinel_42fd867e35648191b96a095006056c7d입니다. work/isolated_en_trial_001/CURRENT_AUTHORIZATION.json의 문답:

Assistant: 폰트가 실제로 생성되는 과정을 확인할 시험 준비가 끝났어요. 새 빈 저장 환경으로 xemu를 한 번 실행하고, 90초 안에 관찰과 종료를 마치도록 설정했습니다. 창이 나타날 수 있는데 지금 진행해도 될까요?
User: 진행

준비본001의 단일 실행 launch_id는 2e344af9458f4318a9877d53767da2b7, 소유 PID는 8052입니다. 전체 실행부터 정리까지 18.750초로 90초를 초과하지 않았습니다.

- 시작 지점 EIP 0x001D8CB0, 7개 identity sample 합계 96바이트 일치, entry trap 해제와 24바이트 재읽기를 같은 연결에서 확인했습니다.
- reader 0x001F5592에서 3회 정지했지만 모두 정확한 EN job-name prefilter에서 other_group으로 제외됐습니다. EN wrapper/raster/native 대상은 선택되지 않았습니다.
- 처음 두 single-step은 예상 PC 0x001F5595를 통과했습니다. 세 번째는 raw stop `T05thread:01;`와 뒤이은 `g` 후 STEP_WRONG_PC로 중단했습니다. 실제 잘못된 PC/ESP 값은 저장되지 않아 interrupt·exception·race·guest 결함 등 특정 원인을 단정할 수 없습니다.
- EN 단계 읽기는 136바이트, 수신 wire는 5,417바이트였습니다. EN trap 두 개 모두 absent이며 연결 닫기를 확인했습니다. 원래 retained handle의 종료를 관찰하고 handle을 닫았습니다. cleanup=owned_process_exit_observed, handle_closed=true입니다. exit_code=1은 소유 프로세스의 의도적 종료 뒤 기록됐으며 자연 충돌 증거가 아닙니다.

근거는 work/isolated_en_trial_001/OUTCOME.json, runtime_2e344af9458f4318a9877d53767da2b7.json, OUTCOME.md 및 OUTCOME_PINS.json입니다. 두 결과 JSON의 SHA-256은 9ef5679948a5283e676c89db854c4fdb00d0121d3078c94e6b5b6639a04fb09c입니다.

## 원문 라벨과 증거 해석

원문 entry_result.status는 SYNTHETIC_ENTRY_SEQUENCE_PASS이고 중첩 identity.capture_provenance는 synthetic입니다. 재사용된 순수 코드의 이 라벨을 그대로 보존합니다. 동시에 외부 entry provenance는 runtime, 별도 capture는 observed_unattested, EN 결과는 runtime_owned_same_channel입니다. 라벨이 혼재한다는 한계를 기록하며, 실제 소유 실행 증거를 합성 시험이었다고 뒤집거나 이 제한된 fingerprint를 전체 이미지·guest-thread 증명으로 확대하지 않습니다.

## 보존과 다음 작업

이번 instance와 one-shot 승인은 소비 상태로 보존하며 재사용하지 않습니다. 사용된 HDD/EEPROM/config의 실제 파일을 다시 읽거나 해시하지 않습니다.071의 미실행 준비 상태는 당시 이력이고 이번 결과가 현재 상태입니다.

저장 결과·소스를 바탕으로 실패 증거와 원인을 파일 수준에서 분석하고 있습니다. 원본 결과나 고정 패키지는 수정하지 않고 새 분석 산출물만 작성합니다. 추가 xemu 실행은 없습니다. 실제 EN 획득·dictionary 완료·폰트 수명·frame/drain/release·한글/엔딩 자막·전체 플레이 검증은 여전히 미완료입니다.

원본 ISO·사용자 저장·설정과 기존 frozen 패키지를 보호합니다.017 선택,018 미승인·미선택·미실행과 엔딩 잠정 문구, 타이틀 보류·상자 원본 상태는 그대로입니다.

071과 모든 이전 기록·README 역사 부분을 보존했습니다. 이번 문서 담당은 보고만 읽고 썼으며 사용자 자료·ISO·사용된 저장/config를 열거나 재해시하지 않았습니다. 백업·전후 검증은 work/progress_checkpoint_update_072/UPDATE_VERIFICATION.json에 있습니다.072는 새로 한 번만 생성한 불변 기록입니다.
