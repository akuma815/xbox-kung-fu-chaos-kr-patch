# GLOBAL 4성 대체 대사 조건부 초안 001

15개 독립 대체 클립의 검토용 초안이다. 연속 대화가 아니다. 모든 원문은 기계 전사 상태이며 직접 청취·사람 최종 승인·자막 적격·빌드 선택·런타임·배포 플래그는 false다.

각 한국어 절은 개별 작성했다. 어색한 영어의 주어·조건·말장난을 상상한 영어로 바꾸지 않았다. 4star_03의 Holy beef!만 의미 미확정으로 null이며 명확한 뒷절은 유지한다. 01 말장난, 10 대명사 조건문, 13 예외문과 15 양말/신발 농담은 명시한 해석일 때만 성립한다.

시간은 원본 ASR의 검토 위치일 뿐 자막·레이아웃·음성 동기화 시간이 아니다. 한국어 문장 분리는 표시행 설계가 아니다. 샤오 팅·쿵푸 카오스 표기를 유지하며 성과·수상·죽음 언급을 게임 보상이나 규칙으로 확장하지 않는다.

## 재현과 보존

작업 중지 요청으로 별도 검증 스크립트 제작은 진행하지 않았다. 이번의 읽기 전용 Python 검사는 input_pins.json 각 파일의 SHA-256, drafts.json의 raw_asr_exact와 해당 원본 JSON의 동일성, 각 절의 raw_words_exact 및 raw_english_exact와 지정 단어 구간의 동일성, 모든 false 상태를 assert로 대조했다. ASR·디코딩·UI·미디어 재생·렌더링은 하지 않았다. 155개 기존 입력의 작업 전 해시를 input_pins.json에 고정했다. 원본 ISO 전체를 다시 읽거나 해시하지 않았다. 원본 ISO 및 아카이브의 기록된 해시는 출처로만 계승한다. 기존 문서와 자산은 수정하지 않는다.

모델: Systran/faster-whisper-medium.en @ a29b04bd15381511a9af671baec01072039215e3. 모델 파일별 해시는 drafts.json에 보존했다. RIFF·PCM·decode map·원본 JSON의 해시와 아카이브 위치도 각 레코드에 있다. 코드가 입증한 대체 선택 구조는 맥락일 뿐 현재 런타임 선택 증거가 아니다.

## GLOBAL-4STAR-01

원본 멤버: global\director\outro_4star\ang_outro_4star_01.wav
RIFF SHA-256: e371e9eaa30ab1f142cb47c1eb96894096198234c3f8d5b32ae1fee187190f29
ASR: work/global_midstar_speech_transcription_001/4star_01_asr_raw.json
ASR SHA-256: 80b63da3896ba47ff66c7afe44e3c128c27cbb005d47866bd17ab79b8073f1fa

### 원문 세그먼트 (공백 포함 JSON 문자열)
- 0.0..3.12: " My greatness must be rubbing off on you, so keep up the good rubbing!"

### GLOBAL-4STAR-01-C1
원문 위치: /segments/0; 단어 반개구간 [0, 8]; 출처 시간 [0.0, 1.86]
원문: " My greatness must be rubbing off on you,"
한국어 조건부 후보: 내 위대함이 네게 묻어나나 보군!
개별 판단: 감독이 상대의 성과를 자기 영향으로 돌리는 추측을 보존한다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm My greatness must be rubbing off on you as a claim of transferred greatness.

### GLOBAL-4STAR-01-C2
원문 위치: /segments/0; 단어 반개구간 [8, 14]; 출처 시간 [2.1, 3.12]
원문: " so keep up the good rubbing!"
한국어 조건부 후보: 그러니 계속 잘 비벼 봐!
개별 판단: rubbing off의 비유 뒤 rubbing을 문자 그대로 되받는 말장난에만 성립하는 제안이다. 순수한 격려로 평탄화하지 않는다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Does so keep up the good rubbing deliberately literalize rubbing off? If it means something else, this clause must be redrafted; no alternate English is asserted.

