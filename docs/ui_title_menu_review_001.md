# 타이틀·메인 메뉴 UI 초안 독립 검토 001

상태: **unapproved**. 승인 용어 없음. 런타임·레이아웃 미검증. 번역 초안·원장·원문은 수정하지 않았습니다.

## 검토 기준

원문 global_en_strings.json과 실제 FES 전이를 다시 읽어 21개 항목을 검토했습니다. 초안의 rationale나 스타일 설명을 정답으로 취급하지 않았습니다. 숫자 점수·내용 합의·문제 미발견은 승인이 아닙니다. 대안은 비교 후보이며 채택하지 않았습니다.

## 주요 결과

- 해제 조건의 별 3개/별 5개, 지정 레벨, Ninja Challenge 안의 임의 Movie Set 범위는 보존됩니다. 실제 해제 로직은 별도 미검증입니다.
- 대전 설명의 “모두가 적”은 원문에 근거하지만 하위 메뉴에 팀전도 있어 기능을 좁게 오해할 수 있습니다. 원문 자체의 긴장도 함께 기록하며 오역으로 단정하지 않습니다.
- “스타별로 준비된”은 근거 있는 캐릭터 구분에 추가 설명이 섞였고 Fight→도전으로 전투성이 약해집니다.
- 뒤집힌 격언과 과장된 반복은 고쳐야 할 오류로 자동 분류하지 않습니다. 모드·레벨 이름은 모두 미승인입니다.

## 항목별 검토

### LOCK_GAME_CHAMPIONSHIP

- 원문: Get 3 Stars On Close Encounters Of The Worst Kind To Unlock
- 관찰 초안: ‘최악과의 조우’에서 별 3개를 획득하면 해제
- 판단 종류: review_needed
- 검토: 별 3개·지정 레벨·해제라는 조건은 보존됐다. 최악과의 조우는 후보 제목이며 원문의 Close Encounters of the Third Kind 연상 가능성을 얼마나 살릴지는 별도 판단이다. 원문 표기 자체도 다른 키에서는 Encounter 단수다.
- 불확실성/선택 비용: 동일 레벨 제목 후보를 IDS_SCIFI_DELETED_TITLE/TIT_SCIFI_DELETED_TITLE/LOCK_CHARACTER_SPANKY와 함께 검토. 실제 임계값이나 3개 이상 조건을 문구만으로 추가하지 않음.
- 미승인 비교 대안: ‘최악과의 조우’에서 별 3개 획득 시 해제
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:9

### LOCK_GAME_VARIETY

- 원문: Get 5 Stars On Any Movie Set In Ninja Challenge To Unlock
- 관찰 초안: 닌자 챌린지의 아무 촬영 세트에서 별 5개를 획득하면 해제
- 판단 종류: review_needed
- 검토: 별 5개, Ninja Challenge 한정, Any Movie Set의 범위를 보존한다. 아무 촬영 세트는 구어적으로 자연스럽지만 누적 별 5개가 아니라 한 세트에서 얻는 조건임을 더 명확히 할 여지가 있다.
- 불확실성/선택 비용: 모드와 촬영 세트 용어 미승인. All Ninja Challenge Levels 조건과 혼동 금지. 실제 해제 판정 코드는 미검증.
- 미승인 비교 대안: 닌자 챌린지의 촬영 세트 중 하나에서 별 5개 획득 시 해제
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:11

### IDS_BUTTON_SELECT

- 원문: Select
- 관찰 초안: 선택
- 판단 종류: no_material_issue_observed
- 검토: Select의 메뉴 확정 동작을 선택으로 전달한다. mainmenu.fes의 A positivebuttontext에 대응한다.
- 불확실성/선택 비용: 관찰 범위 내 의미 문제 미발견은 승인이나 다른 모든 사용처 확인을 뜻하지 않는다.
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:2, extracted/jam/front_end_en/battlemode.fes:2, extracted/jam/front_end_en/varietycharacter.fes:2, extracted/jam/front_end_en/trainingcharacter.fes:2, extracted/jam/front_end_en/specialfeatures.fes:2

### IDS_ATTRACT_BUTTON

