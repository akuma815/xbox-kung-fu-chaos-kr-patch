# 미니시리즈 제목·설명 독립 검토 002

- 검토 초안: `workspace/text/translation/miniseries_titles_draft_002.json`
- SHA-256: `9111a779c65b754dbb1ffe4d4d0f81f7d44a3bb5d830bd1b8afcf078b8f4589b`
- 문맥: `workspace/text/reports/miniseries_titles_002/context.json`
- SHA-256: `ba68b691acc3cfba2739411835a08aca2fdf514478155765e600bd71b6ffc06e`
- 이전 검토: `work/analysis/miniseries_titles_review_001.json`
- SHA-256: `2116e74922f7991b513c0f3885ac8179055e5b1c6fb04ec1ce5c9eb05a7673a8`

## 결과

변경 2개를 전체 문맥으로 새로 의미 검토했고, 나머지 52개의 동일 문구·문맥과 이전 판단을 검증했다. 전체 54개의 원문·제어 토큰·계보 연결은 통과했으며 기계적 위반은 0개다.

이전 특정 의미 우려 2개는 현재 문구에서 해소됐다. 남은 별도 사람 판단 후보 6개는 그대로 유지한다. 48개에서 원자료/문맥 불일치를 발견하지 않았다는 뜻이며, 54개 전부 여전히 미승인·빌드 미선택·배포 비적격·실행 미검증이다.

## 두 변경의 독립 의미 판단

### global_en:IDS_VARIETY_CHOP_TITLE_2

- 이전: 형제의 무덤 탐험\n(보통)
- 현재: 형제와 함께 무덤 탐험\n(보통)
- 판단: 형제와 함께라는 동반 관계를 명시해 형제의 매장 장소라는 이전 소유격 오독 가능성을 해소한다. 영어 전체 안내의 half-brother와 you both arrive, 팀 1의 PLAYER_CHOP 동료 및 팀 2의 도굴꾼 둘과 맞는다. 탐험의 추가는 짝 설명 Explore An Abandoned Tomb으로 뒷받침되며 기존 제목 의역·문체의 사람 승인을 대신하지 않는다.
- 상태: addressed_in_current_candidate_not_human_approved
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CHOP_TITLE_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CHOP_TITLE_2

### global_en:IDS_VARIETY_CAPTAIN_DESC_3

- 이전: 유령조차 네 엉덩이를 피할 수 없다
- 현재: 유령조차 네 엉덩이 앞에선 안전하지 않다
- 판단: 안전하지 않다는 원문의 not safe from 범위를 보존하고, 앞에선은 엉덩이 공격의 위협을 비유적으로 나타낸다. 유령에게 슈퍼 공격만 피해를 준다는 전체 안내와 AttackDamageScalar1=0 설정에 맞으며 필중·회피 불가를 새로 주장하지 않는다. 기존 의미 강화 우려는 현재 문구에 적용되지 않는다.
- 상태: addressed_in_current_candidate_not_human_approved
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CAPTAIN_DESC_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CAPTAIN_DESC_3

## 그대로 남는 6개 판단 후보

### global_en:IDS_VARIETY_LAM_TITLE_3

- 분류/영향: wordplay_and_actor / high
- 기존 판단 유지: 실제 인물 지칭은 맞지만 chop의 타격 말장난 가능성과 그 손실을 사람의 선택으로 남겨야 한다. 독일어 하나만으로 원제를 타격 뜻으로 확정할 수 없다.
- 권고: 인물 정체성을 보존한다는 전제 아래 말장난 처리 결정을 받는다.
- 선택 1: 현재 인물명 중심 후보를 유지하고 가능한 타격 말장난 손실을 이 제목 범위에서 명시적으로 수용한다.
- 선택 2: 인물 촙의 지칭을 유지하면서 타격 의미도 살리는 별도 후보 작성을 요청한 뒤 이 쌍 전체를 다시 검토한다.

### global_en:IDS_VARIETY_NINJA_TITLE_3

- 분류/영향: name_scope / medium
- 기존 판단 유지: 원문 Xui를 쉬탄으로 확장했다. 이름002의 단독 짧은 이름 쉬는 미확인 후보이며 쉬탄도 이 제목에서의 범위 선택이 필요하다.
- 권고: 현재 표기를 오류로 자동 교체하지 말고 단독 짧은 이름과 제목 속 이름의 적용 범위를 분리한다.
- 선택 1: 이 제목에서는 매뉴얼의 쉬탄 성분을 쓰는 범위별 선택과 이름002 전체 이름 후보와의 연결을 기록한다.
- 선택 2: 짧은 이름 표기 결정을 먼저 내린 뒤 그 결정이 이 제목에도 적용되는지 개별 검토한다.

### global_en:IDS_VARIETY_SPANKY_DESC_3

- 분류/영향: voice_intensity / low
- 기존 판단 유지: 그딴이라는 경멸 어휘를 명시하는 것은 말투의 강도를 높이는 선택이다. 성인풍 무례한 장면과 맞지만 아직 말투 승인이 없다.
- 권고: 소스 사실 오류로 단정하지 말고 말투 선호로 판단한다.
- 선택 1: 이 장면의 거친 어조로 현재 표현을 범위 한정해 검토한다.
- 선택 2: 덜 경멸적인 표현을 요청해 원문의 분개가 유지되는지 비교한다.

### global_en:IDS_VARIETY_LUCY_DESC_3

- 분류/영향: wordplay / medium
- 기존 판단 유지: 연기 나는 혼령은 smoke spirits에는 맞지만 흡연 경고를 비튼 Smoking의 중의성은 약해진다. 담배를 피우는 유령이라는 새 사건은 근거가 없다.
- 권고: 혼령의 성질을 보존하는 것을 전제로 말장난 표현을 결정한다.
- 선택 1: 현재의 연기 혼령·건강 경고 구조를 유지하며 중의성 일부 손실을 수용할지 결정한다.
- 선택 2: 실제 흡연 행동을 추가하지 않고 경고문 말장난을 더 살리는 후보 작성을 요청한다.

### global_en:IDS_VARIETY_CAPTAIN_TITLE_2

