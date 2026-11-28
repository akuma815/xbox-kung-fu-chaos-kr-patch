# level_titanic_dino_instructions_review_001

독립 의미·기계 검토다. 사람의 승인, 배포 가능 판정, 번역 선택 또는 런타임 검증이 아니다. 초안 문장은 수정하지 않았다.

## 결과

No confirmed semantic defect or mechanical mismatch found. Human wording decisions, explicit layout and consumer/runtime verification remain pending.
- 완결 지침 10개, 보호 토큰 61개. EN/FR/DE를 각각 1,115개 독립 재파싱하고 EN 기준 추출과 대조했다.
- 전체 문맥 325개 레코드와 설명 88개, 실제 XBE 포인터/소스 구간을 재대조했다. 전체 ISO 해시는 재계산하지 않고 objects.txt의 정확한 ISO 구간과 이미지 크기만 직접 확인했다.
- 모든 숫자는 단순 나열뿐 아니라 인원/횟수/별/목숨의 역할을 대조했다. 실제 LF를 삽입하지 않았고, 빈 구간·끝 줄바꿈·줄바꿈 앞 공백·행동 토큰 위치를 검증했다.

## 정확한 입력

- Draft: workspace/text/translation/level_titanic_dino_instructions_draft_001.json
- Draft SHA-256: e82bb63bfe018d687eb93a417f93803812ec9c9fb4ce800a663c7ebefbead631
- Context: workspace/text/reports/level_titanic_dino_instructions_001/context.json
- Context SHA-256: 60b793221c629189f15dfe9642f4d57b10798c327245d124dc32207ed12897e2
- Full context SHA-256: 21cad12a89148a241259730ad4399a6fcd90a603770454932ac2d4997cdaf1c6

## 단위별 검토

### level-unit:TITANIC_MAIN

- Asset: titanic
- 관련 레코드: global_en:IDS_TITANIC_MAIN_TITLE, global_en:TIT_TITANIC_MAIN_TITLE, global_en:IDS_INSTRUCT_LEVEL_TITANIC_MF, global_en:IDS_INSTRUCT_NC_TITANIC_MF, global_en:IDS_TITANIC_MF_DESC, global_en:IDS_TITANIC_MF_DESC_3, global_en:IDS_TITANIC_MF_DESC_4, global_en:IDS_BAT_TITANIC_MF_DESC, global_en:LOCK_LEVEL_4_MAIN, global_en:IDS_CHAMP_TITANIC_MF_DESC

**global_en:IDS_INSTRUCT_LEVEL_TITANIC_MF**

- EN: Fight your way up the deck of a sinking ocean liner!\nAvoid sliding objects and stay out of the water!\nThrow objects at enemies! Fight in the last lifeboat!
- FR: Avancez sur le pont d'un paquebot qui coule.\nÉvitez les objets glissants et restez hors de l'eau.\nLancez des objets à vos ennemis.\nBattez-vous dans le dernier canot de sauvetage !
- DE: Hinaufkämpfen auf Deck von sinkendem Ozeandampfer!\nVorsicht Rutschobjekte! Nicht ins Wasser fallen!\nBewerfen Sie den Gegner mit Objekten!\nKampf im letzten Rettungsboot!
- KO 후보: 가라앉는 여객선의 갑판을 올라가며 싸워라!\n미끄러져 오는 물건을 피하고 물에 빠지지 마라!\n적에게 물건을 던져라! 마지막 구명보트에서 싸워라!
- 판단: 갑판을 올라가며 싸우고 미끄러지는 물건·물은 피한다. 던지는 물건은 적을 향하고 마지막 구명보트에서 전투한다. 여객선·갑판·구명보트의 관계가 보존됐다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: 명시된 아라비아 숫자 없음
- 권고: 상승 경로, 환경 위험, 투척 대상과 마지막 전투 장소가 바뀌지 않는다.
- 원문 행 SHA-256: fa51c78dc681c60fe7032a50174c1211d732a93c9c104b040c2de57fdd0c5276
- 선택 필요 후보: film_referee_command_voice, combat_terms_manual_candidates

**global_en:IDS_INSTRUCT_NC_TITANIC_MF**

