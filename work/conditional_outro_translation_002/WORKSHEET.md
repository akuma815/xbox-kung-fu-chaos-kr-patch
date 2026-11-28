# 조건부 결과·마무리 대사 검토표

신규 8개 클립의 의미 조건부 초안이다. 실제 청취·사람 승인·자막 채택·게임 선택은 모두 하지 않았다. 영어는 단일 ASR 가설이며 교정하지 않았다. 각 클립은 별도 대체 대사이고 이어지는 독백이 아니다.

원본·모델·PCM·원시 ASR SHA-256, 원시 토큰과 확률, 구간 위치는 drafts.json에 보존했다. 시간은 검토 위치용이며 자막·입 모양·실행 시각이 아니다. 모든 승인/채택 플래그는 false다.

## GLOBAL-5STAR-01

원본 멤버: global\director\outro_5star\ang_outro_5star_01.wav
원본 멤버 SHA-256: 7678fdaf2dd9bf759ddeb87268618699eccb7b5acb0ad6b66fda72fcf76fae53
ASR: work/global_5star_speech_transcription_001/5star_01_asr_raw.json
ASR SHA-256: 1d25e6968777a8f629f14d1acaefd64b4901d6cd8e93b72ae4533539e24b691a
모델: Systran/faster-whisper-medium.en @ a29b04bd15381511a9af671baec01072039215e3

원시 영어 구간 (JSON 인용, 앞 공백 보존):
- 0.0..1.56: " My movie is gonna be a masterpiece!"
- 1.96..3.52: " You must be very proud of my work!"

### GLOBAL-5STAR-01-C1
검토 위치: 0.0..1.56초, /segments/0, 단어 범위 [0, 7]
원시 절: " My movie is gonna be a masterpiece!"
한국어 조건부 후보: 내 영화는 걸작이 될 거야!
적용 조건: Only if the movie/masterpiece prediction is confirmed.
청취·의미 검토 질문: Is gonna the exact spoken form? Confirm my movie and masterpiece; do not turn a future claim into a finished achievement.

### GLOBAL-5STAR-01-C2
검토 위치: 1.96..3.52초, /segments/1, 단어 범위 [0, 8]
원시 절: " You must be very proud of my work!"
한국어 조건부 후보: 내 작품이 무척 자랑스럽겠지!
적용 조건: Only if the director says the addressee must be proud of the director’s work.
청취·의미 검토 질문: Confirm very proud of my work and the must inference. This is self-credit, not praise of the player’s work.

## GLOBAL-5STAR-02

원본 멤버: global\director\outro_5star\ang_outro_5star_02.wav
원본 멤버 SHA-256: 6afd1810cbfbcac1120d29bb3f7f06f44e926470e9b8e8874a673a23e55f4455
ASR: work/global_5star_speech_transcription_001/5star_02_asr_raw.json
ASR SHA-256: 8786972daf4e97b1d63cd77e1ccccb92ff7117bacfc9f529b5a72ed3c1603031
모델: Systran/faster-whisper-medium.en @ a29b04bd15381511a9af671baec01072039215e3

원시 영어 구간 (JSON 인용, 앞 공백 보존):
- 0.0..3.4: " Did you see what I told you to do? If you were any better, you would be me!"

### GLOBAL-5STAR-02-C1
검토 위치: 0.0..1.48초, /segments/0, 단어 범위 [0, 9]
원시 절: " Did you see what I told you to do?"
한국어 조건부 후보: 보류 (null)
적용 조건: Held: the opening question’s wording and intended relation remain unresolved.
청취·의미 검토 질문: Does the audio actually say Did you see what I told you to do? What is see referring to? Do not substitute did, do, or a guessed instruction-compliance sentence.

### GLOBAL-5STAR-02-C2
검토 위치: 1.72..3.4초, /segments/0, 단어 범위 [9, 18]
원시 절: " If you were any better, you would be me!"
한국어 조건부 후보: 여기서 더 잘하면 바로 내가 되겠군!
적용 조건: Only if If you were any better, you would be me is confirmed as the director’s self-aggrandizing comparison.
청취·의미 검토 질문: Confirm were any better and would be me. No reward, unlock or gameplay improvement is implied.

## GLOBAL-5STAR-03

