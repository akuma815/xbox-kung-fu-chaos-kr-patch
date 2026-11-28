# 쉬탄 사우어 전기 초안 독립 검토 001

날짜: 2026-11-07

**상태: 검토 완료, 사람의 문구·배치·배포 승인 아님. 빌드 선택 0행.**

가족 비극·복수 자금 동기·배우와 소년 역할 구분은 보존된다. fans의 단일 의미 선택은 아직 결정할 수 없고, his/her 농담의 한국어 처리·작은 코끼리 어감·가상 명칭은 사람 판단이 남는다.

## 고정한 기준

- 초안: `workspace/text/translation/bio_xui_draft_001.json`
- 초안 SHA-256: `2d0d4dcfee47a463f9b3db0f1f6b3600531160ce109e7b8a9099dcc368dc2876`
- 원본: `workspace/text/source/frontend_en_longtext_001.json` (`d69e1fe98619208069358ccc2ac28f4526df8332c21780d7bade09e70d77478f`)
- 문맥: `work/analysis/character_bio_context_002.json` (`645c035605f17126ba6ae0b4b4fffae8f1638724db33b84b94c353d6d267f06f`)
- 이름 초안: `workspace/text/translation/character_names_draft_002.json` (`086a0d2027358fb0ff2b1b69e1fdb5f47db2e73059d01a4375574352f0489764`)

논리 단위 13개, 원문 물리 행 49개를 대조했다. 이 중 비어 있지 않은 표시 행 32개가 중복·누락 없이 연결된다. 빈 행과 스타일 정의도 각각 확인했다. 원본 INF, 컨테이너 조각, 행/세그먼트 바이트, 문맥 복사본과 단위별 해시가 일치한다.

원문 물리 행과 전체 문단을 먼저 기준으로 삼고 현재 한국어 표현의 인과·주체·배역·수치·어휘를 다시 비교했다. 초안의 questions 및 문맥 해설은 사실을 대신하는 정답으로 채택하지 않았다. 서로 다른 해석·문체의 선택은 근거와 손실을 제시할 뿐 승인하지 않는다.

## 우선 판단할 항목

### bio-xui-review-001:F01 · P1 · unresolved_lexical_sense_and_possible_wordplay

영향 단위: xui_bio_context_002/possession_value

원문: Her fans.

초안: 자신의 팬들.

팬들은 숭배자·관객이라는 한 의미만 선택한다. 본문의 큰 관객 무리와 FR Ses Fans / DE Ihre Fans는 이 해석을 지지하지만 영어 fans의 부채 의미나 중의성을 배제하지는 않는다. 반대로 부채를 소지한 시각 자료가 있더라도 이 소유물 문장의 의도가 부채뿐이라고 자동 입증되지는 않는다. 초안의 보류 주석은 적절하나 주석이 본문 단일 의미 선택을 승인해 주지는 않는다.

원문 행 근거:
- `front_end_en/specialcasttextxui.inf@00000242`: {t2}Her fans.

**대안 A**: 자신의 팬들.
- 영향: 인기와 관객이라는 근거를 따르며 두 현지화와도 일치한다. 부채 말장난이 있었다면 그 층위는 사라진다.
- 권고: 지지 근거가 가장 많은 단일 의미 후보이나 아직 확정 권고가 아님.

**대안 B**: 자신의 부채들.
- 영향: 휴대 부채 의미를 선택한다. 현재 확인한 원문과 FR/DE만으로 이 선택을 더 강하게 지지할 수 없다.
- 권고: 추가 맥락 또는 의식적인 현지화 손실 선택 없이 채택하지 말 것.

**대안 C**: 의미 선택을 보류한다.
- 영향: 필드만 미결로 남기고 다른 프로필 내용의 검토는 계속할 수 있다. 근거 없는 한국어 양면 농담이나 설명 괄호는 새로 만들지 않는다.
- 권고: 현 단계의 권고. 조사 또는 사람의 명시적 의미·손실 판단을 기다린다.