- 분류/영향: wordplay_and_referent / high
- 기존 판단 유지: 토끼와 산탄총은 오해의 두 소재를 보존하지만 Hare/bunnies의 중의성을 그대로 재현하지 않는다. 무장 토끼나 토끼 사냥 총격전으로 오독하지 않게 전체 안내와 함께 판단해야 한다.
- 권고: 적이 여성 둘임을 유지하고 말장난의 보존 수준을 사람에게 결정받는다.
- 선택 1: 현재의 중립적 두 소재 병렬을 유지하고 제목 말장난의 손실을 범위 한정해 수용한다.
- 선택 2: 두 여성에게 오해받는 bunny 발언을 살리는 별도 제목 후보를 요청한다. 산탄총 든 동물은 새로 만들지 않는다.

### global_en:IDS_VARIETY_SHAO_TITLE_1

- 분류/영향: source_title_gameplay_tension / high
- 기존 판단 유지: 영어 제목은 Pole Vault이나 실제 안내는 pole-standing 기록과 경쟁자 떨어뜨리기다. 번역자의 단순 오역이 아니라 원제와 플레이의 의도적일 수 있는 긴장이다.
- 권고: 문자 그대로의 제목 보존과 실제 과제의 선명성 중 어느 쪽을 우선할지 결정한다. 정규 육상 규칙은 추가하지 않는다.
- 선택 1: 장대높이뛰기라는 원제의 스포츠 명칭을 유지하고 실제 안내가 다른 놀이임을 설명한다는 선택을 명시한다.
- 선택 2: 장대 위 버티기·난투에 더 가까운 제목 후보 작성을 요청하되 원제의 운동 경기 농담을 바꾸는 의역임을 기록한다.

## 전체 무결성 재검증

- 입력 46개 해시 일치. 초안001·문맥001·검토001 및 원자료는 그대로다.
- stable ID 54개와 순서·분모 동일. 변경 정확히 2개, 나머지 52개 문구 동일.
- 54개 모두 초안 항목, 문맥 항목, supersession 목록의 이전/current 문구 ID가 일치한다.
- 108개 전체 영어 문맥·108개 보조 언어·41개 추가 영어 원문을 원본 INF 바이트와 대조했다.
- 27개 캐릭터→에피소드→레벨→난이도/스크립트 연결 및 72개 설정·27개 스크립트 범위를 재검증했다.
- 레벨 18개·웨이브 19개·화면 3개와 메뉴 27개·포인터/대상 범위 216개·코드 범위 8개도 원본 해시와 바이트 일치.
- 제목 역슬래시+n 27개 그대로, 실제 CR/LF 없음. SHAO_TITLE_2의 `(어려움 )` 괄호 직전 공백 1개 유지.
- 초기 authored001 해시는 역사적 초안 출처다. 현재002와 다른 두 문구는 해시가 고정된 개별 수정 스크립트로 연결되며, authored001과 현재002가 완전히 같다고 주장하지 않는다.
- 수정 스크립트는 읽기만 했고 실행하지 않았다.

## 54개 항목별 결과와 계보

### miniseries:LAM_1

- 전체 문맥: 술집 싸움의 주정뱅이를 구출하고 소를 피한다. KungFuCSScriptTwo의 흐린 시야와 느린 재생이 취중 상황을 보강한다.

**global_en:IDS_VARIETY_LAM_TITLE_1**

- 원문: Drunken Safety\n(EASY)
- 현재 후보: 취중 구출 작전\n(쉬움)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_LAM_TITLE_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_LAM_TITLE_1
- 원문 행 SHA-256: 1f490d6543b6d5cd47c2ac3161a0fa1d2fb6fde80ad6fb1a1782059733043c4d
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: Safety를 구출 작전으로 구체화한 의역이다. 구출이라는 실제 목표에 맞고 주정뱅이를 적으로 바꾸지 않는다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_LAM_DESC_1**

- 원문: Save Drunken Brawlers In A Haze
- 현재 후보: 몽롱한 시야로 술 취한 싸움꾼들을 구해라
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_LAM_DESC_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_LAM_DESC_1
- 원문 행 SHA-256: 21b9215b2720f5fadd3525f161b94bd2c4a514493a9fb910baa6f5a7545a1211
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 구출 대상과 흐린 시야를 모두 유지한다. 몽롱함을 단순 안개로 축소하지 않았다.
- 원문/토큰/계보: pass

### miniseries:LAM_2

- 전체 문맥: 명상을 방해하는 얼음 닌자를 빙산 밖으로 떨어뜨린다. 닌자 쿼터와 빙벽 파괴·밀치기 설정이다.

**global_en:IDS_VARIETY_LAM_TITLE_2**

- 원문: Icy Ninjas\n(EASY)
- 현재 후보: 얼음 닌자들\n(쉬움)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_LAM_TITLE_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_LAM_TITLE_2
- 원문 행 SHA-256: dd6728b26bdb11a501a25403fe6c816261d38683f59c6d3462e46ad177ea42ef
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 얼음 닌자라는 복수 적 집단을 유지한다. 얼음 자체가 공격 목표라는 오독은 없다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_LAM_DESC_2**

- 원문: Knock Ninjas Off Your Peaceful Berg
- 현재 후보: 평화로운 빙산에서 닌자들을 떨어뜨려라
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_LAM_DESC_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_LAM_DESC_2
- 원문 행 SHA-256: d8c07d71085d243cd95d887b81923fd796b47fb01a68167f081aed7ae7317109
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 빙산과 떨어뜨리기 목표를 보존한다. your의 소유 표현을 생략했지만 설명의 기능과 대상을 바꾸지 않는다.
- 원문/토큰/계보: pass

### miniseries:LAM_3

- 전체 문맥: 성산의 사무라이와 겨룬다. OpponentOne=PLAYER_CHOP, OpponentNumbers=1이며 MysticScriptOne이 사무라이와 플레이어의 강한 KO를 함께 설정한다.

**global_en:IDS_VARIETY_LAM_TITLE_3**

- 원문: Mystic Chop\n(EASY)
- 현재 후보: 신비의 촙\n(쉬움)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_LAM_TITLE_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_LAM_TITLE_3
- 원문 행 SHA-256: 788eb4c3e182c924c0ac23939a6b531b7c311ef7e2f9f8feb142da7541bc20c7
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: needs_human_judgment
- 판단: 촙이라는 실제 상대는 확실하다. 신비의 촙은 그 지칭을 보존하지만 chop의 타격 말장난 가능성을 약화한다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_LAM_DESC_3**