- EN: Fight your way up the deck of a sinking ocean liner!\nAvoid sliding objects and stay out of the water!\nThrow objects at enemies! Fight in the last lifeboat!\n\nTO PASS THIS LEVEL:\nScore at least 3 Stars and defeat Chop & Styx!\n\nHINT: As bosses get harder, save your\nSuper Attack to help beat them!
- FR: Avancez sur le pont d'un paquebot qui coule.\nÉvitez les objets glissants et restez hors de l'eau.\nLancez des objets sur vos ennemis. Battez-vous dans\nle dernier canot de sauvetage.\n\nPOUR RÉUSSIR CE NIVEAU :\ngagnez au moins 3 étoiles et battez Chop  Styx !\n\nCONSEIL : les caïds deviennent de plus en plus coriaces,\nalors utilisez votre super attaque pour les battre !
- DE: Hinaufkämpfen auf das Deck des sinkenden\nOzeandampfers. Vorsicht Rutschobjekte! Nicht\nins Wasser fallen! Gegner mit Gegenständen bewerfen!\nKampf im letzten Rettungsboot!\n\nFÜR NÄCHSTEN LEVEL:\nMindestens 3 Sterne verdienen und\nChop & Styx schlagen!\n\nTIPP:Super-Angriff für härtere Endgegner sparen,\num sie zu schlagen!
- KO 후보: 가라앉는 여객선의 갑판을 올라가며 싸워라!\n미끄러져 오는 물건을 피하고 물에 빠지지 마라!\n적에게 물건을 던져라! 마지막 구명보트에서 싸워라!\n\n이 스테이지의 통과 조건:\n별 3개 이상을 받고 촙 & 스틱스를 물리쳐라!\n\n힌트: 보스가 점점 강해질수록\n필살기를 아껴 뒀다가 보스를 상대해라!
- 판단: 갑판을 올라가며 싸우고 미끄러지는 물건·물은 피한다. 던지는 물건은 적을 향하고 마지막 구명보트에서 전투한다. 여객선·갑판·구명보트의 관계가 보존됐다.
- 모드 차이: 최소 3별 AND 촙 & 스틱스 격파를 모두 요구한다. 더 강한 보스를 위해 필살기를 아끼라는 힌트이며 필살기를 지금 무조건 쓰라는 뜻이 아니다.
- 숫자 역할: [["3", "통과 최소 별"]]
- 권고: 상승 경로, 환경 위험, 투척 대상과 마지막 전투 장소가 바뀌지 않는다.
- 원문 행 SHA-256: 4d31efbbf74bc0a34fdfae2ce325e02866e86876eb0867ff076819c544ba412b
- 선택 필요 후보: film_referee_command_voice, cast_name_candidate_inheritance, combat_terms_manual_candidates

### level-unit:TITANIC_CLOSING

- Asset: titanic_closing_scene
- 관련 레코드: global_en:IDS_TITANIC_CLOSING_TITLE, global_en:TIT_TITANIC_CLOSING_TITLE, global_en:IDS_INSTRUCT_LEVEL_TITANIC_CS, global_en:IDS_INSTRUCT_LEVEL_TITANIC_CS, global_en:IDS_TITANIC_CS_DESC, global_en:IDS_TITANIC_CS_DESC_3, global_en:IDS_TITANIC_CS_DESC_4, global_en:LOCK_LEVEL_4_CLOSING
- 클로징 숫자 대조: {"source_pairs": [{"stars": 3, "required": 35}, {"stars": 5, "required": 50}], "templates": [{"config": "TitanicCSTemplate_Med", "StarThree": "30", "StarFive": "40", "matches_source_instruction_3_and_5": false}, {"config": "TitanicCSTemplate_Easy", "StarThree": "25", "StarFive": "35", "matches_source_instruction_3_and_5": false}, {"config": "TitanicCSTemplate_Hard", "StarThree": "35", "StarFive": "50", "matches_source_instruction_3_and_5": true}], "conclusion": "Exact text-to-config comparison only. All six source instruction pairs match Hard; this does not prove the runtime difficulty selector."}

**global_en:IDS_INSTRUCT_LEVEL_TITANIC_CS**

