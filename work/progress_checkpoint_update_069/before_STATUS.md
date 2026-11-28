# 쿵푸 카오스 진행 기록 068

2026-11-10 UTC. **게임 진입점 관찰을 위한 파일 준비와 독립 검토를 완료했습니다. 실제 후속 실행은 아직 없습니다.** 기록067의 진단 연결 성공에서 나아가, 실제 게스트 이미지와 제한된 breakpoint 동작을 확인할 준비입니다. EN 자원 추적이나 엔딩 자막 표시 시험은 아닙니다.

## 준비된 관찰과 근거

- identity manifest는 정확한 7개 읽기, 합계 96바이트입니다. 합성 22건을 통과했고 원본 XBE를 거부합니다. 전체 ISO017의 유일성은 이 짧은 fingerprint가 아니라 별도의 실행 입력 해시에 의존합니다. 실제 게임 identity는 아직 미검증입니다. manifest SHA-256: 71a64c1a80eab150cc63dc8b4961d330db04f59a39baca2eb8477cf27698693e.
- pinned TCG의 Z0/Z1은 게스트 코드 패치가 아닌 host breakpoint list 경로이며 중복 삽입에 주의해야 합니다. 소스상 `-S` 시작 정지 → listener 준비 → 소유한 entry trap → `c` 순서를 지원하고, 조사한 정상 UI 초기화 경로는 자동 재개하지 않습니다. 실제 설치 빌드의 동작을 관찰한 결과는 아닙니다.
- entry_identity_probe_002는 concrete broker/controller와 정확한 `-accel tcg -S`를 포함합니다.001의 protocol·authority와 17개 시험 그룹/독립 5사례를 유지하고 좁은 4개 그룹 검토를 통과했습니다. producer freeze: da465a2972e3a5929a520b6c8e585db69ef435a58e1b4104c452e2e2180fd4e1.
- 예정된 최소 관찰은 entry 0x1D8CB0의 자연 정지 → 344바이트 `g` 응답의 EIP 확인 → identity 96바이트 → 소유 breakpoint `z1` 제거 → entry 24바이트 재읽기입니다. 자연 stop 대기는 60초, probe 전체는 90초이며 startup/cleanup에는 별도 유한 예산이 있습니다. 잘못된 정지·identity 불일치·불확실한 제어 결과는 복구 명령이나 범위 확장으로 바꾸지 않습니다.

근거: work/guest_xbe_identity_manifest_001/REPORT.md, work/xemu_breakpoint_contract_001/REPORT.md 및 STARTUP_ADDENDUM.md, work/entry_identity_probe_002/REPORT.md. breakpoint 보고의 수정 전 snapshot은 history/REPORT_before_startup_addendum.md에 보존됐으며 SHA-256은 e61b1e0d7bc234ab118dc88aae2e2319e0b839958c8cb906e44a21f41ac0fa86입니다.

## 새 실행 binding의 검토 결과

work/isolated_entry_trial_002의 freeze는 1ce6594e52ad58aef3506abe401f42cb59dc99c9ad3b3b330e611cc00647d68c입니다. 아직 사용하지 않은 work/isolated_entry_trial_001/instance의 새 입력 사본 7개를 사용하며 ISO를 다시 복제하지 않았습니다. 독립 검토에서 전체 입력 해시·별도 파일 ID·미사용·경로·읽기 전용 속성과 좁은 binding 6개 검사를 통과했습니다.

- config SHA-256: c8c31b7b4e794f058872a1afc2eee83123ba89bb092f71862669b5448121356d.
- asset manifest SHA-256: c97c7a33c0fafaedc5a197597d8deca1a5e02a250946ff5031dd72987d06cc87.
- work/entry_preparation_review_002/REVIEW_BINDING.json SHA-256: 6ccfc843cb1cc91e02dfea763b91a41ecb3712547018e8590dbacd8ff54bfa4a.

유효한 실제 scope가 없으면 attempt marker 생성 전에 차단됩니다. 현재 marker 생성과 실행은 모두 0회입니다. 이 준비 검토는 실행 권한을 부여하지 않으며, 과거 discovery-only 범위를 entry 제어 범위로 자동 확장하지 않습니다.

## 다음 단계와 유지 조건

상위 조정자가 적용 가능한 현재 실행 범위와 사용자 화면 사용 상황을 조율한 뒤 한 번의 실제 entry 관찰 여부를 결정합니다. 새로운 승인이 항상 필요하다는 별도 규칙을 만들지는 않습니다. 현재 추가 실행은 없습니다.

실제 entry stop/EIP, 게스트 이미지·주소 기준, breakpoint 제거, EN 자원 적재·프레임, 한글 렌더링·엔딩 자막·음성 자연 타이밍은 미검증입니다. 새 문구나 ISO 변경은 없으며017 선택,018 미승인·미선택·미실행, 엔딩 잠정 문구를 유지합니다. 원본·사용자 저장·설정 보호, 타이틀 보류와 상자 원본 조건도 그대로입니다.

067과 모든 실패/성공 이력 및 README 역사 부분을 보존했습니다. 이번 문서 작업은 보고만 읽고 썼으며 사용자 자료·ISO·HDD·EEPROM·설정을 열거나 재해시하지 않았습니다. 백업·전후 검증은 work/progress_checkpoint_update_068/UPDATE_VERIFICATION.json에 있습니다.068은 새로 한 번만 생성한 불변 기록입니다.
