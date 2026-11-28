# DONKEY 관찰 대조 001

## 결론

- 원본 그림을 직접 확인하면 문구는 **DONKEY!**다. `hud_donkey`, global_en.txd 원본 ordinal 32, 256×32 BC3/DXT5 전체 문구 그림이다. INF 문자열이나 조합형 글자 토큰이 아니다. 원본 struct 위치 682036, 길이 8284, SHA-256 `3bd530b306b9c2f32bb5cd4e78e5244f50baabbe36c09417c904c9d55f052e6c`.
- **실제 ISO008·009 모두 이 원본 그림이 그대로 들어 있다.** 빌드 보고서만 인용하지 않고 실제 ISO 전체 해시, XDVDFS 루트 디렉터리, global_en.group 내부 TXD와 텍스처를 읽고 대조했다. 디스크 바이트 일치는 실행 중 선택·상주·표시의 증명이 아니다.
- 현재 두 ISO의 XBE에서도 관련 코드·테이블 12개 범위가 원본과 같다. 알려진 생산 경로는 **생명 처리 중 공유 목숨값 unsigned >=1일 때 enum 5를 선택**하는 분기다. 관찰과 양립하지만 목격 화면을 독립적으로 확인한 것은 아니다.
- 정확한 트리거를 ‘마지막 목숨 소진’, ‘게임오버’, ‘콤보 실패’, ‘성적 하락’으로 확정하지 않는다. 번역안을 만들거나 패치하지 않았다.

## 사용자 관찰과 코드 증거의 구분

사용자 원문: “짧게 지나갔는데 1 목숨 다 할 때 donkey 같은 글자가 나왔었어”
출처: Sentinel_b3bd73c4fb308191ba024c2bb112fd69.

단어와 타이밍 모두 짧게 본 불확실한 관찰로 기록한다. 1회 목숨 상실인지 마지막 남은 목숨 소진인지도 추가로 확정하지 않는다. 원본 그림의 존재 및 현재 ISO 내 보존은 확인됐지만 이 관찰의 정확한 실행 장면·캐시·언어 선택·표시 주체를 확인한 것은 아니다.

## 정확한 코드 연결

주소는 XBE VA이며 원시 바이트, file offset, gap-free disassembly는 evidence.json에 있다.

1. 이름 `hud_donkey`는 0x2EFA60, 이름 포인터는 피드백 표 0x2D835C다. 표 0x2D8320의 12바이트 레코드 index 5이며 크기는 256×32다.
2. 생명 처리 전체 함수 0x198500..0x198846: 컨트롤러 virtual +108이 참이면 반환한다. 타깃 인물은 별도 함수 인수다. 0x198563에서 타깃 +158C, 0x19856F에서 타깃 +1534가 가리키는 공유 목숨값을 감소시키지만, 설정에 따른 **차감 생략 경로도 있다**. 해당 함수의 호출을 곧바로 실제 1회 차감과 동일시하지 않는다.
3. 타깃 +158A가 참이면 후속 표시 분기를 건너뛴다. 별도의 LAST LIFE/숫자 목숨 팝업 처리 후, 0x1985F2에서 공유 목숨값을 1과 비교하고 0x1985F5의 JAE가 0x198825로 간다. 이는 정확히 unsigned >=1이다. 일반적인 양수 잔여 목숨이 해당되지만 음수 sentinel의 전체 불변조건은 증명하지 않았다.
4. 0x198825 경로는 컨트롤러 this+18의 지정 인물에서 +C08 피드백 객체를 얻고 enum 5, float 1.0을 넘겨 0x198838에서 0x131170을 호출한다. 공유값 0의 다른 경로는 완료/점수 처리를 따른다. 따라서 알려진 DONKEY 분기는 전멸 전용이 아니다.
5. 0x131170..0x1311F7 선택기는 레코드의 그림·재질과 크기를 연결하고 age=0, duration=인수, active=1, enum=5로 설정한다. 0x131200..0x131344 표시 함수는 경과값과 duration에 따른 fade를 처리한다. 인수 1.0은 ‘짧게’라는 관찰과 양립하나 실제 벽시계 표시 시간을 측정하지 않았다.
6. 지정 인물 setter 0x196180 및 초기 설정/재선택/호출 adapter를 함께 대조했다. 지정 인물과 목숨 처리 타깃이 **언제나 같은 인물인지, 언제나 로컬 플레이어인지**는 미확정이다.

표현은 원문 어휘상 부정적·놀림성 HUD 피드백으로 읽히지만 특정 화자·동시 음성·공격자/피격자 역할은 연결하지 않았다. `taunt_unsuccessful_donkey.wav`라는 별도 자산명이 존재한다는 사실만으로 이 표시와의 실행 연결을 주장하지 않는다. 다른 GOOD KILL / YOU COOL / AMAZING KILL / SO BORING의 생산 조건도 이 관찰로 해결되지 않는다.

## 검증 범위와 재현

- 원본 XBE SHA-256: `ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635`
- ISO008 전체 SHA-256: `91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56`
- ISO009 전체 SHA-256: `d7d2cc44d9f6d719e1ddcdd00f7297d286ed9d9c6cc3030da30f75bbcbc122cd`
- 두 ISO의 현재 XBE SHA-256: `1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce`. 전체 XBE는 원본과 다르지만 이 보고서가 근거로 사용하는 10개 코드 범위와 2개 표는 byte-identical이다.
- 새 evidence.json SHA-256: `30e3b18736305294f97f18fc000ecf08164db0438b2f24c66b6fecedb6c98c17`
- `python work/donkey_runtime_observation_001/verify.py`: 읽기 전용 재검증. 최초 생성 외에는 파일을 쓰지 않는다.
- `source_hud_donkey.png`: 기존 원본 디코드 이미지의 바이트 동일 사본. 실제로 눈으로 확인했으며 새로 그리거나 편집하지 않았다.
- 기존 근거: work/remaining_hud_feedback_context_001/evidence.json 및 REPORT.md; work/hud_graphics_consumer_context_addendum_001/REPORT.md; work/hud_graphics_consumer_context_addendum_002/REPORT.md.

런타임 NOT_RUN. UI, 입력, 프로세스 조회, 에뮬레이터, live HDD, EEPROM을 접근하지 않았다. 새 파일은 이 디렉터리 안에만 생성했다. 거부된 작업이나 도구 차단은 없으며 남은 한계는 실행 관찰 및 연결 증거다.
