# 손오공 전기 초안 독립 검토 001

날짜: 2026-11-07

**상태: 검토 완료, 사람의 문구·배치·배포 승인 아님. 빌드 선택 0행.**

핵심 사건과 농담의 골격은 보존된다. 반성의 주체를 명시하는 수정과 Sign의 십이지 맥락을 반영하는 라벨 판단이 우선이다. 가상 영화 제목·화자 문체는 미승인이다.

## 고정한 기준

- 초안: `workspace/text/translation/bio_chi_draft_001.json`
- 초안 SHA-256: `8f555e7acaf87568104c0abadf50178c24f7e9cd3e483aa686c57bd72425ede3`
- 원본: `workspace/text/source/frontend_en_longtext_001.json` (`d69e1fe98619208069358ccc2ac28f4526df8332c21780d7bade09e70d77478f`)
- 문맥: `work/analysis/character_bio_context_002.json` (`645c035605f17126ba6ae0b4b4fffae8f1638724db33b84b94c353d6d267f06f`)
- 이름 초안: `workspace/text/translation/character_names_draft_002.json` (`086a0d2027358fb0ff2b1b69e1fdb5f47db2e73059d01a4375574352f0489764`)

논리 단위 15개, 원문 물리 행 56개를 대조했다. 이 중 비어 있지 않은 표시 행 38개가 중복·누락 없이 연결된다. 빈 행과 스타일 정의도 각각 확인했다. 원본 INF, 컨테이너 조각, 행/세그먼트 바이트, 문맥 복사본과 단위별 해시가 일치한다.

원문 물리 행과 전체 문단을 먼저 기준으로 삼고 현재 한국어 표현의 인과·주체·배역·수치·어휘를 다시 비교했다. 초안의 questions 및 문맥 해설은 사실을 대신하는 정답으로 채택하지 않았다. 서로 다른 해석·문체의 선택은 근거와 손실을 제시할 뿐 승인하지 않는다.

## 우선 판단할 항목

### bio-chi-review-001:F01 · P1 · referent_ambiguity_revision_recommended

영향 단위: chi_bio_context_002/life_history_value

원문: The god was incensed and made Monkey immortal, giving him "plenty of time to think about" what he had done.

초안: 격분한 산신은 손오공을 불사신으로 만들어, 자신이 저지른 일을 "반성할 시간을 아주 넉넉히" 주었다.

영어의 him과 he는 손오공을 가리킨다. 초안은 불사를 형벌로 제시하지만, 주절 주어가 산신인 문장에서 자신이로 이어져 산신이 잘못한 일을 반성하는 것처럼 잠시 읽힐 수 있다. 문맥상 손오공으로 회복 가능하므로 확정적인 사건 역전이라고 단정하지 않는다. 다만 핵심 벌의 원인을 설명하는 문장이므로 지시 대상을 명시하는 수정이 우선이다.

원문 행 근거:
- `front_end_en/specialcasttextchi.inf@00000544`: incensed and made Monkey immortal,
- `front_end_en/specialcasttextchi.inf@0000058c`: giving him "plenty of time to think 
- `front_end_en/specialcasttextchi.inf@000005d8`: about" what he had done.

**대안 A**: 격분한 산신은 손오공이 저지른 일을 "반성할 시간을 아주 넉넉히" 갖도록 그를 불사신으로 만들었다.
- 영향: 손오공이 잘못과 반성의 주체임을 명시한다. 영생을 반성 시간으로 주는 농담과 산신의 분노를 함께 보존한다.
- 권고: 우선 권고. 문장 단위 선택 후 사람 검토가 필요하다.

**대안 B**: 격분한 산신은 손오공을 불사신으로 만들었다. 손오공에게는 저지른 일을 "반성할 시간이 아주 넉넉히" 생긴 셈이다.
- 영향: 두 문장으로 풀어 지시 대상은 선명해진다. 생긴 셈이라는 해설 투가 추가되어 원문의 건조한 문장 리듬보다 설명적이다.
- 권고: 가독성 우선 대안. 해설 투의 추가를 승인해야 한다.

**대안 C**: 초안 유지
- 영향: 사건 순서는 그대로지만 자신이의 순간적인 지시 대상 혼동은 남는다.
- 권고: 권고하지 않음. 유지한다면 모호함을 알고 선택해야 한다.

필요한 결정: 산신이 아니라 손오공이 반성하는 문구를 선택한다. 초안은 이 검토에서 수정하지 않는다.

### bio-chi-review-001:F02 · P2 · zodiac_category_narrowing