원본 멤버: global\director\outro_5star\ang_outro_5star_03.wav
원본 멤버 SHA-256: b830d0e93b592aa8f0feaca923b0c1b0788fa5410282a129a98dc4bd5aeabda4
ASR: work/global_5star_speech_transcription_001/5star_03_asr_raw.json
ASR SHA-256: 761065ec30ad53a8df30e3e56ece264aa938f80177999ef31ff3166ca3bd10d3
모델: Systran/faster-whisper-medium.en @ a29b04bd15381511a9af671baec01072039215e3

원시 영어 구간 (JSON 인용, 앞 공백 보존):
- 0.0..3.6: " I liking your styling! You make this very great director a very proud man!"

### GLOBAL-5STAR-03-C1
검토 위치: 0.0..1.14초, /segments/0, 단어 범위 [0, 4]
원시 절: " I liking your styling!"
한국어 조건부 후보: 네 스타일이 마음에 드는군!
적용 조건: Meaning-conditioned only: the speaker likes the addressee’s style. This does not verify or repair I liking your styling.
청취·의미 검토 질문: What are the exact verb and styling words? Does styling mean general style here, rather than a specific action or costume? Hold this candidate if that meaning differs.

### GLOBAL-5STAR-03-C2
검토 위치: 1.48..3.6초, /segments/0, 단어 범위 [4, 14]
원시 절: " You make this very great director a very proud man!"
한국어 조건부 후보: 이 위대한 감독을 아주 뿌듯하게 만드는구나!
적용 조건: Only if the director describes himself as this very great director and says the addressee makes him very proud.
청취·의미 검토 질문: Confirm this very great director and a very proud man. Korean keeps comic self-importance without adding a new achievement.

## GLOBAL-5STAR-04

원본 멤버: global\director\outro_5star\ang_outro_5star_04.wav
원본 멤버 SHA-256: c7e81142ddb3651dad786745e2c5228721b2b2ebd5e78440e9b646e3f3854ac6
ASR: work/global_5star_speech_transcription_001/5star_04_asr_raw.json
ASR SHA-256: 1e86cc0bae8171b7a6d8036b8718ab2a572475724681b75a3ae6083b6c03732b
모델: Systran/faster-whisper-medium.en @ a29b04bd15381511a9af671baec01072039215e3

원시 영어 구간 (JSON 인용, 앞 공백 보존):
- 0.0..3.56: " If Hollywood dogs come barking at your door, tell them Shao Ting is my master!"
- 3.84..3.98: " Woof!"

### GLOBAL-5STAR-04-C1
검토 위치: 0.0..1.86초, /segments/0, 단어 범위 [0, 8]
원시 절: " If Hollywood dogs come barking at your door,"
한국어 조건부 후보: 할리우드 개들이 네 문 앞에 와서 짖어 대면,
적용 조건: Only if the Hollywood dogs / barking at your door metaphor is confirmed. This is an incomplete conditional clause, not a display-ready line.
청취·의미 검토 질문: Confirm Hollywood dogs, come barking and at your door. Keep the dogs metaphor rather than replacing it with recruiters or an invented insult.

### GLOBAL-5STAR-04-C2
검토 위치: 2.06..3.56초, /segments/0, 단어 범위 [8, 15]
원시 절: " tell them Shao Ting is my master!"
한국어 조건부 후보: 보류 (null)
적용 조건: Held: confirm the reported speech, proper name and sense of master before choosing Korean for this clause.
청취·의미 검토 질문: Does the audio say tell them Shao Ting is my master? Is my the addressee’s quoted first person? Does master mean teacher/mentor (스승) or owner/master (주인) in the dog joke? Canonical 샤오 팅 does not verify the hearing or English spelling.

### GLOBAL-5STAR-04-C3
검토 위치: 3.84..3.98초, /segments/1, 단어 범위 [0, 1]
원시 절: " Woof!"
한국어 조건부 후보: 멍!
적용 조건: Only if the final interjection is a deliberate Woof bark.
청취·의미 검토 질문: Confirm Woof rather than another exclamation; its machine timing is not a mouth-timing interval.

## GLOBAL-5STAR-05