## GLOBAL-4STAR-02

원본 멤버: global\director\outro_4star\ang_outro_4star_02.wav
RIFF SHA-256: 10f2cef8618fd492451a9acae9dc68c3b9035e6e8a32aa5285fd6cea7fb653f8
ASR: work/global_midstar_speech_transcription_001/4star_02_asr_raw.json
ASR SHA-256: 7a193226e1ab00dbd24cfddaf3c03275e21296df01a9edc9dae3fb0d3653f7de

### 원문 세그먼트 (공백 포함 JSON 문자열)
- 0.0..1.34: " I predict you're gonna be famous!"
- 1.74..3.44: " Too bad you're never gonna be as famous as me!"

### GLOBAL-4STAR-02-C1
원문 위치: /segments/0; 단어 반개구간 [0, 6]; 출처 시간 [0.0, 1.34]
원문: " I predict you're gonna be famous!"
한국어 조건부 후보: 내 예언인데, 넌 유명해질 거야!
개별 판단: predict의 호언장담을 살리되 새 보상이나 조건을 만들지 않는다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm the future prediction and famous.

### GLOBAL-4STAR-02-C2
원문 위치: /segments/1; 단어 반개구간 [0, 10]; 출처 시간 [1.74, 3.44]
원문: " Too bad you're never gonna be as famous as me!"
한국어 조건부 후보: 안됐지만 나만큼 유명해질 일은 절대 없겠지!
개별 판단: never와 as famous as me의 비교 및 감독의 자기 우월감을 보존한다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm never and as famous as me, not merely less famous for now.

## GLOBAL-4STAR-03

원본 멤버: global\director\outro_4star\ang_outro_4star_03.wav
RIFF SHA-256: 3b0ddbeaf59c2d4c3f0cf09a7d1dbe899ba459a3bb8a19cb9989f4a8130d8fe0
ASR: work/global_midstar_speech_transcription_001/4star_03_asr_raw.json
ASR SHA-256: a88bddde73e65a96e7df2f32a55d48cc606122935638d28978e8080c0e9642b1

### 원문 세그먼트 (공백 포함 JSON 문자열)
- 0.0..2.86: " Holy beef! You're gonna be some kind of big movie star!"

### GLOBAL-4STAR-03-C1
원문 위치: /segments/0; 단어 반개구간 [0, 2]; 출처 시간 [0.0, 0.72]
원문: " Holy beef!"
한국어 조건부 후보: null (이 절만 보류)
개별 판단: 감탄의 핵심 명사 beef가 실제 단어인지 미확인이다. holy cow 등으로 고치거나 소고기 농담을 지어내지 않는다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Is Holy beef! the actual voiced lexical phrase, another phrase, or a nonlexical vocalization? Exact wording and comic intent require auditory evidence.

### GLOBAL-4STAR-03-C2
원문 위치: /segments/0; 단어 반개구간 [2, 11]; 출처 시간 [1.16, 2.86]
원문: " You're gonna be some kind of big movie star!"
한국어 조건부 후보: 넌 아주 대단한 영화 스타가 되겠어!
개별 판단: 뒤의 명확한 스타 예고는 별도로 번역한다. some kind of의 감탄 기능을 아주 대단한으로 옮긴다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm some kind of big movie star; this is a prediction, not an unlocked rank.

## GLOBAL-4STAR-04

원본 멤버: global\director\outro_4star\ang_outro_4star_04.wav
RIFF SHA-256: 93c7c9e84aa22be19ed4519a34b2c503b7523bfdd4abc76dc4bc1c3fa5418f4f
ASR: work/global_midstar_speech_transcription_001/4star_04_asr_raw.json
ASR SHA-256: f92857023501832e2642c6473ed14e4c98bea7307db526e31ce532e3c9a28e73

