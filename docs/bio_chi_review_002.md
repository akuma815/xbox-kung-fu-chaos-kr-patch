# 손오공 전기 초안 002 독립 변경 검토

날짜: 2026-11-07

**상태: 반성 주체 수정 확인. 라벨·제목 판단은 남음. 사람 승인·빌드 자격 없음.**

002의 실제 문구 변경은 생애 문단의 자신이 저지른 일→손오공이 저지른 일 한 곳이다. 반성 주체의 혼동 후보는 해소됐다. 다른 14단위 문구는 같으며, 별자리/띠 라벨과 가상 영화 제목의 사람 판단은 남는다. 승인이나 빌드 자격은 부여하지 않는다.

## 고정 기준

- 검토 초안: `workspace/text/translation/bio_chi_draft_002.json`
- SHA-256: `db38f16ecef1f017bf883e171252e94ad8a0920634afca50118c83b73cafbd7b`
- 이전 초안: `workspace/text/translation/bio_chi_draft_001.json` (`8f555e7acaf87568104c0abadf50178c24f7e9cd3e483aa686c57bd72425ede3`)
- 이전 검토: `work/analysis/bio_chi_review_001.json` (`1862dd3f1d10e31be11a3ae09684090a5df2750d06043fc0c61b9766964ee470`)
- 원본: `workspace/text/source/frontend_en_longtext_001.json` (`d69e1fe98619208069358ccc2ac28f4526df8332c21780d7bade09e70d77478f`)
- 문맥: `work/analysis/character_bio_context_002.json` (`645c035605f17126ba6ae0b4b4fffae8f1638724db33b84b94c353d6d267f06f`)

15단위 전부와 원문 56행을 다시 대조했다. 38개의 비어 있지 않은 표시 행, 15개의 빈 행, 3개의 스타일 정의 행을 확인했다. 원본 INF·컨테이너 해시와 조각, 원문 행/세그먼트 바이트, 각 단위 연결 해시가 일치한다.

## 실제 문구 변경 1곳

**이전**: 격분한 산신은 손오공을 불사신으로 만들어, 자신이 저지른 일을 "반성할 시간을 아주 넉넉히" 주었다.

**현재**: 격분한 산신은 손오공을 불사신으로 만들어, 손오공이 저지른 일을 "반성할 시간을 아주 넉넉히" 주었다.

**원문**: The god was incensed and made Monkey immortal, giving him "plenty of time to think about" what he had done.

산신의 분노와 불사 부여, 손오공의 잘못과 반성을 명확히 구분한다. 초안의 수정 사유를 신뢰해서가 아니라 원문의 him/he와 완성 문장을 직접 대조하여 확인했다. 001의 대안 A와 전체 어순은 다르지만 같은 지시 대상 문제를 해결한다. 사람의 문체 승인이나 다른 문구 선택을 대체하지 않는다.

변경은 `life_history_value`의 한 구절뿐이다. 다른 14단위의 한국어 문구는 바이트 수준의 문자열 비교에서 같다.

## 원문 출처·목적·버전 메타데이터를 구분한 결과

- purpose는 바뀌지 않았다. 여전히 원문 물리 행에 연결된 완성 문단 제안이며 재삽입 입력이 아니다.
- source_baseline, source_asset, source_context 및 각각의 해시, 이름 초안·해시도 바뀌지 않았다.
- authored_input은 삭제로 출처를 잃은 것이 아니라 previous_authored_input 안에 보존됐다. previous_draft·revision_source와 각 해시가 별도로 추가됐다.
- revision_source 스크립트는 해시만 확인했다. 실행하거나 수정하지 않았다.
- 15개 wording_id의 버전이 바뀌었고 supersedes_wording_id가 모두 올바른 이전 ID를 가리킨다. 문구 변화 1곳과 ID 변화 15곳을 구분한다.
- 생애 단위의 questions는 다시 정리됐다. 반성 시간에 대한 주석이 짧아졌지만 본문의 농담은 그대로다. 다른 14단위의 질문은 같다.
- independent_review 값은 pending에서 pending_for_revision_002로 바뀌었다. 이 보고서는 초안 상태를 직접 고치지 않는다.

### 바뀐 최상위 필드