- EN: Save the drowning actors!\nToss them life rings!\nAvoid the mischievous seal!\n\nPress \g to toss life rings to drowning actors!\n\nSave 35 drowning actors for 3 Stars!\nSave 50 drowning actors for 5 Stars!
- FR: Sauvez les acteurs qui se noient.\nJetez-leur des bouées.\nÉvitez le phoque farceur !\n\nAppuyez sur \g pour lancer des bouées aux acteurs.\n\nSauvez 35 acteurs pour gagner 3 étoiles.\nSauvez 50 acteurs pour obtenir 5 étoiles.
- DE: Retten Sie Leben von ertrinkenden Darstellern!\nWerfen Sie ihnen Rettungsringe zu!\nGehen Sie dem boshaften Seehund aus dem Weg!\n\nDrücken Sie \g, um den ertrinkenden\nDarstellern Rettungsringe zuzuwerfen!\n\nFür 3 Sterne 35 ertrinkende Darsteller retten!\nFür 5 Sterne 50 ertrinkende Darsteller retten!
- KO 후보: 물에 빠진 배우들을 구해라!\n구명튜브를 던져 줘라!\n장난꾸러기 물개를 피해라!\n\n\g를 눌러 물에 빠진 배우들에게 구명튜브를 던져라!\n\n물에 빠진 배우 35명을 구하면 별 3개!\n물에 빠진 배우 50명을 구하면 별 5개!
- 판단: 배우는 구조 대상, 물개는 회피 대상이다. 구명용 고리를 배우에게 던지며 구조 인원 35명/50명이 별 3개/5개에 각각 연결된다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: [["35", "구조 배우 수"], ["3", "별 평가"], ["50", "구조 배우 수"], ["5", "별 평가"]]
- 권고: 구명튜브는 life rings의 후보 표현이다. 구조를 공격으로 바꾸거나 물개를 구조 대상에 넣지 않는다.
- 원문 행 SHA-256: 885664bae5bd6f4a1a20a8c4bfd36398cc33ef780d1f86a24860c83020d2f961
- 선택 필요 후보: film_referee_command_voice, life_ring_name

### level-unit:TITANIC_DELETED

- Asset: titanic_deleted_scene
- 관련 레코드: global_en:IDS_TITANIC_DELETED_TITLE, global_en:TIT_TITANIC_DELETED_TITLE, global_en:IDS_INSTRUCT_LEVEL_TITANIC_DS, global_en:IDS_INSTRUCT_NC_TITANIC_DS, global_en:IDS_TITANIC_DS_DESC, global_en:IDS_TITANIC_DS_DESC_3, global_en:IDS_TITANIC_DS_DESC_4, global_en:IDS_BAT_TITANIC_DS_DESC, global_en:LOCK_LEVEL_4_DELETED

**global_en:IDS_INSTRUCT_LEVEL_TITANIC_DS**

- EN: Bump slippery co-stars off the edge of the iceberg!\nBump with skill or you might slip off the iceberg too!\nPress ATTACK \a to bump with extra power!
- FR: Poussez vos partenaires hors de l'iceberg.\nVisez juste ou c'est vous qui tomberez.\nAppuyez sur ATTAQUER \a pour les pousser violemment !
- DE: Stoßen Sie schlüpfrige Darsteller von Eisscholle!\nAber mit Gefühl, sonst rutschen Sie selbst ins Wasser!\nDrücken Sie ANGRIFF \a, um mit extra Power stoßen!
- KO 후보: 미끄러운 빙산에서 동료 배우들을 밀어 떨어뜨려라!\n잘못 들이받으면 너도 빙산에서 미끄러져 떨어진다!\n공격 \a를 누르면 더 세게 들이받을 수 있다!
- 판단: 미끄러운 빙산에서 동료 배우를 몸으로 밀어 떨어뜨린다. 본인도 미끄러져 떨어질 위험과 공격 동작의 더 강한 충돌 효과를 보존한다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: 명시된 아라비아 숫자 없음
- 권고: 공격 행동 토큰을 물리 버튼명으로 바꾸지 않는다.
- 원문 행 SHA-256: aeccfe43bfafa35a5d4ece74263e5b0ed3711a1b71c67a157d8b3eb0859172c6
- 선택 필요 후보: film_referee_command_voice

**global_en:IDS_INSTRUCT_NC_TITANIC_DS**