### 원문 세그먼트 (공백 포함 JSON 문자열)
- 0.0..3.54: " You're gonna win many awards, but without me, you're an award-winning nobody!"

### GLOBAL-4STAR-04-C1
원문 위치: /segments/0; 단어 반개구간 [0, 13]; 출처 시간 [0.0, 3.54]
원문: " You're gonna win many awards, but without me, you're an award-winning nobody!"
한국어 조건부 후보: 넌 상을 잔뜩 받겠지. 하지만 나 없인 상만 받은 무명 배우일 뿐이야!
개별 판단: award-winning nobody의 모순을 상을 받아도 무명이라는 대비로 보존한다. 감독에게 공을 돌리는 without me도 유지한다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm many awards / without me / award-winning nobody. Awards are dialogue imagery, not gameplay rewards.

## GLOBAL-4STAR-05

원본 멤버: global\director\outro_4star\ang_outro_4star_05.wav
RIFF SHA-256: f2f57b23b262a5538c59edca901d9db25208f6310d4200878efc63fe53a62630
ASR: work/global_midstar_speech_transcription_001/4star_05_asr_raw.json
ASR SHA-256: 17e452a9568cfb4d330329b33d764300f08d1da36c7b5325007a40c94683c219

### 원문 세그먼트 (공백 포함 JSON 문자열)
- 0.0..2.04: " Guess what? I can see your name in lights!"
- 2.4..3.08: " What's your name again?"

### GLOBAL-4STAR-05-C1
원문 위치: /segments/0; 단어 반개구간 [0, 9]; 출처 시간 [0.0, 2.04]
원문: " Guess what? I can see your name in lights!"
한국어 조건부 후보: 있잖아, 네 이름이 빛나는 간판에 걸린 모습이 눈에 선해!
개별 판단: name in lights의 유명 배우 광고 간판 이미지를 살려 뒤의 이름 망각 농담과 연결한다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm name in lights refers to star billing imagery, not a literal game UI label.

### GLOBAL-4STAR-05-C2
원문 위치: /segments/1; 단어 반개구간 [0, 4]; 출처 시간 [2.4, 3.08]
원문: " What's your name again?"
한국어 조건부 후보: 그런데 네 이름이 뭐였더라?
개별 판단: 성공을 예언해 놓고 이름조차 기억하지 못하는 반전을 유지한다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm the director asks the addressee’s name again.

## GLOBAL-4STAR-06

원본 멤버: global\director\outro_4star\ang_outro_4star_06.wav
RIFF SHA-256: 8d04461190eca4a369cd52059d809c873458e827a9c4335a16abd84cbbbafc5b
ASR: work/global_midstar_speech_transcription_001/4star_06_asr_raw.json
ASR SHA-256: 57c9c460ef9dc4d993066dfdf816099e42f1a208347bb516851a627a9a12adfa

### 원문 세그먼트 (공백 포함 JSON 문자열)
- 0.0..3.82: " Excellent feats of actorship I deserve an award just for discovering you"

### GLOBAL-4STAR-06-C1
원문 위치: /segments/0; 단어 반개구간 [0, 4]; 출처 시간 [0.0, 1.4]
원문: " Excellent feats of actorship"
한국어 조건부 후보: 참으로 탁월한 연기 솜씨로군!
개별 판단: feats of actorship의 연기 찬사를 다소 거창한 감독 말투로 옮긴다. 발음이나 비표준 문법을 한국어 희화화로 재현하지 않는다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm the exact phrase Excellent feats of actorship and its meaning as acting praise.

### GLOBAL-4STAR-06-C2
원문 위치: /segments/0; 단어 반개구간 [4, 12]; 출처 시간 [1.4, 3.82]
원문: " I deserve an award just for discovering you"
한국어 조건부 후보: 널 발굴한 것만으로도 난 상을 받아 마땅해!
개별 판단: 상을 받을 주체는 상대가 아니라 감독 자신이다. just의 공로 과장도 유지한다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm I deserve an award just for discovering you, especially I and the clause boundary.