필요한 결정: 지지자 의미를 택하며 가능한 부채 농담의 손실을 수용할지, 추가 자료를 확인할지 결정한다. 다른 단위까지 해석 불명으로 확장하지 않는다.

### bio-xui-review-001:F02 · P2 · gender_wordplay_and_narrator_wording

영향 단위: xui_bio_context_002/film_history_value

원문: In the critically acclaimed gender-bender "Food Big Fight," Xui Tan plays I-Fu Yu, a teenage boy who single-handedly saves the family restaurant while coming to grips with his/her own puberty.

초안: 평단의 호평을 받은, 성별을 넘나드는 영화 "음식 대격투"에서는 십 대 소년 아이 푸 유 역을 맡는다. 이 소년은 그/그녀 자신의 사춘기에 적응해 가면서 홀로 가족 식당을 구해 낸다.

초안은 여성 배우와 남자 배역을 구분하며 his/her의 표면적인 엇갈림도 보존한다. 성별을 넘나드는 영화는 gender-bender를 넓게 전달하고, 남장·성전환·몸 바뀜·특정 성 정체성을 사실로 만들지 않는다. 다만 그/그녀 자신의는 한국어 설명문으로 거칠고, 평단의 호평을 받은 다음 쉼표는 수식 흐름을 끊는다. 이는 단순 오역 판정이 아니라 농담 보존과 한국어 문체의 선택이다. DE도 Jungen과 seiner/ihrer를 함께 남긴다는 점을 독립 확인했다.

원문 행 근거:
- `front_end_en/specialcasttextxui.inf@00000642`: critically acclaimed gender-bender
- `front_end_en/specialcasttextxui.inf@0000068a`: "Food Big Fight," Xui Tan plays I-Fu
- `front_end_en/specialcasttextxui.inf@000006d6`: Yu, a teenage boy who single-handedly
- `front_end_en/specialcasttextxui.inf@00000724`: saves the family restaurant while
- `front_end_en/specialcasttextxui.inf@0000076a`: coming to grips with his/her own
- `front_end_en/specialcasttextxui.inf@000007ae`: puberty.

**대안 A**: 성별을 넘나드는 영화 "음식 대격투"는 평단의 호평을 받았다. 쉬탄은 이 영화에서 십 대 소년 아이 푸 유 역을 맡는다. 아이 푸 유는 홀로 가족 식당을 구해 내는 한편, 그/그녀 자신의 사춘기와도 씨름한다.
- 영향: 배우·작품·소년 역할의 관계와 호평을 독립 문장으로 명료하게 한다. his/her를 슬래시로 남기며 사춘기에 대처한다는 의미를 유지한다. 쉼표를 없애기 위해 호평의 원인을 성별 소재로 새로 묶지 않는다.
- 권고: 원문의 성별 농담 보존을 우선할 때 권고하는 미승인 대안.

**대안 B**: 성별을 넘나드는 영화 "음식 대격투"는 평단의 호평을 받았다. 쉬탄은 이 영화에서 십 대 소년 아이 푸 유 역을 맡는다. 아이 푸 유는 자신의 사춘기에 적응해 가면서 홀로 가족 식당을 구해 낸다.
- 영향: 한국어는 자연스러워지지만 his/her의 노골적인 대명사 장난이 사라진다. 앞 문장의 gender-bender만으로 모든 농담이 보존되었다고 할 수 없다.
- 권고: 손실을 명시적으로 수용하는 사람 판단 없이는 선택하지 말 것.

**대안 C**: 초안 유지
- 영향: 배우·배역과 대명사 장난은 보존된다. 표현의 거침과 쉼표 문제는 그대로 남는다.
- 권고: 허용 여부는 화자 문체 선택으로 결정.

필요한 결정: his/her의 표면 장난을 한국어에도 남길지 결정한다. 어느 선택도 특정 성 정체성이나 영화의 변신·위장 줄거리를 새로 확정하지 않는다.