- EN: Bump slippery Ninjas off the edge of the iceberg!\nBump with skill or you might slip off the iceberg too!\nPress ATTACK \a to bump with extra power!\n\nYou must score 3 Stars or more to pass this level!\n\nHINT: You can also use \a to dodge\nenemies and stay on the iceberg!
- FR: Poussez les ninjas hors de l'iceberg.\nVisez juste ou c'est vous qui tomberez.\nAppuyez sur ATTAQUER \a pour\nles pousser violemment !\n\nVous devez gagner au moins 3\nétoiles pour réussir ce niveau !\n\nCONSEIL : vous pouvez aussi utiliser \a pour\nesquiver vos ennemis et rester sur l'iceberg !
- DE: Stoßen Sie schlüpfrige Ninjas von Eisscholle!\nAber mit Gefühl, sonst rutschen Sie selbst ins Wasser!\nDrücken Sie ANGRIFF \a, um mit extra Power zu stoßen.\n\nSie müssen 3 Sterne oder mehr verdienen,\num in den nächsten Level zu kommen!\n\nTIPP: Sie können auch \a drücken, um \nGegnern auszuweichen und auf der Scholle zu bleiben!
- KO 후보: 미끄러운 빙산에서 닌자들을 밀어 떨어뜨려라!\n잘못 들이받으면 너도 빙산에서 미끄러져 떨어진다!\n공격 \a를 누르면 더 세게 들이받을 수 있다!\n\n별 3개 이상을 받아야 이 스테이지를 통과한다!\n\n힌트: \a로 적을 피해\n빙산 위에 계속 버틸 수도 있다!
- 판단: 미끄러운 빙산에서 동료 배우를 몸으로 밀어 떨어뜨린다. 본인도 미끄러져 떨어질 위험과 공격 동작의 더 강한 충돌 효과를 보존한다.
- 모드 차이: ordinary의 동료 배우가 NC에서는 닌자로 바뀐다. 최소 3별과 공격 동작으로 회피·빙산 유지도 가능하다는 두 번째 용도를 보존한다.
- 숫자 역할: [["3", "통과 최소 별"]]
- 권고: 공격 행동 토큰을 물리 버튼명으로 바꾸지 않는다.
- 원문 행 SHA-256: 051b51deea097b235be7bdaee325c3b0e5b63d84ea8a54fdd3fbad1a571d8d62
- 선택 필요 후보: film_referee_command_voice

### level-unit:DINOSAUR_MAIN

- Asset: dinosaur
- 관련 레코드: global_en:IDS_DINOSAUR_MAIN_TITLE, global_en:TIT_DINOSAUR_MAIN_TITLE, global_en:IDS_INSTRUCT_LEVEL_DINO_MF, global_en:IDS_INSTRUCT_NC_DINO_MF, global_en:IDS_DINOSAUR_MF_DESC, global_en:IDS_DINOSAUR_MF_DESC_3, global_en:IDS_DINOSAUR_MF_DESC_4, global_en:IDS_BAT_DINOSAUR_MF_DESC, global_en:LOCK_LEVEL_5_MAIN, global_en:IDS_CHAMP_DINOSAUR_MF_DESC

**global_en:IDS_INSTRUCT_LEVEL_DINO_MF**

- EN: Fight on a runaway raft and stay out of the water!\nThe river is dangerous! Piranhas will eat your flesh!\nBeware of the angry Tyrannosaurus Rex guest star!
- FR: Battez-vous sur un radeau à la dérive et restez\nhors de l'eau. La rive est dangereuse.\nLes piranhas vont vous grignoter tout cru.\nMéfiez-vous du tyrannosaure !
- DE: Kampf auf abdriftendem Floß, nicht ins Wasser fallen!\nDer Fluss ist gefährlich! Piranhas essen Ihr Fleisch!\nAchtung vor dem Stargast,\ndem wütenden Tyrannosaurus Rex!
- KO 후보: 폭주하는 뗏목 위에서 싸우며 물에 빠지지 마라!\n강은 위험하다! 피라냐가 네 살을 뜯어 먹는다!\n분노한 특별 출연자 티라노사우루스 렉스를 조심해라!
- 판단: 폭주하는 뗏목, 위험한 강과 피라냐, 분노한 티라노사우루스 렉스 특별 출연자를 구별한다. 공룡은 경계 대상이며 일반 지침에 보스 처치 조건은 없다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: 명시된 아라비아 숫자 없음
- 권고: 특별 출연자는 영화 촬영의 메타 농담을 보존하는 후보 표현이다.
- 원문 행 SHA-256: b9a0e0752d9fb205e64fb2588061ce9a0eb27652bd89f15275dbae380efad4f0
- 선택 필요 후보: film_referee_command_voice, guest_star_voice

