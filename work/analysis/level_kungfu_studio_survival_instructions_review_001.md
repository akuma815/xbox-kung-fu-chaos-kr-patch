# level_kungfu_studio_survival_instructions_review_001

독립 의미·기계 검토다. 사람의 승인, 배포 가능 판정, 번역 선택 또는 런타임 검증이 아니다. 초안 문장은 수정하지 않았다.

## 결과

No confirmed semantic defect or mechanical mismatch found. Human wording decisions, explicit layout and consumer/runtime verification remain pending.
- 완결 지침 12개, 보호 토큰 78개. EN/FR/DE를 각각 1,115개 독립 재파싱하고 EN 기준 추출과 대조했다.
- 전체 문맥 325개 레코드와 설명 88개, 실제 XBE 포인터/소스 구간을 재대조했다. 전체 ISO 해시는 재계산하지 않고 objects.txt의 정확한 ISO 구간과 이미지 크기만 직접 확인했다.
- 모든 숫자는 단순 나열뿐 아니라 인원/횟수/별/목숨의 역할을 대조했다. 실제 LF를 삽입하지 않았고, 빈 구간·끝 줄바꿈·줄바꿈 앞 공백·행동 토큰 위치를 검증했다.

## 정확한 입력

- Draft: workspace/text/translation/level_kungfu_studio_survival_instructions_draft_001.json
- Draft SHA-256: 2f23af9610e6b1c4e8c03ad9357cd834b5e12511485edf5404a30ae4b2cb3a69
- Context: workspace/text/reports/level_kungfu_studio_survival_instructions_001/context.json
- Context SHA-256: 0e558a6ca9eada71887eaa850fa762725ccba6cf0520ff02324e0684333e0870
- Full context SHA-256: 21cad12a89148a241259730ad4399a6fcd90a603770454932ac2d4997cdaf1c6

## 단위별 검토

### level-unit:KUNGFU_MAIN

- Asset: kungfu
- 관련 레코드: global_en:IDS_KUNGFU_MAIN_TITLE, global_en:TIT_KUNGFU_MAIN_TITLE, global_en:IDS_INSTRUCT_LEVEL_KUNGFU_MF, global_en:IDS_INSTRUCT_NC_KUNGFU_MF, global_en:IDS_KUNGFU_MF_DESC, global_en:IDS_KUNGFU_MF_DESC_3, global_en:IDS_KUNGFU_MF_DESC_4, global_en:IDS_BAT_KUNGFU_MF_DESC, global_en:LOCK_LEVEL_1_MAIN, global_en:IDS_CHAMP_KUNGFU_MF_DESC

**global_en:IDS_INSTRUCT_LEVEL_KUNGFU_MF**

- EN: Big brawl on the riverfront! Throw everything!\nRun up closing canopies! Punch on junkboats!\nDuke it out on the docks!
- FR: Grosse bagarre sur le bord de la rivière ! Jetez tout !\nMontez sur les auvents ! Cognez-vous sur les rafiots !\nJouez du poing sur les quais !
- DE: Große Prügelei am Fluss!\nWerfen Sie mit allen Gegenständen!\nRennen Sie schließende Markisen hoch!\nSchlägerei auf Dschunken!\nErbitterte Kämpfe auf den Docks!
- KO 후보: 강변의 대난투다! 뭐든 던져라!\n닫히는 차양을 달려 올라가라! 정크선 위에서 싸워라!\n부두에서 주먹으로 승부를 내라!
- 판단: 강변 난투, 아무 물건이나 던지기, 닫히는 차양 위로 달리기, 정크선 전투, 부두 주먹싸움이라는 경로와 명령을 보존한다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: 명시된 아라비아 숫자 없음
- 권고: 정크선은 junkboats의 선박 종류다. junk를 폐품으로 읽지 않는다.
- 원문 행 SHA-256: 7f9b1a3f156925cb526e9c7d4f2fb6ee043b3a83dcaa567f6d61988c0841ebb8
- 선택 필요 후보: film_referee_command_voice, junkboat_name

**global_en:IDS_INSTRUCT_NC_KUNGFU_MF**