## GLOBAL-4STAR-07

원본 멤버: global\director\outro_4star\ang_outro_4star_07.wav
RIFF SHA-256: 8e7eaf4860138f9e03b120a3468aefaba080b86a747f9ae90fe81ffdafdad629
ASR: work/global_midstar_speech_transcription_001/4star_07_asr_raw.json
ASR SHA-256: 8468f777b20507c62ee28b376510a9dd3b7e3be53c028b7593a524da952f0503

### 원문 세그먼트 (공백 포함 JSON 문자열)
- 0.0..1.4: " Hey, this is your finest minute!"
- 1.72..3.34: " Lucky for you, there was film in the camera!"

### GLOBAL-4STAR-07-C1
원문 위치: /segments/0; 단어 반개구간 [0, 6]; 출처 시간 [0.0, 1.4]
원문: " Hey, this is your finest minute!"
한국어 조건부 후보: 야, 지금이 네 최고의 1분이야!
개별 판단: Hey를 남기고 finest minute를 최고의 1분으로 보존한다. finest hour로 영어를 바꾸지 않는다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm Hey and finest minute, including whether minute is literal comic wording.

### GLOBAL-4STAR-07-C2
원문 위치: /segments/1; 단어 반개구간 [0, 9]; 출처 시간 [1.72, 3.34]
원문: " Lucky for you, there was film in the camera!"
한국어 조건부 후보: 카메라에 필름이 들어 있었으니 넌 운 좋은 줄 알아!
개별 판단: 칭찬 뒤 촬영되지 않을 뻔한 듯한 농담을 유지한다. 실제 카메라 시스템이나 필름 아이템을 발명하지 않는다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm there was film in the camera, not no film or an unrecorded take.

## GLOBAL-4STAR-08

원본 멤버: global\director\outro_4star\ang_outro_4star_08.wav
RIFF SHA-256: 5711b8e9d52ac136a3b75a653410ac7cbb3ec19dbd6ef54c3a62b133f6a7e7ad
ASR: work/global_midstar_speech_transcription_001/4star_08_asr_raw.json
ASR SHA-256: 6fc8e714d844d4ef0758aa83b759a0e3e1326957cb7e05ab6f3762933017638c

### 원문 세그먼트 (공백 포함 JSON 문자열)
- 0.0..3.8: " Woohoo! Did you see what I see? We make beautiful movies together!"

### GLOBAL-4STAR-08-C1
원문 위치: /segments/0; 단어 반개구간 [0, 1]; 출처 시간 [0.0, 0.64]
원문: " Woohoo!"
한국어 조건부 후보: 우후!
개별 판단: 기계 전사된 환호만 조건부로 남긴다. 실제 어휘인지 비언어 환호인지는 미확인이다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm Woohoo! and whether it is a voiced interjection or nonlexical cheer; do not add a different cry.

### GLOBAL-4STAR-08-C2
원문 위치: /segments/0; 단어 반개구간 [1, 7]; 출처 시간 [0.84, 1.9]
원문: " Did you see what I see?"
한국어 조건부 후보: 내가 본 걸 너도 봤어?
개별 판단: Did you see what I see의 시제 불일치는 한국어 자연 문법으로만 처리하며 질문을 지시 이행 여부로 바꾸지 않는다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm Did you see what I see? and its shared-observation meaning.

### GLOBAL-4STAR-08-C3
원문 위치: /segments/0; 단어 반개구간 [7, 12]; 출처 시간 [2.26, 3.8]
원문: " We make beautiful movies together!"
한국어 조건부 후보: 우린 함께 멋진 영화를 만드는구나!
개별 판단: we와 together를 모두 살린 공동 영화 제작의 감탄이다. 상대 혼자만의 성과로 바꾸지 않는다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm We make beautiful movies together and present-tense shared work.

## GLOBAL-4STAR-09

