# Character panel independent review 001

21개 문구(공통 표제 3개, 9명분 무술/필살기 18개)를 완전한 인물 단위로 검토했다. 확인된 새 의미 오류나 구조 위반은 없었다. 모든 문구·말장난·어조는 사람의 승인을 기다리며, 이 결과는 빌드/배포/화면 표시 승인이 아니다.

## 검증 결과

- 원문 1115개 전체 독립 파싱 및 메모리 재구성·재파싱. 선택 21개 외 1094개 원문 행 바이트 불변.
- 18개 `<0.9>` 접두와 `CAPTAIIN` 키 보존. 새 INF/게임 자산/ISO는 만들지 않았다.
- EN/FR/DE 패널 63개와 이름 27개 원시 행, 약력 27개 원시 자산, 문맥 입력 93개 확인.
- 실제 ORNATE 스타일 9개와 XBE 증거 27개 바이트 조각 확인. 독립 역어셈블리나 실행 검증을 했다는 뜻은 아니다.
- 고정 패키지의 초안/문맥/README 3개를 메모리에서 재생성하여 바이트 일치를 확인.
- 한국어 매뉴얼의 포스터와 필살기 설명을 직접 보았지만, 영화 포스터 제목을 개별 기술 번역으로 채택하지 않았다.

## 정확한 검토 대상

- work/character_panel_package_001/serialize_package.py
  - SHA-256: ca14a99d4dcc384eff7c3ed182fa5ee8073952cd02fb8d07ca1e3cc7d7c4f025
- work/character_panel_package_001/test_package.py
  - SHA-256: d3173896d0e24c956cb49bc99f6a908f96378961d9409bb8e9ce0e81243ff854
- work/character_panel_package_001/frozen_code.json
  - SHA-256: 3cdae2251b6ff1fcc382028afc9eaffb014dde4f2d3330768d9d2de30797c922
- work/character_panel_package_001/draft.json
  - SHA-256: 34890b1d0200920b4cf82435cc10c73aa4abb11572bf3dc41a77b8128dbfa6b4
- work/character_panel_package_001/context.json
  - SHA-256: 494a88659ed3eef73376d652f4778b8ed0c624b3a1ceb3c9883404a7becd7595
- work/character_panel_package_001/README.md
  - SHA-256: 48909c136f40fc48b2cbedf43967ef6d2cb0d34024e43eb557b8b5e47559477c

- 작성본 SHA-256: f0d2182e43371d890d5dc112812e64b2823d76ede89d09015699660a4b8c4751
- 원문 문맥 SHA-256: e05f7da03405ed82e2023e747ad56323af640925a31b11ab41fb183866b53b40
- 메모리 재구성 SHA-256: b70e2d9aa7cd2b982c77eb64af22d9777749438aedb4e2dab94fa424a405e04c

## 21개 개별 검토

### global_en:IDS_SC_TITLE_NAME

- EN: Name
- KR 초안: 이름
- 검토: Name/Nom/Name와 기존 전체 인명 표시 역할에 맞는다. 이름 자체나 식별자를 바꾸지 않는다.
- 미승인 판단: 표제의 최종 표기와 화면 어조는 사람 검토 대상이다.

### global_en:IDS_SC_TITLE_STYLE

- EN: Martial Art Style
- KR 초안: 무술 스타일
- 검토: Martial Art Style의 무술과 스타일 의미를 모두 남긴다. 실재 유파로 단정하지 않는다.
- 미승인 판단: 무술 스타일이라는 혼용 어휘의 간결성·어조를 사람이 선택해야 한다. 원문 길이는 한국어 폭 제한이 아니다.

### global_en:IDS_SC_TITLE_SPECIAL

- EN: Special Move
- KR 초안: 필살기
- 검토: Special Move의 역할과 한국어 매뉴얼 20~21쪽의 일반 필살기 용어에 부합한다.
- 미승인 판단: 매뉴얼은 이 패널 표제의 정확한 현지화나 개별 18개 기술명을 보증하지 않는다. 패널 용례의 최종 용어 승인이 남는다.

### global_en:IDS_SC_LAM_STYLE