- EN: Big brawl on the riverfront! Throw everything!\nRun up closing canopies! Punch on junkboats!\nDuke it out on the docks!\n\nTO PASS THIS LEVEL:\nDefeat Ninjas to score at least 3 Stars!!\nDefeat the boss Xui Tan Sour!!\nYou will lose 2 Stars if you do not defeat Xui!\n\nHINT: You have 5 lives but collect\ngolden awards for extra lives!
- FR: Grosse bagarre sur le bord de la rivière ! Jetez tout !\nMontez sur les auvents ! Cognez sur les rafiots !\nJouez du poing sur les quais !\n\nPOUR RÉUSSIR CE NIVEAU :\nbattez les ninjas pour gagner au moins 3 étoiles !!\nBattez le caïd Xui Tan Sour\nou vous perdrez 2 étoiles !\n\nCONSEIL : vous disposez de 5 vies, mais récupérez\nles trophées en or pour obtenir des vies supplémentaires !
- DE: <0.9>Große Prügelei am Fluss!\nWerfen Sie mit allen Gegenständen!\nRennen Sie schließende Markisen hoch! Schlägerei auf\nDschunken! Erbitterte Kämpfe auf den Docks!\n\nFÜR NÄCHSTEN LEVEL:\nSchlagen Sie Ninjas für mindestens 3 Sterne!!\nEndgegner Xui Tan Sour schlagen!!\nSie verlieren 2 Sterne, wenn Sie Xui nicht schlagen!\n\nTIPP: Sie haben 5 Leben, können aber \ngoldene Pokale für Extraleben sammeln!
- KO 후보: 강변의 대난투다! 뭐든 던져라!\n닫히는 차양을 달려 올라가라! 정크선 위에서 싸워라!\n부두에서 주먹으로 승부를 내라!\n\n이 스테이지의 통과 조건:\n닌자들을 물리쳐 별 3개 이상을 받아라!!\n보스 쉬탄 사우어를 물리쳐라!!\n쉬탄을 물리치지 못하면 별 2개를 잃는다!\n\n힌트: 목숨은 5개지만 황금 보상을\n모으면 목숨을 더 얻을 수 있다!
- 판단: 강변 난투, 아무 물건이나 던지기, 닫히는 차양 위로 달리기, 정크선 전투, 부두 주먹싸움이라는 경로와 명령을 보존한다.
- 모드 차이: 최소 3별 AND 쉬탄 사우어 격파다. 쉬탄을 못 이기면 별 2개 손실이라는 이 항목만의 벌점, 초기 목숨 5개와 황금 보상 추가 목숨이 유지된다. 다른 보스에 벌점을 복사하지 않는다.
- 숫자 역할: [["3", "통과 최소 별"], ["2", "쉬탄 미격파 시 잃는 별"], ["5", "목숨 수"]]
- 권고: 정크선은 junkboats의 선박 종류다. junk를 폐품으로 읽지 않는다.
- 원문 행 SHA-256: 330f4f8553c1a81a52e90f95d1cca86495ea042d88949158c8a9506c0a5ab3a3
- 선택 필요 후보: film_referee_command_voice, cast_name_candidate_inheritance, junkboat_name

### level-unit:KUNGFU_CLOSING

- Asset: kungfu_closing_scene
- 관련 레코드: global_en:IDS_KUNGFU_CLOSING_TITLE, global_en:TIT_KUNGFU_CLOSING_TITLE, global_en:IDS_INSTRUCT_LEVEL_KUNGFU_CS, global_en:IDS_INSTRUCT_LEVEL_KUNGFU_CS, global_en:IDS_KUNGFU_CS_DESC, global_en:IDS_KUNGFU_CS_DESC_3, global_en:IDS_KUNGFU_CS_DESC_4, global_en:LOCK_LEVEL_1_CLOSING
- 클로징 숫자 대조: {"source_pairs": [{"stars": 3, "required": 40}, {"stars": 5, "required": 65}], "templates": [{"config": "KungFuCSTemplate_Hard", "StarThree": "40", "StarFive": "65", "matches_source_instruction_3_and_5": true}], "conclusion": "Exact text-to-config comparison only. All six source instruction pairs match Hard; this does not prove the runtime difficulty selector."}