- 원문: Press START To Begin.
- 관찰 초안: START 버튼을 눌러 시작
- 판단 종류: no_material_issue_observed
- 검토: START 표기와 시작 동작을 보존한다. 원문의 명령문을 짧은 안내형으로 바꾼 정도이며 버튼을 추가한 것은 자연스러운 명시화다.
- 불확실성/선택 비용: 대안은 시작 의미를 생략하므로 현안보다 자동 우월하지 않다. 두 타이틀의 실제 입력과 레이아웃 미검증.
- 미승인 비교 대안: START 버튼을 누르세요
- 직접 FES 근거: extracted/jam/front_end_en/attracttitlemovie.fes:6, extracted/jam/front_end_en/attracttitledemo.fes:6

### IDS_MAIN_MENU_TITLE

- 원문: Kung Fu Chaos
- 관찰 초안: 쿵푸 카오스
- 판단 종류: terminology_pending
- 검토: 게임명을 한국어로 음역한 후보다. 메인 메뉴 제목 문자열과 영상 로고는 서로 다른 자산이다.
- 불확실성/선택 비용: 고유명 승인 없음. 이 문자열 변경을 타이틀 영상 한글화 완료로 표현하지 않음.
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:2

### IDS_MAIN_MENU_BUTTON_BATTLE

- 원문: Battle Game
- 관찰 초안: 대전
- 판단 종류: no_material_issue_observed
- 검토: Battle Game을 대전으로 축약했지만 모드 구분 기능을 유지한다. battlemode.fes는 개인전과 팀전 선택으로 이어진다.
- 불확실성/선택 비용: 게임/모드 생략은 UI 관행상 가능한 압축이며 기능 축소 근거는 없음.
- 미승인 비교 대안: 대전 모드
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:7

### IDS_MAIN_MENU_SUBTITLE_BATTLE

- 원문: All Fight Against All
- 관찰 초안: 모두가 적인 한판 승부!
- 판단 종류: functional_ambiguity
- 검토: 모두가 적이라는 표현은 All Fight Against All에 충실하지만 실제 하위 메뉴에 Team Play도 존재한다. 개인전 전용 모드로 오해할 위험은 초안뿐 아니라 원문에도 있다. 한판은 고정 1라운드 조건으로 사용하지 말 것.
- 불확실성/선택 비용: 대안은 기능 범위를 넓히지만 원문의 against all을 약화한다. 원문 재현과 기능 명료화 중 선택이 필요하며 자동 교정하지 않음.
- 미승인 비교 대안: 모두 함께 한판 승부!
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:7

### IDS_MAIN_MENU_BUTTON_STORY

- 원문: Ninja Challenge
- 관찰 초안: 닌자 챌린지
- 판단 종류: terminology_pending
- 검토: Ninja Challenge를 닌자 챌린지로 옮겨 모드 이름으로 유지한다. 내부 STORY 키를 근거로 스토리 모드로 바꾸지는 않았다.
- 불확실성/선택 비용: 후보 간 어감 선택이며 승인된 용어가 아니다. 잠금 안내와 일치 유지 필요.
- 미승인 비교 대안: 닌자 도전
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:5

### IDS_MAIN_MENU_SUBTITLE_STORY

- 원문: One Will Fight Evil Ninja Clan Of Darkness
- 관찰 초안: 홀로 어둠의 사악한 닌자 일족에 맞서라!
- 판단 종류: review_needed
- 검토: One을 홀로로 해석하고 악한 닌자 집단과 싸우는 의미를 유지한다. 서술형을 명령형으로 바꿨다. Clan Of Darkness가 고유 집단명인지 일반 수식인지 이 근거만으로 확정할 수 없다.
- 불확실성/선택 비용: 대안은 수식 순서만 바꾸며 고유명 승인에는 이르지 않는다. 플레이 인원·진행 방식은 별도 런타임 검증 대상.
- 미승인 비교 대안: 홀로 사악한 어둠의 닌자 일족과 싸워라!
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:5

### IDS_MAIN_MENU_BUTTON_CHAMP

