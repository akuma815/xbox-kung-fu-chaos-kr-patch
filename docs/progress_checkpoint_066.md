# 쿵푸 카오스 진행 기록 066

2026-11-10 UTC. **승인된 단일 격리 시험을 마쳤으나 연결 전 소유권 검사에서 중단됐습니다. TCP 연결·RSP 전송은0회이며 게임 부팅·한글·자막 검증 결과가 아닙니다. 자동 재시도나 두 번째 실행은 없었습니다.**

## 승인과 실행 전 보완

사용자 승인 메시지: Sentinel_770206abf7088191a95d2b773b0bf4fc. work/isolated_xemu_launch_002/ACTIVATION.json의 정확한 문답은 다음과 같습니다.

Assistant: 다음 단계는 별도의 빈 저장 환경으로 xemu를 잠깐 실행해 진단 연결이 되는지 확인하는 시험이에요. 기존 세이브와 설정은 사용하지 않지만, 창이 나타나거나 화면 작업을 잠시 방해할 수 있습니다. 지금 진행해도 될까요?
User: 그래

범위는 짧은 소유 격리 실행1회·제한된 loopback discovery·해당 인스턴스 정리이며 재시도는 포함하지 않습니다. 기존 ‘실행 전’ 기록은 당시 상태로 보존합니다.

실행 전 freshness 검사 순서 결함을 발견해 ending_rsp_discovery_adapter_002에서 WindowsOwnedBroker._authority만 수정했습니다.59개 시험과 별도 독립7개 시험을 통과했습니다. freeze SHA-256:4dafa9fb24b9a1901a2347ab3798606c2675ed502eba129afbd3f911c7346ac3. controller002는 경로/핀만 변경했고 최종 ACTIVATION_REVIEW.json의 PASS_ACTIVATION_BINDING을 확인했습니다. 해당 보고 SHA-256:da06569a09ebeb94630113ed46a38bc58983d15de86c152e1b5f5a0f2237e1db.

## 실제로 확인한 결과와 한계

- xemu를1회 실행했습니다. 전용 config/base path와 OpenGL 초기화가 로그에 확인됐습니다.
- 최초 실패는 broker.claim 단계의 ‘Exclusive exact loopback listener ownership not established’입니다.127.0.0.1:43217의 정확한 독점 listener 소유권을 확립하지 못해 open_owned/connect 전에 중단됐습니다.
- TCP 연결, qSupported, target.xml/annex 요청, guest memory/register 접근과 UI 입력은 수행하지 않았습니다. 현재 근거로 listener 부재·준비 지연·불일치·충돌 중 어느 원인인지 구별할 수 없습니다.
- PID5348의 원래 retained handle로 소유 프로세스 종료를 관찰했고 handle_closed=true, exit_code=1입니다. 의도된 종료에서도1이 나올 수 있으므로 충돌 증거로 해석하지 않습니다. 명시적 fatal 로그는 없지만 부팅 성공이나 실패 원인은 미확정입니다.
- 다른 사용자 인스턴스·저장·설정에 접근하지 않았고 재접속·재실행하지 않았습니다.

근거: work/isolated_xemu_launch_002/OUTCOME.json 및 runtime_0e7fe0b50fae437bbd4df31e32a2f030.json. launch_id는0e7fe0b50fae437bbd4df31e32a2f030입니다.

## 시험 후 보존과 다음 작업

실제 사용한 work/isolated_xemu_launch_001/instance의 쓰기용 HDD/EEPROM/config는 **한 번 사용한 시험 상태로 보존하며 새 시험에 그대로 재사용하지 않습니다.** 사전 해시는 실행 전 근거일 뿐 실행 후 불변 주장이나 재사용 승인이 아닙니다. 불변 dashboard-free 저장 기준본과 이번 쓰기용 사본은 구분합니다.

다음 작업은 사용자 화면 조작 없이 listener 준비 시점과 소유권 검사 원인을 정적으로 분석하는 것입니다. 새로운 xemu 실행은 아직 예정하거나 시작하지 않았습니다. 이후 실행이 필요해도 이번 단일 시험의 자동 연장으로 취급하지 않습니다.

017 선택,018의 기존 정적 PASS·미승인 문구·미선택·미실행 상태와 엔딩 잠정 문구는 그대로입니다. 첫 영상 확정문·타이틀 영상 보류·상자 원본 유지·원본과 사용자 저장 보호를 지킵니다. 한글 표시·자막·음성 자연 타이밍과 전체 플레이 검수는 미완료입니다.

## 기록 보존

065와 후속 기록을 포함한 모든 이전 checkpoint 및 README 역사 부분을 보존했습니다. 이번 문서 갱신은 보고만 읽고 썼으며 사용자 자료·ISO·HDD·EEPROM·설정을 재해시하거나 열지 않았습니다. 백업·전후 해시 검증은 work/progress_checkpoint_update_066/UPDATE_VERIFICATION.json에 있습니다.066은 한 번만 생성한 불변 기록입니다.
