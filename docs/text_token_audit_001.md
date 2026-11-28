# 텍스트 포맷·제어 토큰 후보 감사 001

## 결과와 범위

UI·창·에뮬레이터를 조작하지 않고 파일 읽기와 XBE 정적 분석만 수행했다. 원문·번역 원장·빌드·기존 스크립트는 수정하지 않았다. 이 문서는 번역이나 확정 토큰 정책이 아니다. runtime은 미검증이다.

기존 global_en_strings.json의 1,115개 레코드를 strings.inf 실제 바이트와 대조했다. 추가로 영어 front_end INF 10개의 스타일 후보와 FES textfile 참조를 살폈다. 전체 게임 토큰 분모를 확정한 것은 아니다.

## 입력 식별
- JSON SHA-256: `96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149`
- strings.inf SHA-256: `7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441`
- XBE SHA-256: `ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635`
- ISO 기준 SHA-256: `3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2` (이 감사에서는 ISO를 다시 해시하지 않음).

## 계수

- 백슬래시: 220개 원문, 832회. 실제 저장 단위는 단일 U+005C 다음 문자이며 JSON 표시의 이중 이스케이프를 저장 문자 수로 세지 않았다.
- 선두 `<0.7>`, `<0.8>`, `<0.9>`: 58개 원문, 58회. 모두 문자열 시작이다.
- `%`: 7개 원문, 7회. printf 변환형 후보 0개. 대괄호·중괄호 및 실제 C0 제어문자는 주 문자열 값에서 각각 0개.
- 0회 결과는 이 선언된 문자열 집합과 검사식에 한정한다. 다른 리소스나 동적 포맷이 없다는 뜻이 아니다.

## 후보별 근거와 실제 원문

### newline_candidate: `\n`
- 692회 / 192개 원문.
- 정적 관찰: Inspected renderer recognizes U+005C U+006E when object flag +0x3A is zero; layout consumer finalizes maximum line width, resets current width, adds next-line height and consumes two UTF-16 code units.
- 미확인: Actual screen layout, all call paths, blank-line effects and permission to move line breaks are unverified. This is not a finalized movable-layout policy.
- 예시 ID: `global_en:IDS_TITANIC_DELETED_TITLE`
```text
Big Trouble on\nLittle Iceberg
```
- 예시 ID: `global_en:IDS_DINOSAUR_CLOSING_TITLE`
```text
Climbing Fish,\nFalling Turtle
```

### action_a: `\a`
- 36회 / 19개 원문.
- 정적 관찰: Predicate recognizes the two UTF-16 code units when flag +0x3A is zero. Mapper returns action index 2. Source prose suggests ATTACK. Render record selection calls a configuration-dependent mapping.
- 미확인: Do not replace with a fixed physical controller button: mapping varies by configuration. Exact icon appearance, all scopes and runtime behavior unverified.
- 예시 ID: `global_en:IDS_INSTRUCT_LEVEL_TITANIC_DS`
```text
Bump slippery co-stars off the edge of the iceberg!\nBump with skill or you might slip off the iceberg too!\nPress ATTACK \a to bump with extra power!
```
- 예시 ID: `global_en:IDS_INSTRUCT_NC_TITANIC_DS`
```text
Bump slippery Ninjas off the edge of the iceberg!\nBump with skill or you might slip off the iceberg too!\nPress ATTACK \a to bump with extra power!\n\nYou must score 3 Stars or more to pass this level!\n\nHINT: You can also use \a to dodge\nenemies and stay on the iceberg!
```

### action_f: `\f`
- 19회 / 16개 원문.
- 정적 관찰: Predicate recognizes the two UTF-16 code units when flag +0x3A is zero. Mapper returns action index 1. Source prose suggests FAST ATTACK. Render record selection calls a configuration-dependent mapping.
- 미확인: Do not replace with a fixed physical controller button: mapping varies by configuration. Exact icon appearance, all scopes and runtime behavior unverified.
- 예시 ID: `global_en:IDS_INSTRUCT_NC_SURVIVAL2`
```text
Kill as many Ninjas as you can before\nthe clock runs out!\n\nScore at least 3 Stars to pass!\n\nHINT: Remember to use BLOCK \b\nand COUNTER \f on the harder enemies!
```
- 예시 ID: `global_en:IDS_INSTRUCT_COMBAT_COUNT_TRAIN`
```text
Red angry effects around an enemy means he is\nlaunching an UNBLOCKABLE attack!\nCounter-attack him quickly before he hits you!\n"Counter" with ATTACK \a or FAST ATTACK \f!\n\nHINT: Don't forget to hold \b to block until you see\nthe enemy flash red!
```

