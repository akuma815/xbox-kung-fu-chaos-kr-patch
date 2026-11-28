# Shao Ting biography draft 001 independent review

**Independent review complete. Wording, terminology, human approval, layout and runtime remain unapproved. Not a product input.**

Reviewed 13/13 logical units and the complete filmography paragraph. Source coverage: 48 physical rows = 32 text-bearing rows + 16 structural rows. No draft, source, existing report or game asset was changed.

## Evidence baseline

- Draft: `workspace/text/translation/bio_shao_draft_001.json`
  - SHA-256: `5e0aec5cda65f92ff9f338e7a174eb856ecd7be753cebb0c86b4e9350dea3709`
- Context: `work/analysis/character_bio_context_001.json`
  - SHA-256: `a3904392a1a7c75bbdff4062e20a48e21538ecbd328edbc94a6fa4add58e6667`
- Protected source: `workspace/text/source/frontend_en_longtext_001.json`
  - SHA-256: `d69e1fe98619208069358ccc2ac28f4526df8332c21780d7bade09e70d77478f`
- Consumer report: `docs/character_bio_consumer_001.md`
  - SHA-256: `21094c7a2cbd8fd2782e57cdaf6ff8ca6cd12d028720068c5b04585ad27e8d75`
- Consumer JSON SHA-256: `e56de2b9b97dfdd445ebfde8ba6be418586d64843977a7d2ab780d717eea7a2c`
- Name-draft SHA-256: `086a0d2027358fb0ff2b1b69e1fdb5f47db2e73059d01a4375574352f0489764`

## Result and priority

The four-film structure and all high-risk factual relations are preserved. The material revision recommendation is the label **출연·제작 영화:**, which adds actor/production duties not stated by Film History. **영화 경력:** is a recommended but unselected alternative. Award category, full names, king identity and plot facts are intact; names, titles, voice and wordplay still require human selection.

## All 13 unit decisions

No factual issue identified is a bounded review observation, not approval. Every unit remains ineligible. Source/raw identity for each ID was checked independently; exact source/control text and reviewed prose are retained in the companion review JSON.

### 1. `shao_bio_context_001/display_name`

- Reviewed prose: 샤오 팅
- Result: `no_factual_issue_identified`
- Review: Shao Ting과 샤오 팅의 연결은 기존 한국어 매뉴얼 증거와 일치한다. 띄어쓰기도 유지했다. 이 검토가 이름을 승인하지는 않는다.
- Findings: S-NAME

### 2. `shao_bio_context_001/age_label`

- Reviewed prose: 나이:
- Result: `no_factual_issue_identified`
- Review: Age의 라벨 기능과 콜론을 유지한다. 나이의 수치를 요구하도록 농담을 고치지 않는다.
- Findings: None specific; general approval/layout gates still apply.

### 3. `shao_bio_context_001/age_value`

- Reviewed prose: 중년의 위기.
- Result: `no_factual_issue_identified`
- Review: Mid-life crisis를 중년의 위기로 옮겨 나이 대신 상태를 답하는 농담을 유지한다. 실제 나이나 진단을 추가하지 않는다.
- Findings: S-VOICE

### 4. `shao_bio_context_001/born_label`

- Reviewed prose: 출생:
- Result: `no_factual_issue_identified`
- Review: Born을 출생으로 두고 아래의 쥐띠와 연결한다. 임의의 출생연도나 출생지로 바꾸지 않는다.
- Findings: None specific; general approval/layout gates still apply.

### 5. `shao_bio_context_001/born_value`

- Reviewed prose: 쥐띠.
- Result: `no_factual_issue_identified`
- Review: Year of the Rat에 대응하는 쥐띠다. 처녀자리와 구분하며 특정 연도를 추산하지 않는다.
- Findings: None specific; general approval/layout gates still apply.

### 6. `shao_bio_context_001/sign_label`

- Reviewed prose: 별자리:
- Result: `no_factual_issue_identified`
- Review: 뒤따르는 Virgo가 서양 별자리이므로 별자리라는 기능 해석이 맞는다.
- Findings: None specific; general approval/layout gates still apply.

### 7. `shao_bio_context_001/sign_value`

- Reviewed prose: 처녀자리.
- Result: `no_factual_issue_identified`
- Review: Virgo를 처녀자리로 옮겼고 쥐띠와 혼동하지 않는다.
- Findings: None specific; general approval/layout gates still apply.

