# 쿵푸 카오스 진행 기록 065

2026-11-10 UTC. **격리 시험을 위한 로컬 파일 준비 중입니다. 실제 xemu·게임·자막 실행은 아직 없습니다.** 현재 선택은017 그대로이며018 배너의 문구/배치는 미승인,018은 미선택·미실행입니다. 엔딩 번역 후보도 잠정 상태입니다.

## 이번에 완료한 것

- **진단 클라이언트002/003 동결:** 오류 뒤 세션 무효화와32비트 레지스터 계약 등을 보완했고 각각36개/48개 오프라인 시험을 통과했습니다.003은 소스와 실행 파일에 연결된 정확한 XML annex만 허용합니다. 이는 실제 응답을 관찰한 결과가 아닙니다.
- **xemu 정적 계약 확인:** 디버거 접속 자체가 VM을 정지시킵니다. `?`는 breakpoint를 제거하고 합성T05를 반환하며 `D`는 재개할 수 있어003과 discovery adapter에서 보내지 않습니다. 연결을 닫았다고 실행 상태가 복원된 것으로 간주하지 않습니다.
- **discovery adapter001 동결:** 오프라인51개 시험 중28개를 독립 작성했고 모두 통과했습니다. 기존46개 입력과003은 보존됐습니다. 실제 Windows API/socket 구현은 있으나 미실행입니다. 유효한 사용자 범위를 소유한 전용 실행 객체에 연결하는 내부 ticket의60/120초는 ticket 신선도 검사이지 사용자 승인 만료 시간이 아닙니다. freeze SHA-256:95874cfb7ef9770d3d5269b092c7702fa0caff4b8880829161624207313be368.
- **새 폐기용 저장 기준본 정적 검증 완료:** 첨부 HDD는 실제 확보해 독립 검사했고 사용자 저장은 없었습니다. 새 파생본에서는 유일한 C의 xboxdash.xbe 항목과 소유 데이터·slack까지 제거해 C가 비었습니다. X/Y/Z는 비어 있고 E에는 빈 TDATA/UDATA만 있습니다. 원본 보존·비대상 동일·역복원·별도 파일 ID·backing/별칭 없음이 독립 PASS입니다. 최종 통합 검증의33개 pin,독립 검사2개와 EEPROM 검증도 통과했다는 완료 보고를 받았습니다. 첨부의 공식 배포본 동일성은 미확정이며 실제 부팅·locking도 미검증입니다.

저장 기준본은 work/dashboard_free_hdd_candidate_001 아래의 다음 두 파일입니다. **불변 기준본을 직접 실행에 쓰지 않고 새 일반 파일로 복제해 사용해야 합니다.**

- xbox_hdd_no_dashboard.qcow2:4,521,984바이트, SHA-256 032f72e600775f4e85f77624f72e268c6bd409766b373fe1811421ba15f0032d.
- test_eeprom_r1_disposable.bin:256바이트, SHA-256 05afc9b0f2c1b3fa98eb0e9921bf8ca6fe7bce46be6733ef2ec352143fd94f62. 기존 사용자 EEPROM이 아닌 새 합성R1 자료입니다.

정확한 근거는 work/xemu_rsp_static_contract_001, ending_diagnostic_client_002, ending_diagnostic_client_003, ending_rsp_discovery_adapter_001의 동결 명세와 work/disposable_eeprom_offline_001/REPORT.md, work/dashboard_free_hdd_candidate_001/FINAL_REPORT.md 및 STORAGE_GATE.json입니다. 앞선 클라우드 진단 묶음의 사용 불가 기록과 이번에 실제 확보한 HDD 첨부는 서로 다른 대상입니다.

## 지금 준비 중인 것과 다음 판별 단계

work/isolated_xemu_launch_001에서 전용 실행 폴더·설정·기본 비실행 controller를 준비 중입니다. 담당 완료 전 보고에 따르면 pinned source에서 exe 옆 xemu.toml의 portable mode, 전용 CWD의 xemu.log, cache_shaders=false, volume_limit=0, auto_bind=false, background_input_capture=false, 빈 입력 ports와 net.enable=false의 근거를 확인했고 exe/BIOS/MCPX/ISO017 사본 해시 검증까지 마쳤습니다. **전체 실행 준비 완료나 실제 동작 검증으로 표시하지 않습니다.** 최종 결과는 별도 후속 기록으로 연결합니다.

다음은 격리된 쓰기 경로와 실행·종료 소유권의 최종 확인, 사용자 화면 사용 조율, 허용 범위에 맞춘 최소 부팅/저장 관찰입니다. C dashboard가 없으므로 disc boot 실패나 service 오류는 중지 조건이며 기존 dashboard·사용자 HDD로 되돌아갈 근거가 아닙니다. 실제 프로토콜 응답, guest thread identity, 렌더러·한글 표시·음성 자연 타이밍은 후속 별도 증거가 필요합니다. 파일 형식·mock 시험 성공을 게임이나 자막 성공으로 대체하지 않습니다.

타이틀 영상 보류·상자 원본 유지·첫 영상 확정문을 유지합니다. 원본과 사용자 저장·설정을 보호하며 전체 한글화·플레이 검수·배포는 미완료입니다.018의 기존 독립 정적 PASS와 남은 재생 경계는 기록063/064를 따릅니다.

## 기록 보존

064와 이전 기록, README 역사 부분을 보존했습니다. 이번 문서 담당은 작은 보고·명세만 읽었으며 사용자 저장·ISO·설정·HDD/EEPROM 데이터를 열거나 해시하지 않았습니다. 갱신 전 백업과 해시 검증은 work/progress_checkpoint_update_065/UPDATE_VERIFICATION.json에 있습니다.065는 새로 한 번만 생성한 불변 기록입니다.