### bio-xui-review-001:F03 · P2 · miniature_elephant_register_choice

영향 단위: xui_bio_context_002/film_history_value

원문: Circus life for Xui ended tragically the day the midget elephant of rival circus company Fun Tent Wonderful trampled her entire family and pets to death.

초안: 경쟁 서커스단 펀 텐트 원더풀의 난쟁이 코끼리가 가족과 애완동물 전부를 밟아 죽인 날, 그녀의 서커스 생활도 비극적으로 끝났다.

작은 코끼리가 온 가족과 애완동물을 죽인다는 크기와 파국의 부조화가 핵심이다. 난쟁이 코끼리는 이 작은 체구를 전달하는 가능한 후보이며 사망이나 소속을 바꾸지 않았다. 다만 한국어 난쟁이는 특정 신체 조건이나 기형적 외양을 더 강하게 연상시킬 수 있다. 원문에는 어린 코끼리라는 말이 없으므로 아기 코끼리로 바꾸는 것은 근거 없는 나이 추가다. 특정 코끼리 종이나 성장 장애도 확정하지 않는다.

원문 행 근거:
- `front_end_en/specialcasttextxui.inf@00000434`: Xui ended tragically the day the
- `front_end_en/specialcasttextxui.inf@00000478`: midget elephant of rival circus
- `front_end_en/specialcasttextxui.inf@000004ba`: company Fun Tent Wonderful
- `front_end_en/specialcasttextxui.inf@000004f2`: trampled her entire family and
- `front_end_en/specialcasttextxui.inf@00000532`: pets to death. Xui moved into film

**대안 A**: 경쟁 서커스단 펀 텐트 원더풀의 아주 작은 코끼리가 가족과 애완동물 전부를 밟아 죽인 날
- 영향: 체구 대비를 보존하며 나이·종·질환을 덧붙이지 않는다. 난쟁이라는 단어의 기괴한 서커스 어감은 약해진다.
- 권고: 사실을 보수적으로 전달할 때 권고하는 미승인 후보.

**대안 B**: 경쟁 서커스단 펀 텐트 원더풀의 난쟁이 코끼리가 가족과 애완동물 전부를 밟아 죽인 날
- 영향: 초안의 기괴한 공연 어감을 유지한다. 어휘의 더 강한 연상을 알고 선택해야 한다.
- 권고: 원문의 거친 서커스 농담 어감을 우선할 때 가능한 후보.

필요한 결정: 체구 대비와 서커스의 기괴한 어감 중 어느 한국어 표현을 택할지 결정한다. 죽음이나 피해자 범위는 바꾸지 않는다.

### bio-xui-review-001:F04 · P2 · unapproved_fictional_names_and_title

영향 단위: xui_bio_context_002/film_history_value

원문: Circus of Sharp and Steel / Fun Tent Wonderful / "Food Big Fight" / I-Fu Yu

초안: 서커스단 샤프 앤 스틸 / 펀 텐트 원더풀 / "음식 대격투" / 아이 푸 유

서커스단 둘, 영화, 배역은 서로 다른 대상을 가리키며 초안은 이를 혼동하지 않는다. 서커스단과 배역 음역은 현재 자료에 없는 발음·말장난을 확정하는 번역으로 승격할 수 없다. 음식 대격투는 원문 제목의 음식·큰 싸움이라는 표면 의미와 일부러 어색한 제목감을 보존하는 후보다. 아이 푸 유에 특정 영어 욕설이나 문장 풀이를 덧붙일 근거는 없다.

원문 행 근거:
- `front_end_en/specialcasttextxui.inf@000002da`: the touring Circus of Sharp and
- `front_end_en/specialcasttextxui.inf@0000031c`: Steel, Xui Tan became a highly
- `front_end_en/specialcasttextxui.inf@000004ba`: company Fun Tent Wonderful
- `front_end_en/specialcasttextxui.inf@0000068a`: "Food Big Fight," Xui Tan plays I-Fu
- `front_end_en/specialcasttextxui.inf@000006d6`: Yu, a teenage boy who single-handedly