**global_en:IDS_INSTRUCT_LEVEL_KUNGFU_CS**

- EN: Stuntmen are falling out the window! Save them!\nLarge objects are falling out the window! Avoid them!\n\nBounce 40 stuntmen for 3 Stars!\nBounce 65 stuntmen for 5 Stars!\n\nPress \j to jump quickly from side to side!
- FR: Des cascadeurs tombent de la fenêtre. Sauvez-les !\nDe gros objets tombent de la fenêtre. Évitez-les !\n\nSauvez 40 cascadeurs pour gagner 3 étoiles.\nSauvez 65 cascadeurs pour gagner 5 étoiles.\n\nAppuyez sur \j pour sauter\nrapidement d'un côté à l'autre.
- DE: Stuntleute fallen aus dem Fenster. Hilfe!\nGroße Gegenstände fallen aus dem Fenster. Vorsicht!\n\n40 Stuntleute = 3 Sterne!\n65 Stuntleute = 5 Sterne!\n\nMit \j schnell aus dem Weg springen!
- KO 후보: 창문에서 스턴트맨들이 떨어진다! 구해라!\n창문에서 큰 물건들도 떨어진다! 피해라!\n\n스턴트맨 40명을 튕겨 구하면 별 3개!\n스턴트맨 65명을 튕겨 구하면 별 5개!\n\n\j를 눌러 좌우로 빠르게 뛰어다녀라!
- 판단: 창문에서 떨어지는 스턴트맨은 튕겨 구조하고 큰 낙하물은 피한다. 40/65명은 구조 수, 3/5는 별이다. 점프 동작으로 좌우를 빠르게 오간다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: [["40", "튕겨 구조한 스턴트맨 수"], ["3", "별 평가"], ["65", "구조 수"], ["5", "별 평가"]]
- 권고: 스턴트맨을 떨어뜨리거나 큰 물건을 구조하는 의미가 아니다.
- 원문 행 SHA-256: 416947277155ec805bd8e41432a55f0feb1a664d58a48ffd56978d391c34be76
- 선택 필요 후보: film_referee_command_voice

### level-unit:KUNGFU_DELETED

- Asset: kungfu_deleted_scene
- 관련 레코드: global_en:IDS_KUNGFU_DELETED_TITLE, global_en:TIT_KUNGFU_DELETED_TITLE, global_en:IDS_INSTRUCT_LEVEL_KUNGFU_DS, global_en:IDS_INSTRUCT_NC_KUNGFU_DS, global_en:IDS_KUNGFU_DS_DESC, global_en:IDS_KUNGFU_DS_DESC_3, global_en:IDS_KUNGFU_DS_DESC_4, global_en:IDS_BAT_KUNGFU_DS_DESC, global_en:LOCK_LEVEL_1_DELETED

**global_en:IDS_INSTRUCT_LEVEL_KUNGFU_DS**

- EN: Leap over the rotating pole!\nPunch the pole to change its direction!\nPress JUMP to leap! Press SPIN ATTACK to punch!
- FR: Sautez sur les mâts pivotants !\nCognez le mât pour changer sa direction !\nAppuyez sur SAUTER pour bondir !\nAppuyez sur ATTAQUE TOURNANTE pour cogner !
- DE: <0.9>Springen Sie über den Drehstock!\nSchlagen Sie den Drehstock,\num seine Richtung zu wechseln!\nDrücken Sie SPRINGEN, um zu springen!\nDrücken Sie RUNDUMANGRIFF, um zu schlagen!
- KO 후보: 회전하는 장대를 뛰어넘어라!\n장대를 때려 회전 방향을 바꿔라!\n점프로 뛰어넘고 스핀 어택으로 장대를 쳐라!
- 판단: 회전 장대를 뛰어넘고 쳐서 회전 방향을 바꾼다. ordinary는 JUMP/SPIN ATTACK 이름을 쓰며 NC는 토큰을 쓴다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: 명시된 아라비아 숫자 없음
- 권고: 회전 방향 전환과 점프/스핀 어택의 기능이 서로 바뀌지 않는다.
- 원문 행 SHA-256: 01cfe01058af040f71f496a1db63a2bf986bc985e65d36cd03da3b42c3177015
- 선택 필요 후보: film_referee_command_voice, combat_terms_manual_candidates