- 원문: Defeat Samurai In Invigorating Atmosphere
- 현재 후보: 힘이 솟는 공기 속에서 사무라이를 쓰러뜨려라
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_LAM_DESC_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_LAM_DESC_3
- 원문 행 SHA-256: db5d3d291fd48aefa390756ed0c1391dbc6cc505a49f427d3afe5865cc8d2365
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 두 사람을 강하게 만드는 공기와 사무라이 격퇴를 유지한다. 사무라이를 복수의 일반 적으로 확장하지 않았다.
- 원문/토큰/계보: pass

### miniseries:NINJA_1

- 전체 문맥: 악몽의 그림자 무리를 물리쳐 깨어난다. shadow 렌더링·강한 타격 설정이 있다. 안내의 90초와 스크립트 95초는 해결되지 않은 원자료 차이다.

**global_en:IDS_VARIETY_NINJA_TITLE_1**

- 원문: Mystic Shadows\n(EASY)
- 현재 후보: 신비의 그림자들\n(쉬움)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_NINJA_TITLE_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_NINJA_TITLE_1
- 원문 행 SHA-256: b28c42b9089531c53bfa2553d0df480fa4ae82e04e89ea35aaf5dd421512da79
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 그림자 무리라는 대상과 신비로운 분위기를 유지한다. 실제 인물 이름으로 대체하지 않았다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_NINJA_DESC_1**

- 원문: Overcome Your Fears And Defeat The Shadows
- 현재 후보: 두려움을 이겨 내고 그림자들을 쓰러뜨려라
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_NINJA_DESC_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_NINJA_DESC_1
- 원문 행 SHA-256: eb8259c3f567395bf25b2b0781be3266f8ab61a527ddfadb0c0bca5fccfb9019
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 두려움 극복과 그림자 격퇴를 함께 유지한다. 타이머 차이를 문구에 임의로 반영하지 않는다.
- 원문/토큰/계보: pass

### miniseries:NINJA_2

- 전체 문맥: 낮은 중력의 달 같은 장소에서 닌자와 보스 루시를 상대한다. 중력 30 및 낮은 속도 설정이 있다.

**global_en:IDS_VARIETY_NINJA_TITLE_2**

- 원문: Lunar Ninjas\n(EASY)
- 현재 후보: 달의 닌자들\n(쉬움)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_NINJA_TITLE_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_NINJA_TITLE_2
- 원문 행 SHA-256: 9666f5cbfe0ba8238865271e465a6d6c7eec95161376512ec4dbf6325ad31976
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: Lunar를 달로 옮겨 장소와 적 집단을 유지한다. 실제 달인지에 관한 안내의 농담은 이 짧은 제목에서 새로 확정할 필요가 없다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_NINJA_DESC_2**

- 원문: Defeat Ninjas On Gravity-Challenged Moon
- 현재 후보: 중력이 약한 달에서 닌자들을 쓰러뜨려라
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_NINJA_DESC_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_NINJA_DESC_2
- 원문 행 SHA-256: 9bfef5eb32f5562cf21f88b06f21595939c859f5a578ec8e60db6b21840356a5
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 낮은 중력을 정확히 유지한다. 무중력이나 강한 중력으로 뒤집지 않았고 보스 생략은 영어 설명 자체의 범위와 같다.
- 원문/토큰/계보: pass

### miniseries:NINJA_3

- 전체 문맥: PLAYER_XUITAN 한 명과 술집에서 오해에 따른 복수 싸움을 한다. 슈퍼 공격만 승점 1을 주며 도발 5회가 필요하다.

**global_en:IDS_VARIETY_NINJA_TITLE_3**

- 원문: Xui Barfight\n(EASY)
- 현재 후보: 쉬탄의 술집 싸움\n(쉬움)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_NINJA_TITLE_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_NINJA_TITLE_3
- 원문 행 SHA-256: afe78e59db0ef90a485d0450c6677449463bef1541a4a86ea17368c8c69a0df3
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: needs_human_judgment
- 판단: 인물과 술집 싸움은 맞지만 Xui를 쉬탄으로 확대한 범위 선택이 현재 짧은 이름 후보 쉬와 다르다. 공식 단독 짧은 이름으로 승인된 상태는 아니다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_NINJA_DESC_3**

- 원문: Don't Let Others Take Out Revenge On You
- 현재 후보: 남의 복수에 당하지 마라
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_NINJA_DESC_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_NINJA_DESC_3
- 원문 행 SHA-256: b4dd7186c8c2fb8c0eba95f8997597eb1dc934b16d653540daf868e6aba3c260
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 복수를 하는 쪽과 당하는 쪽을 뒤집지 않는다. 가족 살해가 확정된 사실이라고 추가하지 않고 슈퍼 공격 규칙도 왜곡하지 않는다.
- 원문/토큰/계보: pass

### miniseries:CHOP_1

- 전체 문맥: 로즈웰 기록 영상에서 외계인 다섯을 잡아 바구니에 던진다. VV_FAST 재생 및 외계인 이동 속도 설정이 있다. OpponentNumbers=0인 촙 슬롯을 별도 적으로 세지 않는다.

**global_en:IDS_VARIETY_CHOP_TITLE_1**

- 원문: Quick Aliens\n(MEDIUM)
- 현재 후보: 재빠른 외계인들\n(보통)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CHOP_TITLE_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CHOP_TITLE_1
- 원문 행 SHA-256: 4bb39a243101df3958e3e5993771a465996ba7702b64a00f28124625e9d30336
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 빠른 외계인이라는 원제 표현과 빠른 재생 문맥이 양립한다. 외계인을 죽이는 임무로 바꾸지 않았다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_CHOP_DESC_1**

- 원문: The Truth About UFOs Is Finally Revealed
- 현재 후보: UFO의 진실이 마침내 드러난다
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CHOP_DESC_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CHOP_DESC_1
- 원문 행 SHA-256: a8cd36ad7ac73cbee02d0b85ea5c8f5863c4baaebc9358be1b515e7f446981ce
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: UFO의 진실 공개라는 설명의 과장과 시제를 유지한다. 잡는 방법은 원문 설명에도 없으므로 추가하지 않아도 된다.
- 원문/토큰/계보: pass