**대안 A**: 샤프 앤 스틸 / 펀 텐트 원더풀 / "음식 대격투" / 아이 푸 유
- 영향: 현재 의미와 명칭 분리를 보존한다. 모두 검토 중인 가상 명칭이며 배우의 매뉴얼 이름과 승인 범위가 다르다.
- 권고: 현 단계 후보로 유지하되 명칭별 사람 선택 필요.

**대안 B**: 샤프 앤 스틸 / 펀 텐트 원더풀 / "음식 대난투" / 아이 푸 유
- 영향: 대난투는 싸움의 규모·소동을 살리면서 대격투보다 익숙한 한국어 제목이 될 수 있다. 원문의 의도적인 비문 느낌은 덜해진다.
- 권고: 영화 제목의 어색함 정도를 조절하려는 경우의 대안. 새 격투 줄거리의 근거는 아님.

필요한 결정: 가상 명칭을 배우 이름 결정과 분리해 승인한다. 확인되지 않은 실제 인물·서커스·영화·영어 문장과 연결하지 않는다.

## 전체 문단의 인과·관계·농담 대조

### 가족 및 서커스 관계
- 원문: her father, patriarch of the touring Circus of Sharp and Steel
- 초안: 순회 서커스단 샤프 앤 스틸의 우두머리인 아버지
- 판단: 자신을 키운 아버지가 첫 서커스단을 이끄는 관계를 보존한다.

### 세 가지 기술과 인기
- 원문: a highly respected acrobat, fighting expert and contortionist, drawing massive crowds everywhere
- 초안: 곡예와 격투, 몸을 자유자재로 꺾는 연기의 명인으로 인정받아 가는 곳마다 엄청난 관객
- 판단: 세 직능, 높은 평가, 여러 곳의 큰 관객을 모두 유지한다.

### 가해 동물 및 피해자
- 원문: midget elephant of rival circus company Fun Tent Wonderful trampled her entire family and pets to death
- 초안: 경쟁 서커스단 펀 텐트 원더풀의 난쟁이 코끼리 ... 가족과 애완동물 전부를 밟아 죽인
- 판단: 경쟁 단체 소속 코끼리, 온 가족과 애완동물, 밟혀 죽음이라는 사실이 보존된다. 모든 단원 사망 또는 어린 코끼리라고 바꾸지 않는다.

### 배우 진출 동기
- 원문: purely to finance her grim resolve to seek revenge on those who killed her family
- 초안: 오직 ... 복수하겠다는 비장한 결심을 실행할 돈을 마련하기 위해서
- 판단: 복수 자금을 위한 수단으로 배우가 되는 역설을 보존한다. 명성이 목적이라고 바꾸거나 복수 상대를 코끼리 하나로 특정하지 않는다.

### 배우와 역할
- 원문: Xui Tan plays I-Fu Yu, a teenage boy
- 초안: 십 대 소년 아이 푸 유 역을 맡는다
- 판단: 쉬탄과 아이 푸 유를 구분한다. 십 대 소년은 배우의 신상 변경이 아니라 영화 배역이다.

### 서로 다른 가족 서사
- 원문: her entire family ... to death / a teenage boy who ... saves the family restaurant
- 초안: 그녀의 가족 사망 / 이 소년은 ... 가족 식당을 구해 낸다
- 판단: 배우의 살해당한 가족과 영화 속 식당을 자동으로 같은 가족·실화로 연결하지 않는다.

### 평가와 해결 능력
- 원문: critically acclaimed / single-handedly
- 초안: 평단의 호평 / 홀로
- 판단: 호평을 평단의 평가로 유지하고 혼자 식당을 구한다는 능력을 누락하지 않았다.

### 성별과 사춘기
- 원문: gender-bender / a teenage boy / his/her own puberty
- 초안: 성별을 넘나드는 영화 / 십 대 소년 / 그/그녀 자신의 사춘기
- 판단: 표면의 성별 엇갈림은 남는다. 정체성·성전환·남장·몸 바뀜의 구체적 기제는 추가하지 않는다. 문체 선택은 F02이다.