**global_en:IDS_INSTRUCT_NC_DINO_MF**

- EN: Fight on a runaway raft and stay out of the water!\nThe river is dangerous! Piranhas will eat your flesh!\nBeware of the angry Tyrannosaurus Rex guest star!\n\nTO PASS THIS LEVEL:\nScore at least 3 Stars and defeat Monkey!\n\nHINT: If you fall in the river, jump back\nonto the raft as quick as you can!\n
- FR: Battez-vous sur un radeau à la dérive et restez hors\nde l'eau. La rive est dangereuse. Les piranhas vont\nvous grignoter tout cru.\nMéfiez-vous du tyrannosaure !\n\nPOUR RÉUSSIR CE NIVEAU :\ngagnez au moins 3 étoiles et battez Monkey !\n\nCONSEIL : si vous tombez dans la rivière, remontez\nsur le radeau le plus vite possible !
- DE: Kampf auf abdriftendem Floß, nicht ins Wasser fallen.\nDer Fluss ist gefährlich! Piranhas essen Ihr Fleisch!\nAchtung vor dem Stargast,\ndem wütendenTyrannosaurus Rex!\n\nFÜR NÄCHSTEN LEVEL:\nMindestens 3 Sterne verdienen und Monkey schlagen\n\nTIPP: Fallen Sie in den Fluss,\nso schnell wie möglich zurück auf das Floß springen!
- KO 후보: 폭주하는 뗏목 위에서 싸우며 물에 빠지지 마라!\n강은 위험하다! 피라냐가 네 살을 뜯어 먹는다!\n분노한 특별 출연자 티라노사우루스 렉스를 조심해라!\n\n이 스테이지의 통과 조건:\n별 3개 이상을 받고 손오공을 물리쳐라!\n\n힌트: 강에 빠지면 최대한 빨리\n뗏목 위로 다시 뛰어올라라!\n
- 판단: 폭주하는 뗏목, 위험한 강과 피라냐, 분노한 티라노사우루스 렉스 특별 출연자를 구별한다. 공룡은 경계 대상이며 일반 지침에 보스 처치 조건은 없다.
- 모드 차이: 최소 3별 AND 개인명 Monkey의 후보 손오공 격파다. 강에 빠졌을 때 뗏목으로 신속히 뛰어오르며 끝의 줄바꿈을 보존한다.
- 숫자 역할: [["3", "통과 최소 별"]]
- 권고: 특별 출연자는 영화 촬영의 메타 농담을 보존하는 후보 표현이다.
- 원문 행 SHA-256: e1aaeb32f35eddf68fe386ed9f4c9b8e4c5b6f6588f431e191bd7f66d6ebb573
- 선택 필요 후보: film_referee_command_voice, cast_name_candidate_inheritance, guest_star_voice

### level-unit:DINOSAUR_CLOSING

- Asset: dinosaur_closing_scene
- 관련 레코드: global_en:IDS_DINOSAUR_CLOSING_TITLE, global_en:TIT_DINOSAUR_CLOSING_TITLE, global_en:IDS_INSTRUCT_LEVEL_DINO_CS, global_en:IDS_INSTRUCT_LEVEL_DINO_CS, global_en:IDS_DINOSAUR_CS_DESC, global_en:IDS_DINOSAUR_CS_DESC_3, global_en:IDS_DINOSAUR_CS_DESC_4, global_en:LOCK_LEVEL_5_CLOSING
- 클로징 숫자 대조: {"source_pairs": [{"stars": 3, "required": 7}, {"stars": 5, "required": 14}], "templates": [{"config": "DinosaurCSTemplate_Med", "StarThree": "7", "StarFive": "10", "matches_source_instruction_3_and_5": false}, {"config": "DinosaurCSTemplate_Easy", "StarThree": "6", "StarFive": "9", "matches_source_instruction_3_and_5": false}, {"config": "DinosaurCSTemplate_Hard", "StarThree": "7", "StarFive": "14", "matches_source_instruction_3_and_5": true}], "conclusion": "Exact text-to-config comparison only. All six source instruction pairs match Hard; this does not prove the runtime difficulty selector."}

**global_en:IDS_INSTRUCT_LEVEL_DINO_CS**