영향 단위: chi_bio_context_002/sign_label, chi_bio_context_002/sign_value, chi_bio_context_002/born_value

원문: Year of Himself. / Sign: / Monkey.

초안: 출생: 자신의 해. / 별자리: 원숭이.

Sign은 서양 황도대뿐 아니라 이 문맥의 십이지 상징도 포괄할 수 있다. 원문 생애는 동물 이름을 딴 해의 유래를 설명한다. 별자리는 원숭이를 별자리로 분류하므로 원문보다 범위를 좁힌다. 다른 인물의 서양 별자리와 일부러 대비되는 원문의 유머는 보존하되, 원문부터 원숭이 별자리라는 오류를 낸다고 가정하면 안 된다. 자신의 해라는 자기지시 농담은 현재 보존되어 있다.

원문 행 근거:
- `front_end_en/specialcasttextchi.inf@00000142`: {t2}Year of Himself.
- `front_end_en/specialcasttextchi.inf@00000172`: {t1}Sign:
- `front_end_en/specialcasttextchi.inf@00000188`: {t2}Monkey.

**대안 A**: 띠: 원숭이.
- 영향: 손오공 프로필에서만 Sign의 맥락상 의미를 적용한다. 공통 영어 라벨을 전 인물에서 같은 한국어로 번역할 필요는 없다. 다른 프로필은 변경하지 않는다.
- 권고: 이 프로필에 한정한 의미 정확성 측면에서 우선 권고.

**대안 B**: 띠/별자리: 원숭이.
- 영향: 두 점성술 체계를 한 라벨로 포괄한다. 슬래시와 긴 라벨은 별도 문구·배치 검토가 필요하며 다른 프로필에 자동 전파하지 않는다.
- 권고: 공통 라벨을 원할 때의 대안.

**대안 C**: 별자리: 원숭이.
- 영향: 현재 표기를 유지하면 한국어에 별자리 분류라는 추가적인 어긋남이 생긴다. 그 어긋남 자체를 의도적 현지화 농담으로 택하는 판단이다.
- 권고: 원문 의미가 동일하다는 이유만으로 유지하지 말 것.

필요한 결정: Sign의 프로필별 번역 정책을 결정한다. 이 검토는 공통 라벨을 일괄 치환할 권한을 부여하지 않는다.

### bio-chi-review-001:F03 · P2 · unapproved_fictional_title_and_allusion

영향 단위: chi_bio_context_002/film_history_value

원문: Monkey appeared one day on the set of the early Ting experimental short "Un Singe Andalusia."

초안: 어느 날 손오공은 팅의 초기 실험 단편영화 "안달루시아의 원숭이" 촬영장에 나타났다.

안달루시아의 원숭이는 제목의 원숭이 요소와 지명을 살린 유효한 의미 번역 후보다. 실험영화 문맥과 제목 형태가 외부 영화 제목을 연상시키지만 이번 로컬 파일 검토는 그 외부 전거를 확인하지 않았다. 따라서 공식 한국어 영화 제목 또는 확인된 패러디 번역이라고 승인할 수 없다. Monkey가 나타나기 전부터 촬영 중이던 작품이고 이후 각본에 추가된다는 순서는 초안이 보존한다.

원문 행 근거:
- `front_end_en/specialcasttextchi.inf@0000063a`: {t2}Monkey appeared one day on the
- `front_end_en/specialcasttextchi.inf@00000682`: set of the early Ting experimental
- `front_end_en/specialcasttextchi.inf@000006ca`: short "Un Singe Andalusia." Although 

**대안 A**: "안달루시아의 원숭이"
- 영향: 원문 제목의 의미와 원숭이 장치를 직접 전달한다. 외부 전거를 확정하지 않는 후보로 유지한다.
- 권고: 현 단계에서 가장 설명 가능한 후보. 제목 선택은 사람 검토 대상.

**대안 B**: 원문 제목 "Un Singe Andalusia"를 검토용으로 유지
- 영향: 불확실한 제목 현지화를 유보하지만 한국어 완성 문구가 아니다. 이는 검토용 대안이며 런타임 잔류 영어의 승인이나 삽입 허가가 아니다.
- 권고: 전거 확인 뒤 결정을 원할 때의 보류안.

필요한 결정: 가상 제목의 한국어 문구를 선택하고 외부 전거 검증 여부를 구분해 기록한다. 실제 영화의 다른 동물 이름으로 교체하지 않는다.

## 전체 문단의 인과·관계·농담 대조