- `authored_input`: 출처·계보·검토 상태 메타데이터. 별도 previous_authored_input 구조로 옮겨짐.
- `authored_input_sha256`: 출처·계보·검토 상태 메타데이터. 별도 previous_authored_input 구조로 옮겨짐.
- `draft_id`: 출처·계보·검토 상태 메타데이터. 값 변경.
- `independent_review`: 출처·계보·검토 상태 메타데이터. 값 변경.
- `previous_authored_input`: 출처·계보·검토 상태 메타데이터. 새 필드.
- `previous_draft`: 출처·계보·검토 상태 메타데이터. 새 필드.
- `previous_draft_sha256`: 출처·계보·검토 상태 메타데이터. 새 필드.
- `revision_rationale`: 출처·계보·검토 상태 메타데이터. 새 필드.
- `revision_source`: 출처·계보·검토 상태 메타데이터. 새 필드.
- `revision_source_sha256`: 출처·계보·검토 상태 메타데이터. 새 필드.

## 남은 판단

### bio-chi-review-001:F02 · P2

원문: Year of Himself. / Sign: / Monkey.

초안: 출생: 자신의 해. / 별자리: 원숭이.

Sign은 서양 황도대뿐 아니라 이 문맥의 십이지 상징도 포괄할 수 있다. 원문 생애는 동물 이름을 딴 해의 유래를 설명한다. 별자리는 원숭이를 별자리로 분류하므로 원문보다 범위를 좁힌다. 다른 인물의 서양 별자리와 일부러 대비되는 원문의 유머는 보존하되, 원문부터 원숭이 별자리라는 오류를 낸다고 가정하면 안 된다. 자신의 해라는 자기지시 농담은 현재 보존되어 있다.

- 대안 A: 띠: 원숭이.
  - 영향: 손오공 프로필에서만 Sign의 맥락상 의미를 적용한다. 공통 영어 라벨을 전 인물에서 같은 한국어로 번역할 필요는 없다. 다른 프로필은 변경하지 않는다.
  - 권고: 이 프로필에 한정한 의미 정확성 측면에서 우선 권고.
- 대안 B: 띠/별자리: 원숭이.
  - 영향: 두 점성술 체계를 한 라벨로 포괄한다. 슬래시와 긴 라벨은 별도 문구·배치 검토가 필요하며 다른 프로필에 자동 전파하지 않는다.
  - 권고: 공통 라벨을 원할 때의 대안.
- 대안 C: 별자리: 원숭이.
  - 영향: 현재 표기를 유지하면 한국어에 별자리 분류라는 추가적인 어긋남이 생긴다. 그 어긋남 자체를 의도적 현지화 농담으로 택하는 판단이다.
  - 권고: 원문 의미가 동일하다는 이유만으로 유지하지 말 것.

필요한 결정: Sign의 프로필별 번역 정책을 결정한다. 이 검토는 공통 라벨을 일괄 치환할 권한을 부여하지 않는다.

### bio-chi-review-001:F03 · P2

원문: Monkey appeared one day on the set of the early Ting experimental short "Un Singe Andalusia."

초안: 어느 날 손오공은 팅의 초기 실험 단편영화 "안달루시아의 원숭이" 촬영장에 나타났다.

안달루시아의 원숭이는 제목의 원숭이 요소와 지명을 살린 유효한 의미 번역 후보다. 실험영화 문맥과 제목 형태가 외부 영화 제목을 연상시키지만 이번 로컬 파일 검토는 그 외부 전거를 확인하지 않았다. 따라서 공식 한국어 영화 제목 또는 확인된 패러디 번역이라고 승인할 수 없다. Monkey가 나타나기 전부터 촬영 중이던 작품이고 이후 각본에 추가된다는 순서는 초안이 보존한다.

- 대안 A: "안달루시아의 원숭이"
  - 영향: 원문 제목의 의미와 원숭이 장치를 직접 전달한다. 외부 전거를 확정하지 않는 후보로 유지한다.
  - 권고: 현 단계에서 가장 설명 가능한 후보. 제목 선택은 사람 검토 대상.
- 대안 B: 원문 제목 "Un Singe Andalusia"를 검토용으로 유지
  - 영향: 불확실한 제목 현지화를 유보하지만 한국어 완성 문구가 아니다. 이는 검토용 대안이며 런타임 잔류 영어의 승인이나 삽입 허가가 아니다.
  - 권고: 전거 확인 뒤 결정을 원할 때의 보류안.

필요한 결정: 가상 제목의 한국어 문구를 선택하고 외부 전거 검증 여부를 구분해 기록한다. 실제 영화의 다른 동물 이름으로 교체하지 않는다.