## 전 단위 검토

### xui_bio_context_002/display_name
- 원문: Xui Tan Sour
- 초안: 쉬탄 사우어
- 검토: Xui Tan Sour는 매뉴얼 근거 이름 초안의 쉬탄 사우어와 일치한다. 본문의 쉬탄은 Xui Tan에 대응하며 추정 단독 짧은 이름 쉬로 강제 통일할 필요가 없다.
- 연결: `front_end_en/specialcasttextxui.inf@000000d2`
- 결과: no_additional_semantic_issue_identified_not_approval

### xui_bio_context_002/age_label
- 원문: Age:
- 초안: 나이:
- 검토: Age:의 항목 기능과 콜론이 유지된다.
- 연결: `front_end_en/specialcasttextxui.inf@000000fa`
- 결과: no_additional_semantic_issue_identified_not_approval

### xui_bio_context_002/age_value
- 원문: 16.
- 초안: 16세.
- 검토: 원문 나이 16을 16세로 정확하게 전달한다.
- 연결: `front_end_en/specialcasttextxui.inf@0000010e`
- 결과: no_additional_semantic_issue_identified_not_approval

### xui_bio_context_002/born_label
- 원문: Born:
- 초안: 출생:
- 검토: Born:의 출생 항목을 유지한다. 출생 연도를 계산하여 새로 넣지 않는다.
- 연결: `front_end_en/specialcasttextxui.inf@00000124`
- 결과: no_additional_semantic_issue_identified_not_approval

### xui_bio_context_002/born_value
- 원문: Year of the Rooster.
- 초안: 닭띠.
- 검토: Year of the Rooster를 닭띠로 옮긴 관용적인 후보다. 원문에 없는 정확한 달력 연도는 추가하지 않았다.
- 연결: `front_end_en/specialcasttextxui.inf@0000013a`
- 결과: no_additional_semantic_issue_identified_not_approval

### xui_bio_context_002/sign_label
- 원문: Sign:
- 초안: 별자리:
- 검토: 이 프로필의 Sign 값은 Gemini이므로 별자리라는 라벨이 문맥에 맞는다. 손오공 프로필의 별도 문제를 이 필드로 확대하지 않는다.
- 연결: `front_end_en/specialcasttextxui.inf@00000172`
- 결과: no_additional_semantic_issue_identified_not_approval

### xui_bio_context_002/sign_value
- 원문: Gemini.
- 초안: 쌍둥이자리.
- 검토: Gemini를 쌍둥이자리로 옮겨 별자리 값이 유지된다.
- 연결: `front_end_en/specialcasttextxui.inf@00000188`
- 결과: no_additional_semantic_issue_identified_not_approval

### xui_bio_context_002/hobbies_label
- 원문: Hobbies:
- 초안: 취미:
- 검토: Hobbies:의 항목 기능을 유지한다.
- 연결: `front_end_en/specialcasttextxui.inf@000001a6`
- 결과: no_additional_semantic_issue_identified_not_approval

### xui_bio_context_002/hobbies_value
- 원문: Plotting revenge.
- 초안: 복수 계획 세우기.
- 검토: Plotting revenge의 계획 수립과 복수 목적이 보존된다. 영화 출연으로 복수 자금을 마련한다는 본문 동기와 연결된다.
- 연결: `front_end_en/specialcasttextxui.inf@000001c2`
- 결과: no_additional_semantic_issue_identified_not_approval

### xui_bio_context_002/possession_label
- 원문: Most Valuable Worldly Possession:
- 초안: 세상에서 가장 소중한 소유물:
- 검토: Most Valuable Worldly Possession의 가장 소중한 소유물이라는 항목 기능을 보존한다. 가능한 팬/부채 말장난을 이 라벨만으로 단정하지 않는다.
- 연결: `front_end_en/specialcasttextxui.inf@000001f4`
- 결과: no_additional_semantic_issue_identified_not_approval