### 주체 및 인원
- 원문: only 11 animals and Monkey
- 초안: 동물 11마리와 손오공
- 판단: 다른 동물 11마리와 손오공 1명, 총 12라는 구분이 보존된다. 손오공을 11마리 안에 포함시키지 않았다.

### 보답과 벌
- 원문: rewarded ... by naming a year after each one / was incensed and made Monkey immortal
- 초안: 이름을 딴 해를 하나씩 주었다 / 격분한 산신은 손오공을 불사신으로 만들어
- 판단: 잔치 참석의 보답은 해 이름, 소변을 본 뒤의 형벌은 불사라는 서로 다른 원인이 보존된다. 반성 주체만 F01에서 명시화가 권고된다.

### 신화 수입 금지
- 원문: Mountain God / Magical staff
- 초안: 산신 / 마법의 지팡이
- 판단: 손오공이라는 이름 외에 옥황상제·부처·여의봉·삼장법사·서유기 사건을 추가하지 않았다.

### 몸단장 농담
- 원문: Trickery, magic, picking bugs off nether regions.
- 초안: 속임수, 마술, 아랫도리에서 벌레 떼기.
- 판단: 고상한 능력과 저속한 몸단장 취미의 대비가 남는다.

### 각본 편입 시점
- 원문: appeared one day on the set ... took the arrival ... as an omen and wrote him into the script
- 초안: 촬영장에 나타났다 / 징조로 받아들이고 그를 각본에 넣었다
- 판단: 촬영 중인 영화에 뒤늦게 등장해 각본에 추가되는 순서를 바꾸지 않았다.

### 실험영화 농담
- 원문: not ... any live actors whatsoever (early cuts ... entirely of muddy puddles drying to dust in the sun)
- 초안: 살아 있는 배우를 단 한 명도 쓰지 않았다 / 진흙 웅덩이가 햇볕에 말라 먼지가 되는 장면뿐
- 판단: 물질만 촬영했다는 괄호의 설명을 온전히 옮겼다. 죽은 배우의 사용 또는 배우의 사망을 주장하지 않는다.

### 상징 체계
- 원문: an integral element of Ting's cinematic symbology
- 초안: 팅의 영화적 상징 체계에서 빠질 수 없는 존재
- 판단: 단순히 인기 배우가 되었다는 뜻으로 축소하지 않고 영화적 상징이라는 예술론 어감을 유지한다.

## 전 단위 검토

### chi_bio_context_002/display_name
- 원문: Monkey
- 초안: 손오공
- 검토: 원문 Monkey는 현재 매뉴얼 근거 이름 초안의 손오공과 일치한다. 이는 이름에 한정된 대응이며 서유기 설정의 수입 권한이 아니다.
- 연결: `front_end_en/specialcasttextchi.inf@000000d2`
- 결과: no_additional_semantic_issue_identified_not_approval

### chi_bio_context_002/age_label
- 원문: Age:
- 초안: 나이:
- 검토: Age:의 항목 기능과 콜론이 유지된다.
- 연결: `front_end_en/specialcasttextchi.inf@000000ee`
- 결과: no_additional_semantic_issue_identified_not_approval

### chi_bio_context_002/age_value
- 원문: 1,000+ years.
- 초안: 1,000세 이상.
- 검토: 1,000+를 1,000세 이상으로 옮겨 고정된 정확한 나이 1,000세로 줄이지 않는다.
- 연결: `front_end_en/specialcasttextchi.inf@00000102`
- 결과: no_additional_semantic_issue_identified_not_approval

### chi_bio_context_002/born_label
- 원문: Born:
- 초안: 출생:
- 검토: Born:의 출생 항목이다. 연도나 장소를 새로 채우지 않았다.
- 연결: `front_end_en/specialcasttextchi.inf@0000012c`
- 결과: no_additional_semantic_issue_identified_not_approval

### chi_bio_context_002/born_value
- 원문: Year of Himself.
- 초안: 자신의 해.
- 검토: Year of Himself의 자기지시를 자신의 해로 보존한다. 단독으로는 건조하지만 인접한 원숭이 표기와 생애 설명이 참조를 제공한다. 손오공의 해로 명시하는 선택은 원문의 Himself 농담을 바꾸므로 자동 교체하지 않는다.
- 연결: `front_end_en/specialcasttextchi.inf@00000142`
- 결과: judgment_or_revision_candidate

### chi_bio_context_002/sign_label
- 원문: Sign:
- 초안: 별자리:
- 검토: Sign이 이 인물에서는 십이지를 가리키는 문맥을 별자리로 좁히는 문제는 F02 참조.
- 연결: `front_end_en/specialcasttextchi.inf@00000172`
- 결과: judgment_or_revision_candidate