### action_h: `\h`
- 5회 / 5개 원문.
- 정적 관찰: Predicate recognizes the two UTF-16 code units when flag +0x3A is zero. Mapper returns action index 0. Source prose suggests HEAVY ATTACK. Render record selection calls a configuration-dependent mapping.
- 미확인: Do not replace with a fixed physical controller button: mapping varies by configuration. Exact icon appearance, all scopes and runtime behavior unverified.
- 예시 ID: `global_en:IDS_INSTRUCT_COMBAT_FAST`
```text
Enemy will do simple attack combo against you!\nHold BLOCK\b and Counter him\nDURING the attack by pressing FAST ATTACK \f!\n\nHINT: Follow a Counter with ATTACK \a, TRIP \g or\nHEAVY ATTACK \h for maximum damage!
```
- 예시 ID: `global_en:IDS_WIN_COMBAT_WOOD_TRAIN_ADV`
```text
You start a combo with:\n\a,\a or \f or \a,\f\n\nYou can usually tag on attacks such as\nATTACK \a, FAST \f, TRIP \g,\nHEAVY \h or SPIN \s
```

### action_r: `\r`
- 4회 / 4개 원문.
- 정적 관찰: Predicate recognizes the two UTF-16 code units when flag +0x3A is zero. Mapper returns action index 3. Source prose suggests RUNNING ATTACK. Render record selection calls a configuration-dependent mapping.
- 미확인: Do not replace with a fixed physical controller button: mapping varies by configuration. Exact icon appearance, all scopes and runtime behavior unverified.
- 예시 ID: `global_en:IDS_INSTRUCT_COMBAT_RUN_SPEC`
```text
Run briefly, and then press RUNNING ATTACK \r!\nTry to knock down as many enemies as possible!\nYou can aim this attack while you are doing it!\n\nHINT: Run into crowds of enemies who\nare fighting for the best use of this attack!
```
- 예시 ID: `global_en:IDS_FAIL_COMBAT_RUN_SPEC`
```text
Run briefly, and then press RUNNING ATTACK \r!\nTry to knock down as many enemies as possible!\nYou can aim this attack while you are doing it!
```

### action_s: `\s`
- 10회 / 9개 원문.
- 정적 관찰: Predicate recognizes the two UTF-16 code units when flag +0x3A is zero. Mapper returns action index 4. Source prose suggests SPIN/WIDE ATTACK. Render record selection calls a configuration-dependent mapping.
- 미확인: Do not replace with a fixed physical controller button: mapping varies by configuration. Exact icon appearance, all scopes and runtime behavior unverified.
- 예시 ID: `global_en:IDS_INSTRUCT_NC_KUNGFU_DS`
```text
Leap over the rotating pole!\nPunch the pole to change its direction!\n\nPress \j to jump!\nPress \s to knock the pole back!\n\nHINT: When surrounded by enemies in main levels\nuse SPIN ATTACK \s to make some space!
```
- 예시 ID: `global_en:IDS_INSTRUCT_COMBAT_WIDE`
```text
When lots of characters surround you\nmake some space with SPIN ATTACK \s!\nWait for enemy to surround you and make it so!\n\nHINT: This is best used to get yourself out of\na tight corner. However, the attack is weak!
```

### action_j: `\j`
- 7회 / 7개 원문.
- 정적 관찰: Predicate recognizes the two UTF-16 code units when flag +0x3A is zero. Mapper returns action index 5. Source prose suggests JUMP. Render record selection calls a configuration-dependent mapping.
- 미확인: Do not replace with a fixed physical controller button: mapping varies by configuration. Exact icon appearance, all scopes and runtime behavior unverified.
- 예시 ID: `global_en:IDS_INSTRUCT_LEVEL_DINO_CS`
```text
Stop the giant climbing fish from eating you!\nThrow a turtle and hit the fish on the head!\n\nPress \g to pick up a turtle!\nPress \g again to throw the turtle!\nPress \j to jump over attacking turtles!\n\nHit the fish with the turtle 7 times for 3 Stars!\nHit the fish with the turtle 14 times for 5 Stars!
```
- 예시 ID: `global_en:IDS_INSTRUCT_LEVEL_KUNGFU_CS`
```text
Stuntmen are falling out the window! Save them!\nLarge objects are falling out the window! Avoid them!\n\nBounce 40 stuntmen for 3 Stars!\nBounce 65 stuntmen for 5 Stars!\n\nPress \j to jump quickly from side to side!
```