### xui_bio_context_002/possession_value
- 원문: Her fans.
- 초안: 자신의 팬들.
- 검토: 지지자 뜻은 후보로 지지되지만 중의성이 미결이다. F01에서 선택 범위와 가능한 손실을 분리한다.
- 연결: `front_end_en/specialcasttextxui.inf@00000242`
- 결과: judgment_or_revision_candidate

### xui_bio_context_002/film_history_label
- 원문: Film History:
- 초안: 영화 경력:
- 검토: 원문부터 성장 배경과 배우 활동을 Film History 아래에 함께 둔다. 영화 경력이라는 라벨 때문에 성장 배경을 삭제하거나 별도 원문 항목을 만들어서는 안 된다.
- 연결: `front_end_en/specialcasttextxui.inf@00000264`
- 결과: no_additional_semantic_issue_identified_not_approval

### xui_bio_context_002/film_history_value
- 원문: Raised by her father, patriarch of the touring Circus of Sharp and Steel, Xui Tan became a highly respected acrobat, fighting expert and contortionist, drawing massive crowds everywhere. Circus life for Xui ended tragically the day the midget elephant of rival circus company Fun Tent Wonderful trampled her entire family and pets to death. Xui moved into film acting purely to finance her grim resolve to seek revenge on those who killed her family. In the critically acclaimed gender-bender "Food Big Fight," Xui Tan plays I-Fu Yu, a teenage boy who single-handedly saves the family restaurant while coming to grips with his/her own puberty.
- 초안: 순회 서커스단 샤프 앤 스틸의 우두머리인 아버지 밑에서 자란 쉬탄은 곡예와 격투, 몸을 자유자재로 꺾는 연기의 명인으로 인정받아 가는 곳마다 엄청난 관객을 모았다. 그러나 경쟁 서커스단 펀 텐트 원더풀의 난쟁이 코끼리가 가족과 애완동물 전부를 밟아 죽인 날, 그녀의 서커스 생활도 비극적으로 끝났다. 쉬탄이 영화배우가 된 이유는 오직 가족을 죽인 자들에게 복수하겠다는 비장한 결심을 실행할 돈을 마련하기 위해서였다. 평단의 호평을 받은, 성별을 넘나드는 영화 "음식 대격투"에서는 십 대 소년 아이 푸 유 역을 맡는다. 이 소년은 그/그녀 자신의 사춘기에 적응해 가면서 홀로 가족 식당을 구해 낸다.
- 검토: 아버지의 순회 서커스, 곡예·격투·몸을 꺾는 세 기술, 큰 관객, 경쟁 서커스의 작은 코끼리, 온 가족과 애완동물의 사망, 오직 복수 자금 마련을 위한 배우 진출, 평단의 호평, 십 대 소년 배역과 가족 식당 구조를 보존한다. 복수 대상을 코끼리 하나로 축소하지 않았고 영화 속 식당을 배우 가족의 실제 식당으로 합치지 않았다. F02~F04는 농담·어휘·가상 명칭의 선택이다.
- 연결: `front_end_en/specialcasttextxui.inf@0000028a`, `front_end_en/specialcasttextxui.inf@000002da`, `front_end_en/specialcasttextxui.inf@0000031c`, `front_end_en/specialcasttextxui.inf@0000035c`, `front_end_en/specialcasttextxui.inf@000003a4`, `front_end_en/specialcasttextxui.inf@000003ec`, `front_end_en/specialcasttextxui.inf@00000434`, `front_end_en/specialcasttextxui.inf@00000478`, `front_end_en/specialcasttextxui.inf@000004ba`, `front_end_en/specialcasttextxui.inf@000004f2`, `front_end_en/specialcasttextxui.inf@00000532`, `front_end_en/specialcasttextxui.inf@0000057a`, `front_end_en/specialcasttextxui.inf@000005c0`, `front_end_en/specialcasttextxui.inf@00000604`, `front_end_en/specialcasttextxui.inf@00000642`, `front_end_en/specialcasttextxui.inf@0000068a`, `front_end_en/specialcasttextxui.inf@000006d6`, `front_end_en/specialcasttextxui.inf@00000724`, `front_end_en/specialcasttextxui.inf@0000076a`, `front_end_en/specialcasttextxui.inf@000007ae`
- 결과: judgment_or_revision_candidate

