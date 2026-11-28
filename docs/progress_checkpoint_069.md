# 쿵푸 카오스 진행 기록 069

2026-11-10 UTC. **실제 게임 진입점의 제한된 코드 identity와 breakpoint 제거를 관찰했습니다 (ENTRY_IDENTITY_REMOVAL_OBSERVED).** 승인된 실행은 종료·정리됐고 추가 실행은 없습니다. EN 자원 추적이나 한글·엔딩 자막 표시 결과는 아닙니다.

## 승인과 실행 준비

사용자 메시지 ID는 Sentinel_cb39f1077ac48191b52ff709a8e1914e입니다. work/isolated_entry_trial_003/CURRENT_AUTHORIZATION.json의 정확한 문답:

Assistant: 다음 시험 준비가 끝났어요. 이번에는 게임 시작 지점까지 진행하며 코드를 확인하는 시험이라 최대 90초 동안 xemu 창이 뜰 수 있습니다. 별도 저장 환경을 사용하고 시험이 끝나면 종료합니다. 지금 진행해도 될까요?
User: 진행해

전체 실행 수명 90초 예산을 맞추기 위해 entry_identity_probe_003은 절대 launch deadline을 전달하도록 보완됐습니다. 준비 당시의 NOT_RUN 표기는 불변 이력이며 이후 실제 결과가 아래에 연결됩니다.

- work/entry_identity_probe_003/PACKAGE_FREEZE.json: 734d7fb8a639c8a5fb94294f501587fecdf5fe73af70dd4ff9aa15aefaa19bb4.
- work/isolated_entry_trial_003/PACKAGE_FREEZE.json: 8d58164d592b493c457b634ca11ee0061b427daa5c3a3c8747333d23bd6a1392.
- work/entry_preparation_review_003/REVIEW_BINDING.json: a148c0e3a9031de4003b9aa9df07b656c10de2dfafb405f9525f33dbdf3b06d9.

## 실제 관찰 결과와 범위

- 명시적인 `-accel tcg -S`로 시작했습니다. 한 번의 plain `c` 뒤 자연 T05를 실제 제한 parser가 수락했고, `g` 응답에서 EIP 0x001D8CB0을 확인했습니다. 원문 stop packet은 저장하지 않았으므로 원문을 보존·직접 검토했다고 주장하지 않습니다.
- 7개 코드 읽기, 합계 96바이트가 manifest와 일치했습니다. 소유 breakpoint의 `z1` 해제 ACK 뒤 entry 24바이트를 다시 읽어 이전 sample과 같음을 확인했습니다. 총 메모리 읽기는 120바이트이고 `g` 344바이트 응답은 별도입니다.
- 이는 선택한 코드 fingerprint의 실제 일치이지 전체 XBE/ISO의 런타임 증명이나 guest-thread identity가 아닙니다. 순수 validator의 detached capture 표기 observed_unattested/runtime_provenance_attested=false와 외부 controller의 actual runtime provenance를 구분합니다. 해당 표기는 합성 실행을 뜻하지도, 전체 이미지 증명을 제공하지도 않습니다.
- 전체 launch-to-cleanup은 16.906초로 90초 이내였습니다. 원래 소유 PID 1184의 의도적 종료·대기·handle 닫기를 확인했습니다. exit_code=1은 기록된 의도적 종료이며 자연 충돌 증거가 아닙니다. 자동 재시도는 없었습니다.

근거: work/isolated_entry_trial_003/OUTCOME.md, OUTCOME.json 및 runtime_4a5ed6d222a04067a8a4ee64f7961ed6.json. 두 JSON의 SHA-256은 모두 9db5ecbb8bdabdfe9fc5f4c9894b5031183b7808bbe06fd47ef5ebaea31a3250입니다. launch_id는 4a5ed6d222a04067a8a4ee64f7961ed6입니다.

## 현재 파일 작업과 남은 단계

기존 EN reader/dictionary/frame/drain 계획의 정확한 필드, 안전한 읽기 순서·범위와 순수 decoder를 준비하는 후속 파일 작업을 시작했습니다. 실제 xemu를 다시 실행하지 않습니다. 이 근거를 바탕으로 제한된 폰트 자원 관찰을 준비할 단계이며 아직 runtime-ready라고 주장하지 않습니다.

EN trace, 폰트 적재·소유권, 추가 게임 진행, 한글 표시·엔딩 자막·전체 플레이 검증은 아직 없습니다. ISO017 선택, ISO018 미승인·미선택·미실행과 잠정 엔딩 문구는 그대로입니다. 새 문구나 ISO 변경은 없습니다.

사용한 work/isolated_entry_trial_001/instance의 저장/config는 CONSUMED.json으로 사용됨을 기록하고 보존합니다. 새 시험에 그대로 재사용하지 않습니다. 사용자 원본·현재·과거 HDD/EEPROM/save/설정에는 접근하지 않았으며 후속 해시도 하지 않았습니다. 타이틀 보류·상자 원본과 기존 보호 조건을 유지합니다.

068과 모든 과거 이력 및 README 역사 부분은 보존했습니다. 이번 문서 담당은 보고만 읽고 썼으며 사용자 자료·ISO·저장/config를 열거나 재해시하지 않았습니다. 백업·전후 검증은 work/progress_checkpoint_update_069/UPDATE_VERIFICATION.json에 있습니다.069는 새로 한 번만 생성한 불변 기록입니다.
