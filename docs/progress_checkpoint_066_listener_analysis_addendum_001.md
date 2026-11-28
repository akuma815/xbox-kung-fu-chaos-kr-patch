# 기록066 후속: listener 실패 정적 분석 완료

2026-11-10 UTC. **시험1회와 정적 분석을 마쳤으며 다음 실제 시험 여부·화면 사용 조율을 기다립니다. 추가 xemu 실행은 하지 않았습니다.**

work/xemu_listener_failure_analysis_001/REPORT.md에서 다음을 확인했습니다.

- 관찰한 GL marker는 qemu_main/qemu_init 이전의 매우 초기 출력입니다. OpenGL 초기 생성만 보여주며 gdb listener 준비나 게임 부팅의 증거가 아닙니다.1초 검사 시점이 너무 빨랐을 가능성은 있으나 확정하지 못했습니다.
- 실패는 정확한 포트의 exclusive LISTEN-row 조건입니다. 해당 포트의 raw/decoded 행을 기록하지 않아 무리스너·wildcard·다른 소유자·중복 중 어느 경우였는지 구별할 수 없습니다. TCP 연결 거절이나 이전 freshness 결함과는 다릅니다.
- pinned gdbserver_start가 server=on/wait=off를 붙이고 지정 argv 문법을 지원합니다. 다른 포트로 자동 전환하지 않습니다. 누락된 server/wait 옵션을 입증된 원인으로 취급하지 않습니다.
- owner-table decoder의 endian/layout은 정적·합성 검사에서 일관됐지만 실제 API 행 decoding은 미검증입니다. 명시적 fatal 로그가 없다는 이유로 초기화 성공을 보장하지 않습니다.

## 다음 판별 방안, 아직 미실행

새 쓰기용 저장 사본과 검토된 별도 controller로 한정된 시작 구간에서 **정확한 지정 포트 행과 생성 시각**만 관찰하는 방안입니다. 우선 socket/RSP 연결 없이 retained handle의 생존·종료와 target-port의 raw/decoded 행·명시적0건을 기록하면 조기 검사와 소유권 조건 실패를 구분할 수 있습니다. 넓은 포트 탐색·소유권 조건 완화·다른 프로세스 채택은 하지 않습니다.

적용 가능한 기존 승인 범위와 현재 사용자 화면 사용 상황을 상위 조정자가 확인·조율한 뒤 실제 시험 여부를 결정합니다. 이 문서가 일률적인 추가 승인 의무를 만들거나 새로운 실행을 시작하지는 않습니다. 사용된 instance는 보존하고 그대로 재사용하지 않습니다. 원래 소유 handle만 정리하는 조건과 불확실한 결과·종료 의도의 분리 기록을 유지합니다.

066의 단일 시험·TCP/RSP0회·소유 프로세스 정리 결과는 그대로입니다.017 선택,018 미승인·미선택·미실행, 엔딩 잠정 문구와 원본·사용자 저장 보호도 변함없습니다. 부팅·locking·실제 프로토콜·한글 표시·자막·음성 타이밍은 미검증입니다.

066 및 모든 이전 기록은 보존했습니다. 현재 STATUS/README만 이 후속 상태를 가리킵니다. 백업·보고 해시 검증은 work/progress_checkpoint_update_066_listener_addendum_001/UPDATE_VERIFICATION.json에 있습니다. 이번 문서 작업에서는 실행·사용자 자료·저장·ISO·설정 접근을 하지 않았습니다.