### 8. `shao_bio_context_001/hobbies_label`

- Reviewed prose: 취미:
- Result: `no_factual_issue_identified`
- Review: Hobbies의 기능과 세 가지 취미의 범위를 유지한다.
- Findings: None specific; general approval/layout gates still apply.

### 9. `shao_bio_context_001/hobbies_value`

- Reviewed prose: 남 비판하기, 치료받기, 여자 밝히기.
- Result: `needs_human_semantic_judgment`
- Review: 비판의 대상인 남, 치료, 여성 편력이라는 세 요소가 남는다. 치료 종류를 단정하지 않은 점은 적절하다. 여자 밝히기의 구어성 및 행위보다 성향에 무게를 둔 정도는 어조 선택이다.
- Findings: S-HOBBY, S-VOICE

### 10. `shao_bio_context_001/possession_label`

- Reviewed prose: 세상에서 가장 소중한 소유물:
- Result: `no_factual_issue_identified`
- Review: Most Valuable Worldly Possession의 최상급과 소유물 범주를 유지한다. 세상에서라는 표현이 worldly의 물질적/세속적 뉘앙스를 모두 전달하는지는 낮은 영향의 문체 선택이며 짧게 고칠 기술적 근거는 없다.
- Findings: S-VOICE

### 11. `shao_bio_context_001/possession_value`

- Reviewed prose: "최고의 자막 색상 선정" 부문 원더링 아이 영화상.
- Result: `needs_human_semantic_judgment`
- Review: 수상 부문은 자막 색상 선정으로 정확히 한정된다. 자막 번역상/감독상으로 바꾸지 않았다. 원더링 아이는 미승인 고유명 음차이며 여성 편력과의 말장난을 확정하지 않는다.
- Findings: S-AWARD

### 12. `shao_bio_context_001/film_history_label`

- Reviewed prose: 출연·제작 영화:
- Result: `revision_recommended`
- Review: 출연·제작은 Film History와 Ting의 영화라는 서술에 없는 역할을 덧붙인다. 감독이라는 알려진 맥락도 이 네 영화에서 출연/제작했다는 근거가 되지 않는다.
- Findings: S-LABEL

### 13. `shao_bio_context_001/film_history_value`

- Reviewed prose: 팅의 홍콩 액션 영화에는 줄거리라고는 전혀 없는 "쿵푸 영화: 쿵푸에 관한 영화", 7세기 전사왕 우 팅의 흥망성쇠를 그린 대서사극 "절규하는 주먹: 역사의 전설"이 있다. 우 팅은 모든 백성을 자신과 함께 묻으라는 명령을 내려 제국의 몰락을 자초한다. 또 우아한 만찬이 폭력과 뒤엎어진 그릇들로 끝나는 "부러진 지팡이가 아버지를 집에 붙잡아 두다"와, 귀신 들린 웍을 가진 요리사가 주인공인 아시아 서부극 "불발과 규율의 날개를 단 분노"도 있다.
- Result: `needs_human_semantic_judgment`
- Review: 네 작품과 줄거리 연결, 7세기, 왕/감독 구분, 전 백성 동반 매장 명령과 제국 몰락의 인과가 유지된다. 제목, 이름, 어조는 미승인이다. 상세 문단 검토를 참조한다.
- Findings: S-NAME, S-TITLES, S-VOICE

## Complete filmography paragraph review