**global_en:IDS_INSTRUCT_NC_KUNGFU_DS**

- EN: Leap over the rotating pole!\nPunch the pole to change its direction!\n\nPress \j to jump!\nPress \s to knock the pole back!\n\nHINT: When surrounded by enemies in main levels\nuse SPIN ATTACK \s to make some space!
- FR: Sautez par dessus le bras rotatif !\nCognez le bras pour changer sa direction !\nAppuyez sur \j pour sauter !\nAppuyez sur \s pour revenir !\n\nCONSEIL : aux niveaux principaux, lorsque vous êtes\ncerné par vos ennemis, utilisez une\nATTAQUE TOURNANTE \s pour vous dégager !
- DE: Springen Sie über den Drehstock!\nSchlagen Sie den Drehstock,\num seine Richtung zu wechseln!\n\nDrücken Sie \j, um zu springen!\nDrücken Sie \s, um den Stock zurückzuschlagen!\n\nTIPP: Wenn Sie in einem Hauptlevel von Gegnern\numgeben sind, machen Sie RUNDUMANGRIFF\n\s, um Platz zu schaffen!
- KO 후보: 회전하는 장대를 뛰어넘어라!\n장대를 때려 회전 방향을 바꿔라!\n\n\j를 눌러 뛰어넘어라!\n\s를 눌러 장대를 반대쪽으로 쳐내라!\n\n힌트: 본편 스테이지에서 적에게 둘러싸이면\n스핀 어택 \s로 싸울 공간을 확보해라!
- 판단: 회전 장대를 뛰어넘고 쳐서 회전 방향을 바꾼다. ordinary는 JUMP/SPIN ATTACK 이름을 쓰며 NC는 토큰을 쓴다.
- 모드 차이: 점프 토큰으로 뛰어넘고 스핀 어택 토큰으로 장대를 반대로 친다. 본편에서 포위됐을 때 스핀 어택으로 공간을 만들라는 힌트를 보존한다. 없는 별 조건을 보충하지 않는다.
- 숫자 역할: 명시된 아라비아 숫자 없음
- 권고: 회전 방향 전환과 점프/스핀 어택의 기능이 서로 바뀌지 않는다.
- 원문 행 SHA-256: b4d03f70f8b3972ce4a04c34e80b4db72d72a6a29731eedb0f31cd4ad7688520
- 선택 필요 후보: film_referee_command_voice, combat_terms_manual_candidates

### level-unit:WAREHOUSE_MAIN

- Asset: dojo_deleted_scene
- 관련 레코드: global_en:IDS_WAREHOUSE_MAIN_TITLE, global_en:TIT_WAREHOUSE_MAIN_TITLE, global_en:IDS_INSTRUCT_LEVEL_WAREHOUSE_MF, global_en:IDS_INSTRUCT_NC_WAREHOUSE_MF, global_en:IDS_WAREHOUSE_MF_DESC, global_en:IDS_WAREHOUSE_MF_DESC_3, global_en:IDS_WAREHOUSE_MF_DESC_4, global_en:LOCK_LEVEL_7_MAIN

**global_en:IDS_INSTRUCT_LEVEL_WAREHOUSE_MF**