원본 멤버: global\director\outro_5star\ang_outro_5star_05.wav
원본 멤버 SHA-256: e9c36e0531e5be4b42d53f747c56dd9f5a2381402f70bb63e4d824b1caa6ab36
ASR: work/global_5star_speech_transcription_001/5star_05_asr_raw.json
ASR SHA-256: 7796fd14d82461c9a0382d18febcbb05ea4286ad96e8301d497384670878bfb9
모델: Systran/faster-whisper-medium.en @ a29b04bd15381511a9af671baec01072039215e3

원시 영어 구간 (JSON 인용, 앞 공백 보존):
- 0.0..3.76: " Oh joy! This is making my bank manager, I mean me, so happy!"

### GLOBAL-5STAR-05-C1
검토 위치: 0.0..0.56초, /segments/0, 단어 범위 [0, 2]
원시 절: " Oh joy!"
한국어 조건부 후보: 아, 기뻐라!
적용 조건: Only if Oh joy is confirmed as a joyful exclamation.
청취·의미 검토 질문: Confirm Oh joy and delivery; no sarcastic intent is established.

### GLOBAL-5STAR-05-C2
검토 위치: 0.94..3.76초, /segments/0, 단어 범위 [2, 13]
원시 절: " This is making my bank manager, I mean me, so happy!"
한국어 조건부 후보: 이러니 내 은행 지점장이, 아니 내가 정말 행복하잖아!
적용 조건: Only if the bank manager to me self-correction is confirmed.
청취·의미 검토 질문: Confirm my bank manager, I mean me, so happy. Keep the financial slip and correction; no actual payout, balance, payment or mechanic is established.

## ADVENTURE-3STAR-01

원본 멤버: adventure_closing_scene\ang_outro_3star_advcs_01.wav
원본 멤버 SHA-256: 3a6090da1bf853d2ca22747c4d31db8324c40819082c516fdb815d85a49d4a4b
ASR: work/adventure_remaining_speech_transcription_002/3star_01_asr_raw.json
ASR SHA-256: 306fd1eefad1234b0b8b0afe302e7fa1fb2104986dd9b836cb1ae788cc4608d3
모델: Systran/faster-whisper-medium.en @ a29b04bd15381511a9af671baec01072039215e3

원시 영어 구간 (JSON 인용, 앞 공백 보존):
- 0.0..2.58: " You're pretty quick, but those vampires almost sucked you dry!"
- 3.1..3.42: " Whoops!"

### ADVENTURE-3STAR-01-C1
검토 위치: 0.0..2.58초, /segments/0, 단어 범위 [0, 10]
원시 절: " You're pretty quick, but those vampires almost sucked you dry!"
한국어 조건부 후보: 제법 빠르긴 한데, 저 흡혈귀들한테 피를 몽땅 빨릴 뻔했군!
적용 조건: Only if the contrast and vampires almost sucked you dry are confirmed.
청취·의미 검토 질문: Confirm You’re, vampires and sucked you dry; Korean interprets the vampire image as near blood-draining, not an actual death or a numeric health effect.

### ADVENTURE-3STAR-01-C2
검토 위치: 3.1..3.42초, /segments/1, 단어 범위 [0, 1]
원시 절: " Whoops!"
한국어 조건부 후보: 어이쿠!
적용 조건: Only if the final interjection is Whoops.
청취·의미 검토 질문: Confirm the separate Whoops and its comic reaction; no new action is implied.

## ADVENTURE-3STAR-02

원본 멤버: adventure_closing_scene\ang_outro_3star_advcs_02.wav
원본 멤버 SHA-256: 7111a01b3b555e82c70f8b8ebb1a37d533b63f4a3077ada5742cbbec1c6809a3
ASR: work/adventure_remaining_speech_transcription_002/3star_02_asr_raw.json
ASR SHA-256: b1c7799860d39c5b76c9df6b2865e31d2d61db9f4a3ba6f56ce871e509ce8907
모델: Systran/faster-whisper-medium.en @ a29b04bd15381511a9af671baec01072039215e3

원시 영어 구간 (JSON 인용, 앞 공백 보존):
- 0.0..2.8: " Run, run, run! Oh phew, you made it out there alive!"
- 3.1..3.46: " Whoa!"