### miniseries:CHOP_2

- 전체 문맥: 이복형제와 함께 버려진 무덤을 탐험한다. PLAYER_CHOP은 팀 1의 동료이고 PLAYER_LAM 두 명은 팀 2의 도굴꾼이다.

**global_en:IDS_VARIETY_CHOP_TITLE_2**

- 원문: Brotherly Tomb\n(MEDIUM)
- 현재 후보: 형제와 함께 무덤 탐험\n(보통)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CHOP_TITLE_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CHOP_TITLE_2
- 원문 행 SHA-256: 240538aab0932d65ac057b9842c7abc4af94670d7ae282956ca44c8f6fcc907f
- 검토 방식: fresh_semantic_review_of_changed_unit_and_complete_pair_context
- 결과: no_source_context_issue_found
- 판단: 형제와 함께라는 동반 관계를 명시해 형제의 매장 장소라는 이전 소유격 오독 가능성을 해소한다. 영어 전체 안내의 half-brother와 you both arrive, 팀 1의 PLAYER_CHOP 동료 및 팀 2의 도굴꾼 둘과 맞는다. 탐험의 추가는 짝 설명 Explore An Abandoned Tomb으로 뒷받침되며 기존 제목 의역·문체의 사람 승인을 대신하지 않는다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_CHOP_DESC_2**

- 원문: Explore An Abandoned Tomb
- 현재 후보: 버려진 무덤을 탐험해라
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CHOP_DESC_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CHOP_DESC_2
- 원문 행 SHA-256: e4d3e6679d9275a9f4753f93baaa665d66e48fe925ed1643ef8e30ae13471756
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 버려진 무덤의 탐험을 정확히 유지한다. 무덤 주인을 형제로 확정하거나 도굴꾼과 형제의 팀을 뒤집지 않는다.
- 원문/토큰/계보: pass

### miniseries:CHOP_3

- 전체 문맥: 두 자매와 목각 인형 격파 대결을 하면서 검에 몰래 독을 바른다. PLAYER_XUITAN 두 명 및 TripKills=true가 이를 보강한다.

**global_en:IDS_VARIETY_CHOP_TITLE_3**

- 원문: Poison Duel\n(MEDIUM)
- 현재 후보: 맹독 결투\n(보통)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CHOP_TITLE_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CHOP_TITLE_3
- 원문 행 SHA-256: 1498949211b8671192405c672bdc859726a935829832af74f2ec27465c1d44da
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 독을 사용한 대결이라는 제목을 유지한다. 실제 대결이 목각 인형 점수 경쟁이라는 세부를 부정하지 않는다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_CHOP_DESC_3**

- 원문: No Rest For The Honorable
- 현재 후보: 명예로운 자에게 휴식은 없다
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CHOP_DESC_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CHOP_DESC_3
- 원문 행 SHA-256: 5287fbde422f7182870fc9d1b0eac4b45d506ab8959421db7c99ce7bf6a7e69d
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 명예로운 자라는 자기 미화와 몰래 독을 쓰는 행동의 아이러니를 유지한다. 부정직하다는 평으로 자동 수정할 대상이 아니다.
- 원문/토큰/계보: pass

### miniseries:SPANKY_1

- 전체 문맥: 사회봉사 처벌로 주정뱅이 85명을 경찰 보트로 보낸다. StarFive=85, VV_FAST이다. 안내 1분 미만과 스크립트 72초는 원자료 차이다.

**global_en:IDS_VARIETY_SPANKY_TITLE_1**

- 원문: Community Brawl\n(HARD)
- 현재 후보: 사회봉사 난투극\n(어려움)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_SPANKY_TITLE_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_SPANKY_TITLE_1
- 원문 행 SHA-256: 54dfe2deabaab5771ba306891d607c200a96e12d7d8967651e37446ad58fa567
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: Community를 사회봉사로 구체화한 제목은 처벌 문맥과 일치한다. 난투극은 원제 Brawl의 분위기를 유지한다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_SPANKY_DESC_1**

- 원문: Pay Your Debt To Society
- 현재 후보: 사회에 진 빚을 갚아라
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_SPANKY_DESC_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_SPANKY_DESC_1
- 원문 행 SHA-256: 12cbe26c4532229721bb1514cf07bff49d54698b66fab360792b00866b55b01b
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 사회의 빚을 갚는 비유를 유지한다. 실제 현금 납부를 요구한다는 문구로 바꾸지 않는다.
- 원문/토큰/계보: pass

### miniseries:SPANKY_2

- 전체 문맥: 캔디 자매가 캡틴 원톤 악당 배역을 함께 상대한다. SPANKY 팀 1과 CAPTAIN 팀 2가 분리된다. 안내 3분과 스크립트 195초는 원자료 차이다.

**global_en:IDS_VARIETY_SPANKY_TITLE_2**

- 원문: Mystic Captain\n(HARD)
- 현재 후보: 신비의 캡틴\n(어려움)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_SPANKY_TITLE_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_SPANKY_TITLE_2
- 원문 행 SHA-256: a1557cc662c9bc12908f99c6aaa0199e2219d9768f82873ded5556b2f5501af8
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 캡틴이라는 실제 상대와 신비로운 수식이 맞다. 캡틴의 전 작품 성격이 악당이라고 일반화하지 않는다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_SPANKY_DESC_2**

- 원문: Rid The World Of Villains
- 현재 후보: 세상에서 악당을 몰아내라
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_SPANKY_DESC_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_SPANKY_DESC_2
- 원문 행 SHA-256: e468b863682b535f25bcdec9ddbaf1aa373ae0311ba74914c49d608dbe881824
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 악당을 몰아내는 목적을 유지한다. 영어의 일반적 복수 악당을 한국어 무표 복수로 처리해도 두 명의 캡틴이 있다는 뜻은 아니다.
- 원문/토큰/계보: pass

### miniseries:SPANKY_3

- 전체 문맥: 유람선에서 캡틴과 촙의 무례에 맞서 20회 도발로 예절을 가르친다. TauntingIncreasesScore=true이고 일반 KO 점수는 0이다.

**global_en:IDS_VARIETY_SPANKY_TITLE_3**