- 원문: Championship
- 관찰 초안: 챔피언십
- 판단 종류: terminology_pending
- 검토: Championship의 모드명 음역이다. START_GAME_CHAMPIONSHIP 및 잠금 키와 대응한다.
- 불확실성/선택 비용: 음역과 풀어쓰기 선택 미승인. 대회 방식은 FES 전이만으로 확정하지 않음.
- 미승인 비교 대안: 선수권 대회
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:9

### IDS_MAIN_MENU_SUBTITLE_CHAMP

- 원문: All Fight Long Long Long Path
- 관찰 초안: 모두가 겨루는 길고 길고 긴 여정!
- 판단 종류: no_material_issue_observed
- 검토: All과 Long 세 번의 반복을 모두가/길고 길고 긴으로 살렸다. Fight를 겨루다로 완화했으나 대전 맥락에 맞는다.
- 불확실성/선택 비용: 여정은 Path의 자연스러운 의역이다. 실제 게임 시간이 길다는 정량 보증으로 해석하지 않음.
- 미승인 비교 대안: 다 함께 싸우는 길고 길고 긴 여정!
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:9

### IDS_MAIN_MENU_BUTTON_VARIETY

- 원문: Miniseries
- 관찰 초안: 미니시리즈
- 판단 종류: terminology_pending
- 검토: Miniseries를 미니시리즈로 유지했다. 내부 VARIETY를 근거로 미니게임 모음으로 치환하지 않았다.
- 불확실성/선택 비용: 영화/방송 용어의 의미 유지 여부는 모드 전체 설명과 함께 최종 선택.
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:11

### IDS_MAIN_MENU_SUBTITLE_VARIETY

- 원문: One Can Fight Each Star Path To Fame
- 관찰 초안: 스타별로 준비된 명성의 길에 홀로 도전하라!
- 판단 종류: review_needed
- 검토: One/Each Star/Path To Fame을 홀로/스타별/명성의 길로 옮겼다. 준비된은 원문에 없는 보충이고 Fight의 전투성이 도전으로 약해졌다. varietycharacter.fes의 개별 캐릭터 선택은 스타별이라는 해석을 뒷받침하지만 모든 코스의 실제 구조는 증명하지 않는다.
- 불확실성/선택 비용: 대안은 준비된 보충을 덜고 Fight를 살리지만 문구 리듬과 뜻의 자연스러움 재검토 필요.
- 미승인 비교 대안: 스타마다 명성을 향해 홀로 싸워라!
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:11

### IDS_MAIN_MENU_BUTTON_TRAIN

- 원문: Rehearsal
- 관찰 초안: 리허설
- 판단 종류: terminology_pending
- 검토: Rehearsal의 공연/촬영 연습 뜻을 리허설로 보존한다. trainingcharacter.fes→traininggame.fes로 이어져 훈련 경로라는 정적 근거가 있다.
- 불확실성/선택 비용: 기능 명료화 대안은 촬영 맥락을 약화한다. 프리스타일과 동일 명칭으로 합치지 않음.
- 미승인 비교 대안: 연습
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:15

### IDS_MAIN_MENU_SUBTITLE_TRAIN

- 원문: Fight To Learn Some Fighting Skills
- 관찰 초안: 싸우면서 배우는 싸움의 기술!
- 판단 종류: no_material_issue_observed
- 검토: 싸워서 전투 기술을 익힌다는 목적을 보존한다. Some을 생략했지만 수량 제한이나 전 기술 보장을 추가하지 않았다.
- 불확실성/선택 비용: 명령형 여부는 UI 문체 선택이며 이번 검토에서 통일 규칙을 채택하지 않음.
- 미승인 비교 대안: 싸우며 전투 기술을 익혀라!
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:15

### IDS_MAIN_MENU_BUTTON_SPECIAL

- 원문: Special Features
- 관찰 초안: 특별 수록
- 판단 종류: terminology_pending
- 검토: Special Features의 부가 콘텐츠 의미를 특별 수록으로 옮겼다. 하위 FES에는 예고편·영상·인물소개·크레딧 등이 있어 기능 맥락과 부합한다.
- 불확실성/선택 비용: 대안은 영상에 치우칠 수 있으므로 자동 권장하지 않음.
- 미승인 비교 대안: 특별 영상과 부록
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:17