### ADVENTURE-3STAR-02-C1
검토 위치: 0.0..0.66초, /segments/0, 단어 범위 [0, 3]
원시 절: " Run, run, run!"
한국어 조건부 후보: 뛰어, 뛰어, 뛰어!
적용 조건: Only if all three Run repetitions are spoken commands.
청취·의미 검토 질문: Confirm repetition count. The second run has a zero-length machine word interval and cannot supply subtitle timing.

### ADVENTURE-3STAR-02-C2
검토 위치: 0.86..1.22초, /segments/0, 단어 범위 [3, 5]
원시 절: " Oh phew,"
한국어 조건부 후보: 아, 휴!
적용 조건: Only if Oh phew is the actual relieved interjection.
청취·의미 검토 질문: Confirm both sounds and relief rather than silently correcting the ASR.

### ADVENTURE-3STAR-02-C3
검토 위치: 1.54..2.8초, /segments/0, 단어 범위 [5, 11]
원시 절: " you made it out there alive!"
한국어 조건부 후보: 보류 (null)
적용 조건: Held: out there alive does not settle the spatial/escape relation.
청취·의미 검토 질문: Does the audio say made it out there alive or a different wording? Is this getting out of danger alive, or reaching somewhere alive? Do not silently insert of or translate it as escape before hearing resolves the relation.

### ADVENTURE-3STAR-02-C4
검토 위치: 3.1..3.46초, /segments/1, 단어 범위 [0, 1]
원시 절: " Whoa!"
한국어 조건부 후보: 와!
적용 조건: Only if Whoa is an exclamation of amazement/relief, not a stop command.
청취·의미 검토 질문: Confirm Whoa and its function. Hold the candidate if it is an instruction to stop.

## ADVENTURE-5STAR-01

원본 멤버: adventure_closing_scene\ang_outro_5star_advcs_01.wav
원본 멤버 SHA-256: 49f94ad82b0a3a25b3f747918ea69212e11b62691d76bdc422923a978f03791b
ASR: work/adventure_remaining_speech_transcription_002/5star_01_asr_raw.json
ASR SHA-256: 631b5bfdc6bfb4b2459fe6a670d72a058dcb1cec787984d294bac63b4470d2e4
모델: Systran/faster-whisper-medium.en @ a29b04bd15381511a9af671baec01072039215e3

원시 영어 구간 (JSON 인용, 앞 공백 보존):
- 0.0..3.58: " Fearless tomb robbing! Now I don't have to pay those stupid vampires anymore!"

### ADVENTURE-5STAR-01-C1
검토 위치: 0.0..1.06초, /segments/0, 단어 범위 [0, 3]
원시 절: " Fearless tomb robbing!"
한국어 조건부 후보: 겁도 없이 무덤을 터는군!
적용 조건: Only if Fearless tomb robbing praises fearless tomb-robbing.
청취·의미 검토 질문: Confirm Fearless tomb robbing and whether it evaluates the just-completed action; no separate named reward is inferred.

### ADVENTURE-5STAR-01-C2
검토 위치: 1.52..3.58초, /segments/0, 단어 범위 [3, 13]
원시 절: " Now I don't have to pay those stupid vampires anymore!"
한국어 조건부 후보: 이제 저 멍청한 흡혈귀들한테 더는 돈을 안 줘도 되겠어!
적용 조건: Only if the director says he no longer has to pay those stupid vampires.
청취·의미 검토 질문: Confirm don’t have to pay and anymore. Retain selfish payment joke without asserting that vampires are killed or a gameplay wage mechanic exists.

## 기존 대사와 경계

4star02: work/conditional_dialogue_review_001/hypotheses.json의 ENDING-02-GOLD를 그대로 참조한다. 재작성하거나 신규 8개에 합산하지 않았다.
4star01: ENDING-01-JOKE-HOLD의 미해결 말장난은 그대로 보류한다. 새 한국어 말장난을 만들지 않았다.

샤오 팅은 기존 표기를 유지할 대상이다. GLOBAL 04의 실제 고유명 청취·영문 철자, master의 스승/주인 의미는 별도 검토 대상이며 후보 채택으로 해결하지 않는다.

글자 배치·길이·폰트·제어 토큰·표시 종료·실제 선택 분기는 검사하지 않았다. 원문 청취 확인 후에도 의미·말투·사람 승인과 별도 자막/게임 검증이 필요하다. 원본, 기존 증거, 모델, 게임 파일은 변경하지 않았다.