- **Four films and original order** (pass): 쿵푸 영화 → 절규하는 주먹 → 부러진 지팡이 → 불발과 규율의 날개를 단 분노로 네 제목과 각 설명을 유지한다.
- **Hong Kong action-film framing** (pass): 팅의 홍콩 액션 영화라는 도입을 유지한다. 아시아 서부극은 네 번째 작품의 장르다.
- **Film 1 no-plot absolute** (pass): 줄거리라고는 전혀 없는으로 no plot whatsoever의 절대적 농담을 유지한다.
- **Film 2 king and century** (pass): 7세기 전사왕 우 팅의 흥망성쇠를 그린 대서사극이다. 감독 샤오 팅과 다른 인물이며 감독이 왕을 연기했다는 진술이 없다.
- **Film 2 decree and downfall** (pass): 모든 백성을 자신과 함께 묻으라는 명령 및 그 명령으로 제국이 몰락한다는 인과가 남는다. 산 채 매장, 집행 완료, 특정 왕조, 사망 시점은 추가하지 않는다. 자초한다는 원문의 인과를 전달한다.
- **Film 3 dinner and bowls** (pass): 우아한 만찬, 폭력, 뒤엎어진 그릇들을 유지한다. 팔이 부러졌다고 하거나 가족관계를 감독에게 전이하지 않는다.
- **Film 4 protagonist and haunting** (pass): 귀신 들린 것은 웍이며 요리사가 주인공이다. 귀신 요리사/귀신 식당으로 바뀌지 않았다.
- **Whole-paragraph referents** (pass_with_unapproved_wording): 두 번째 문장의 우 팅은 직전 영화 줄거리 속 왕을 가리킨다. 또로 셋째/넷째 영화 목록에 돌아오므로 실제 감독 약력과 왕의 일대기를 섞지 않는다. 제목과 팅/우 팅 표기는 별도 승인 대상이다.

## Findings, options and recommendations

### S-LABEL: source_fidelity_issue

- Source evidence: Film History: / Ting's Hong Kong action movies include
- Affected IDs: shao_bio_context_001/film_history_label
- Assessment: 출연·제작 영화:는 원문에 없는 직무를 암시한다. 작성자의 경고 메모는 화면에 보이는 라벨의 추가 의미를 상쇄하지 못한다.
- Unselected options: 영화 경력: / 작품 활동:
- Recommendation: 원문에 가깝고 역할을 추가하지 않는 영화 경력:을 우선 검토한다. 미선택 권고다.
- Human decision: not received. No option selected, no draft changed.

### S-NAME: terminology_decision

- Source evidence: Shao Ting / Ting / Wu T'ing
- Affected IDs: shao_bio_context_001/display_name, shao_bio_context_001/film_history_value
- Assessment: 샤오 팅은 기존 매뉴얼 증거가 있다. 팅은 그 이름의 문맥상 단축형이며 독립된 공식 한국어 단축 표기까지 검증된 것은 아니다. 우 팅은 별개의 영화 속 왕 이름 후보로, 같은 팅 음절 때문에 혼동하지 않도록 문맥을 유지해야 한다.
- Unselected options: 샤오 팅 및 문단의 팅을 유지하고 역할 구분을 유지 / 문단 처음만 샤오 팅으로 풀어 지시 대상을 명확히 함
- Recommendation: 우 팅을 감독의 별명/배역으로 바꾸지 않는다. 인명 전이는 해당 인물과 용례 범위별로 승인받아야 한다.
- Human decision: not received. No option selected, no draft changed.

### S-HOBBY: voice_and_lexical_choice

- Source evidence: Criticizing others, therapy, womanizing.
- Affected IDs: shao_bio_context_001/hobbies_value
- Assessment: 치료받기는 넓은 의미를 유지하며 진단이나 치료 제공자 역할을 만들지 않는다. 여자 밝히기는 여성 편력을 희화화한 말투이지만 실제 반복적 연애 행위보다 성향이 강조된다.
- Unselected options: 남 비판하기, 치료받기, 여자 밝히기. 유지 / 여성 편력의 행위성과 프로필 어조를 함께 검토
- Recommendation: 현재 표현을 사실 오류로 자동 교정하지 않는다. 치료 종류/진단과 불륜 여부를 추가하지 않는 범위에서 사람의 어조 선택을 남긴다.
- Human decision: not received. No option selected, no draft changed.

### S-AWARD: name_and_wordplay_decision

- Source evidence: The Wandering Eye Film Award for "Best Subtitle Color Selection."
- Affected IDs: shao_bio_context_001/possession_value
- Assessment: 자막 색상 선정 부문을 정확히 유지했다. 원더링 아이는 이름을 보존하는 대신 로맨틱한 곁눈질 암시를 거의 전달하지 못한다. womanizing과의 의도된 연결은 가능하지만 확정 증거가 아니다.
- Unselected options: 원더링 아이 영화상과 현행 부문명 유지 / 곁눈질 이미지를 드러내는 상명 의역을 별도 제안하고 검토
- Recommendation: 범주를 자막상/번역상으로 넓히지 않는다. 음차와 의역의 유머 보존 차이를 사람이 선택해야 하며 바람둥이에게 주는 상이라고 단정하지 않는다.
- Human decision: not received. No option selected, no draft changed.

