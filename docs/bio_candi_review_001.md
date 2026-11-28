# Candi Roll biography draft 001 independent review

**Independent review complete. Wording, terminology, human approval, layout and runtime remain unapproved. Not a product input.**

Reviewed 13/13 logical units and the complete filmography paragraph. Source coverage: 49 physical rows = 33 text-bearing rows + 16 structural rows. No draft, source, existing report or game asset was changed.

## Evidence baseline

- Draft: `workspace/text/translation/bio_candi_draft_001.json`
  - SHA-256: `892d4dcdd721cc24e993bdfb68465ad5f7220cf510d645edf7b4f08bb8a1ce79`
- Context: `work/analysis/character_bio_context_001.json`
  - SHA-256: `a3904392a1a7c75bbdff4062e20a48e21538ecbd328edbc94a6fa4add58e6667`
- Protected source: `workspace/text/source/frontend_en_longtext_001.json`
  - SHA-256: `d69e1fe98619208069358ccc2ac28f4526df8332c21780d7bade09e70d77478f`
- Consumer report: `docs/character_bio_consumer_001.md`
  - SHA-256: `21094c7a2cbd8fd2782e57cdaf6ff8ca6cd12d028720068c5b04585ad27e8d75`
- Consumer JSON SHA-256: `e56de2b9b97dfdd445ebfde8ba6be418586d64843977a7d2ab780d717eea7a2c`
- Name-draft SHA-256: `086a0d2027358fb0ff2b1b69e1fdb5f47db2e73059d01a4375574352f0489764`

## Result and priority

Current age 22, career beginning at five, Tammy as a role, the film-only possession story, perpetual dampness and never-released status are preserved. Revise the overly narrow **출연 영화:** label, clarify the dense T-shirt sentence, and recover the final **starred** meaning rather than only 출연. **영화 경력:** and **여러 편의 운동 및 자기계발 비디오에서도 주연을 맡았다** are unselected recommendations. **성질머리 피트니스** remains an explicit adaptation proposal.

## All 13 unit decisions

No factual issue identified is a bounded review observation, not approval. Every unit remains ineligible. Source/raw identity for each ID was checked independently; exact source/control text and reviewed prose are retained in the companion review JSON.

### 1. `candi_bio_context_001/display_name`

- Reviewed prose: 캔디 롤
- Result: `no_factual_issue_identified`
- Review: Candi Roll과 캔디 롤의 연결 및 띄어쓰기는 기존 매뉴얼 증거와 일치한다. SPANKY 내부 키를 이름으로 쓰지 않았다.
- Findings: C-NAME

### 2. `candi_bio_context_001/age_label`

- Reviewed prose: 나이:
- Result: `no_factual_issue_identified`
- Review: Age 라벨의 의미와 콜론을 유지한다.
- Findings: None specific; general approval/layout gates still apply.

### 3. `candi_bio_context_001/age_value`

- Reviewed prose: 22세.
- Result: `no_factual_issue_identified`
- Review: 22를 현재 프로필 나이22세로 명시한다. 배우 생활을 시작한 다섯 살과 혼동하지 않는다.
- Findings: None specific; general approval/layout gates still apply.

### 4. `candi_bio_context_001/born_label`

- Reviewed prose: 출생:
- Result: `no_factual_issue_identified`
- Review: Born과 토끼띠가 연결되고 출생연도나 장소를 추가하지 않는다.
- Findings: None specific; general approval/layout gates still apply.

### 5. `candi_bio_context_001/born_value`

- Reviewed prose: 토끼띠.
- Result: `no_factual_issue_identified`
- Review: Year of the Rabbit의 토끼띠를 보존한다. 실제 출생연도 계산은 하지 않는다.
- Findings: None specific; general approval/layout gates still apply.

### 6. `candi_bio_context_001/sign_label`

- Reviewed prose: 별자리:
- Result: `no_factual_issue_identified`
- Review: Aquarius가 뒤따르므로 별자리로 해석한 것이 맞다.
- Findings: None specific; general approval/layout gates still apply.

### 7. `candi_bio_context_001/sign_value`

- Reviewed prose: 물병자리.
- Result: `no_factual_issue_identified`
- Review: Aquarius의 물병자리이며 토끼띠와 별개 속성으로 유지한다.
- Findings: None specific; general approval/layout gates still apply.

### 8. `candi_bio_context_001/hobbies_label`

- Reviewed prose: 취미:
- Result: `no_factual_issue_identified`
- Review: 세 가지 Hobbies를 묶는 라벨 기능을 유지한다.
- Findings: None specific; general approval/layout gates still apply.

### 9. `candi_bio_context_001/hobbies_value`