- EN: Stop the giant climbing fish from eating you!\nThrow a turtle and hit the fish on the head!\n\nPress \g to pick up a turtle!\nPress \g again to throw the turtle!\nPress \j to jump over attacking turtles!\n\nHit the fish with the turtle 7 times for 3 Stars!\nHit the fish with the turtle 14 times for 5 Stars!
- FR: Arrêtez le poisson géant qui veut vous dévorer !\nFrappez le poisson en lançant une tortue !\n\nAppuyez sur \g pour prendre une tortue.\nAppuyez de nouveau sur \g pour la lancer.\nAppuyez sur \j pour parer les attaques de tortues.\n\nCognez le poisson 7 fois pour gagner 3 étoiles.\nCognez le poisson 14 fois pour gagner 5 étoiles.
- DE: <0.9>Stoppen Sie kletternden Riesenfisch, der Sie verspeisen will!\nVerdreschen Sie den Fischkopf mit einer Schildkröte!\n\nDrücken Sie \g, um Schildkröte aufzulesen!\nDrücken Sie nochmals \g, um Schildkröte zu schleudern!\nDrücken Sie \j, um vor Schildkrötenangriff in\nDeckung zu gehen!\n\n7 Mal Fisch mit Schildkröte vermöbeln = 3 Sterne!\n14 Mal Fisch mit Schildkröte vermöbeln = 5 Sterne!
- KO 후보: 기어오르는 거대 물고기에게 잡아먹히지 마라!\n거북이를 던져 물고기의 머리를 맞혀라!\n\n\g를 눌러 거북이를 집어라!\n\g를 다시 눌러 거북이를 던져라!\n\j를 눌러 덤벼드는 거북이를 뛰어넘어라!\n\n거북이로 물고기를 7번 맞히면 별 3개!\n거북이로 물고기를 14번 맞히면 별 5개!
- 판단: 기어오르는 거대 물고기의 머리를 거북이로 맞힌다. 거북이 집기→다시 눌러 던지기와 공격해 오는 거북이 뛰어넘기가 구별된다. 7/14는 명중 횟수, 3/5는 별 평가다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: [["7", "거북이로 물고기 명중 횟수"], ["3", "별 평가"], ["14", "명중 횟수"], ["5", "별 평가"]]
- 권고: 물고기 처치 수, 거북이 구조 수 또는 정해진 물리 버튼으로 바꾸지 않는다.
- 원문 행 SHA-256: 8bc59294e8bf2e7e53e4e951f56865354c1067f366a580e6357e8c8358c9e4cf
- 선택 필요 후보: film_referee_command_voice

### level-unit:DINOSAUR_DELETED

- Asset: dinosaur_deleted_scene
- 관련 레코드: global_en:IDS_DINOSAUR_DELETED_TITLE, global_en:TIT_DINOSAUR_DELETED_TITLE, global_en:IDS_INSTRUCT_LEVEL_DINO_DS, global_en:IDS_INSTRUCT_NC_DINO_DS, global_en:IDS_DINOSAUR_DS_DESC, global_en:IDS_DINOSAUR_DS_DESC_3, global_en:IDS_DINOSAUR_DS_DESC_4, global_en:IDS_BAT_DINOSAUR_DS_DESC, global_en:LOCK_LEVEL_5_DELETED

**global_en:IDS_INSTRUCT_LEVEL_DINO_DS**

- EN: Fight on sinking lily pads and stay out of the water!\nThe little flesh-eating fish will nibble you quickly!\nThe big flesh-eating fish will swallow you whole!
- FR: Battez-vous sur les feuilles de nénuphar et restez hors\nde l'eau ! Les mini-poissons vous mordillent jusqu'aux\nos ! Les gros poissons avalent tout d'un coup !
- DE: Kampf auf sinkenden Seerosenblättern,\nnicht ins Wasser fallen!\nKleine Fleischfressfische knabbern Sie schnell auf!\nDer große Fisch verschlingt Sie am Stück!
- KO 후보: 가라앉는 수련 잎 위에서 싸우며 물에 빠지지 마라!\n작은 식인 물고기는 순식간에 네 살을 뜯어 먹는다!\n큰 식인 물고기는 너를 통째로 삼킨다!
- 판단: 가라앉는 수련 잎 위 전투, 작은 물고기의 빠른 살 뜯기와 큰 물고기의 통째 삼키기가 구분된다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: 명시된 아라비아 숫자 없음
- 권고: 수련 잎은 EN lily pads 및 FR nénuphar/DE Seerosenblätter와 일치하는 식물 후보다. 연잎으로 자동 치환하지 않는다.
- 원문 행 SHA-256: da97949fda142eba7842f7971176c783b960a84e9891d8d7ace1d18e9aa9146b
- 선택 필요 후보: film_referee_command_voice, lily_pad_name