원본 멤버: global\director\outro_4star\ang_outro_4star_09.wav
RIFF SHA-256: 2a249a2f89a0977c6ff905be55782207c7d3151494c5d1007015a323f579dc3b
ASR: work/global_midstar_speech_transcription_001/4star_09_asr_raw.json
ASR SHA-256: f28a8d8022d3f435ddff25ff5f0e213661240d5d372857223be93db151cbda75

### 원문 세그먼트 (공백 포함 JSON 문자열)
- 0.0..1.56: " Your performance was stupendous!"
- 1.84..3.32: " I'm so glad I told you how to do it!"

### GLOBAL-4STAR-09-C1
원문 위치: /segments/0; 단어 반개구간 [0, 4]; 출처 시간 [0.0, 1.56]
원문: " Your performance was stupendous!"
한국어 조건부 후보: 네 연기는 정말 굉장했어!
개별 판단: stupendous의 강한 칭찬과 performance의 영화 연기 맥락을 보존한다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm performance was stupendous as praise of acting.

### GLOBAL-4STAR-09-C2
원문 위치: /segments/1; 단어 반개구간 [0, 10]; 출처 시간 [1.84, 3.32]
원문: " I'm so glad I told you how to do it!"
한국어 조건부 후보: 내가 어떻게 하라고 알려 주길 정말 잘했지!
개별 판단: 성과를 자신의 지시 덕으로 돌리는 웃음의 핵심을 유지한다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm I told you how to do it; the director takes credit for instruction.

## GLOBAL-4STAR-10

원본 멤버: global\director\outro_4star\ang_outro_4star_10.wav
RIFF SHA-256: 7ac966502dc5e861b234f095b9540f71f3cc94ae77992610c0bd16dbd080b41e
ASR: work/global_midstar_speech_transcription_001/4star_10_asr_raw.json
ASR SHA-256: a064bb52c59bc3ecd16b32623151eaf6173413a9ee061e56a672b9fc2e362d6e

### 원문 세그먼트 (공백 포함 JSON 문자열)
- 0.0..1.28: " That was incredible acting!"
- 1.8..3.44: " If you were me, I would kiss you!"

### GLOBAL-4STAR-10-C1
원문 위치: /segments/0; 단어 반개구간 [0, 4]; 출처 시간 [0.0, 1.28]
원문: " That was incredible acting!"
한국어 조건부 후보: 정말 기막힌 연기였어!
개별 판단: incredible acting의 감탄을 간결한 반말로 옮긴다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm incredible acting.

### GLOBAL-4STAR-10-C2
원문 위치: /segments/1; 단어 반개구간 [0, 8]; 출처 시간 [1.8, 3.44]
원문: " If you were me, I would kiss you!"
한국어 조건부 후보: 네가 나였다면 내가 너한테 입을 맞췄을 텐데!
개별 판단: 이상한 조건문의 주체를 그대로 둔다. If I were you로 수정하지 않는 문자적 조건부 후보이며 자기애 농담이라는 단정도 하지 않는다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Does the audio actually say If you were me, I would kiss you? Confirm both pronouns and the intended counterfactual; do not invert them. Candidate applies only to this literal reading.

## GLOBAL-4STAR-11

원본 멤버: global\director\outro_4star\ang_outro_4star_11.wav
RIFF SHA-256: 47684c7a4a5b88456cf0b99777badce79f610e93eb0ce91ebc34bf7449b59fa2
ASR: work/global_midstar_speech_transcription_001/4star_11_asr_raw.json
ASR SHA-256: 1801fb7629bb08627d39bdb2fba01a120df891cbe2cd5236aea6756b9693ac0e

### 원문 세그먼트 (공백 포함 JSON 문자열)
- 0.0..3.1: " You're gonna be a big fat star, but not as big and fat as me."