- Reviewed prose: 롤러스케이트 데이트, 친목 다지기, 요요 놀이.
- Result: `needs_human_semantic_judgment`
- Review: 롤러스케이트 데이트와 요요 놀이가 보존된다. schmoozing을 친목 다지기로 옮기면 사교적 수다/환심을 사려는 뉘앙스가 중립적으로 약해질 수 있다. 특정 목적이나 상대는 추가하지 않았다.
- Findings: C-HOBBY

### 10. `candi_bio_context_001/possession_label`

- Reviewed prose: 세상에서 가장 소중한 소유물:
- Result: `no_factual_issue_identified`
- Review: 최상급과 소유물 범주를 유지하고 Shao와 동일한 라벨을 쓴다. 물질적/세속적 뉘앙스는 문체 판단 영역이다.
- Findings: C-VOICE

### 11. `candi_bio_context_001/possession_value`

- Reviewed prose: 요요, 롤러스케이트, 작은 검은 수첩.
- Result: `needs_human_semantic_judgment`
- Review: 요요와 롤러스케이트 및 작은 검은 수첩이라는 물건은 유지한다. 영어 little black book의 관용적 연락처/데이트 암시는 한국어 직역에서 약해진다. 특정 연락 대상이나 내용까지 단정할 수는 없다.
- Findings: C-BOOK

### 12. `candi_bio_context_001/film_history_label`

- Reviewed prose: 출연 영화:
- Result: `revision_recommended`
- Review: 출연 영화는 영화 목록처럼 읽히지만 이어지는 문단에는 운동/자기계발 비디오도 포함된다. 경력을 설명하는 중립적 라벨이 더 적절하다.
- Findings: C-LABEL

### 13. `candi_bio_context_001/film_history_value`

- Reviewed prose: 캔디는 불과 다섯 살 때 "꼬마 태미와 마법의 버섯"에 주연으로 출연하며 배우 생활을 시작했다. 이 영화에서 태미(캔디)는 동네 히피의 정원에 우연히 발을 들인다. 최신 장편영화 "여대생 사교클럽 도살장"에서는 언제나 축축함을 유지하는 영문 모를 힘을 지닌 귀신 들린 티셔츠를 입은 룸메이트들이 귀신에 들린다. 이 작품은 제작 과정이 난항을 겪었고, 끝내 개봉되지 않았다. 캔디는 운동 및 자기계발 비디오에도 여러 편 출연했는데, 크게 성공한 "성질머리 피트니스: 분노 조절과 탄탄한 복근"도 그중 하나다.
- Result: `revision_recommended`
- Review: 주요 사건과 인물 관계는 보존하지만 티셔츠 수식이 과밀하며 마지막 starred가 단순 출연으로 약해졌다. Hissyfitness 의역은 선택이 필요한 제안이다.
- Findings: C-SENTENCE, C-STAR, C-TITLES, C-NAME, C-VOICE

## Complete filmography paragraph review

- **Current age versus debut age** (pass): 현재 프로필 22세와 다섯 살에 시작한 배우 경력이 분리된다. 임의의 출생연도/현재 연도는 추가하지 않는다.
- **Tiny Tammy role and garden** (pass): 캔디가 태미 역으로 주연한 영화이고 동네 히피의 정원에 들어간다. 우연히 발을 들인다는 wanders into의 자연스러운 표현 후보이며 초자연적 이동을 만들지 않는다.
- **Magic Mushroom implication boundary** (pass): 마법의 버섯이라는 제목과 히피 정원 암시는 남지만 섭취, 취함, 중독 또는 실제 배우의 약물 사용을 추가하지 않는다.
- **Most recent feature and roommates** (pass_with_readability_candidate): 최신 장편영화의 룸메이트들이 티셔츠를 입고 귀신에 들리는 영화 속 이야기다. 배우 캔디의 실제 빙의라고 쓰지 않았다. 수식 구조와 입었을 때의 인과는 두 문장으로 더 명확하게 할 수 있다.
- **Haunted T-shirt perpetual dampness** (pass_with_readability_candidate): 귀신 들린 티셔츠가 항상 축축함을 유지하는 설명 불가능한 힘을 지닌다는 뜻을 보존한다. 영구적 속성을 일시적인 젖음으로 약화하지 않는다.
- **Production trouble and never released** (pass): 제작 과정 난항과 끝내 개봉되지 않은 결과를 유지한다. 단순 연기/개봉 예정으로 바꾸지 않는다. 개봉은 feature의 자연스러운 표현이지만 영어 released보다 극장 개봉을 강하게 떠올리므로 매체 범위에 민감하면 공개된 적 없다도 미선택 대안이다.
- **Exercise and self-help videos** (partial_fidelity_candidate): 여러 편, 운동/자기계발, 크게 성공한 특정 비디오를 유지한다. 감독/제작자로 바꾸지는 않았지만 starred의 주연 의미가 단순 출연으로 약해진다.
- **Whole-paragraph chronology and titles** (pass_with_unapproved_adaptation): 유년기 데뷔작 → 최신 장편 → 비디오 활동이라는 원문 정보 순서를 유지한다. 비디오 활동의 정확한 연대는 만들지 않는다. 세 제목은 한 묶음씩 유지되며 성질머리 피트니스는 명시된 의역 제안이다.