- 원문: Shouting Lesson\n(HARD)
- 현재 후보: 고함으로 한 수 가르치기\n(어려움)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_SPANKY_TITLE_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_SPANKY_TITLE_3
- 원문 행 SHA-256: d7bef4d75fcd6b87ca89265114ac07ab781ee9de13d8d77fb4899f5816ee9fee
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 고함 수업을 받는 일이 아니라 상대에게 예절을 가르친다는 안내를 반영한 제목이다. 고함과 응징을 연결한 의역 선택이다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_SPANKY_DESC_3**

- 원문: No One Talks To You Like That
- 현재 후보: 누구도 너에게 그딴 식으로 말할 순 없다
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_SPANKY_DESC_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_SPANKY_DESC_3
- 원문 행 SHA-256: 0f86a420281a83a700dd79befa800992cc897f62ac59122bc8e49134195753ac
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: needs_human_judgment
- 판단: 그딴은 원문의 분개를 자연스럽게 강화하지만 원문에 없는 경멸 어휘를 명시한다. 틀린 대상이나 규칙 문제는 아니며 말투 강도 결정이다.
- 원문/토큰/계보: pass

### miniseries:LUCY_1

- 전체 문맥: 닌자가 만든 게임에서 Cannon Ninjas를 피하고 닌자 본인을 이긴다. ForestMFScriptTwo의 대포/다리 설정과 웨이브 인덱스 3이 있다.

**global_en:IDS_VARIETY_LUCY_TITLE_1**

- 원문: Forest Cannons\n(MEDIUM)
- 현재 후보: 숲속 대포들\n(보통)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_LUCY_TITLE_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_LUCY_TITLE_1
- 원문 행 SHA-256: 44a87542deb8a2d372c1ae35df2f8af4d56bf192e58844a6ec36fdbbf4086d8e
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 대포는 실제 장애물 쪽 지칭이다. 루시 캐논의 성으로 바꾸지 않은 선택이 목표 문맥에 맞다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_LUCY_DESC_1**

- 원문: Ninja Dodging
- 현재 후보: 닌자 피하기
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_LUCY_DESC_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_LUCY_DESC_1
- 원문 행 SHA-256: 713ec5d2c681c789c5915a3e63eacaa2b4ff62ac2430d5f10a7710010fd61f54
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: Ninja Dodging의 짧은 명사형을 유지한다. 도전한 닌자를 처치하는 상세 목표는 원문 설명에도 없으며 전체 안내가 제공한다.
- 원문/토큰/계보: pass

### miniseries:LUCY_2

- 전체 문맥: 에볼라를 옮기는 원숭이 둘의 입맞춤을 피하고 같은 팀인 캔디를 보호한다. SPANKY 팀 1, CHIKI 둘 팀 2 및 kiss-only 설정이다.

**global_en:IDS_VARIETY_LUCY_TITLE_2**

- 원문: Dojo Monkeys\n(MEDIUM)
- 현재 후보: 도장의 원숭이들\n(보통)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_LUCY_TITLE_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_LUCY_TITLE_2
- 원문 행 SHA-256: c47c2ff80c976de9f37d00aed12787523ca58fbf94db309b40eb06dbb3e8aa55
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 복수 원숭이 생물이라는 서술을 유지한다. CHIKI 템플릿 재사용만 보고 둘 다 개인 이름 손오공으로 치환해서는 안 된다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_LUCY_DESC_2**

- 원문: Kiss Of Death
- 현재 후보: 죽음의 입맞춤
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_LUCY_DESC_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_LUCY_DESC_2
- 원문 행 SHA-256: 400e621e81dacce6a8e92039f55494e2602764b8f6fbe9cc0d320469cd588053
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 즉사하는 입맞춤을 정확히 전달한다. 캔디가 입맞춤 공격을 한다는 뜻으로 바뀌지 않았다.
- 원문/토큰/계보: pass

### miniseries:LUCY_3

- 전체 문맥: 철창 춤 중 마법사가 무적의 연기 혼령 둘을 부른다. XUITAN 둘은 fogmesh·빠른 회복 대상이고 LAM 마법사는 승점 대상이다.

**global_en:IDS_VARIETY_LUCY_TITLE_3**

- 원문: Ghostly Cage\n(MEDIUM)
- 현재 후보: 유령의 철창\n(보통)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_LUCY_TITLE_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_LUCY_TITLE_3
- 원문 행 SHA-256: 701aba2c80f7c5c0addf805a7c81cb1bab3abe92d0dce622219bcea557414bbb
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 철창과 유령의 분위기를 유지한다. cage-dancing 문맥을 실제 감옥 수감 사건으로 추가하지 않았다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_LUCY_DESC_3**

- 원문: Smoking Spirits Are Bad For Your Health
- 현재 후보: 연기 나는 혼령은 건강에 해롭다
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_LUCY_DESC_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_LUCY_DESC_3
- 원문 행 SHA-256: 3299cc666ada23df60a8c789775ee819e3b035702ec4a40d71fc6296de7fc79b
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: needs_human_judgment
- 판단: 연기 혼령을 흡연자로 잘못 확정하지 않는다. 건강 경고 문장 구조는 남지만 Smoking의 흡연/연기 말장난 일부가 약화한다.
- 원문/토큰/계보: pass

### miniseries:CHIKI_1

- 전체 문맥: 인간 고고학자인 척하고 고대 무덤의 금을 훔친다. 적 슬롯 0, 금 수집 클로징 장면이다.

**global_en:IDS_VARIETY_CHIKI_TITLE_1**

- 원문: Ancient Gold\n(EASY)
- 현재 후보: 고대의 황금\n(쉬움)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CHIKI_TITLE_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CHIKI_TITLE_1
- 원문 행 SHA-256: dac08df5f160db65d2a9f39ea3c9d987ce3028b6e26e633784cba2b2c441f1f9
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 고대 무덤의 황금이라는 대상을 유지한다. 새 고유 장소나 보물 이름으로 바꾸지 않았다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_CHIKI_DESC_1**

- 원문: Earn Some Easy Money
- 현재 후보: 손쉽게 돈을 벌어라
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CHIKI_DESC_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CHIKI_DESC_1
- 원문 행 SHA-256: d9cdb9d1b37eee73ba8360928751c6b25aef2a769f459bcd1a00d57963162ba9
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 손쉬운 돈벌이라는 원문의 능청스러움을 유지한다. 실은 절도라는 상세는 안내에 있고 설명만 정직한 노동으로 바꾸지 않는다.
- 원문/토큰/계보: pass