### action_t: `\t`
- 6회 / 6개 원문.
- 정적 관찰: Predicate recognizes the two UTF-16 code units when flag +0x3A is zero. Mapper returns action index 6. Source prose suggests TAUNT. Render record selection calls a configuration-dependent mapping.
- 미확인: Do not replace with a fixed physical controller button: mapping varies by configuration. Exact icon appearance, all scopes and runtime behavior unverified.
- 예시 ID: `global_en:IDS_INSTRUCT_NC_ADVENTURE_MF`
```text
Follow the magic lantern through the haunted tomb!\nKeep away from the deadly fog!\nAvoid protruding spikes and invincible vampires!\n\nTO PASS THIS LEVEL:\nScore at least 3 Stars and defeat Master Sho-Yu!\n\nHINT: Taunt \t and use Super Attacks \x\nagainst bosses for extra damage!
```
- 예시 ID: `global_en:IDS_INSTRUCT_NC_FOREST_MF`
```text
The princess has been kidnapped by the Flying Ninjas!\nRescue her from the treetop Ninja Fortress!\nFight on collapsing platforms! Avoid Flying Ninjas!\n\nTO PASS THIS LEVEL:\nScore at least 3 Stars and defeat Ninja Fu Hiya!\n\nHINT: Get double points by defeating\nenemies with Super Attacks \x, so \nremember to TAUNT\t to power up!
```

### action_g: `\g`
- 28회 / 16개 원문.
- 정적 관찰: Predicate recognizes the two UTF-16 code units when flag +0x3A is zero. Mapper returns action index 7. Source prose suggests PICK UP/THROW/TRIP depending on source context. Render record selection calls a configuration-dependent mapping.
- 미확인: Do not replace with a fixed physical controller button: mapping varies by configuration. Exact icon appearance, all scopes and runtime behavior unverified.
- 예시 ID: `global_en:IDS_INSTRUCT_LEVEL_TITANIC_CS`
```text
Save the drowning actors!\nToss them life rings!\nAvoid the mischievous seal!\n\nPress \g to toss life rings to drowning actors!\n\nSave 35 drowning actors for 3 Stars!\nSave 50 drowning actors for 5 Stars!
```
- 예시 ID: `global_en:IDS_INSTRUCT_LEVEL_DINO_CS`
```text
Stop the giant climbing fish from eating you!\nThrow a turtle and hit the fish on the head!\n\nPress \g to pick up a turtle!\nPress \g again to throw the turtle!\nPress \j to jump over attacking turtles!\n\nHit the fish with the turtle 7 times for 3 Stars!\nHit the fish with the turtle 14 times for 5 Stars!
```

### action_b: `\b`
- 19회 / 16개 원문.
- 정적 관찰: Predicate recognizes the two UTF-16 code units when flag +0x3A is zero. Mapper returns action index 8. Source prose suggests BLOCK. Render record selection calls a configuration-dependent mapping.
- 미확인: Do not replace with a fixed physical controller button: mapping varies by configuration. Exact icon appearance, all scopes and runtime behavior unverified.
- 예시 ID: `global_en:IDS_INSTRUCT_NC_SURVIVAL1`
```text
Performance is rated from 1 to 5 Stars!\nKill lots of Ninjas to get a better star rating!!\n\nScore at least 3 Stars to pass!!!\n\nHINT: Your basic moves are:\n\b - BLOCK\n\a - ATTACK\n\j - JUMP\n\g - TRIP/PICK UP/THROW
```
- 예시 ID: `global_en:IDS_INSTRUCT_NC_SURVIVAL2`
```text
Kill as many Ninjas as you can before\nthe clock runs out!\n\nScore at least 3 Stars to pass!\n\nHINT: Remember to use BLOCK \b\nand COUNTER \f on the harder enemies!
```