### IDS_MAIN_MENU_SUBTITLE_SPECIAL

- 원문: Extra Super Bonus Additional Extras
- 관찰 초안: 덤에 덤을 더한 초특급 보너스!
- 판단 종류: humor_review
- 검토: Extra/Super/Bonus/Additional/Extras의 과잉 중복을 덤에 덤/초특급/보너스로 재구성했다. 광고식 과장과 반복은 남지만 원문의 어색한 중복 문법 자체는 더 매끈해졌다.
- 불확실성/선택 비용: 자연스러운 한국어와 원문의 엉성한 광고 말투 중 어느 정도를 보존할지 사용자 스타일 검토 필요.
- 미승인 비교 대안: 추가 특별 보너스에 또 추가 보너스!
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:17

### IDS_MAIN_MENU_BUTTON_OPTIONS

- 원문: Game Options
- 관찰 초안: 게임 설정
- 판단 종류: no_material_issue_observed
- 검토: Game Options의 설정 기능을 게임 설정으로 전달한다. 실제 nextscreen은 gameoptions.fes다.
- 불확실성/선택 비용: 메뉴 옵션 전부의 기능을 검증했다는 뜻은 아님.
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:19

### IDS_MAIN_MENU_SUBTITLE_OPTIONS

- 원문: Fight The Way You Like It
- 관찰 초안: 내 취향대로 싸워라!
- 판단 종류: no_material_issue_observed
- 검토: 원하는 방식으로 싸운다는 원문의 기능 안내와 전투 어휘를 유지한다. 내는 일반적인 플레이어 관점 전환이다.
- 불확실성/선택 비용: 대안은 1인칭 전환을 없앤다. 내용 차이가 큰 수정은 아님.
- 미승인 비교 대안: 원하는 방식으로 싸워라!
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:19

### IDS_MAIN_MENU_BUTTON_FREE

- 원문: Freestyle
- 관찰 초안: 프리스타일
- 판단 종류: terminology_pending
- 검토: Freestyle을 프리스타일로 유지한다. trainingcharacterfree.fes 전이와 별도 원문 IDS_WIN_COMBAT_WOOD_TRAIN의 연습/콤보 발견 안내가 자유 훈련 해석을 뒷받침한다.
- 불확실성/선택 비용: 프리스타일을 개인전 Free for All과 혼동하지 않도록 모드 용어 검토 필요. 자유 연습 채택은 미승인.
- 미승인 비교 대안: 자유 연습
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:13

### IDS_MAIN_MENU_SUBTITLE_FREE

- 원문: Perfect Makes Practice
- 관찰 초안: 완벽이 연습을 만든다!
- 판단 종류: humor_review
- 검토: Perfect Makes Practice의 일반 격언 역전을 완벽이 연습을 만든다로 그대로 보존했다. 낯설고 비논리적인 한국어가 되는 것은 사실이나, 원문에도 같은 역전이 있어 오역이라고 단정할 수 없다.
- 불확실성/선택 비용: 대안은 격언 패러디의 대응을 약화하고 새 조건 의미를 더한다. 연습이 완벽을 만든다로 자동 정상화하면 원문 역전을 삭제하므로 금지. 의도적 농담/오타 판정은 미확정.
- 미승인 비교 대안: 완벽해야 연습도 한다!
- 직접 FES 근거: extracted/jam/front_end_en/mainmenu.fes:13

## 증거와 한계

원문 SHA-256: 96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149
초안 SHA-256: 7cc4181ae2601cc9f3ca75fa7e7426a83168f13566f73871026333ac7e192b5f

기계 판독 보고서: work/analysis/ui_title_menu_review_001.json. 실제 FES 경로·행·원문과 파일 해시를 포함합니다. FES width/height 및 원문 글자 수를 번역 길이 제한으로 사용하지 않았습니다. 이 검토는 표기·의미 검토이며 전체 모드 실행·숫자 판정 코드·글리프 공급·화면 잘림을 증명하지 않습니다.
