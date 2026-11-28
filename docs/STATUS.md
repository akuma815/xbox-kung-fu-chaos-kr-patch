# 쿵푸 카오스 인계 중단 상태

2026-11-10 UTC · **STOPPED_FOR_HANDOFF**

사용자가 작업 중단과 인수인계를 요청했습니다. [최신 인수인계 문서](HANDOFF_2026-11-10.md)를 먼저 읽으세요. 현재 분석·번역·빌드·테스트·xemu 실행은 중단 상태이며 이 문서는 재개 승인이 아닙니다.

최신 실제 증거는 work/isolated_en_trial_002/OUTCOME.json 및 OUTCOME.md입니다. 시험002는 17.922초에 종료·정리됐고, 16번째 reader에서 s/T05/g 뒤 EIP 0x1F5592와 선택 레지스터가 그대로여서 STEP_WRONG_PC로 끝났습니다. EN 선택·dictionary 성공·네이티브 자막 표시는 미확인입니다. 001·002와 좁은 재시도 래퍼는 소비 상태이며 자동 재실행할 activation이 없습니다.

ISO017 선택, ISO018 미승인·미선택·미실행, 첫 도입9카드 승인본 보존, 타이틀 영상 보류·상자 원본 유지 결정은 그대로입니다. 기존 저장·설정·원본·빌드·증거는 보호합니다. 아래073은 당시의 미실행 준비 기록으로 보존하며 현재 상태보다 우선하지 않습니다.

---

# 쿵푸 카오스 진행 기록 073

2026-11-10 UTC. **진단 기록을 보강한 새 EN 시험 준비본002의 통합·독립 검토·최종 파일 연결 검증이 완료됐습니다. 상태는 PREPARED_NOT_RUN / NOT_AUTHORIZED입니다.** 새 승인이나 실제 시도 마커는 없으며 추가 xemu 실행도 없습니다. 실제 실패001과 원인 미확정 상태는 [기록072](progress_checkpoint_072.md)에 그대로 보존합니다.

## 달라진 준비와 검증

이미 읽는 선택 레지스터 7개(eip, esp, eax, ebx, ebp, esi, edi)를 의미 검사 전에 보존하고, 기존 길이 제한 안의 control 응답을 stop/vCPU 검사 전에 기록하도록 했습니다. 실제 owner 기록은 detached copy에서 순수 validator 결과와 구분합니다. 기존 순수 결과나001의 혼재된 원문 라벨을 소급 수정하지 않습니다.

명령·메모리 읽기·판정·재시도 범위는 확대하지 않았습니다. 시작 지점 확인부터 EN 관찰까지 같은 소유 연결을 쓰며 전체 launch 기준 90초 협력적 예산과 소유 handle 정리는 유지합니다. OS 지연을 강제로 선점하는 보장은 아닙니다. 이 변경은 STEP_WRONG_PC 원인 해결이나 게임·에뮬레이터 수정이 아니라, 다음 실패에서도 비교 근거가 남도록 하는 기록 개선입니다.

- 진단 후보: work/en_step_diagnostic_001/PACKAGE_FREEZE.json, SHA-256 7af282ff5e28a6e6935f918bb35c4653785e8c47356ef91766da2fa449a74cfe.
- 후보 독립 검토: work/en_step_diagnostic_review_001/REVIEW_RESULT.json, SHA-256 2cbafb441275aca8f572c3a8cdc5d20164083c2d158abf9f17e0212feb9f6f05. PASS_DIAGNOSTIC_ONLY_DELTA이며 원인 확정이나 runtime 허가가 아닙니다.
- 최종002: work/isolated_en_trial_002/PACKAGE_FREEZE.json, SHA-256 b6866a017ac9f8fcc8b73b0277eadf2bb959143920b2f56bffc446e27445332d.
- 통합 독립 검토: work/en_owner_integration_review_002/REVIEW_BINDING.json, SHA-256 a723d6cf075ce73a2025a72750c2daa752880df999eb72db227b5630a451d63d. 상세 설명은 같은 폴더 REPORT.md입니다.
- 최종 파일 검증: work/en_trial_preparation_validation_002.json, SHA-256 f6b1cf2e5d8e17b0b9cffb3041a7e8b7fdec845509a5fe937b4b3ab43740e5f3. validate_preparation만 실행한 PASS이며 실제 activate/run_once는 실행하지 않았습니다.

보고서 기준 패키지 시험 76개와 독립 시험 19개가 통과했고, 고정 파일 28개·참조 pin 117개·새 입력 7개를 확인했습니다. 이 문서 작업은 보고서만 읽었으며 새 입력의 실제 바이트를 읽거나 재해시하지 않았습니다.

## 다음 경계와 보존

다음은 창이 나타날 수 있는 같은 범위의 짧은 1회 재관찰에 사용자 동의를 받은 뒤, 정확한002 고정본과 검토 연결을 사용해 실행하는 것입니다. 소비된001 승인·instance를 재사용하지 않습니다.001 결과와 사용된 저장/config는 변경하거나 읽어 복사하지 않았습니다.

EN 생성·dictionary 완료·장기 수명·frame/drain/release·실제 한글 및 엔딩 자막 표시는 여전히 미확인입니다.001에서 저장하지 않은 잘못된 PC/ESP는 복원되지 않았으며 합성 시험의 값은 실제 관찰이 아닙니다.

원본·사용자 세이브·기존 ISO·설정과 모든 이전 기록을 보존합니다. ISO017 선택, ISO018 미승인·미선택·미실행, 엔딩 문구 잠정, 타이틀 영상 보류·상자 원본 상태는 그대로입니다.

072 이하 기록과 README 역사 부분은 변경하지 않았습니다. 이번 갱신은 문서 전용이며 실제 입력·사용된 저장/config·사용자 자료에 접근하지 않았습니다. 백업과 전후 해시 검증은 work/progress_checkpoint_update_073/UPDATE_VERIFICATION.json에 있습니다.073은 한 번만 생성한 불변 기록입니다.