## 제한적으로 확인한 다른 언어의 원문

- fr: `extracted/jam/front_end_fr/specialcasttextxui.inf`
  - SHA-256: `048b81c848d212987f9951b96c9d21ed2803af879b8f363b07537691e035bdcf`
  - 0부터 센 행 범위: [21, 22]
  - 원문: {t1}Bien le plus précieux : / {t2}Ses Fans. / 
  - 한계: EN 해석을 돕는 제한적 비교 자료다. EN의 의미·농담을 대체하거나 한국어 문구를 승인하지 않는다.

- de: `extracted/jam/front_end_de/specialcasttextxui.inf`
  - SHA-256: `819335ad3ecb68ecc07818fc1a2b91b5829abafc6b0a631158de4266ede1fa47`
  - 0부터 센 행 범위: [21, 22]
  - 원문: {t1}Wertvollster weltlicher Besitz: / {t2}Ihre Fans. / 
  - 한계: EN 해석을 돕는 제한적 비교 자료다. EN의 의미·농담을 대체하거나 한국어 문구를 승인하지 않는다.

- de: `extracted/jam/front_end_de/specialcasttextxui.inf`
  - SHA-256: `819335ad3ecb68ecc07818fc1a2b91b5829abafc6b0a631158de4266ede1fa47`
  - 0부터 센 행 범위: [42, 47]
  - 원문: Verwechslungskomödie "Essen großer / Kampf" spielt Xui Tan I-Fu Yu, einen / Jungen im Teenageralter, der ganz / allein das Familienrestaurant rettet / und mit seiner/ihrer Pubertät zu Rande / kommt. / 
  - 한계: EN 해석을 돕는 제한적 비교 자료다. EN의 의미·농담을 대체하거나 한국어 문구를 승인하지 않는다.

## 보존·검증 경계

문단 초안 길이를 한 런타임 행으로 간주하지 않는다. 원문 행 수 또는 관측 폭을 이유로 번역을 자동 축약하지 않는다. 실제 한국어 행 배치, 글리프·인코딩, 측정 폭, 스크롤 도달, 런타임 표시는 이번 파일 검토로 확인되지 않았다.

기존 정적 분석의 SIMPLE(f2), 자동 줄바꿈 없음, 행당 payload 79 UTF-16 코드 단위, 빈 행 포함 512행, 명목 폭 425라는 값은 소비자 분석의 범위다. 이 값은 한국어 한 행에 들어가는 글자 수나 이번 초안의 런타임 통과를 뜻하지 않는다.

- 이 검토는 문구 선택, 화자 문체, 문화적 현지화, 배치, 배포 또는 빌드 승인이 아니다.
- 원문·초안·이름 문서·INF·JAM·폰트·ISO를 수정하지 않았다. UI·에뮬레이터·창·포커스·입력을 조작하지 않았다.
- 로컬 자료만 사용했다. 외부 작품 제목의 1차 자료나 발음 전거를 새로 조사하지 않았다.
- P1은 이 문구 검토에서 우선 처리할 의미·지시 대상 판단, P2는 문구 선택 전에 필요한 의미·어감·명칭 판단이다. 게임 실행 장애의 심각도 등급이 아니다.
- 문법·문체 후보에 대한 독립 검토의 동의는 사람의 승인과 같지 않다.

세부 원문 행 감사, 모든 단위와 해시, 상태 플래그는 동명 JSON에 보존했다. 원문을 되써 넣는 입력이 아닌 검토 문서다.
