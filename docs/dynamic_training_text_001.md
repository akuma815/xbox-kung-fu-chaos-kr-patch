# 훈련 동적 문자열 정적 조사 001

## 결론

두 템플릿은 단순 검색 흔적이 아니라 실제 push→formatter→키 lookup 콜사이트까지 연결된다. 그러나 WOOD1 15개와 WOOD2 27개의 모든 원문이 정상 플레이에서 실행된다고 확정할 수 없다. runtime은 미검증이다.

- WOOD1: template VA 0x2D928C, format call 0x1D27BD, receiver call 0x1D27D6. 모드 필드 값 1.
- WOOD2: template VA 0x2D9274, format call 0x1D27FC, receiver call 0x1D2816. 모드 필드 값 10.
- 둘 다 인덱스는 객체 +0x430, 상한은 객체 +0x42C다. 인덱스 초기값 0과 증가 코드가 존재한다.
- formatter 0x208428은 destination/format/varargs를 받아 0x20B08B로 넘기고 종단하는 sprintf-compatible wrapper다. 심볼 이름이 복구됐다는 뜻은 아니다.
- receiver 0x16FFE0에서 hash/key lookup 0x136A20을 호출하고 후속 표시용 키를 저장한다.

## 실제 상한의 입력

상한은 코드에 박힌 15/27이 아니라 CWoodenManSpawnEntity의 KeyedFloat PosX 배열 첫 dword다. source entity +0x30 → count → runtime object +0x42C, 레코드 배열은 +0x434에 24바이트 간격으로 구성된다.

원본 ISO를 SHA-256으로 확인한 뒤, 26개 .level의 .txt 멤버만 읽기 전용으로 스캔했다. mystic.level/mys_entity.txt의 ent_woodenspawn 및 ent_woodenspawn1은 모두 PosX/PosY/PosZ/Probability/AttackIndex 각각 15행이다. 다른 레벨의 같은 엔티티 이름에는 17/72 등 다른 count가 있어 이름만으로 레벨을 선택하면 안 된다.

0x5D3F0 부근에서는 모드 1이 ent_woodenspawn1을 비활성화하고 ent_woodenspawn을 선택한다. 모드 10은 반대로 선택한다. 하지만 이 모드가 실제로 어떤 레벨 파일을 로드하는지와 데이터 교체 경로는 이번 조사에서 끝까지 확인하지 않았다.

## 조건부 인덱스 도메인

검사한 생성·증가 경로를 따르고 mystic의 해당 엔티티 데이터가 교체 없이 사용된다는 조건에서는 i=0..14가 상한 내 인덱스다. 따라서 WOOD1_SUB0..14 및 WOOD2_SUB0..14는 조건부 범위에 대응한다. WOOD2_SUB15..26은 이 조건부 범위 밖이다. 이것을 전체 게임에서 미사용이라는 판정으로 바꾸면 안 된다.

또한 game-mode vcall 결과 10, actor state 0x98, timing 조건을 만족해야 formatter에 도달한다. 각각의 i가 정상 플레이에서 실제 발생하는지 증명하지 않았다.

## 입력 식별
- XBE: `ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635`
- source JSON: `96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149`
- strings.inf: `7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441`
- ISO(이번 조사 재검증): `3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2`

## 후속 검증

1. 모드 1/10 → 실제 레벨 선택과 이름별 엔티티 선택을 완전히 연결한다.
2. 엔티티 배열 override 및 객체 필드의 다른 writer/alias를 확인한다.
3. 필요 시 허용된 비간섭 실행 검증에서 도달 인덱스와 표시 키를 기록한다.
4. WOOD2 15..26은 근거 없는 삭제·제외 대신 미확정으로 유지한다.

JSON에 42개 원문 ID/실제 원문/행 해시, 각 후보의 조건부 범위, 26개 컨테이너 스캔 분모, 엔티티 배열, VA·기계어·디스어셈블을 기록했다. 원본·기존 입력·번역·빌드·기존 스크립트는 수정하지 않았고 화면·입력·에뮬레이터는 사용하지 않았다.