### action_x: `\x`
- 6회 / 6개 원문.
- 정적 관찰: Predicate recognizes the two UTF-16 code units when flag +0x3A is zero. Mapper returns action index 9. Source prose suggests SUPER/SPECIAL ATTACK. Render record selection calls a configuration-dependent mapping.
- 미확인: Do not replace with a fixed physical controller button: mapping varies by configuration. Exact icon appearance, all scopes and runtime behavior unverified.
- 예시 ID: `global_en:IDS_INSTRUCT_NC_ADVENTURE_MF`
```text
Follow the magic lantern through the haunted tomb!\nKeep away from the deadly fog!\nAvoid protruding spikes and invincible vampires!\n\nTO PASS THIS LEVEL:\nScore at least 3 Stars and defeat Master Sho-Yu!\n\nHINT: Taunt \t and use Super Attacks \x\nagainst bosses for extra damage!
```
- 예시 ID: `global_en:IDS_INSTRUCT_NC_FOREST_MF`
```text
The princess has been kidnapped by the Flying Ninjas!\nRescue her from the treetop Ninja Fortress!\nFight on collapsing platforms! Avoid Flying Ninjas!\n\nTO PASS THIS LEVEL:\nScore at least 3 Stars and defeat Ninja Fu Hiya!\n\nHINT: Get double points by defeating\nenemies with Super Attacks \x, so \nremember to TAUNT\t to power up!
```

### leading_scale_7: `<0.7>`
- 7회 / 7개 원문.
- 정적 관찰: Function 0x136E50 checks leading <, dot at code-unit 2, > at code-unit 4; reads code-unit 3 minus 0x30, multiplies object +0x5C by digit*0.1 for 0<digit<10, then advances text pointer by five UTF-16 units. Caller invokes this before glyph creation.
- 미확인: Not a general angle-tag parser: it does not validate the first digit at code-unit 1, nor support arbitrary-length numeric text here. Behavior only established at string start with flag +0x3A zero. No edit policy or runtime validation.
- 예시 ID: `global_en:IDS_PLAYER_CPU_SHORT`
```text
<0.7>CPU
```
- 예시 ID: `global_en:IDS_STORY_RES_BUTTON_QUIT`
```text
<0.7>Quit to Main Menu
```

### leading_scale_8: `<0.8>`
- 20회 / 20개 원문.
- 정적 관찰: Function 0x136E50 checks leading <, dot at code-unit 2, > at code-unit 4; reads code-unit 3 minus 0x30, multiplies object +0x5C by digit*0.1 for 0<digit<10, then advances text pointer by five UTF-16 units. Caller invokes this before glyph creation.
- 미확인: Not a general angle-tag parser: it does not validate the first digit at code-unit 1, nor support arbitrary-length numeric text here. Behavior only established at string start with flag +0x3A zero. No edit policy or runtime validation.
- 예시 ID: `global_en:FILM_EFFECT_UNLOCK`
```text
<0.8>Kung Fu Film Effect
```
- 예시 ID: `global_en:PLAYER_DIFFICULTY_EASY`
```text
<0.8>Easy
```

### leading_scale_9: `<0.9>`
- 31회 / 31개 원문.
- 정적 관찰: Function 0x136E50 checks leading <, dot at code-unit 2, > at code-unit 4; reads code-unit 3 minus 0x30, multiplies object +0x5C by digit*0.1 for 0<digit<10, then advances text pointer by five UTF-16 units. Caller invokes this before glyph creation.
- 미확인: Not a general angle-tag parser: it does not validate the first digit at code-unit 1, nor support arbitrary-length numeric text here. Behavior only established at string start with flag +0x3A zero. No edit policy or runtime validation.
- 예시 ID: `global_en:IDS_SCIFI_CLOSING_TITLE`
```text
<0.9>Invasion\nof the\nBrain Snatcher
```
- 예시 ID: `global_en:IDS_SCIFI_DELETED_TITLE`
```text
<0.9>Close Encounter\nof the\nWorst Kind
```