**global_en:IDS_INSTRUCT_NC_DINO_DS**

- EN: Fight on sinking lily pads and stay out of the water!\nThe little flesh-eating fish will nibble you quickly!\nThe big flesh-eating fish will swallow you whole!\n\nYou must score 3 Stars or more to pass this level!!\n\nHINT: If you get knocked into the water, bash\nall buttons and wriggle Left thumbstick as fast you can!
- FR: Battez-vous sur les feuilles de nénuphar et restez\nhors de l'eau ! Les mini-poissons vous mordillent\njusqu'aux os ! Les gros poissons avalent tout\nd'un coup !\n\nVous devez gagner au moins 3\nétoiles pour réussir ce niveau !\n\nCONSEIL : si vous tombez dans l'eau, appuyez sur\ntoutes les touches et utilisez le stick analogique\ngauche le plus vite possible !
- DE: Kampf auf sinkenden Seerosenblättern,\nnicht in Wasser fallen!\nKleine Fleischfressfische knabbern Sie schnell auf!\nDer große Fisch verschlingt Sie am Stück!\n\nSie müssen 3 Sterne oder mehr verdienen,\num in den nächsten Level zu kommen\n\nTIPP: Fallen Sie ins Wasser, schnell alle Tasten\ndrücken und linken Ministick bewegen,\nso schnell Sie können!
- KO 후보: 가라앉는 수련 잎 위에서 싸우며 물에 빠지지 마라!\n작은 식인 물고기는 순식간에 네 살을 뜯어 먹는다!\n큰 식인 물고기는 너를 통째로 삼킨다!\n\n별 3개 이상을 받아야 이 스테이지를 통과한다!!\n\n힌트: 물에 빠지면 모든 버튼을 마구 누르고\n왼쪽 스틱을 최대한 빨리 흔들어라!
- 판단: 가라앉는 수련 잎 위 전투, 작은 물고기의 빠른 살 뜯기와 큰 물고기의 통째 삼키기가 구분된다.
- 모드 차이: 최소 3별이다. 물에 빠졌을 때 모든 버튼을 연타하고 왼쪽 스틱을 빠르게 흔드는 두 물리 조작을 모두 보존한다.
- 숫자 역할: [["3", "통과 최소 별"]]
- 권고: 수련 잎은 EN lily pads 및 FR nénuphar/DE Seerosenblätter와 일치하는 식물 후보다. 연잎으로 자동 치환하지 않는다.
- 원문 행 SHA-256: 6195d5541ef29b2a37bbaa9c479c7513582df009b2a34e7a760cac7104a51077
- 선택 필요 후보: film_referee_command_voice, lily_pad_name

## 인간 판단 후보

### film_referee_command_voice

짧은 명령, 느낌표, 촬영·배우·별 평가 어휘를 통해 과장된 진행자/감독 같은 지침 어조를 유지한다. 문법적으로 어색한 영어를 한국어 비문이나 특정 인종의 말투로 그대로 재현하지는 않는다. 실제 발화자가 항상 같은 캐릭터라는 증거는 없다.
- 현재 자연스러운 명령조 유지: 조작 목적을 명확히 한다.
- 더 과장된 구어체 검토: 희극성을 늘릴 수 있으나 의미와 조작 명료성을 다시 검토해야 한다.
- 권고: 말투를 소스에서 확인된 기능적 지침 어조로 다루고 특정 캐릭터 성격으로 확정하지 않는다. 최종 인간 어조 승인이 남는다.

### cast_name_candidate_inheritance

