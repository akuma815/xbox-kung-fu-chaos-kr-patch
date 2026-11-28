# 조건부 대사 검토표

이 문서는 원문 검토를 돕는 준비 자료이며 확정 번역·자막·게임 입력이 아닙니다. 직접 듣기 및 사람의 원문 확인은 없었습니다. 모든 항목은 source_verified=false, auditory_review=false, selected_for_build=false, subtitle_eligible=false입니다.

서로 다른 ASR 표기를 다수결·점수·문법·줄거리로 확정하지 않았습니다. 기존 한국어 초안 5개와 보류 3개는 원래 파일 그대로입니다. 아래 문장은 조건이 확인될 때만 검토할 후보입니다. 세부 출처·정확한 기계 문자열·모델 버전·입력 해시는 hypotheses.json에 있습니다.

## 도입부
### INTRO-002-COMEBACK

**기계 원문(표기 그대로):**
- medium.en: ' I make comeback with kung-fu chaos!'

**조건:** Only if the focused phrase is confirmed as a comeback announcement with Kung Fu Chaos as the work/vehicle. This drafts only the focused phrase, not the preceding Stupid actors, for today.

**한국어 조건부 후보:** 나는 쿵푸 카오스로 복귀한다!

**검토 질문 / 한계:** Confirm comeback versus combat and the relationship of with Kung Fu Chaos. 쿵푸 카오스 is a provisional transliteration here, not an approved new Korean title. Large-v3 trailing The is retained in its provenance only as a comparison-window overlap, not a new utterance.

### INTRO-002-COMBAT

**기계 원문(표기 그대로):**
- small.en: ' I make combat with Kung Fu Chaos!'
- large-v3: ' I make combat with Kung Fu Chaos. The'

**조건:** If combat is the actual source word.

**한국어 조건부 후보:** 보류 (null)

**검토 질문 / 한계:** The machine string I make combat with Kung Fu Chaos does not establish whether with identifies an opponent, collaborator, means, or a work title. Do not turn it into a new claim that the director fights someone or makes an action film. Review the actual verb phrase and with relationship.

**어휘 비교용, 문장 아님:** {"combat": "전투 / 싸움 (어휘 뜻만, 문장 번역 아님)"}

### INTRO-003-CLAN

**기계 원문(표기 그대로):**
- medium.en: ' The star will fight, mysterious clan of ninjas, many will perish in picturesque agony.'
- large-v3: ' The star will fight, mysterious clan of ninja. Many will perish in picturesque agony.'

**조건:** Only if clan names the opponent of the star, ninja/ninjas denotes that collective, and the following many will perish in picturesque agony wording and linkage are confirmed.

**한국어 조건부 후보:** 주인공은 수수께끼의 닌자 일족과 싸우고, 많은 이들이 그림 같은 고통 속에 죽어 갈 거다.

**검토 질문 / 한계:** The machine punctuation does not itself establish the clause relation. Confirm star, opponent, many, in and picturesque agony as well as clan. Many is not reassigned specifically to ninjas. ninja versus ninjas stays unresolved: Korean 닌자 일족 need not assert a headcount, so no artificial second Korean wording is added. If singular ninja means one specific person, this draft does not apply and must be held. Comic imagery is kept literally, not replaced with a new gag.

### INTRO-003-PLAN

**기계 원문(표기 그대로):**
- small.en: ' The star will fight, mysterious plan of ninja, many will perish in picturesque agony!'

**조건:** If plan of ninja is the actual wording.

**한국어 조건부 후보:** 보류 (null)

**검토 질문 / 한계:** Plan suggests a plan rather than a clan, but The star will fight, mysterious plan of ninja does not settle the grammatical relation or whether ninja is singular/collective. Do not repair the English to fight against a ninja plot, or make many refer to an invented group.

**어휘 비교용, 문장 아님:** {"mysterious plan of ninja": "닌자의 수수께끼 같은 계획 (명사구 뜻만, 문장 관계·수 미확정)"}

### INTRO-008-ON

**기계 원문(표기 그대로):**
- medium.en: ' That means turn on the lights, idiot!'
- large-v3: ' That means turn on the lights, idiot.'

**조건:** Only if turn on the lights and the remaining sentence are confirmed.

**한국어 조건부 후보:** 불을 켜라는 뜻이야, 이 멍청아!

**검토 질문 / 한계:** Retains the instruction to switch on the lights and idiot. Do not add all, threats, or actions. The earlier 라이트! cue remains unchanged.

### INTRO-008-ALL

**기계 원문(표기 그대로):**
- small.en: ' That means turn all the lights, idiot!'

**조건:** If all is actually spoken in That means turn all the lights, idiot!

**한국어 조건부 후보:** 보류 (null)

**검토 질문 / 한계:** All indicates totality, but turn all the lights lacks the operation/direction needed to distinguish switch on, switch off, or physically turn. Do not insert on from the competing branch or translate as 불을 다 켜.

**어휘 비교용, 문장 아님:** {"all the lights": "모든 조명 (범위만; 동작 미확정)"}

## 4성 엔딩

01과 02는 번갈아 선택되는 대체 대사입니다. 이어 붙이지 않습니다.

### ENDING-01-JOKE-HOLD

**기계 원문(표기 그대로):**
- medium.en: ' That was amazing! Get it? AMAZING!'

**조건:** The single machine hypothesis is That was amazing! Get it? AMAZING!; no alternate source word has been established.

**한국어 조건부 후보:** 보류 (null)

**검토 질문 / 한계:** Confirm the opening and especially the final word, whether repetition is the joke or another sound/word is intended, and what Get it? refers to. ASR capitals are not audible emphasis evidence. No invented Korean pun, phonetic repair, or claim that a maze pun is present. Hold the whole Korean line until the joke/source is understood.

### ENDING-02-GOLD

**기계 원문(표기 그대로):**
- medium.en: " You took almost all the gold! Now give it back! It's mine!"

**조건:** Only if the entire single-pass machine wording is confirmed and gold denotes gold rather than a separately established named reward.

**한국어 조건부 후보:** 금을 거의 다 가져갔군! 이제 돌려줘! 내 거야!

**검토 질문 / 한계:** Retains almost all (거의 다), the return command, and first-person ownership (내 거야). Does not change almost all to all, gold to money/medals, or took to stole. Korean omits You without deciding singular versus plural. Brisk director-like voice is proposed, not heard or approved.

## 다음 검토의 범위

실제 원문의 단어·문장 관계·농담을 확인한 뒤 해당 조건이 성립하는지 판단합니다. 분기 확인만으로 번역 적격·빌드 선택으로 바뀌지 않습니다. 별도 의미·말투 검토와 실제 자막 경로 검증이 필요합니다. 이 작업에서는 음성 재생, 새 ASR, 외부 전송, 게임·원본 수정, 타이틀 소재 접근을 하지 않았습니다.