## 전 단위 재검토

### chi_bio_context_002/display_name
- 현재 문구: 손오공
- 문구 변경: 없음
- 변경 필드: supersedes_wording_id, wording_id
- 연결: `bio-chi-draft-001:display_name` → `bio-chi-draft-002:display_name`
- 판단: 원문 Monkey는 현재 매뉴얼 근거 이름 초안의 손오공과 일치한다. 이는 이름에 한정된 대응이며 서유기 설정의 수입 권한이 아니다.

### chi_bio_context_002/age_label
- 현재 문구: 나이:
- 문구 변경: 없음
- 변경 필드: supersedes_wording_id, wording_id
- 연결: `bio-chi-draft-001:age_label` → `bio-chi-draft-002:age_label`
- 판단: Age:의 항목 기능과 콜론이 유지된다.

### chi_bio_context_002/age_value
- 현재 문구: 1,000세 이상.
- 문구 변경: 없음
- 변경 필드: supersedes_wording_id, wording_id
- 연결: `bio-chi-draft-001:age_value` → `bio-chi-draft-002:age_value`
- 판단: 1,000+를 1,000세 이상으로 옮겨 고정된 정확한 나이 1,000세로 줄이지 않는다.

### chi_bio_context_002/born_label
- 현재 문구: 출생:
- 문구 변경: 없음
- 변경 필드: supersedes_wording_id, wording_id
- 연결: `bio-chi-draft-001:born_label` → `bio-chi-draft-002:born_label`
- 판단: Born:의 출생 항목이다. 연도나 장소를 새로 채우지 않았다.

### chi_bio_context_002/born_value
- 현재 문구: 자신의 해.
- 문구 변경: 없음
- 변경 필드: supersedes_wording_id, wording_id
- 연결: `bio-chi-draft-001:born_value` → `bio-chi-draft-002:born_value`
- 판단: Year of Himself의 자기지시 문구가 그대로다. 자체에서 새 문제가 발견되지 않았으며, 인접 Sign 라벨 선택은 bio-chi-review-001:F02로 따로 다룬다.

### chi_bio_context_002/sign_label
- 현재 문구: 별자리:
- 문구 변경: 없음
- 변경 필드: supersedes_wording_id, wording_id
- 연결: `bio-chi-draft-001:sign_label` → `bio-chi-draft-002:sign_label`
- 판단: 001과 문구가 같다. Sign의 십이지 문맥을 별자리로 좁히는 bio-chi-review-001:F02 판단이 그대로 남는다.

### chi_bio_context_002/sign_value
- 현재 문구: 원숭이.
- 문구 변경: 없음
- 변경 필드: supersedes_wording_id, wording_id
- 연결: `bio-chi-draft-001:sign_value` → `bio-chi-draft-002:sign_value`
- 판단: 원숭이라는 띠의 값은 그대로 맞다. 라벨과 묶어서 bio-chi-review-001:F02 판단이 남는다.

### chi_bio_context_002/hobbies_label
- 현재 문구: 취미:
- 문구 변경: 없음
- 변경 필드: supersedes_wording_id, wording_id
- 연결: `bio-chi-draft-001:hobbies_label` → `bio-chi-draft-002:hobbies_label`
- 판단: Hobbies:의 기능이 유지된다.

### chi_bio_context_002/hobbies_value
- 현재 문구: 속임수, 마술, 아랫도리에서 벌레 떼기.
- 문구 변경: 없음
- 변경 필드: supersedes_wording_id, wording_id
- 연결: `bio-chi-draft-001:hobbies_value` → `bio-chi-draft-002:hobbies_value`
- 판단: 속임수·마술이라는 능력 뒤에 아랫도리에서 벌레를 떼는 저속한 몸단장 동작을 둔 급전환이 보존된다. nether regions를 저승으로 오독하지 않는다. 벌레의 종이나 구체적 성기 명칭을 추가하지 않았다.

### chi_bio_context_002/possession_label
- 현재 문구: 세상에서 가장 소중한 소유물:
- 문구 변경: 없음
- 변경 필드: supersedes_wording_id, wording_id
- 연결: `bio-chi-draft-001:possession_label` → `bio-chi-draft-002:possession_label`
- 판단: Worldly possession의 소유물 항목과 가장 소중하다는 평가가 보존된다. 긴 명사형 문체는 미승인 문체 판단이며 길이만으로 줄이지 않는다.