### S-TITLES: title_adaptation_decision

- Source evidence: Kung-Fu Movie: The Movie of Kung-Fu / Screaming Fist: The Legend of History / Broken Cane Keeps Father Home / Fury with Wings of Misfire and Discipline
- Affected IDs: shao_bio_context_001/film_history_value
- Assessment: 네 제목은 네 개의 미승인 번역안이다. 첫 제목의 반복, 둘째의 거창함, 셋째의 지팡이/아버지/집 관계, 넷째의 불발/규율/날개/분노는 남는다. 셋째는 한국어 제목으로 뻣뻣하지만 내용 오류라고 단정할 이유는 없다. 실재 영화 패러디는 확인되지 않았다.
- Unselected options: 현행 직역 성향의 네 제목을 검토 대상으로 유지 / 의도된 우스꽝스러움을 유지하는 개별 제목 다듬기안을 별도로 검토
- Recommendation: 현재 표현을 승인 없이 다듬거나 실재 영화 제목에 맞추지 않는다. 네 제목 각각의 의미와 리듬을 사람이 선택한다.
- Human decision: not received. No option selected, no draft changed.

### S-VOICE: narrator_register_decision

- Source evidence: Third-person labeled mock biography, not dialogue
- Affected IDs: shao_bio_context_001/age_value, shao_bio_context_001/hobbies_value, shao_bio_context_001/possession_label, shao_bio_context_001/film_history_value
- Assessment: 명사형 속성 목록과 한다/있다 서술이 건조한 가짜 약력에 대체로 일관된다. 중년의 위기, 줄거리라고는 전혀 없는, 귀신 들린 웍의 농담이 설명체 과장 없이 남는다. 여자 밝히기의 구어성 및 자초한다의 평가성을 최종 어조와 함께 판단한다.
- Unselected options: 현재 제3자 평서체 유지 / 같은 제3자 평서체 내에서 구어 강도를 조정
- Recommendation: 자기소개/존댓말 대사로 바꾸지 않는다. 건조한 목록식 어조를 우선 권고하지만 승인된 목소리 규칙은 아니다.
- Human decision: not received. No option selected, no draft changed.

## Source protection and consumer boundary

Independent byte/JSON checks passed: draft baseline/context/name hashes, all 13 unit IDs and ordered links, all raw ranges and hashes, exact source snapshot equality, row/segment offsets and decoded text, original BOM/CRLF/blank rows, and original INF bytes against the actual front_end_en.group slice. Every physical row is covered exactly once by the text groups or structural rows. No producer module was imported or executed. Inputs were hash-rechecked after creation; outputs were read back and parsed.

The older context JSON remains a protected snapshot with unresolved-parser notes. The newer hash-bound consumer report establishes the original narrow brace grammar. That new evidence does not approve prose, rewrite the snapshot or authorize reflow.

The game stores physical rows and does not word-wrap these prose paragraphs. Preserve uppercase T style saves, lowercase t restores, style associations, BOM, CRLF and blank rows. The safe bound is 79 UTF-16 payload units plus NUL per row and at most 512 emitted rows, not 79 visible Korean characters as a proven layout capacity. f2 selects FONT_SIMPLE; the existing SYSTEM font work does not prove this path. The 425-wide source rectangle does not establish Korean fit.

Target wrapping, glyph coverage/metrics, geometry, visual presentation, scrolling/end-of-text and actual runtime consumption were not checked. A long logical paragraph is not a single valid row and must not be inserted or automatically shortened from this report. No UI, emulator, window, input or game-asset operation was used.

Existing audited Korean-manual/name reports informed the name comparison; this review did not independently re-render the manual or approve spellings. Consumer disassembly was read as evidence, not rerun. No full-ISO verification is claimed.

## Next step

Keep 001 unchanged. If a separate 002 draft incorporates selected revisions, bind its review to its new hash and recheck the affected units plus the complete paragraph. Human terminology/voice/wording selection and exact target layout/presentation/runtime remain separate gates. No additional biography corpus was drafted.

Companion machine-readable review: `work/analysis/bio_shao_review_001.json`.