- EN: Your jealous co-stars want to upstage you\nand steal the starring part!\nFight them two at a time with all your skill!\n\nYou must receive 4 Stars to pass.\n
- FR: Vos partenaires jaloux veulent vous voler la vedette\net votre rôle !\nSoyez habile pour en affronter deux à la fois !\n\nIl vous faut 4 étoiles pour réussir.\n
- DE: Eifersüchtige Darstellerkollegen wollen Ihnen die Schau stehlen\nund die Hauptrolle wegnehmen!\nKämpfen Sie, so gut Sie können gegen zwei zusammen!\n\nSie brauchen 4 Sterne, um weiter zu kommen.\n
- KO 후보: 너를 질투하는 동료 배우들이 너를 제치고\n주연 자리를 빼앗으려 한다!\n모든 실력을 발휘해 한 번에 둘씩 상대해라!\n\n별 4개를 받아야 통과한다.\n
- 판단: 질투하는 동료 배우 둘을 한 번에 상대하며 주연을 지킨다. ordinary 통과는 4별, NC 통과는 최소 4별이고 힌트의 5별 평가는 별개다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: [["4", "통과 별"]]
- 권고: 5별은 최종 장면 잠금 해제와도 관련되지만 그 사실을 이 4별 통과 조건으로 덮어쓰지 않는다.
- 원문 행 SHA-256: b599b3033bb4b0fd685719f41d1d33ac411169a35b7b9f5d81c0ce1ddb385ec4
- 선택 필요 후보: film_referee_command_voice, combat_terms_manual_candidates

**global_en:IDS_INSTRUCT_NC_WAREHOUSE_MF**

- EN: Your jealous co-stars want to upstage you\nand steal the starring part!\nFight them two at a time with all your skill!\n\nTO PASS THIS LEVEL:\nScore at least 4 Stars to pass!\n\nHINT: To get a 5 Star rating use Super\nAttacks to score double points against co-stars!\n
- FR: Vos partenaires jaloux veulent vous voler la vedette\net votre rôle !\nSoyez habile pour en affronter deux à la fois !\n\nPOUR RÉUSSIR CE NIVEAU :\ngagnez au moins 4 étoiles !\n\nCONSEIL : pour obtenir 5 étoiles, utilisez les\nattaques superpuissantes qui vous permettent de\ndoubler vos points face à vos partenaires !
- DE: Eifersüchtige Darstellerkollegen wollen Ihnen die\nSchau stehlen und die Hauptrolle wegnehmen!\nKämpfen Sie, so gut Sie können gegen zwei zusammen!\n\nFÜR NÄCHSTEN LEVEL:\nSie brauchen mindestens 4 Sterne,\num weiter zu kommen!\n\nTIPP: Für 5 Sterne Super-Power-Angriffe nutzen,\num Doppelpunkte gegen Kollegen zu gewinnen.
- KO 후보: 너를 질투하는 동료 배우들이 너를 제치고\n주연 자리를 빼앗으려 한다!\n모든 실력을 발휘해 한 번에 둘씩 상대해라!\n\n이 스테이지의 통과 조건:\n별 4개 이상을 받아라!\n\n힌트: 별 5개 평가를 원한다면\n동료 배우에게 필살기를 써서 두 배 점수를 받아라!\n
- 판단: 질투하는 동료 배우 둘을 한 번에 상대하며 주연을 지킨다. ordinary 통과는 4별, NC 통과는 최소 4별이고 힌트의 5별 평가는 별개다.
- 모드 차이: 최소 4별 통과와 별 5개 목표 힌트를 구분한다. authored_002의 ‘동료 배우에게 필살기를 써서 두 배 점수’는 원문 against co-stars의 범위를 보존하며, 원문에 없는 처치 전제는 추가하지 않는다.
- 숫자 역할: [["4", "통과 별"], ["5", "힌트 목표 평가 별"]]
- 권고: 5별은 최종 장면 잠금 해제와도 관련되지만 그 사실을 이 4별 통과 조건으로 덮어쓰지 않는다.
- 원문 행 SHA-256: 899dc2683bff07f2126cd55a382917a92c01b8884c19bd2ec8415e445a284df6
- 선택 필요 후보: film_referee_command_voice, combat_terms_manual_candidates

### level-unit:WAREHOUSE_DELETED

- Asset: warehouse
- 관련 레코드: global_en:IDS_WAREHOUSE_DELETED_TITLE, global_en:TIT_WAREHOUSE_DELETED_TITLE, global_en:IDS_INSTRUCT_LEVEL_WAREHOUSE_DS, global_en:IDS_INSTRUCT_NC_WAREHOUSE_DS, global_en:IDS_WAREHOUSE_DS_DESC, global_en:IDS_WAREHOUSE_DS_DESC_3, global_en:IDS_WAREHOUSE_DS_DESC_4, global_en:IDS_BAT_WAREHOUSE_DS_DESC, global_en:LOCK_LEVEL_7_DELETED