- EN: <0.9>Agile Panda
- KR 초안: <0.9>민첩한 판다
- 검토: Agile의 날렵함과 Panda의 동물 이미지를 보존한다. 기존 이름 마스터 쇼-유나 명상·정신 수양 약력과 충돌하지 않는다.
- 미승인 판단: 비유적인 무술명으로서 말맛과 자연스러움은 미승인이다. 실제 판다권 유파 또는 특정 작품의 인용으로 확정할 근거는 없다.

### global_en:IDS_SC_LAM_SPECIAL

- EN: <0.9>Flaming Orbs of Righteousness
- KR 초안: <0.9>불타는 정의의 구슬들
- 검토: 불타는 구체의 복수성과 Righteousness의 도덕적 수식어를 남긴다. FR의 진리, DE의 불만 따라 구체를 지우지 않았다.
- 미승인 판단: 정의라는 어휘와 구슬들의 거창하고 우스운 어감을 사람이 검토한다. 그림 속 구체의 개수·유도·피해량은 번역문이 보증하지 않는다.

### global_en:IDS_SC_NINJA_STYLE

- EN: <0.9>Studied Silence
- KR 초안: <0.9>갈고닦은 침묵
- 검토: Studied를 학생 또는 공부의 뜻이 아니라 의도적으로 갈고닦은 침묵으로 옮겼다. FR étudié와 DE Einstudierte, 거울 앞 기술 연습 약력과 일치한다.
- 미승인 판단: 훈련된 침묵이라는 은유의 최종 표현은 미승인이다. 침묵 효과나 기술 시전 조건을 뜻한다고 볼 증거는 없다.

### global_en:IDS_SC_NINJA_SPECIAL

- EN: <0.9>Invincible Star of Destruction
- KR 초안: <0.9>파괴의 무적 수리검
- 검토: 별은 매뉴얼 5쪽의 수리검 이미지로 뒷받침되는 무기 의미로 옮겼고, EN Invincible 수식어와 Destruction을 모두 남겼다. 플레이어가 무적이 된다고 쓰지 않았다.
- 미승인 판단: 수리검이라는 구체화와 수식어 배열의 자연스러움을 검토해야 한다. 그림은 특정 애니메이션·공격 횟수·무적 상태 검증이 아니다.

### global_en:IDS_SC_CHOP_STYLE

- EN: <0.9>Iron Destiny
- KR 초안: <0.9>강철의 운명
- 검토: Iron Destiny의 강인한 금속 이미지와 운명을 보존한다. 철/강철의 문자적 차이는 이 비유적 명칭에서 확인된 사실 오류로 보지 않는다.
- 미승인 판단: 강철의 수식어 강도와 최종 무술명 어조는 미승인이다. 실재 검술 유파로 바꾸거나 포스터 영화명을 끌어오지 않는다.

### global_en:IDS_SC_CHOP_SPECIAL

- EN: <0.9>Winged Howl of Youth
- KR 초안: <0.9>날개 달린 젊음의 포효
- 검토: 날개, 포효, Youth의 세 성분을 남긴다. 젊음을 추상 개념으로 골랐으며 촙과 스틱스 중 누가 울거나 나는지 명시하지 않았다. 기존 약력의 부자 관계·50세와 2세는 유지한다.
- 미승인 판단: Youth가 젊음인가 어린 인물인가에 따라 농담이 달라질 수 있다. 현재 추상화가 의도된 아들 암시를 약화하는지는 확인되지 않았으므로 확정 오역이 아니라 지시 대상 선택으로 남긴다.

### global_en:IDS_SC_SPANKY_STYLE

- EN: <0.9>Kitten's Cradle of Fortitude
- KR 초안: <0.9>아기 고양이의 불굴의 요람
- 검토: 작은 고양이, 요람, 불굴의 의지라는 세 이미지를 남긴다. DE도 이를 지지한다. FR의 호랑이 용기는 EN과 달라 지배 근거로 쓰지 않았다. 캔디의 요요 약력을 아기 고양이의 실제 존재로 바꾸지 않는다.
- 미승인 판단: 반복되는 의와 추상적인 불굴의 요람은 한국어가 뻣뻣하다. Cat's cradle/실뜨기/요요 연상은 가능한 언어유희이나 확정되지 않았다. 뜻을 고치는 자동 교정과 별개로 사람이 리듬·유머 손실을 결정해야 한다.