### miniseries:CHIKI_2

- 전체 문맥: 맥주를 요구하는 축구 팬 훌리건 무리와 싸운다. 닌자 쿼터 및 회전 공격 강화 설정이며 정규 축구 경기가 아니다.

**global_en:IDS_VARIETY_CHIKI_TITLE_2**

- 원문: Football Survival\n(EASY)
- 현재 후보: 축구팬들 사이에서 살아남기\n(쉬움)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CHIKI_TITLE_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CHIKI_TITLE_2
- 원문 행 SHA-256: c0dffae1782efef85e17492756214bd92ba06d677d9d05911500e9b8a9abf0f6
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 축구팬을 명시하여 경기 생존이라는 오해를 줄이는 의역이다. 술집 폭력배라는 세부를 짧은 제목에 전부 넣지 않은 것은 누락 오류가 아니다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_CHIKI_DESC_2**

- 원문: Take On The Team
- 현재 후보: 한 팀을 통째로 상대해라
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CHIKI_DESC_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CHIKI_DESC_2
- 원문 행 SHA-256: 4666c24eb873d477adfd4769e1426d2cfb2af1d2af174b8174421501153d6ab3
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 팀 전체와 맞선다는 뜻을 보존한다. 프랑스어 Menez l’équipe의 이끌기 뜻은 영어와 안내를 뒤집는 근거가 될 수 없다.
- 원문/토큰/계보: pass

### miniseries:CHIKI_3

- 전체 문맥: 플레이어 Monkey가 독기 소굴에서 유령 5명과 마법사를 상대한다. EnergyGain1=-150으로 실제 에너지는 감소한다.

**global_en:IDS_VARIETY_CHIKI_TITLE_3**

- 원문: Poison Lair\n(EASY)
- 현재 후보: 맹독의 소굴\n(쉬움)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CHIKI_TITLE_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CHIKI_TITLE_3
- 원문 행 SHA-256: b51ccea791d6e22fa7b72cfb5f14dffa28f4149cdbabf3e52e3f37ce0d9a13fe
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 독기 소굴이라는 장소를 유지한다. 소굴의 주인을 플레이어로 바꾸지 않는다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_CHIKI_DESC_3**

- 원문: Poisonous Air Doesn't Keep Monkey Down
- 현재 후보: 독기조차 손오공을 꺾지 못한다
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CHIKI_DESC_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CHIKI_DESC_3
- 원문 행 SHA-256: 8525a2482f0542972a9a9df52aa396f1ee82c88bb566eac08fe9fc5555223ec1
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 여기서 단수 Monkey는 현재 플레이어이고 이름002의 손오공 후보와 일치한다. 꺾지 못한다는 자부심이지 독 면역이라는 규칙이 아니다.
- 원문/토큰/계보: pass

### miniseries:CAPTAIN_1

- 전체 문맥: 산속 은신처의 캡틴이 공격해 온 두 소녀를 상대한다. PLAYER_SPANKY 두 명이 팀 2이고 OpponentNumbers=2다.

**global_en:IDS_VARIETY_CAPTAIN_TITLE_1**

- 원문: Mystic Candis\n(HARD)
- 현재 후보: 신비의 캔디들\n(어려움)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CAPTAIN_TITLE_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CAPTAIN_TITLE_1
- 원문 행 SHA-256: 3e15dfc8e09c24c6d7b7dfa52d5427fb35869a6b91c6bb3bc12b69ca31fe8c51
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 영문 Candis의 복수와 두 소녀가 맞물린다. 캔디들 유지가 영어 기준으로 타당하며 프랑스어·독일어 단수는 이를 고칠 근거가 아니다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_CAPTAIN_DESC_1**

- 원문: Disturbance Of Your Peace
- 현재 후보: 너의 평온을 깨는 자들
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CAPTAIN_DESC_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CAPTAIN_DESC_1
- 원문 행 SHA-256: 950c8da7b9f4e8bc2b0d261efa956ccc57c477c22553fe59b29410e2d56a0020
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 추상적인 평온의 방해를 방해하는 사람들로 옮긴 의역이다. 주체인 두 소녀와 어긋나지 않으며 관계나 동기를 새로 추가하지 않는다.
- 원문/토큰/계보: pass

### miniseries:CAPTAIN_2

- 전체 문맥: 토끼를 사냥하던 캡틴의 cute bunnies 발언을 여성 둘이 오해하여 산탄총을 쏜다. LUCY 두 명과 ShotgunModeAttackStrings_Lucy가 확인된다.

**global_en:IDS_VARIETY_CAPTAIN_TITLE_2**

- 원문: Shotgun Hare\n(HARD)
- 현재 후보: 토끼와 산탄총\n(어려움)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CAPTAIN_TITLE_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CAPTAIN_TITLE_2
- 원문 행 SHA-256: 121ce3c387e917b05e627ebd05e8f6b5b9f40c8f98503623ad700d63db3579c3
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: needs_human_judgment
- 판단: 토끼와 산탄총은 두 핵심 소재를 남기지만 Hare와 bunny의 중의성을 느슨한 병렬로 바꾼다. 실제 산탄총 든 토끼가 등장한다고 정할 수 없다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_CAPTAIN_DESC_2**

- 원문: A Terrible Misunderstanding ...With Guns
- 현재 후보: 끔찍한 오해... 게다가 총까지
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CAPTAIN_DESC_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CAPTAIN_DESC_2
- 원문 행 SHA-256: 0b75db2576987f3edc93d2a5e9cb3f471fbe0f2e525f1cf79667830c0840311d
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 끔찍한 오해와 총이라는 뒤늦은 덧붙임을 보존한다. 무장한 주체가 토끼라고 추가하지 않는다.
- 원문/토큰/계보: pass

### miniseries:CAPTAIN_3

- 전체 문맥: 마을 유령 5명을 엉덩이 슈퍼 공격으로 깔아뭉개야 한다. 일반 공격 피해는 0이고 유령에게 피해를 주는 공격 종류가 제한된다.

**global_en:IDS_VARIETY_CAPTAIN_TITLE_3**