### GLOBAL-4STAR-11-C1
원문 위치: /segments/0; 단어 반개구간 [0, 15]; 출처 시간 [0.0, 3.1]
원문: " You're gonna be a big fat star, but not as big and fat as me."
한국어 조건부 후보: 넌 크고 뚱뚱한 스타가 될 거야. 그래도 나만큼 크고 뚱뚱하진 않겠지만!
개별 판단: big fat star의 명성 과장과 몸집 표현을 동시에 남기고 반복 비교를 보존한다. 원문에 없는 비하 호칭은 추가하지 않는다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm big fat star and not as big and fat as me; assess the intended size/fame double meaning.

## GLOBAL-4STAR-12

원본 멤버: global\director\outro_4star\ang_outro_4star_12.wav
RIFF SHA-256: 70c9038230baba7df90b2bafe663851d0c0e08560578ebd92993fb5094b5544e
ASR: work/global_midstar_speech_transcription_001/4star_12_asr_raw.json
ASR SHA-256: 139ae222485236a9d3ff89bba7f4234598eaebde749944d23216001b208da991

### 원문 세그먼트 (공백 포함 JSON 문자열)
- 0.0..2.02: " That was fabulous! Can I have your autograph?"
- 2.48..3.7: " Uhh, forget I ever said that."

### GLOBAL-4STAR-12-C1
원문 위치: /segments/0; 단어 반개구간 [0, 3]; 출처 시간 [0.0, 0.86]
원문: " That was fabulous!"
한국어 조건부 후보: 정말 멋졌어!
개별 판단: fabulous의 감탄이다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm That was fabulous!

### GLOBAL-4STAR-12-C2
원문 위치: /segments/0; 단어 반개구간 [3, 8]; 출처 시간 [1.2, 2.02]
원문: " Can I have your autograph?"
한국어 조건부 후보: 나 사인 하나 해 줄래?
개별 판단: 감독이 상대에게 사인을 청하는 위상 역전이다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm Can I have your autograph? The director requests, not offers, an autograph.

### GLOBAL-4STAR-12-C3
원문 위치: /segments/1; 단어 반개구간 [0, 1]; 출처 시간 [2.48, 2.74]
원문: " Uhh,"
한국어 조건부 후보: 어,
개별 판단: Uhh의 머뭇거림만 조건부로 유지한다. 통증이나 놀람으로 확정하지 않는다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Is Uhh an actual hesitation sound or ASR substitution? Exact vocalization remains unverified.

### GLOBAL-4STAR-12-C4
원문 위치: /segments/1; 단어 반개구간 [1, 6]; 출처 시간 [2.86, 3.7]
원문: " forget I ever said that."
한국어 조건부 후보: 방금 그 말은 잊어버려.
개별 판단: 사인 요청을 곧바로 거둬들이는 체면 회복 농담을 보존한다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm forget I ever said that refers to the preceding autograph request.

## GLOBAL-4STAR-13

원본 멤버: global\director\outro_4star\ang_outro_4star_13.wav
RIFF SHA-256: 27d058147037a75542aef8a1ea69386cf5efd369e94f6e30baf6177a8e83b7a2
ASR: work/global_midstar_speech_transcription_001/4star_13_asr_raw.json
ASR SHA-256: 37dfb9474a8e1cdc10af9b6fd5c0405be857f50a465a94d4b4581351316d2a79

### 원문 세그먼트 (공백 포함 JSON 문자열)
- 0.0..2.88: " You couldn't have done that any better unless I had done it better myself."

### GLOBAL-4STAR-13-C1
원문 위치: /segments/0; 단어 반개구간 [0, 7]; 출처 시간 [0.0, 1.5]
원문: " You couldn't have done that any better"
한국어 조건부 후보: 네가 그보다 더 잘할 순 없었겠지.
개별 판단: could not have done any better의 최고 찬사를 그대로 두어 다음 자기자랑과 충돌하게 한다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm couldn’t have done that any better, including negation.