### global_en:IDS_SC_SPANKY_SPECIAL

- EN: <0.9>The Pink Tornado
- KR 초안: <0.9>분홍빛 회오리
- 검토: Pink와 회전하는 폭풍 이미지를 남긴다. 회오리는 자연스러운 기술명 후보이며 스케이트·요요 캐릭터를 유지한다.
- 미승인 판단: Tornado보다 회오리의 범위가 넓다는 어휘 차이와 분홍빛의 어조를 검토한다. 실제 회전 동작·토네이도 소환을 검증한 이름은 아니다.

### global_en:IDS_SC_LUCY_STYLE

- EN: <0.9>Busta Chop
- KR 초안: <0.9>버스타 촙
- 검토: EN/FR/DE에 같은 Busta Chop을 음차한다. 버스타 촙 전체가 루시의 무술 스타일이며 별도 배우 촙 & 스틱스를 지칭한다는 주장을 하지 않는다.
- 미승인 판단: Bust a chop 또는 음악계 이름 패러디가 존재할 가능성과 음차로 잃는 유머를 검토해야 한다. Busta Rhymes와의 대응은 미확인이다. 촙이라는 겹치는 음절만으로 인물 혼동을 확정하지 않는다.

### global_en:IDS_SC_LUCY_SPECIAL

- EN: <0.9>The Mowdown Sound
- KR 초안: <0.9>싹쓸이 사운드
- 검토: Mowdown의 쓸어버림과 Sound의 소리·음악 어감을 싹쓸이 사운드로 남긴다. 루시의 산탄총·강경한 액션 인물 약력과 충돌하지 않는다.
- 미승인 판단: Motown Sound의 패러디 가능성은 미확인이다. 음차/의역으로 라임이나 문화적 인용이 약해질 수 있으나 확인된 의미 오류로 단정하지 않는다. 음파 공격이라는 기전을 추가하지 않는다.

### global_en:IDS_SC_MONKEY_STYLE

- EN: <0.9>Mad Monkey Kung Fu
- KR 초안: <0.9>광란의 원숭이 쿵푸
- 검토: Mad, Monkey, Kung Fu의 거친 원숭이 무술 이미지를 보존한다. 기존 공식 매뉴얼 기반 이름 손오공을 원숭이로 대체한 인명 번역이 아니라 스타일 이름이다.
- 미승인 판단: 광란의 강도와 원숭이의 인물 연상을 사람이 검토한다. 손오공 이름만으로 실제 신화의 무공·설정을 새로 도입하지 않는다.

### global_en:IDS_SC_MONKEY_SPECIAL

- EN: <0.9>Thunderbolt of Immortality
- KR 초안: <0.9>불사의 벼락
- 검토: Thunderbolt와 Immortality를 불사의 벼락으로 옮겼다. 약력은 손오공이 벌로 불사신이 되었음을 설명하므로 인물과의 연결은 있으나 기술이 불사 버프를 준다는 주장은 없다.
- 미승인 판단: 불사라는 기술명 수식어와 벼락의 어감을 승인해야 한다. 지속시간·공격 방식·불사 효과는 미검증이다.

### global_en:IDS_SC_CAPTAIN_STYLE

- EN: <0.9>Los Carnes Muertos
- KR 초안: <0.9>로스 카르네스 무에르토스
- 검토: Los Carnes Muertos의 비표준 스페인어를 음차하여 남긴다. 문법적 성 일치를 고치거나 실재 레슬링 유파라고 만들지 않았다. 원톤의 음식·레슬링 약력과 모순되지 않는다.
- 미승인 판단: 죽은 고기/곤죽 위협/음식 농담이 한국어 독자에게 전달되지 않는 손실은 사람 선택 대상이다. 이 음차를 의미가 완전히 전달된 번역이라고 승인할 수 없으며, 원문의 비문이 의도적인지도 미확인이다.

### global_en:IDS_SC_CAPTAIIN_SPECIAL

- EN: <0.9>Shadow of the Shaking Rump
- KR 초안: <0.9>흔들리는 엉덩이의 그림자
- 검토: Shadow, Shaking, Rump의 그림자·흔들림·엉덩이를 모두 남긴다. FR croupe와 DE Hinterteil도 신체 부위를 뒷받침한다. 구조 키 CAPTAIIN의 오타를 보존한다.
- 미승인 판단: 우스꽝스러운 거창함과 흔들리는 엉덩이의 어감을 검토한다. 실제 엉덩방아 공격·그림자 소환·착지 효과는 미검증이다.