### percent_literal_candidate: `%`
- 7회 / 7개 원문.
- 정적 관찰: Seven percent signs exist, all terminal or standalone. No printf-like conversion was found by the declared lexical scan.
- 미확인: No formatter call-site proof for every affected ID; terminal percent alone must not be labelled printf substitution.
- 예시 ID: `global_en:STAT_STUNTMEN_ACCURACY`
```text
Stuntmen %
```
- 예시 ID: `global_en:STAT_NINJA_KNOCK_ACCURACY`
```text
Ninja Bash %
```

## 별도 scrolly INF 스타일 문법 후보
- 영어 front_end INF 10개에서 닫힌 중괄호 후보 432회. 이는 global_en strings.inf 집합과 별도이다.
- 대표 원문: `{hl f2 s1.6 r0.0 g0.0 b0.0 T0}`, `{t0}`, `{hc f2 s1.3 r1.0   g1.0   b1.0   T0}`.
- `specialcredits.fes`는 `SCROLLY textfile="credits.inf"`, `specialcasttextxui.fes`는 `textfile="specialcasttextxui.inf"`를 선언한다.
- VA 0x138600은 `{`부터 `}`까지 UTF-16 단위로 스캔하고 `}` 다음 포인터를 반환한다. f는 1개 문자 인자, h는 c/l/r, s/r/g/b/T/t는 각각 다른 분기로 처리된다.
- s는 float 필드, r/g/b는 숫자×255 필드로 전달된다. T는 현 스타일을 전역 슬롯에 복사하고 t는 슬롯을 현재 스타일로 복사한다. 이 복사 방향은 0x1360F0의 실제 load/store로 확인했다.
- 정렬·색·폰트라는 화면 의미는 필드와 원문 맥락을 바탕으로 한 해석이며 실제 화면 검증은 없다. 범위·중첩·잘못된 입력 처리·모든 명령은 확정하지 않았다.
- JSON에는 각 후보의 실제 원문 행, 파일명, byte offset, UTF-16 바이트와 각 파일 해시가 있다.

## 소비자 근거 요약

- 0x1366A0의 strings.inf 로더는 BOM 다음의 UTF-16 데이터와 CRLF를 다루며 첫 여는 따옴표 뒤를 값 시작으로 저장한다. 0x13687F..0x1368FF에서 줄 끝 직전 닫는 따옴표 위치를 종단시킨다. 검사한 범위에는 C-style escape 변환이 없다.
- 0x136BE2에서 선두 배율 처리 0x136E50을 글리프 생성 전에 호출한다. `<0.x>`의 5단위 길이와 숫자 범위를 임의 확대하면 안 된다.
- 0x1374E0: a/f/h/r/s/j/t/g/b/x 인식. 0x137540: 각각 2/1/0/3/4/5/6/7/8/9 매핑. 0xAF630: 설정을 참조해 후속 테이블을 선택하므로 특정 물리 버튼으로 고정 치환할 근거가 없다.
- 0x1373A0 이후: `\n` 소비 시 폭/높이 상태를 갱신한다. 원문의 두 코드 단위와 실제 LF(U+000A)는 동일하게 가정하지 않았다.
- object +0x3A가 0이 아니면 prefix/escape 해석을 우회하는 분기가 존재한다. 모든 원문 ID의 실제 소비 경로는 아직 연결되지 않았다.
- JSON xbe_evidence에 VA, file offset, 원본 기계어 및 디스어셈블을 기록했다.

## 보존 및 다음 단계

후보 검출은 번역 적격성·배포 적격성을 부여하지 않는다. 이 감사는 preserve/movable-layout/forbidden 등의 제품 빌드 정책을 확정하지 않았다. 불확실한 후보가 있는 원문을 번역 입력으로 승격하기 전에 소비 경로와 경계·인자·위치를 확인해야 한다. 특히 줄바꿈 위치 이동, 액션 토큰의 버튼명 치환, 스타일 태그 정규화를 하지 않는다.

1. 대표 화면별 ID→호출 경로와 +0x3A 플래그를 확인한다.
2. 컨트롤러 구성별 액션→아이콘 매핑을 확인한다.
3. 방해하지 않는 실행 검증이 따로 허용될 때 배율·빈 줄·정렬을 확인한다.
4. scrolly의 T 선언/t 사용을 짝지어 추적하고 배열·숫자 범위를 확정한다.

기계 판독 보고서: `work/analysis/text_token_audit_001.json`.