### chi_bio_context_002/possession_value
- 현재 문구: 마법의 지팡이.
- 문구 변경: 없음
- 변경 필드: supersedes_wording_id, wording_id
- 연결: `bio-chi-draft-001:possession_value` → `bio-chi-draft-002:possession_value`
- 판단: Magical staff는 이름 없는 마법의 지팡이다. 여의봉이라는 고유 명칭을 추가하지 않았다.

### chi_bio_context_002/life_history_label
- 현재 문구: 살아온 이야기:
- 문구 변경: 없음
- 변경 필드: supersedes_wording_id, wording_id
- 연결: `bio-chi-draft-001:life_history_label` → `bio-chi-draft-002:life_history_label`
- 판단: Life History를 살아온 이야기로 옮긴 후보다. 영화 경력과 별도 생애 항목을 유지한다.

### chi_bio_context_002/life_history_value
- 현재 문구: 아득히 먼 옛날, 산신은 동물 왕국의 모든 생물을 성대한 잔치에 초대했다. 하지만 동물 11마리와 손오공만 나타났다. 산신은 참석한 동물들에게 상으로 각자의 이름을 딴 해를 하나씩 주었다. 손오공은 술에 취해 산신이 가장 아끼는 식탁보에 오줌을 쌌다. 격분한 산신은 손오공을 불사신으로 만들어, 손오공이 저지른 일을 "반성할 시간을 아주 넉넉히" 주었다.
- 문구 변경: 있음
- 변경 필드: draft_prose, questions, supersedes_wording_id, wording_id
- 연결: `bio-chi-draft-001:life_history_value` → `bio-chi-draft-002:life_history_value`
- 판단: 001에서 지적한 자신이의 지시 대상 모호함이 손오공이라는 명시적인 주어로 해소됐다. 영생을 주는 주체는 산신, 잘못하고 반성하는 주체는 손오공이다. 같은 문장에서 손오공이 반복되는 점은 명료화를 위한 작은 문체 비용이며 새 의미 오류가 아니다.

### chi_bio_context_002/film_history_label
- 현재 문구: 영화 경력:
- 문구 변경: 없음
- 변경 필드: supersedes_wording_id, wording_id
- 연결: `bio-chi-draft-001:film_history_label` → `bio-chi-draft-002:film_history_label`
- 판단: Film History의 영화 이력 기능을 유지한다. 생애 항목과 혼동하지 않는다.

### chi_bio_context_002/film_history_value
- 현재 문구: 어느 날 손오공은 팅의 초기 실험 단편영화 "안달루시아의 원숭이" 촬영장에 나타났다. 그때까지 팅은 살아 있는 배우를 단 한 명도 쓰지 않았다. 초기 편집본은 진흙 웅덩이가 햇볕에 말라 먼지가 되는 장면뿐이었다. 팅은 손오공의 등장을 징조로 받아들이고 그를 각본에 넣었다. 이후 손오공은 팅의 영화적 상징 체계에서 빠질 수 없는 존재가 되었다.
- 문구 변경: 없음
- 변경 필드: supersedes_wording_id, wording_id
- 연결: `bio-chi-draft-001:film_history_value` → `bio-chi-draft-002:film_history_value`
- 판단: 전체 영화 경력 문단을 다시 읽어 각본 추가 시점·무생물 실험영화 농담·상징 체계의 사실이 그대로임을 확인했다. 가상 제목과 그 전거의 미승인 판단 bio-chi-review-001:F03은 남는다.

## 경계

문단 초안 길이를 한 런타임 행으로 간주하지 않는다. 원문 행 수 또는 관측 폭을 이유로 번역을 자동 축약하지 않는다. 실제 한국어 행 배치, 글리프·인코딩, 측정 폭, 스크롤 도달, 런타임 표시는 이번 파일 검토로 확인되지 않았다.

- 원문·초안001/002·기존 검토001·이름 자료·INF·JAM·폰트·ISO를 수정하지 않았다.
- UI·에뮬레이터·창·포커스·입력 조작을 하지 않았다.
- 사람의 문구·배치·표시 승인, 실제 런타임 검증, 배포 자격, 빌드 선택은 모두 미부여다.
- 새 사실 오류는 발견하지 않았지만 독립 검토만으로 문구나 제품이 승인되는 것은 아니다.