- 원문: Ghost Town\n(HARD)
- 현재 후보: 유령 마을\n(어려움)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CAPTAIN_TITLE_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CAPTAIN_TITLE_3
- 원문 행 SHA-256: c7ee2a27eb688ea4e677d9a43f418e6bc1b9572e6751f809acfe6ece3f75baa9
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 유령이 출몰하는 마을이라는 제목을 유지한다. 모든 주민이 사라진 폐허라는 의미를 따로 추가하지 않았다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_CAPTAIN_DESC_3**

- 원문: Not Even Ghosts Are Safe From Your Bottom
- 현재 후보: 유령조차 네 엉덩이 앞에선 안전하지 않다
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_CAPTAIN_DESC_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_CAPTAIN_DESC_3
- 원문 행 SHA-256: bd5c3c09975c4e741f64e18ec049797e195393c49d1a775017e8c8aa98305420
- 검토 방식: fresh_semantic_review_of_changed_unit_and_complete_pair_context
- 결과: no_source_context_issue_found
- 판단: 안전하지 않다는 원문의 not safe from 범위를 보존하고, 앞에선은 엉덩이 공격의 위협을 비유적으로 나타낸다. 유령에게 슈퍼 공격만 피해를 준다는 전체 안내와 AttackDamageScalar1=0 설정에 맞으며 필중·회피 불가를 새로 주장하지 않는다. 기존 의미 강화 우려는 현재 문구에 적용되지 않는다.
- 원문/토큰/계보: pass

### miniseries:XUI_1

- 전체 문맥: 황열병 때문에 배고파진다는 과장된 이야기에서 거북이로 큰 물고기를 10회 맞힌다. 노란 화면 효과와 물고기·거북이 설정이 있다.

**global_en:IDS_VARIETY_XUI_TITLE_1**

- 원문: Hungry Fever\n(MEDIUM)
- 현재 후보: 배고픈 열병\n(보통)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_XUI_TITLE_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_XUI_TITLE_1
- 원문 행 SHA-256: 115f747bc520758ea49c2335e04fa6f12533df1bf3794d02727d29b7fcdcb4f4
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 배고픈 열병은 원제의 의인화를 그대로 따른다. 병 때문에 배고프다는 관계는 안내에 있으나 한국어 제목의 자연스러움은 취향 검토 대상이다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_XUI_DESC_1**

- 원문: Do Some Fishing From Your Sickbed
- 현재 후보: 병상에서 낚시를 해라
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_XUI_DESC_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_XUI_DESC_1
- 원문 행 SHA-256: 378771d83a3bd2358b45d7273f588adbbe12c77944f1b65c462f4ddba596a9a2
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 병상 낚시라는 원문 비유를 유지한다. 실제 침대 오브젝트나 낚싯대 사용을 지시하는 상세를 추가하지 않았다.
- 원문/토큰/계보: pass

### miniseries:XUI_2

- 전체 문맥: 한 Monkey가 여자보다 높이 뛴다고 허풍을 떨자 쉬탄이 회전 장대 넘기로 겨룬다. PLAYER_CHIKI 한 명과 두 인물용 장대 동작 설정이 있다.

**global_en:IDS_VARIETY_XUI_TITLE_2**

- 원문: Jumping Monkey\n(MEDIUM)
- 현재 후보: 뛰어오르는 원숭이\n(보통)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_XUI_TITLE_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_XUI_TITLE_2
- 원문 행 SHA-256: 270ae139882a0bdd5278437ac804990d3732188f0fc5985aa4f50cbaee55d935
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 한 상대를 동물 별칭으로 부르는 문맥이다. 원숭이라는 표현을 남기는 것이 이름002 손오공을 부정하는 것이 아니며 일반 원숭이 무리로도 바뀌지 않는다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_XUI_DESC_2**

- 원문: Making A Point For High-Jumping Girls Everywhere
- 현재 후보: 높이 뛰는 모든 소녀를 대신해 본때를 보여 줘라
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_XUI_DESC_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_XUI_DESC_2
- 원문 행 SHA-256: 69e6d10e0d301ad915c3c4de0f7cd562a42a4d17cd1f2bd6ce974be1d5c624ba
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 모든 높이 뛰는 소녀를 대표해 허풍을 꺾는 취지를 유지한다. 본때를 보여 준다는 강도는 teach him a lesson이라는 안내에 뒷받침된다.
- 원문/토큰/계보: pass

### miniseries:XUI_3

- 전체 문맥: 투명술을 익힌 닌자와 닌자 성채의 보스를 찾아 물리친다. distort, InvisibleRender, spawn 효과 억제 설정이다.

**global_en:IDS_VARIETY_XUI_TITLE_3**

- 원문: Invisible Ninjas\n(MEDIUM)
- 현재 후보: 투명 닌자들\n(보통)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_XUI_TITLE_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_XUI_TITLE_3
- 원문 행 SHA-256: acea7ccc8f351ad5780a488ee11420f2d8a3a094bda8bcdca5ac075d0b1c5e9a
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 투명 닌자라는 적 집단과 능력을 유지한다. 공격이 통하지 않는 무적 닌자로 바꾸지 않았다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_XUI_DESC_3**

- 원문: What You Can't See Can Hurt You
- 현재 후보: 보이지 않는 것도 널 해칠 수 있다
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_XUI_DESC_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_XUI_DESC_3
- 원문 행 SHA-256: 65bd1c5d6ab87ebc63915e46c29a4bf3976e55ecde07010177e3194d78ca9f11
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 영문 can hurt의 긍정 의미를 보존한다. 독어 kann nicht weh tun은 정반대이므로 한국어를 부정문으로 고칠 근거가 아니다.
- 원문/토큰/계보: pass

### miniseries:SHAO_1

- 전체 문맥: 장대 위 버티기 세계 기록을 노리고 심판이 점심 먹는 동안 세 경쟁자를 떨어뜨린다. 서로 다른 세 팀·각 2목숨, DropPrincess=false이다.

**global_en:IDS_VARIETY_SHAO_TITLE_1**