## Findings, options and recommendations

### C-LABEL: scope_and_label_issue

- Source evidence: Film History: followed by features and exercise/self-help videos
- Affected IDs: candi_bio_context_001/film_history_label
- Assessment: 출연 영화:는 영화 제목 목록처럼 읽혀 마지막의 여러 비디오 활동을 범위 밖으로 밀어낸다. 원문의 Film History도 넓은 경력 문단의 표제다.
- Unselected options: 영화 경력: / 영상 활동 경력:
- Recommendation: 공통 라벨인 영화 경력:을 우선 검토한다. 영상 활동 경력:은 범위를 명료화하는 더 적극적인 의역이므로 별도 판단 대상이다.
- Human decision: not received. No option selected, no draft changed.

### C-SENTENCE: readability_candidate

- Source evidence: roommates become possessed when wearing a haunted t-shirt that has inexplicable powers of perpetual dampness
- Affected IDs: candi_bio_context_001/film_history_value
- Assessment: 현재 문장은 핵심 사실을 담지만 힘을 지닌/귀신 들린/입은이라는 수식이 연속되어 룸메이트와 티셔츠의 속성을 한 번에 파악하기 어렵다. 언제나 축축함을 유지한다는 힘은 티셔츠에 연결되며 영화 속 룸메이트가 빙의한다.
- Unselected options: 현재 문장을 유지하되 사람이 가독성을 검토 / 룸메이트가 티셔츠를 입어 빙의하는 내용과 티셔츠의 영원한 축축함을 두 문장으로 구분
- Recommendation: 두 문장 구분을 권고한다. 배우 본인의 실제 빙의, 여러 개의 티셔츠라는 수량 단정, 새로운 저주 원인/해결책은 추가하지 않는다.
- Human decision: not received. No option selected, no draft changed.

### C-STAR: source_fidelity_candidate

- Source evidence: Candi also starred in several exercise and self-help videos
- Affected IDs: candi_bio_context_001/film_history_value
- Assessment: 첫 영화의 starred는 주연으로 명시했지만 마지막의 starred는 여러 편 출연으로만 옮겨 주연/주요 출연자라는 의미가 약해진다. 감독/제작자로 바꾼 오류는 없다.
- Unselected options: 캔디는 여러 편의 운동 및 자기계발 비디오에서도 주연을 맡았다. / 주연 출연의 의미를 보존하는 다른 문장
- Recommendation: 주연을 맡았다는 의미를 복원하는 수정을 권고한다. 이 보고서에서는 초안을 바꾸지 않는다.
- Human decision: not received. No option selected, no draft changed.

### C-HOBBY: lexical_and_voice_decision

- Source evidence: Roller-dating, schmoozing, yo-yo-ing.
- Affected IDs: candi_bio_context_001/hobbies_value
- Assessment: 친목 다지기는 schmoozing의 사교적 수다/환심 사기보다 중립적이다. 아첨이라고 고정하면 반대로 부정성이 세질 수 있다. Roller-dating의 롤러스케이트 맥락은 소유물과 캐릭터와 맞는다.
- Unselected options: 친목 다지기 유지 / 사람들과 어울려 수다 떨기 / 환심 사기를 강조하는 의역은 별도 검토
- Recommendation: 구체적 사교 목적을 발명하지 않는 범위에서 중립성과 익살의 강도를 고른다. 단어 존재 검사로 오류 판정하지 않는다.
- Human decision: not received. No option selected, no draft changed.

### C-BOOK: idiom_decision

- Source evidence: little black book
- Affected IDs: candi_bio_context_001/possession_value
- Assessment: 작은 검은 수첩은 물건의 겉모습을 보존하지만 관용적인 연락처 수첩이라는 암시는 잘 드러나지 않는다. 연인 명단/전화번호의 구체적 내용은 원문에 직접 적혀 있지 않다.
- Unselected options: 작은 검은 수첩 유지 / 검은 연락처 수첩
- Recommendation: 관용 의미를 드러낼지 사람이 결정한다. 애인 명단처럼 대상을 특정하거나 수첩 내용에 대한 새 사실을 추가하지 않는다.
- Human decision: not received. No option selected, no draft changed.

### C-TITLES: title_adaptation_decision