### global_en:IDS_SC_XUI_STYLE

- EN: <0.9>Vengeful Charity
- KR 초안: <0.9>복수심 어린 자비
- 검토: Vengeful와 Charity/mercy의 모순을 복수심 어린 자비로 남긴다. FR charité와 DE Barmherzigkeit가 자비 해석을 뒷받침한다. Charity라는 인물을 만들지 않았으며 기존 복수 동기와 맞는다.
- 미승인 판단: 자선보다 자비를 택한 어감과 역설의 강도는 사람이 결정해야 한다. 모순을 순수한 복수로 단순화하지 않는다.

### global_en:IDS_SC_XUI_SPECIAL

- EN: <0.9>Blades of Fanatical Vengeance
- KR 초안: <0.9>광적인 복수의 칼날들
- 검토: 복수, 광적 열의, 복수의 칼날을 유지한다. 매뉴얼에 칼날 부채가 그려져 있고 약력에 복수 동기가 있지만, fanatical 안의 fan 언어유희를 확정하거나 새 한국어 농담을 덧붙이지 않았다.
- 미승인 판단: 부채/열성 팬 말장난이 실제 의도인지, 직역이 유머를 얼마나 잃는지 미결정이다. 약력의 Her fans 모호성과 별도로 판단하며 칼날 개수·투척 효과를 확정하지 않는다.

### global_en:IDS_SC_SHAO_STYLE

- EN: <0.9>Mouth Frothing, Arms Flailing
- KR 초안: <0.9>입에 거품 물고 팔 휘젓기
- 검토: 거품 문 입과 휘젓는 팔이라는 희극적 신체 묘사를 남긴다. 샤오 팅 감독의 과장된 인물상을 유지하며 다른 Ang Wu 인물이나 의학적 진단을 만들지 않는다.
- 미승인 판단: 휘젓기의 동작 강도가 Flailing의 마구 휘두름을 충분히 살리는지, 목록형 말맛이 기술명에 맞는지는 사람 어조 판단이다. FR의 다른 입 묘사로 EN을 대체하지 않는다.

### global_en:IDS_SC_SHAO_SPECIAL

- EN: <0.9>Ego Blast
- KR 초안: <0.9>자뻑 폭발
- 검토: Ego의 자만·자기 중요성을 자뻑으로, Blast의 폭발 이미지를 폭발로 옮긴다. 영혼·초능력 또는 검증된 광역 공격으로 바꾸지 않았다.
- 미승인 판단: 자뻑은 강한 현대 구어이므로 다른 거창한 기술명 및 건조한 제3자 약력과의 어조 균형을 사람이 승인해야 한다. 의미 오류로 자동 정정할 항목은 아니지만 최종 목소리 선택은 남는다.

## 표시·출시 경계

실제 스타일은 ORNATE 34/35/36이며 원문 스케일은 0.55/0.8/0.6, 상세 문구 접두는 0.9배다. 초기 텍스트 사각형 640×480과 고정 배치가 확인된 것과 한국어 안전 폭·가독성이 입증된 것은 다르다. 512픽셀 커서 텍스처를 글자 폭 한도로 쓰지 않는다. 글리프 공급, 겹침·잘림, 선택 상태·전환, 실제 화면 검증이 남는다.

독립 검토 완료만 참이다. 사람 승인, 용어/문구/레이아웃 승인, 빌드 선택, 실행 검증, 배포 적격은 모두 거짓이다. 기술명은 실제 공격 횟수·유도·피해·버프·애니메이션을 보증하지 않는다.

이 검토는 기존 번역·정본·이전 결과물·프로젝트 README/STATUS·게임 자산·ISO를 바꾸지 않았다. UI·에뮬레이터·창·포커스·입력 조작을 하지 않았다.

## 재현

python -B work/analysis/character_panel_review_001.py --check
python -B work/character_panel_package_001/serialize_package.py --check
python -B work/character_panel_package_001/test_package.py

Reproducing reports preserves recorded semantic judgments; it is not an automated new semantic review.