**global_en:IDS_INSTRUCT_LEVEL_WAREHOUSE_DS**

- EN: The filming is over, but the fighting has just begun!\nFight your co-stars in a behind-the-scenes cage match!\nShow them you're the biggest star!
- FR: Le tournage est terminé, mais une bagarre vient\nd'éclater ! Combattez vos partenaires au cours d'un\nmatch en cage en coulisses !\nMontrez-leur que vous êtes une star !
- DE: Der Dreh ist abgeschlossen,\naber der Kampf hat erst begonnen!\nBekämpfen Sie Ihre Darstellerkollegen in\neinem Käfigkampf hinter den Kulissen!\nBeweisen Sie, dass Sie der größte Star sind!
- KO 후보: 촬영은 끝났지만 싸움은 이제 시작이다!\n카메라 밖 철창 대결에서 동료 배우들과 싸워라!\n네가 최고의 스타라는 걸 보여 줘라!
- 판단: ordinary는 촬영 후 동료 배우들과의 철창 대결이다. NC는 샤오 팅이 사용자를 죽이고 배역을 빼앗으려 하므로 그를 이겨 영화를 지키는 별도 문맥이다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: 명시된 아라비아 숫자 없음
- 권고: NC 최종 5별은 닌자 챌린지 완료 조건이다. ordinary의 동료 배우 전투와 합치지 않는다.
- 원문 행 SHA-256: f37af5131fb2c697dc8dd3954957c12d0e236661a50d24a6009f79ed0910cf3c
- 선택 필요 후보: film_referee_command_voice

**global_en:IDS_INSTRUCT_NC_WAREHOUSE_DS**

- EN: Shao Ting is displeased with your performance!\nHe wants to kill you and play your part himself!\nBeat him at his game and save the movie!\n\nScore 5 Stars to complete Ninja Challenge!
- FR: Shao Ting est mécontent de vous !\nIl veut vous occire et jouer votre rôle lui-même !\nBattez-le à son propre jeu et sauvez le film !\n\nGagnez 5 étoiles pour réussir le défi Ninja !
- DE: Shao Ting ist mit Ihnen unzufrieden!\nEr will Sie töten und die Rolle selber spielen!\nSchlagen Sie ihn, um den Film zu retten!\n\nGewinnen Sie 5 Sterne,\num die Ninja-Aufgabe zu schaffen!
- KO 후보: 샤오 팅이 네 연기에 불만을 품었다!\n너를 죽이고 네 배역을 직접 연기하려 한다!\n그가 벌인 싸움에서 이겨 영화를 구해라!\n\n별 5개를 받아 닌자 챌린지를 완료해라!
- 판단: ordinary는 촬영 후 동료 배우들과의 철창 대결이다. NC는 샤오 팅이 사용자를 죽이고 배역을 빼앗으려 하므로 그를 이겨 영화를 지키는 별도 문맥이다.
- 모드 차이: 샤오 팅을 이겨 영화를 지키며 별 5개로 닌자 챌린지를 완료한다. 앞 스테이지의 4별 통과 및 5별 잠금 해제와 구분한다.
- 숫자 역할: [["5", "NC 완료 별"]]
- 권고: NC 최종 5별은 닌자 챌린지 완료 조건이다. ordinary의 동료 배우 전투와 합치지 않는다.
- 원문 행 SHA-256: 0bf30185f82c7d10cbbe458b80d4ca31e6591b0498224c8cea2d7002675dc918
- 선택 필요 후보: film_referee_command_voice, cast_name_candidate_inheritance

### level-unit:NC_SURVIVAL_1

- Asset: survival1
- 관련 레코드: global_en:IDS_NC_SURVIVAL_1_TITLE, global_en:TIT_NC_SURVIVAL_1_TITLE, global_en:IDS_INSTRUCT_NC_SURVIVAL1, global_en:IDS_NC_SURVIVAL_1_DESC, global_en:IDS_NC_SURVIVAL_1_DESC_3, global_en:IDS_NC_SURVIVAL_1_DESC_4