### chi_bio_context_002/sign_value
- 원문: Monkey.
- 초안: 원숭이.
- 검토: Monkey.를 원숭이.로 옮긴 것은 동물 띠의 값이다. 배우 이름 손오공으로 치환하지 않은 것이 맞다. 라벨과 묶어서 F02 판단이 필요하다.
- 연결: `front_end_en/specialcasttextchi.inf@00000188`
- 결과: judgment_or_revision_candidate

### chi_bio_context_002/hobbies_label
- 원문: Hobbies:
- 초안: 취미:
- 검토: Hobbies:의 기능이 유지된다.
- 연결: `front_end_en/specialcasttextchi.inf@000001a6`
- 결과: no_additional_semantic_issue_identified_not_approval

### chi_bio_context_002/hobbies_value
- 원문: Trickery, magic, picking bugs off nether regions.
- 초안: 속임수, 마술, 아랫도리에서 벌레 떼기.
- 검토: 속임수·마술이라는 능력 뒤에 아랫도리에서 벌레를 떼는 저속한 몸단장 동작을 둔 급전환이 보존된다. nether regions를 저승으로 오독하지 않는다. 벌레의 종이나 구체적 성기 명칭을 추가하지 않았다.
- 연결: `front_end_en/specialcasttextchi.inf@000001c2`, `front_end_en/specialcasttextchi.inf@00000210`
- 결과: no_additional_semantic_issue_identified_not_approval

### chi_bio_context_002/possession_label
- 원문: Most Valuable Worldly Possession:
- 초안: 세상에서 가장 소중한 소유물:
- 검토: Worldly possession의 소유물 항목과 가장 소중하다는 평가가 보존된다. 긴 명사형 문체는 미승인 문체 판단이며 길이만으로 줄이지 않는다.
- 연결: `front_end_en/specialcasttextchi.inf@00000236`
- 결과: no_additional_semantic_issue_identified_not_approval

### chi_bio_context_002/possession_value
- 원문: Magical staff.
- 초안: 마법의 지팡이.
- 검토: Magical staff는 이름 없는 마법의 지팡이다. 여의봉이라는 고유 명칭을 추가하지 않았다.
- 연결: `front_end_en/specialcasttextchi.inf@00000284`
- 결과: no_additional_semantic_issue_identified_not_approval

### chi_bio_context_002/life_history_label
- 원문: Life History:
- 초안: 살아온 이야기:
- 검토: Life History를 살아온 이야기로 옮긴 후보다. 영화 경력과 별도 생애 항목을 유지한다.
- 연결: `front_end_en/specialcasttextchi.inf@000002b0`
- 결과: no_additional_semantic_issue_identified_not_approval

### chi_bio_context_002/life_history_value
- 원문: An infinity ago, the Mountain God invited all the creatures of the animal kingdom to a fabulous feast. When only 11 animals and Monkey showed up, the god rewarded the animals who attended by naming a year after each one. Monkey got drunk and urinated on the god's favorite tablecloth. The god was incensed and made Monkey immortal, giving him "plenty of time to think about" what he had done.
- 초안: 아득히 먼 옛날, 산신은 동물 왕국의 모든 생물을 성대한 잔치에 초대했다. 하지만 동물 11마리와 손오공만 나타났다. 산신은 참석한 동물들에게 상으로 각자의 이름을 딴 해를 하나씩 주었다. 손오공은 술에 취해 산신이 가장 아끼는 식탁보에 오줌을 쌌다. 격분한 산신은 손오공을 불사신으로 만들어, 자신이 저지른 일을 "반성할 시간을 아주 넉넉히" 주었다.
- 검토: 초청→11마리와 손오공 참석→해 이름이라는 보답→술에 취한 소변→분노→불사 형벌 순서는 보존된다. 산신·가장 아끼는 식탁보·반성 시간 농담도 남아 있다. 반성 주체의 지시 문제는 F01이다.
- 연결: `front_end_en/specialcasttextchi.inf@000002d6`, `front_end_en/specialcasttextchi.inf@0000031c`, `front_end_en/specialcasttextchi.inf@00000360`, `front_end_en/specialcasttextchi.inf@000003a4`, `front_end_en/specialcasttextchi.inf@000003e6`, `front_end_en/specialcasttextchi.inf@0000042e`, `front_end_en/specialcasttextchi.inf@00000476`, `front_end_en/specialcasttextchi.inf@000004bc`, `front_end_en/specialcasttextchi.inf@000004fe`, `front_end_en/specialcasttextchi.inf@00000544`, `front_end_en/specialcasttextchi.inf@0000058c`, `front_end_en/specialcasttextchi.inf@000005d8`
- 결과: judgment_or_revision_candidate

