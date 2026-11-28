# 쿵푸 카오스 진행 기록 070

2026-11-10 UTC. **EN 폰트 자원 관찰기의 파일 전용 구현과 독립 검토를 완료했습니다. 실제 실행 연결 통합은 준비·검토 중이며 추가 xemu 실행은 없습니다.** 실제 entry 성공은 기록069의 범위 그대로입니다.

## 새로 완료한 근거와 구현

초기 en_resource_trace_manifest_001의 합성 26건과 레지스터 전용 제한을 바탕으로, guest_read_domain_source_001의 REPORT.md, ACTIVE_ITEM_ADDENDUM.md, active_item_evidence.json에서 읽기 근거를 보완했습니다. 정확한 caller stack 24+4바이트, 현재 active job과 즉시 생성된 wrapper/raster/native의 source-proven 짧은 생존 구간을 사용합니다. 이는 실제 page map이나 장기 수명·표시 증거가 아닙니다. 별도 레지스터 전용 시험이나 일반화된 포인터 탐색으로 대체하지 않습니다.

work/en_resource_probe_001의 최종 freeze SHA-256은 29713828ac98ba39246fa8882db037c5f23fab98726e88839671554523713489입니다. 제작자 22개와 독립 40개 시험이 같은 최종 snapshot에서 통과했습니다. 독립 근거는 work/en_resource_probe_review_001/REPORT.md, REVIEW_RESULT.json, REVIEW_FREEZE.json입니다. 판정은 PASS_FILE_ONLY_SCOPED_PROTOCOL이며 runtime_ready=false, runtime_performed=false입니다.

목표 범위는 **EN group/descriptor/name → 새 wrapper/raster/primary native metadata → 같은 dictionary 호출의 성공**입니다. source에 연결된 정확한 guard와 읽기 순서로 후보를 좁히며 raw texel이나 native backing pointer는 읽지 않습니다. 최종 raster extension 오프셋은 +0x11의 format=15, +0x14의 mip count=1입니다. native format/size 등의 값은 raw metadata로 남기며 검증되지 않은 의미를 붙이지 않습니다.

관찰기에는 reader hit 64개, stop/step event 130개, 이벤트당 guest 512바이트와 합계 16,384바이트 등 유한 한도가 있습니다. 제어 결과가 불확실하면 재전송·추측 복구하지 않습니다. 이 합성 검증은 실제 폰트 적재·소유권을 관찰한 결과가 아닙니다.

## 현재 통합 준비와 실행 경계

work/isolated_en_trial_001에서 새 빈 시험 HDD, synthetic EEPROM, ISO017 등 필요한 입력 사본을 준비했다는 보고를 받았습니다. 같은 연결에서 entry 확인·trap 해제를 마친 뒤 EN 관찰로 넘기는 owner integration과 기본 비실행 activation을 구현·검토 중입니다. 기존 entry 도구는 연결을 닫으므로 두 도구를 연달아 호출하는 것만으로 통합이 성립하지 않습니다. 현재 runtime_integrated 또는 ready라고 주장하지 않습니다.

새 실행 승인은 없으며 이전 one-shot 승인을 재사용하지 않습니다. 공통 절대 launch deadline 90초를 유지하고 모든 결과에서 원래 소유 handle을 정리하는 검토가 남았습니다. 실제 통합 완료는 별도 후속 요청과 근거를 받아 기록합니다. 현재 파일 작업은 계속되며 실제 xemu를 다시 실행하지 않습니다.

guest-thread identity, 장기 보존, frame/drain/release, GPU 완료, 한글·자막 표시와 전체 플레이 검증은 미확인입니다. ISO017 선택, ISO018 미승인·미선택·미실행, 엔딩 잠정 문구와 기존 보호 조건은 그대로입니다. 새 문구·게임 이미지 변경은 없습니다.

069와 모든 과거 이력·README 역사 부분을 보존했습니다. 이번 문서 담당은 보고·근거 JSON만 읽고 썼으며 새 입력 사본의 실제 바이트나 사용자 자료·ISO·HDD·EEPROM/config를 열거나 재해시하지 않았습니다. 백업과 검증은 work/progress_checkpoint_update_070/UPDATE_VERIFICATION.json에 있습니다.070은 새로 한 번만 생성한 불변 기록입니다.