**global_en:IDS_INSTRUCT_NC_SURVIVAL1**

- EN: Performance is rated from 1 to 5 Stars!\nKill lots of Ninjas to get a better star rating!!\n\nScore at least 3 Stars to pass!!!\n\nHINT: Your basic moves are:\n\b - BLOCK\n\a - ATTACK\n\j - JUMP\n\g - TRIP/PICK UP/THROW
- FR: <0.9>Les performances sont évaluées à l'aide\nd'étoiles, de 1 à 5 ! Tuez un maximum de\nninjas pour améliorer votre score !\n\nIl vous faut au moins 3 étoiles pour\npasser au niveau suivant !!!\n\nCONSEIL : vos figures de base sont\n\b - BLOQUER\n\a - ATTAQUER\n\j - SAUTER\n\g - FAIRE CHUTER/SAISIR/LANCER
- DE: <0.9>Leistung wird mit 1 bis 5 Sternen bewertet!\nSchlagen Sie viele Ninjas, um eine\nbessere Bewertung zu erhalten!!\n\nSie brauchen mindestens 3 Sterne,\num in den nächsten Level zu kommen!!!\n\nTIPP: Machen Sie Grundbewegungen:\n\b - BLOCKEN\n\a - ANGRIFF\n\j - SPRINGEN\n\g - BEINSTELLEN/GREIFEN/WERFEN
- KO 후보: 연기는 별 1개부터 5개까지 평가받는다!\n닌자를 많이 죽여 더 좋은 평가를 받아라!!\n\n별 3개 이상을 받아야 통과한다!!!\n\n힌트: 기본 동작은 다음과 같다.\n\b - 방어\n\a - 공격\n\j - 점프\n\g - 넘어뜨리기/집기/던지기
- 판단: 연기 평가의 범위 1~5별, 많은 닌자 처치, 최소 3별 통과, 방어/공격/점프/넘어뜨리기·집기·던지기 기본 동작이 유지된다.
- 모드 차이: NC-only survival instruction. No ordinary counterpart or absent lock key was invented.
- 숫자 역할: [["1", "평가 최저 별"], ["5", "평가 최고 별"], ["3", "통과 최소 별"]]
- 권고: kill을 단순 명중 횟수로 바꾸지 않는다. 이 항목에는 제한 시간 문구를 추가하지 않는다.
- 원문 행 SHA-256: 8099a9e99f47c6f77e8178567c487f0c64330d98a01f0d02a460779883bbeed6
- 선택 필요 후보: film_referee_command_voice

### level-unit:NC_SURVIVAL_2

- Asset: survival2
- 관련 레코드: global_en:IDS_NC_SURVIVAL_2_TITLE, global_en:TIT_NC_SURVIVAL_2_TITLE, global_en:IDS_INSTRUCT_NC_SURVIVAL2, global_en:IDS_NC_SURVIVAL_2_DESC, global_en:IDS_NC_SURVIVAL_2_DESC_3, global_en:IDS_NC_SURVIVAL_2_DESC_4, global_en:LOCK_LEVEL_SURVIVAL2

**global_en:IDS_INSTRUCT_NC_SURVIVAL2**