### chi_bio_context_002/film_history_label
- 원문: Film History:
- 초안: 영화 경력:
- 검토: Film History의 영화 이력 기능을 유지한다. 생애 항목과 혼동하지 않는다.
- 연결: `front_end_en/specialcasttextchi.inf@00000614`
- 결과: no_additional_semantic_issue_identified_not_approval

### chi_bio_context_002/film_history_value
- 원문: Monkey appeared one day on the set of the early Ting experimental short "Un Singe Andalusia." Although up until that point Ting had not been using any live actors whatsoever (early cuts of the film consisted entirely of muddy puddles drying to dust in the sun), Ting took the arrival of Monkey as an omen and wrote him into the script. Monkey has since been an integral element of Ting's cinematic symbology.
- 초안: 어느 날 손오공은 팅의 초기 실험 단편영화 "안달루시아의 원숭이" 촬영장에 나타났다. 그때까지 팅은 살아 있는 배우를 단 한 명도 쓰지 않았다. 초기 편집본은 진흙 웅덩이가 햇볕에 말라 먼지가 되는 장면뿐이었다. 팅은 손오공의 등장을 징조로 받아들이고 그를 각본에 넣었다. 이후 손오공은 팅의 영화적 상징 체계에서 빠질 수 없는 존재가 되었다.
- 검토: 이미 촬영 중인 초기 실험 단편, 당시 살아 있는 배우를 전혀 쓰지 않음, 햇볕에 먼지로 마르는 진흙 웅덩이만 있는 초기 편집본, 등장에 대한 징조 해석, 각본 추가, 이후 팅의 상징 체계에서 중요한 존재라는 순서를 보존한다. 죽은 배우를 썼다는 뜻을 추가하지 않았다. 제목은 F03이다. 영화적 상징 체계는 의도적으로 예술론 같은 원문의 어감을 살리는 후보이고 문체 승인은 별도다.
- 연결: `front_end_en/specialcasttextchi.inf@0000063a`, `front_end_en/specialcasttextchi.inf@00000682`, `front_end_en/specialcasttextchi.inf@000006ca`, `front_end_en/specialcasttextchi.inf@00000718`, `front_end_en/specialcasttextchi.inf@0000075e`, `front_end_en/specialcasttextchi.inf@000007ac`, `front_end_en/specialcasttextchi.inf@000007f4`, `front_end_en/specialcasttextchi.inf@0000083e`, `front_end_en/specialcasttextchi.inf@00000882`, `front_end_en/specialcasttextchi.inf@000008c8`, `front_end_en/specialcasttextchi.inf@0000090e`, `front_end_en/specialcasttextchi.inf@00000956`
- 결과: judgment_or_revision_candidate

## 보존·검증 경계

문단 초안 길이를 한 런타임 행으로 간주하지 않는다. 원문 행 수 또는 관측 폭을 이유로 번역을 자동 축약하지 않는다. 실제 한국어 행 배치, 글리프·인코딩, 측정 폭, 스크롤 도달, 런타임 표시는 이번 파일 검토로 확인되지 않았다.

기존 정적 분석의 SIMPLE(f2), 자동 줄바꿈 없음, 행당 payload 79 UTF-16 코드 단위, 빈 행 포함 512행, 명목 폭 425라는 값은 소비자 분석의 범위다. 이 값은 한국어 한 행에 들어가는 글자 수나 이번 초안의 런타임 통과를 뜻하지 않는다.

- 이 검토는 문구 선택, 화자 문체, 문화적 현지화, 배치, 배포 또는 빌드 승인이 아니다.
- 원문·초안·이름 문서·INF·JAM·폰트·ISO를 수정하지 않았다. UI·에뮬레이터·창·포커스·입력을 조작하지 않았다.
- 로컬 자료만 사용했다. 외부 작품 제목의 1차 자료나 발음 전거를 새로 조사하지 않았다.
- P1은 이 문구 검토에서 우선 처리할 의미·지시 대상 판단, P2는 문구 선택 전에 필요한 의미·어감·명칭 판단이다. 게임 실행 장애의 심각도 등급이 아니다.
- 문법·문체 후보에 대한 독립 검토의 동의는 사람의 승인과 같지 않다.

세부 원문 행 감사, 모든 단위와 해시, 상태 플래그는 동명 JSON에 보존했다. 원문을 되써 넣는 입력이 아닌 검토 문서다.