- 원문: Pole Vault\n(HARD)
- 현재 후보: 장대높이뛰기\n(어려움)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_SHAO_TITLE_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_SHAO_TITLE_1
- 원문 행 SHA-256: 7bd2757018ec36247cf0a81a6538f81fdaff80a92fed6865e68979405b64a6d7
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: needs_human_judgment
- 판단: 장대높이뛰기는 영어 Pole Vault의 직접 대응이다. 그러나 실제 장대 위 버티기·경쟁자 떨어뜨리기와 한국어에서 더 선명하게 충돌할 수 있어 원제 농담을 유지할지 판단이 필요하다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_SHAO_DESC_1**

- 원문: Aiming For A Local Record
- 현재 후보: 지역 기록을 노려라
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_SHAO_DESC_1
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_SHAO_DESC_1
- 원문 행 SHA-256: 8f72d77b5453caa9b785e02aea70c3753364c4e4673ab1739c528fa76668ecff
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 지역 기록은 영어 설명 Local Record와 맞는다. 안내의 world record/local paper 차이는 원자료 내부 차이이므로 설명을 세계 기록으로 자동 수정하면 안 된다.
- 원문/토큰/계보: pass

### miniseries:SHAO_2

- 전체 문맥: 플레이보이 파티 기대와 달리 Bunny Ninjas 무리가 나타나 캡틴과 함께 싸운다. 실제 동료 슬롯은 CAPTAIN 한 명이고 도발은 비활성이다.

**global_en:IDS_VARIETY_SHAO_TITLE_2**

- 원문: Ninja Bunnies\n(HARD )
- 현재 후보: 닌자 토끼들\n(어려움 )
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_SHAO_TITLE_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_SHAO_TITLE_2
- 원문 행 SHA-256: d044db68e2a20281aab40690dec28a10ca4a3e0ba814eb1cf49e8e86fd707fb7
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: Ninja Bunnies라는 제목의 역전 관계와 복수를 유지한다. 어려움 뒤 괄호 앞 한 칸도 정확히 보존했다. 미사용 XUI/LUCY 슬롯을 실제 여성 상대 둘이라고 단정하지 않는다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_SHAO_DESC_2**

- 원문: The Best Party Ever
- 현재 후보: 최고의 파티
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_SHAO_DESC_2
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_SHAO_DESC_2
- 원문 행 SHA-256: 931708afaebfe846c0406b5ee98913e82753c6eaa7f7f43d311a96248a9ea1d3
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 최고의 파티라는 반어법과 최상급을 유지한다. ever의 강조는 최고의에 흡수할 수 있으며 다른 파티를 추가하지 않는다.
- 원문/토큰/계보: pass

### miniseries:SHAO_3

- 전체 문맥: 샤오 팅의 악몽에서 광대 원숭이 5명과 닌자 유령을 만난다. CHIKI 점수 1·목숨 1, 일반 닌자 점수 0이다.

**global_en:IDS_VARIETY_SHAO_TITLE_3**

- 원문: Nightmare Monkeys\n(HARD)
- 현재 후보: 악몽의 원숭이들\n(어려움)
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_SHAO_TITLE_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_SHAO_TITLE_3
- 원문 행 SHA-256: b5c12f48092f680b1156bd7d7118a705e51498005fc107e756f3e070e9800065
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 복수 광대 원숭이 무리의 제목을 유지한다. CHIKI 재사용을 근거로 단일 인물 손오공의 악몽으로 뒤집지 않는다.
- 원문/토큰/계보: pass

**global_en:IDS_VARIETY_SHAO_DESC_3**

- 원문: The Worst Nightmare Ever
- 현재 후보: 최악의 악몽
- 이전 문구 ID: miniseries-titles-draft-001:global_en:IDS_VARIETY_SHAO_DESC_3
- 현재 문구 ID: miniseries-titles-draft-002:global_en:IDS_VARIETY_SHAO_DESC_3
- 원문 행 SHA-256: a1d01281cb39b4a3fc1f49a22725819f75aadcb0269a9f9f076afa7cf44c7610
- 검토 방식: prior_semantic_finding_carried_forward_after_exact_text_source_context_and_lineage_revalidation
- 결과: no_source_context_issue_found
- 판단: 최악의 악몽이라는 최상급을 보존한다. 악몽을 꾸는 사람은 샤오 팅이며 설명이 다른 인물의 공포로 바뀌지 않는다.
- 원문/토큰/계보: pass

## 범위 한계와 다음 단계

- 모든 문구·의역·이름 적용 범위는 아직 사람 승인을 받지 않았다. 독립 검토는 승인이 아니다.
- 글리프 공급, 인코딩 가능성, 실제 폭·행수·잘림·선택 화면 배치는 확인하지 않았다. 원문 길이 최대값을 표시 한계로 사용하지 않았다.
- 27개의 문자 두 개로 된 역슬래시+n 토큰을 그대로 유지했으나 토큰 보존만으로 실제 표시가 검증된 것은 아니다.
- 이 보고서는 전체 27개 제목·설명 쌍 54개에만 해당한다. 안내 27개와 잠금 27개는 영어 문맥이며 번역·승인하지 않았다.
- 원자료의 시간·목숨·기록 표현 차이를 임의로 통일하지 않았다. 주석·비활성 명령과 실제 설정도 구분했다.
- 원본 ISO 전체 해시는 이번 검토에서 재계산하지 않았다. 기록된 objects.txt 멤버를 정확한 오프셋·크기로 직접 읽어 해시 및 72개 설정 범위를 검증했다.
- XBE의 기록·포인터·8개 코드 범위는 원본 바이트와 대조했지만 전체 제어 흐름이나 리소스 실행·상주를 새로 증명하지 않았다.
- 레이블 Mystic/Dojo/WAREHOUSE 또는 소유 캐릭터 enum만으로 의미를 결정하지 않았다. 전체 안내와 명시적 팀·상대·스크립트 연결을 함께 사용했다.
- 변경 두 문구는 이전의 특정 의미 우려를 해소한 후보이다. 제목 의역, 문체, 자연스러움, 표시 적합성의 사람 승인과 기술 검증은 여전히 별도다.
- 수정 후 문구 길이가 바뀌었지만 글자 수만으로 잘림이나 표시 적합을 판정하지 않았다. 실제 소비 경로에서 폭·줄바꿈·글리프를 검증해야 한다.

이 검토는 이전 문제의 수정 확인이며 문구 승인 또는 배포 승인 기록이 아니다. 다른 미승인 의미 판단과 실제 표시·글리프 검증은 그대로 남는다.