- EN: Kill as many Ninjas as you can before\nthe clock runs out!\n\nScore at least 3 Stars to pass!\n\nHINT: Remember to use BLOCK \b\nand COUNTER \f on the harder enemies!
- FR: Tuez un maximum de ninjas\navant la fin du délai imparti !\n\nIl vous faut au moins 3 étoiles\npour passer au niveau suivant.\n\nCONSEIL : pensez à utiliser BLOQUER \b\net CONTRER \f sur les ennemis les plus coriaces !
- DE: Schlagen Sie so viele Ninjas wie möglich,\nbis die Uhr abläuft!\n\nSie brauchen mindestens 3 Sterne,\num in den nächsten Level zu kommen!\n\nTIPP: Dran denken: bei starken \nGegnern BLOCKEN \b und KONTERN \f!
- KO 후보: 제한 시간이 다 되기 전에\n최대한 많은 닌자를 죽여라!\n\n별 3개 이상을 받아야 통과한다!\n\n힌트: 강한 적에게는 방어 \b와\n반격 \f를 쓰는 걸 잊지 마라!
- 판단: 제한 시간이 끝나기 전 최대한 많은 닌자를 죽여 최소 3별을 얻는다. 강한 적에게 방어와 반격 행동을 권한다.
- 모드 차이: NC-only survival instruction. No ordinary counterpart or absent lock key was invented.
- 숫자 역할: [["3", "통과 최소 별"]]
- 권고: 시간 제한의 구체 초/분 값을 추측하지 않는다. 반격 토큰과 기본 물리 버튼은 별개다.
- 원문 행 SHA-256: f02783da01d5d064b2bb731a9a16c25e6a80328d9c522ccdbae30fd210e7a41f
- 선택 필요 후보: film_referee_command_voice, combat_terms_manual_candidates

### level-unit:NC_SURVIVAL_3

- Asset: survival3
- 관련 레코드: global_en:IDS_NC_SURVIVAL_3_TITLE, global_en:TIT_NC_SURVIVAL_3_TITLE, global_en:IDS_INSTRUCT_NC_SURVIVAL3, global_en:IDS_NC_SURVIVAL_3_DESC, global_en:IDS_NC_SURVIVAL_3_DESC_3, global_en:IDS_NC_SURVIVAL_3_DESC_4, global_en:LOCK_LEVEL_SURVIVAL3

**global_en:IDS_INSTRUCT_NC_SURVIVAL3**

- EN: Kill as many Ninja as you can before\nthe clock runs out!\n\nScore at least 3 Stars to pass!\n\nHINT: The harder the enemy, the more\npoints you score for defeating them!
- FR: Tuez un maximum de ninjas\navant la fin du délai imparti !\nIl vous faut au moins 3 étoiles\npour passer au niveau suivant.\n\nCONSEIL : plus les ennemis sont coriaces,\nplus vous marquez de points lorsque\nvous les battez.
- DE: Schlagen Sie so viele Ninjas wie möglich,\nbis die Uhr abläuft!\n\nSie brauchen mindestens 3 Sterne,\num in den nächsten Level zu kommen.\n\nTIPP: Je stärker der Gegner, desto mehr\nPunkte erhalten Sie, wenn Sie ihn schlagen!
- KO 후보: 제한 시간이 다 되기 전에\n최대한 많은 닌자를 죽여라!\n\n별 3개 이상을 받아야 통과한다!\n\n힌트: 적이 강할수록 물리쳤을 때\n더 많은 점수를 받는다!
- 판단: 제한 시간 내 최대한 많은 닌자 처치와 최소 3별, 강한 적일수록 물리칠 때 더 많은 점수라는 관계가 유지된다.
- 모드 차이: NC-only survival instruction. No ordinary counterpart or absent lock key was invented.
- 숫자 역할: [["3", "통과 최소 별"]]
- 권고: 시간 수치, 생명 수 또는 다른 생존전과 공유하지 않은 조작법을 추가하지 않는다.
- 원문 행 SHA-256: 1906d04dd493e79d788f46734711e8c045ab2a23df97b2b8cdbc598905831097
- 선택 필요 후보: film_referee_command_voice

## 개별 수정 재검토

- Parent individual revision removes the unproved defeat prerequisite; current wording retains the source against-co-stars scope. This review made no prose edit.
- 현재 문장: 동료 배우에게 필살기를 써서 두 배 점수를 받아라!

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

### junkboat_name

junkboats는 정크선이라는 선종이며 폐품 배라는 뜻이 아니다. DE Dschunken도 선종 해석을 지지한다.
- 정크선 유지: 선종 정보를 보존한다.
- 범선 등 일반 표현 검토: 쉽지만 구체 선종 정보를 줄인다.
- 권고: 현 후보는 지지된다. 화면과 용어 취향 검토는 남는다.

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