### GLOBAL-4STAR-13-C2
원문 위치: /segments/0; 단어 반개구간 [7, 14]; 출처 시간 [1.5, 2.88]
원문: " unless I had done it better myself."
한국어 조건부 후보: 내가 직접 더 잘했다면 모를까!
개별 판단: unless 이하의 감독 자신이라는 예외를 유지한다. 논리가 어색하다고 주어를 교체하거나 지도 덕이라고 고치지 않는다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm unless I had done it better myself and its deliberate illogical exception; no repaired English is proposed.

## GLOBAL-4STAR-14

원본 멤버: global\director\outro_4star\ang_outro_4star_14.wav
RIFF SHA-256: bf1d0fbccacd8d80fbe842989663cac1ff3d1f323c0cc967cb00e8696c8629e8
ASR: work/global_midstar_speech_transcription_001/4star_14_asr_raw.json
ASR SHA-256: 589c7d9d18d1af159d6fc170ff6304d529391d13dc209776d67f9922707a7676

### 원문 세그먼트 (공백 포함 JSON 문자열)
- 0.0..2.64: " Hey, you're still not dead! That must mean you're doing great!"

### GLOBAL-4STAR-14-C1
원문 위치: /segments/0; 단어 반개구간 [0, 11]; 출처 시간 [0.0, 2.64]
원문: " Hey, you're still not dead! That must mean you're doing great!"
한국어 조건부 후보: 야, 아직 안 죽었네! 그럼 아주 잘하고 있다는 뜻이겠지!
개별 판단: Hey와 still not dead의 과격한 농담 및 must mean의 추론을 유지한다. 목숨 수나 생존 보상 규칙을 추가하지 않는다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm still not dead and must mean you’re doing great; this is comic inference, not a verified mechanic.

## GLOBAL-4STAR-15

원본 멤버: global\director\outro_4star\ang_outro_4star_15.wav
RIFF SHA-256: 7fcbe7e4367c325822432adbfe911274db5045fb10732401e7545ecf2ad166ef
ASR: work/global_midstar_speech_transcription_001/4star_15_asr_raw.json
ASR SHA-256: d4f5a9cf4187d70ff54541ff01f35f82b43ed6e060267b01bef96f54c1ea2eda

### 원문 세그먼트 (공백 포함 JSON 문자열)
- 0.0..2.9: " You knock my socks off! But you still don't knock off my shoes!"

### GLOBAL-4STAR-15-C1
원문 위치: /segments/0; 단어 반개구간 [0, 5]; 출처 시간 [0.0, 1.22]
원문: " You knock my socks off!"
한국어 조건부 후보: 내 양말이 벗겨질 만큼 끝내줬어!
개별 판단: knock my socks off의 감탄 의미와 양말 이미지를 함께 남겨 다음 신발 농담의 발판을 만든다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm knock my socks off as an idiom deliberately followed by literal footwear wordplay.

### GLOBAL-4STAR-15-C2
원문 위치: /segments/0; 단어 반개구간 [5, 13]; 출처 시간 [1.5, 2.9]
원문: " But you still don't knock off my shoes!"
한국어 조건부 후보: 그래도 아직 내 신발까지 벗길 정도는 아니야!
개별 판단: 양말과 신발의 대비 및 still don’t의 유보를 보존한다. 다른 신체나 물건 농담으로 바꾸지 않는다.
성립 조건: Only if this exact machine hypothesis and the stated interpretation are confirmed by source review. No selection or approval.
정확한 미확인 질문: Confirm still don’t knock off my shoes; socks and shoes must remain distinct.

## 작업 보류

현재 직렬화 완료 직후 상위 작업자의 중지 지시에 따라 추가 번역을 중단했다. 번역 워크플로 §3.1의 사람 평가 및 배정 범위 근거가 정리되기 전까지 전 레코드는 보류 상태이며 생산용 채택이 아니다. 별도 재현 검증 스크립트는 아직 작성하지 않았다.