- Source evidence: Tiny Tammy and the Magic Mushroom / Sorority Slaughterhouse / Hissyfitness: Anger Management and Shapely Abs
- Affected IDs: candi_bio_context_001/film_history_value
- Assessment: 꼬마 태미와 마법의 버섯 및 여대생 사교클럽 도살장은 기본 뜻을 보존하나 영문의 두운은 약해진다. 성질머리 피트니스는 hissy fit/fitness 결합을 풀어 익살을 살리는 명시적 의역 제안이다. 성질머리는 순간적 짜증보다 성향을 강조하며 탄탄한 복근은 shapely의 보기 좋은 모양을 운동 어법으로 바꾼다.
- Unselected options: 성질머리 피트니스: 분노 조절과 탄탄한 복근 유지 / 음차 중심 제목과 직역 부제를 별도 비교하되 언어유희 손실을 명시
- Recommendation: 현행 의역은 타당한 검토안이나 공식 제목/승인 표현이 아니다. Tiny/태미와 Sorority/도살장 의미를 유지하고 두운 손실을 허용할지 사람이 선택한다.
- Human decision: not received. No option selected, no draft changed.

### C-NAME: terminology_decision

- Source evidence: Candi Roll / Candi / Tammy (Candi)
- Affected IDs: candi_bio_context_001/display_name, candi_bio_context_001/film_history_value
- Assessment: 캔디 롤과 캔디는 기존 한국어 매뉴얼 증거에 맞는다. 태미는 그 배우가 맡은 영화 속 배역의 별도 음차안이다. 태미(캔디)는 원문 괄호를 따르지만 태미 역을 맡은 캔디라는 관계를 독자가 읽어야 한다.
- Unselected options: 현행 태미(캔디) 유지 / 태미 역의 캔디처럼 배역 관계를 명시
- Recommendation: 배우 이름을 태미로 대체하지 않는다. 태미의 공식 한국어 표기를 확인했다고 주장하지 않는다.
- Human decision: not received. No option selected, no draft changed.

### C-VOICE: narrator_register_decision

- Source evidence: Third-person mock actress biography
- Affected IDs: candi_bio_context_001/hobbies_value, candi_bio_context_001/possession_label, candi_bio_context_001/film_history_value
- Assessment: 속성 목록과 평서형 배우 약력의 어조가 Shao와 대체로 일치한다. 불과 다섯 살은 tender age의 어린 나이 강조이며, 영문 모를/끝내는 원문의 기괴함과 미공개 결과에 맞는다. 배우의 직접 발화나 존대 관계를 새로 만들지 않았다.
- Unselected options: 현재 제3자 평서체 유지 / 제3자 평서체를 유지하며 긴 문장만 나눔
- Recommendation: 전체를 과장된 광고문이나 인물의 자기소개로 바꾸지 않고 현재 문체를 기본 검토안으로 삼는다. 목소리 승인은 별도다.
- Human decision: not received. No option selected, no draft changed.

## Source protection and consumer boundary

Independent byte/JSON checks passed: draft baseline/context/name hashes, all 13 unit IDs and ordered links, all raw ranges and hashes, exact source snapshot equality, row/segment offsets and decoded text, original BOM/CRLF/blank rows, and original INF bytes against the actual front_end_en.group slice. Every physical row is covered exactly once by the text groups or structural rows. No producer module was imported or executed. Inputs were hash-rechecked after creation; outputs were read back and parsed.

The older context JSON remains a protected snapshot with unresolved-parser notes. The newer hash-bound consumer report establishes the original narrow brace grammar. That new evidence does not approve prose, rewrite the snapshot or authorize reflow.

The game stores physical rows and does not word-wrap these prose paragraphs. Preserve uppercase T style saves, lowercase t restores, style associations, BOM, CRLF and blank rows. The safe bound is 79 UTF-16 payload units plus NUL per row and at most 512 emitted rows, not 79 visible Korean characters as a proven layout capacity. f2 selects FONT_SIMPLE; the existing SYSTEM font work does not prove this path. The 425-wide source rectangle does not establish Korean fit.

Target wrapping, glyph coverage/metrics, geometry, visual presentation, scrolling/end-of-text and actual runtime consumption were not checked. A long logical paragraph is not a single valid row and must not be inserted or automatically shortened from this report. No UI, emulator, window, input or game-asset operation was used.

Existing audited Korean-manual/name reports informed the name comparison; this review did not independently re-render the manual or approve spellings. Consumer disassembly was read as evidence, not rerun. No full-ISO verification is claimed.

## Next step

Keep 001 unchanged. If a separate 002 draft incorporates selected revisions, bind its review to its new hash and recheck the affected units plus the complete paragraph. Human terminology/voice/wording selection and exact target layout/presentation/runtime remain separate gates. No additional biography corpus was drafted.

Companion machine-readable review: `work/analysis/bio_candi_review_001.json`.