촙 & 스틱스, 손오공, 루시 캐논, 마스터 쇼-유, 닌자 푸 히야, 쉬탄 사우어, 샤오 팅은 현재 미승인 캐릭터 이름 후보와 연결된다. Xui를 쉬탄으로 부르는 짧은 재지칭은 같은 인물을 가리키며 별도 UI 짧은 이름 후보와는 범위가 다르다.
- 현재 매뉴얼 유래 이름을 문장 안 후보로 유지한다.
- 이름 승인 시 문장 내 짧은 호칭 범위도 함께 결정한다.
- 권고: 인물 동일성과 별/보스 AND 관계는 보존됐다. 매뉴얼 근거를 인간 승인으로 간주하거나 이전 UI 후보를 자동 교체하지 않는다.

### life_ring_name

life rings는 구명용 고리다. 구명튜브는 알아보기 쉽지만 실제 재질을 특정하지 않는 구명환이라는 선택지도 있다.
- 구명튜브 유지: 친숙한 명칭을 쓴다.
- 구명환 계열 검토: 물체 명칭을 더 중립적으로 한다.
- 권고: 구조 기능은 분명하므로 현 문장을 오류로 보지 않는다. 영상 물체와 명칭 취향은 인간이 선택한다.

### lily_pad_name

EN lily pads, FR nénuphar와 DE Seerosenblätter는 수련 잎을 뒷받침한다.
- 수련 잎 유지: 식물명 정확성을 보존한다.
- 더 일반적인 물 위 잎사귀 표현 검토: 인지하기 쉽지만 식물 정보를 줄인다.
- 권고: 수련 잎이 의미상 지지된다. 최종 용어 승인은 별도다.

### guest_star_voice

Tyrannosaurus Rex guest star는 영화 촬영 설정의 농담이다. 특별 출연자라는 후보는 역할을 보존한다.
- 특별 출연자 유지: 방송/영화 표현을 살린다.
- 초대 손님/게스트 계열: 더 구어적이나 영화의 출연자 맥락이 약해질 수 있다.
- 권고: 현 후보를 유지 가능한 표현으로 제시한다. 감독/심판 같은 명령조의 세부 어감은 인간 검토를 받는다.

### combat_terms_manual_candidates

필살기, 조롱/조롱하기, 스핀 어택, 반격은 수집된 한국어 매뉴얼 근거와 문맥상 연결된다. 매뉴얼 인용은 용어 채택 승인이나 이 타깃 개정판의 UI 일치 증거가 아니다.
- 매뉴얼 유래 후보를 해당 행동에 채택하고 이전 UI 후보와 따로 재대조한다.
- 이전 UI 표현을 유지할지 명시적으로 선택한다.
- 권고: 같은 행동의 이름만 비교한다. 행동 토큰을 기본 물리 버튼으로 바꾸지 않는다. 기존 초안을 일괄 교체하지 않는다.

## 유지한 차이와 한계

- All six closing scene instruction pairs match Hard templates. Other supplied Easy/Med pairs differ. This is source evidence, not a proved runtime difficulty selector.
- NC uses the same six closing instruction IDs as ordinary mode. No NC closing translation was invented.
- Ordinary instruction text composes with a separately selected combat-rule string. It does not prove active kills/lives/time/team rules.
- The two-star penalty and five lives are explicit in NC KUNGFU_MF alone. No general boss penalty is inferred.
- WAREHOUSE_MAIN maps to dojo_deleted_scene while WAREHOUSE_DELETED maps to warehouse; pointer identity was not corrected to folder intuition.
- Empty INF values, empty C strings, null pointers and missing named keys remain separate.
- Literal Directional Pad, Left thumbstick and all buttons are physical controls; floor buttons are traps; action tokens remain configuration-dependent actions.
- FR/DE support context but do not override EN or authorize adding language-specific controls, thresholds, targets or line breaks.
- Korean phrasing redistributes some clauses across adjacent source lines while all token segment assignments remain unchanged. This is recorded as an unapproved explicit-layout choice, not approval of content relocation, width or presentation.

## 남은 검증

- Human wording, name, term and voice approval
- Runtime difficulty, score-to-star and penalty selection, effective wave/template overrides
- Final Hangul glyph/encoding supply and renderer reachability
- Confirmed consumer geometry, explicit line placement and presentation approval
- Exact product artifact build/reinsertion and runtime verification

원본·기존 초안·이전 검토·게임 파일·빌드 파일을 수정하지 않았다. UI, 에뮬레이터, 창/프로세스 조사, 입력 조작은 수행하지 않았다. 모든 결과는 미승인·빌드 미선택 상태다.
