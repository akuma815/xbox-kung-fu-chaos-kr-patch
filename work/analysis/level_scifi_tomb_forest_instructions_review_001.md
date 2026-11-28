# level_scifi_tomb_forest_instructions_review_001

독립 의미·기계 검토다. 사람의 승인, 배포 가능 판정, 번역 선택 또는 런타임 검증이 아니다. 초안 문장은 수정하지 않았다.

## 결과

No confirmed semantic defect or mechanical mismatch found. Human wording decisions, explicit layout and consumer/runtime verification remain pending.
- 완결 지침 15개, 보호 토큰 88개. EN/FR/DE를 각각 1,115개 독립 재파싱하고 EN 기준 추출과 대조했다.
- 전체 문맥 325개 레코드와 설명 88개, 실제 XBE 포인터/소스 구간을 재대조했다. 전체 ISO 해시는 재계산하지 않고 objects.txt의 정확한 ISO 구간과 이미지 크기만 직접 확인했다.
- 모든 숫자는 단순 나열뿐 아니라 인원/횟수/별/목숨의 역할을 대조했다. 실제 LF를 삽입하지 않았고, 빈 구간·끝 줄바꿈·줄바꿈 앞 공백·행동 토큰 위치를 검증했다.

## 정확한 입력

- Draft: workspace/text/translation/level_scifi_tomb_forest_instructions_draft_001.json
- Draft SHA-256: e5f8c5f6a6ea48790bab718444ce044c34b23fd84786e44b13a10326380ff626
- Context: workspace/text/reports/level_scifi_tomb_forest_instructions_001/context.json
- Context SHA-256: 53bd4b4991ee6bb8d53486fdad3f2955718a86c7e5e893c390932a9a73a2db38
- Full context SHA-256: 21cad12a89148a241259730ad4399a6fcd90a603770454932ac2d4997cdaf1c6

## 단위별 검토

### level-unit:SCIFI_MAIN

- Asset: scifi
- 관련 레코드: global_en:IDS_SCIFI_MAIN_TITLE, global_en:TIT_SCIFI_MAIN_TITLE, global_en:IDS_INSTRUCT_LEVEL_SCIFI_MF, global_en:IDS_INSTRUCT_NC_SCIFI_MF, global_en:IDS_SCIFI_MF_DESC, global_en:IDS_SCIFI_MF_DESC_3, global_en:IDS_SCIFI_MF_DESC_4, global_en:IDS_BAT_SCIFI_MF_DESC, global_en:LOCK_LEVEL_6_MAIN, global_en:IDS_CHAMP_SCIFI_MF_DESC

**global_en:IDS_INSTRUCT_LEVEL_SCIFI_MF**

- EN: Aliens are attacking big city skyscrapers!\nThrow alien bombs before they explode!\nKeep away from the flying saucer death ray!
- FR: Les extraterrestres attaquent les gratte-ciels !\nJetez leurs bombes avant qu'elles n'explosent !\nÉvitez le rayon mortel de la soucoupe volante !
- DE: Angriff von Aliens auf  Wolkenkratzer von großer Stadt!\nAlien-Bomben wegwerfen, bevor sie explodieren!\nFernhalten vom Todesstrahl der fliegenden Untertasse!
- KO 후보: 외계인들이 대도시의 고층 건물을 공격한다!\n외계인 폭탄이 터지기 전에 던져 버려라!\n비행접시의 죽음의 광선을 피해라!
- 판단: 외계인은 고층 건물의 공격자다. 폭탄은 터지기 전에 던지며 비행접시의 죽음의 광선은 회피한다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: 명시된 아라비아 숫자 없음
- 권고: 폭탄을 수집하거나 광선을 사용하라는 지침으로 바뀌지 않는다.
- 원문 행 SHA-256: 66e55d424d679da24db8846b8b9ab3bec660e9d1b506679a664301c1e5d590d8
- 선택 필요 후보: film_referee_command_voice

**global_en:IDS_INSTRUCT_NC_SCIFI_MF**

- EN: Aliens are attacking big city skyscrapers!\nThrow alien bombs before they explode!\nKeep away from the flying saucer death ray!\n\nTO PASS THIS LEVEL:\nScore at least 3 Stars and defeat Lucy Cannon!
- FR: Les extraterrestres attaquent les gratte-ciel !\nJetez leurs bombes avant qu'elles n'explosent !\nÉvitez le rayon mortel de la soucoupe volante !\n\nPOUR RÉUSSIR CE NIVEAU :\ngagnez au moins 3 étoiles et battez Lucy Cannon !
- DE: Angriff von Aliens auf  Wolkenkratzer von großer Stadt!\nAlien-Bomben wegwerfen, bevor sie explodieren!\nFernhalten vom Todesstrahl der fliegenden Untertasse!\n\nFÜR NÄCHSTEN LEVEL:\nMindestens 3 Sterne verdienen und\nLucy Cannon schlagen.
- KO 후보: 외계인들이 대도시의 고층 건물을 공격한다!\n외계인 폭탄이 터지기 전에 던져 버려라!\n비행접시의 죽음의 광선을 피해라!\n\n이 스테이지의 통과 조건:\n별 3개 이상을 받고 루시 캐논을 물리쳐라!
- 판단: 외계인은 고층 건물의 공격자다. 폭탄은 터지기 전에 던지며 비행접시의 죽음의 광선은 회피한다.
- 모드 차이: 최소 3별 AND 루시 캐논 격파를 모두 요구한다.
- 숫자 역할: [["3", "통과 최소 별"]]
- 권고: 폭탄을 수집하거나 광선을 사용하라는 지침으로 바뀌지 않는다.
- 원문 행 SHA-256: 1efd03e5d61fa920b681c67f573924bfb548087bf76f7abe6800a051e8710602
- 선택 필요 후보: film_referee_command_voice, cast_name_candidate_inheritance

### level-unit:SCIFI_CLOSING

- Asset: scifi_closing_scene
- 관련 레코드: global_en:IDS_SCIFI_CLOSING_TITLE, global_en:TIT_SCIFI_CLOSING_TITLE, global_en:IDS_INSTRUCT_LEVEL_SCIFI_CS, global_en:IDS_INSTRUCT_LEVEL_SCIFI_CS, global_en:IDS_SCIFI_CS_DESC, global_en:IDS_SCIFI_CS_DESC_3, global_en:IDS_SCIFI_CS_DESC_4, global_en:LOCK_LEVEL_6_CLOSING
- 클로징 숫자 대조: {"source_pairs": [{"stars": 3, "required": 10}, {"stars": 5, "required": 14}], "templates": [{"config": "SciFiCSTemplate_Med", "StarThree": "9", "StarFive": "12", "matches_source_instruction_3_and_5": false}, {"config": "SciFiCSTemplate_Easy", "StarThree": "6", "StarFive": "10", "matches_source_instruction_3_and_5": false}, {"config": "SciFiCSTemplate_Hard", "StarThree": "10", "StarFive": "14", "matches_source_instruction_3_and_5": true}], "conclusion": "Exact text-to-config comparison only. All six source instruction pairs match Hard; this does not prove the runtime difficulty selector."}

**global_en:IDS_INSTRUCT_LEVEL_SCIFI_CS**

- EN: Aliens are escaping from their crashed UFO!\nThey need to be captured for experimentation!\nChase them! Don't let them get away!\n\nPress \g to pick up an alien experiment!\nPress \g to toss it into the crate!\n\nCollect 10 alien experiments for 3 Stars!\nCollect 14 alien experiments for 5 Stars!
- FR: Les extraterrestres s'échappent du\nvaisseau qui s'est écrasé !\nIl faut les capturer pour les étudier.\n\nPoursuivez-les ! Ne les laissez pas s'enfuir !\nAppuyez sur \g pour ramasser les extraterrestres.\nAppuyez sur \g pour les jeter dans leurs caisses.\n\nRamassez 10 extraterrestres pour gagner 3 étoiles.\nRamassez 14 extraterrestres pour gagner 5 étoiles.
- DE: Aliens entkommen aus kaputtem UFO!\nMüssen für Experimente gefangen werden!\nFangen Sie Alien-Gehirne ein und bringen Sie sie zurück!\n\nDrücken Sie \g, um ein Alien-Gehirn aufzuheben!\nDrücken Sie \g, um es in Kiste zu werfen!\n\n10 Alien-Experimente = 3 Sterne!\n14 Alien-Experimente =  5 Sterne!
- KO 후보: 추락한 UFO에서 외계인들이 탈출한다!\n실험에 쓰려면 놈들을 붙잡아야 한다!\n쫓아가라! 도망치게 두지 마라!\n\n\g를 눌러 외계인 실험체를 집어라!\n\g를 눌러 상자에 던져 넣어라!\n\n외계인 실험체 10명을 모으면 별 3개!\n외계인 실험체 14명을 모으면 별 5개!
- 판단: 추락 UFO에서 탈출하는 외계인을 실험용으로 붙잡고 상자에 넣는다. 집기와 던지기, 10/14 실험체와 3/5 별의 짝이 유지된다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: [["10", "포획 실험체 수"], ["3", "별 평가"], ["14", "포획 실험체 수"], ["5", "별 평가"]]
- 권고: 외계인 실험체는 포획 대상이다. EN에 없는 뇌 회수 목표를 DE 비교만으로 추가하지 않는다.
- 원문 행 SHA-256: 02eb94d73ba2c530237a47687c8b289f88c732d937ebca2f7aef907b627a6319
- 선택 필요 후보: film_referee_command_voice

### level-unit:SCIFI_DELETED

- Asset: scifi_deleted_scene
- 관련 레코드: global_en:IDS_SCIFI_DELETED_TITLE, global_en:TIT_SCIFI_DELETED_TITLE, global_en:IDS_INSTRUCT_LEVEL_SCIFI_DS, global_en:IDS_INSTRUCT_NC_SCIFI_DS, global_en:IDS_SCIFI_DS_DESC, global_en:IDS_SCIFI_DS_DESC_3, global_en:IDS_SCIFI_DS_DESC_4, global_en:IDS_BAT_SCIFI_DS_DESC, global_en:LOCK_LEVEL_6_DELETED

**global_en:IDS_INSTRUCT_LEVEL_SCIFI_DS**

- EN: Fight on a wobbly saucer from outer space!\nCareless Kung Fu will make you fall off the UFO!
- FR: Battez-vous sur une soucoupe volante instable !\nVous risquez de tomber si votre\ntechnique n'est pas au point !
- DE: Kampf auf wackeliger Untertasse!\nAber Vorsicht vor Kung-Fu, sonst fallen Sie vom UFO!
- KO 후보: 우주에서 온 흔들리는 비행접시 위에서 싸워라!\n함부로 쿵푸를 펼치다간 UFO에서 떨어진다!
- 판단: 우주에서 온 흔들리는 비행접시 위 전투와 부주의한 쿵푸로 UFO 밖에 떨어지는 위험을 보존한다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: 명시된 아라비아 숫자 없음
- 권고: 일반 지침에는 NC의 닌자/별 조건이 추가되지 않았다.
- 원문 행 SHA-256: 67dd4d044413359863dbb046904a2f49152e13c8abf070c94c41993778ca43bc
- 선택 필요 후보: film_referee_command_voice

**global_en:IDS_INSTRUCT_NC_SCIFI_DS**

- EN: Fight on a wobbly saucer from outer space!\nCareless Kung Fu will make you fall off the UFO!\n\nScore at least 3 Stars by knocking Ninjas off the UFO!
- FR: Battez-vous sur une soucoupe volante instable !\nVous risquez de tomber si votre technique\nn'est pas au point !\nGagnez au moins 3 étoiles en éjectant les\nninjas du vaisseau !
- DE: Kampf auf wackeliger Untertasse!\nAber Vorsicht vor Kung-Fu, sonst fallen Sie vom UFO!\n\nMindestens 3 Sterne gewinnen durch\nWerfen von Ninjas von UFO!
- KO 후보: 우주에서 온 흔들리는 비행접시 위에서 싸워라!\n함부로 쿵푸를 펼치다간 UFO에서 떨어진다!\n\n닌자들을 UFO 밖으로 떨어뜨려 별 3개 이상을 받아라!
- 판단: 우주에서 온 흔들리는 비행접시 위 전투와 부주의한 쿵푸로 UFO 밖에 떨어지는 위험을 보존한다.
- 모드 차이: 닌자들을 UFO 밖으로 떨어뜨려 최소 3별을 얻는다. 단순 닌자 명중이나 사살만으로 바꾸지 않는다.
- 숫자 역할: [["3", "통과 최소 별"]]
- 권고: 일반 지침에는 NC의 닌자/별 조건이 추가되지 않았다.
- 원문 행 SHA-256: c565d196e21a4a9203124e2d76ca2248d7025e81232455c897a3622df2d22af5
- 선택 필요 후보: film_referee_command_voice

### level-unit:ADVENTURE_MAIN

- Asset: adventure
- 관련 레코드: global_en:IDS_ADVENTURE_MAIN_TITLE, global_en:TIT_ADVENTURE_MAIN_TITLE, global_en:IDS_INSTRUCT_LEVEL_ADVENTURE_MF, global_en:IDS_INSTRUCT_NC_ADVENTURE_MF, global_en:IDS_ADVENTURE_MF_DESC, global_en:IDS_ADVENTURE_MF_DESC_3, global_en:IDS_ADVENTURE_MF_DESC_4, global_en:IDS_BAT_ADVENTURE_MF_DESC, global_en:LOCK_LEVEL_3_MAIN, global_en:IDS_CHAMP_ADVENTURE_MF_DESC

**global_en:IDS_INSTRUCT_LEVEL_ADVENTURE_MF**

- EN: Follow the magic lantern through the haunted tomb!\nKeep away from the deadly fog!\nAvoid protruding spikes and invincible vampires!
- FR: Suivez la lanterne magique dans le tombeau hanté !\nMéfiez-vous du brouillard terrible. Évitez les\npointes protubérantes et les vampires invincibles !
- DE: Folgen Sie der magischen Laterne durch die verhexte\nGruft! Vorsicht tödliche Nebel! Achtung vor\nvorstehenden Spitzen und unbesiegbaren Vampiren!
- KO 후보: 유령 들린 무덤에서 마법의 등불을 따라가라!\n치명적인 안개에 가까이 가지 마라!\n튀어나오는 가시와 무적의 흡혈귀를 피해라!
- 판단: 유령 들린 무덤에서 마법의 등불을 따라가며 치명적 안개, 튀어나온 가시, 무적 흡혈귀를 피한다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: 명시된 아라비아 숫자 없음
- 권고: 등불은 경로 안내물이고 무적 흡혈귀는 처치 목표가 아니다.
- 원문 행 SHA-256: d3251323a583c93a7bb38117d542ef99ccc8ce15155c749ee1a95c9ccb16e3aa
- 선택 필요 후보: film_referee_command_voice, combat_terms_manual_candidates

**global_en:IDS_INSTRUCT_NC_ADVENTURE_MF**

- EN: Follow the magic lantern through the haunted tomb!\nKeep away from the deadly fog!\nAvoid protruding spikes and invincible vampires!\n\nTO PASS THIS LEVEL:\nScore at least 3 Stars and defeat Master Sho-Yu!\n\nHINT: Taunt \t and use Super Attacks \x\nagainst bosses for extra damage!
- FR: Suivez la lanterne magique dans le tombeau hanté.\nMéfiez-vous du brouillard terrible. Évitez les\npointes protubérantes et les vampires invincibles !\n\nPOUR RÉUSSIR CE NIVEAU : Gagnez au moins 3 étoiles\net battez Master Sho-Yu !\n\nCONSEIL : persiflez \t et utilisez vos super\nattaques \x contre les caïds pour leur infliger\nencore plus de dégâts !
- DE: Folgen Sie der magischen Laterne\ndurch die verhexte Gruft.\nVorsicht! Tödlicher Nebel.\nAchtung vor vorstehenden Spitzen\nund unverwundbaren Vampiren!\n\nFÜR NÄCHSTEN LEVEL: Mindestens 3 Sterne verdienen\nund Master Sho-Yu besiegen!\n\nTIPP: Verhöhnen \t und Super-Angriffe \x\ngegen Endgegner bewirken Extraschaden!
- KO 후보: 유령 들린 무덤에서 마법의 등불을 따라가라!\n치명적인 안개에 가까이 가지 마라!\n튀어나오는 가시와 무적의 흡혈귀를 피해라!\n\n이 스테이지의 통과 조건:\n별 3개 이상을 받고 마스터 쇼-유를 물리쳐라!\n\n힌트: 조롱 \t을 활용하고 필살기 \x로\n보스에게 더 큰 피해를 줘라!
- 판단: 유령 들린 무덤에서 마법의 등불을 따라가며 치명적 안개, 튀어나온 가시, 무적 흡혈귀를 피한다.
- 모드 차이: 최소 3별 AND 마스터 쇼-유 격파다. authored_002는 조롱을 활용하고 필살기로 보스에게 더 큰 피해를 주는 관계를 명확히 한다. 조롱만으로 추가 피해가 난다고 단정하지 않는다.
- 숫자 역할: [["3", "통과 최소 별"]]
- 권고: 등불은 경로 안내물이고 무적 흡혈귀는 처치 목표가 아니다.
- 원문 행 SHA-256: b790680bc14dd8ccfe1f20bb16677f5989cfa1f187bbf251a194464216f639ca
- 선택 필요 후보: film_referee_command_voice, cast_name_candidate_inheritance, combat_terms_manual_candidates

### level-unit:ADVENTURE_CLOSING

- Asset: adventure_closing_scene
- 관련 레코드: global_en:IDS_ADVENTURE_CLOSING_TITLE, global_en:TIT_ADVENTURE_CLOSING_TITLE, global_en:IDS_INSTRUCT_LEVEL_ADVENTURE_CS, global_en:IDS_INSTRUCT_LEVEL_ADVENTURE_CS, global_en:IDS_ADVENTURE_CS_DESC, global_en:IDS_ADVENTURE_CS_DESC_3, global_en:IDS_ADVENTURE_CS_DESC_4, global_en:LOCK_LEVEL_3_CLOSING
- 클로징 숫자 대조: {"source_pairs": [{"stars": 3, "required": 75}, {"stars": 5, "required": 94}], "templates": [{"config": "AdventureCSTemplate_Med", "StarThree": "60", "StarFive": "94", "matches_source_instruction_3_and_5": false}, {"config": "AdventureCSTemplate_Easy", "StarThree": "60", "StarFive": "94", "matches_source_instruction_3_and_5": false}, {"config": "AdventureCSTemplate_Hard", "StarThree": "75", "StarFive": "94", "matches_source_instruction_3_and_5": true}], "conclusion": "Exact text-to-config comparison only. All six source instruction pairs match Hard; this does not prove the runtime difficulty selector."}

**global_en:IDS_INSTRUCT_LEVEL_ADVENTURE_CS**

- EN: Steal the golden rings from the haunted tomb!\nInvincible vampires will try to stop you! Avoid them!\n\nSteal 75 golden rings for 3 Stars!\nSteal 94 golden rings for 5 Stars!\n\nHINT: You can use the Directional Pad to move!
- FR: Volez les anneaux du tombeau hanté.\nÉvitez les vampires\ninvincibles qui veulent vous arrêter !\n\nVolez 75 anneaux d'or pour gagner 3 étoiles.\nVolez 94 anneaux d'or pour gagner 5 étoiles.\n\nCONSEIL : vous pouvez utiliser le bouton\nmultidirectionnel pour vous déplacer !
- DE: Stehlen Sie goldene Ringe aus verhexter Gruft!\nAchtung! Unbesiegbare Vampire wollen Sie abhalten!\n\n75 goldene Ringe = 3 Sterne!\n94 goldene Ringe = 5 Sterne!\n\nTIPP: Nutzen Sie Steuerkreuz zum Bewegen!
- KO 후보: 유령 들린 무덤에서 금고리를 훔쳐라!\n무적의 흡혈귀가 막아설 테니 피해라!\n\n금고리 75개를 훔치면 별 3개!\n금고리 94개를 훔치면 별 5개!\n\n힌트: 방향 패드로 움직여도 된다!
- 판단: 무덤의 금고리를 훔치면서 무적 흡혈귀를 피한다. 75/94개와 별 3/5개, 방향 패드로 이동할 수 있다는 선택적 힌트가 유지된다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: [["75", "훔친 금고리 수"], ["3", "별 평가"], ["94", "훔친 금고리 수"], ["5", "별 평가"]]
- 권고: 방향 패드는 소스의 물리 조작부 이름이다. 행동 아이콘으로 대체하지 않는다.
- 원문 행 SHA-256: 16194e458b8f197baabc791da8232ea7006a4e5d93cfd64eefb74ab5b56220a6
- 선택 필요 후보: film_referee_command_voice

### level-unit:ADVENTURE_DELETED

- Asset: adventure_deleted_scene
- 관련 레코드: global_en:IDS_ADVENTURE_DELETED_TITLE, global_en:TIT_ADVENTURE_DELETED_TITLE, global_en:IDS_INSTRUCT_LEVEL_ADVENTURE_DS, global_en:IDS_INSTRUCT_NC_ADVENTURE_DS, global_en:IDS_ADVENTURE_DS_DESC, global_en:IDS_ADVENTURE_DS_DESC_3, global_en:IDS_ADVENTURE_DS_DESC_4, global_en:IDS_BAT_ADVENTURE_DS_DESC, global_en:LOCK_LEVEL_3_DELETED

**global_en:IDS_INSTRUCT_LEVEL_ADVENTURE_DS**

- EN: Throw your co-stars in the Mouths of Doom!\nStep on floor buttons to trap them inside!\nPick up and throw the burning pots if you dare!
- FR: Jetez vos partenaires aux portes de l'enfer !\nMarchez sur les boutons pour les y enfermer à jamais !\nRamassez et lancez les pots brûlants si vous l'osez !
- DE: Werfen Sie Darstellerkollegen in den Abgrund des Todes!\nSpringen Sie auf Knöpfe, um Darsteller für immer in\nden Abgrund des Todes zu sperren!\nNehmen Sie brennende Töpfe und werfen Sie sie,\nwenn Sie Mut haben!
- KO 후보: 동료 배우들을 파멸의 입 속으로 던져라!\n바닥 버튼을 밟아 그 안에 가둬라!\n배짱이 있다면 불타는 항아리를 집어 던져라!
- 판단: 동료 배우를 입 모양 함정에 던지고 바닥 버튼을 밟아 가둔다. 불타는 항아리를 집어 던지는 행동은 담력에 대한 권유다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: 명시된 아라비아 숫자 없음
- 권고: 파멸의 입 명칭은 후보이며 바닥 버튼을 컨트롤러 버튼과 혼동하지 않는다.
- 원문 행 SHA-256: 2bd53ff7b8703c25f12ddbeed9f691a331ac1461050dda739513bd7bc51d1c97
- 선택 필요 후보: film_referee_command_voice, mouths_of_doom_name

**global_en:IDS_INSTRUCT_NC_ADVENTURE_DS**

- EN: Throw Ninjas in the Mouths of Doom!\nStep on floor buttons to trap them inside!\n\nYou must score 3 Stars or more to pass this level!!\n\nHINT: If you dare, pick up the burning pots\nfrom inside the Mouths of Doom and throw\nat enemies to blow them up!
- FR: Jetez les ninjas aux portes de l'enfer !\nMarchez sur les boutons pour les y\nenfermer à jamais !\n\nVous devez gagner au moins 3 étoiles pour\nréussir ce niveau !\n\nCONSEIL : si vous l'osez, franchissez les portes de\nl'enfer pour aller récupérer des pots brûlants\net lancez-les sur vos ennemis pour les assommer.
- DE: Schmeißen Sie Ninjas in den Abgrund des Todes.\nSpringen Sie auf Knöpfe, um Ninjas für immer\nin den Abgrund des Todes zu sperren!\n\nSie müssen 3 Sterne oder mehr verdienen,\num in den nächsten Level zu kommen!!\n\nTIPP: Sind Sie mutig, nehmen Sie brennende Töpfe\naus dem Abgrund des Todes und  werfen\nSie sie auf Gegner, um sie in die Luft zu jagen!
- KO 후보: 닌자들을 파멸의 입 속으로 던져라!\n바닥 버튼을 밟아 그 안에 가둬라!\n\n별 3개 이상을 받아야 이 스테이지를 통과한다!!\n\n힌트: 배짱이 있다면 파멸의 입 속에서\n불타는 항아리를 집어 적에게 던져라!\n적들을 폭발에 휘말리게 해 줘라!
- 판단: 동료 배우를 입 모양 함정에 던지고 바닥 버튼을 밟아 가둔다. 불타는 항아리를 집어 던지는 행동은 담력에 대한 권유다.
- 모드 차이: ordinary의 배우가 닌자로 바뀌며 최소 3별을 요구한다. 불타는 항아리는 파멸의 입 안에서 꺼내 적에게 던져 폭발시키는 대상이다.
- 숫자 역할: [["3", "통과 최소 별"]]
- 권고: 파멸의 입 명칭은 후보이며 바닥 버튼을 컨트롤러 버튼과 혼동하지 않는다.
- 원문 행 SHA-256: 32a97b45cc2006f3ca2b0d22f0b426c2e65fc7be67b472d05bc2d5c4665d457b
- 선택 필요 후보: film_referee_command_voice, mouths_of_doom_name

### level-unit:FOREST_MAIN

- Asset: forest
- 관련 레코드: global_en:IDS_FOREST_MAIN_TITLE, global_en:TIT_FOREST_MAIN_TITLE, global_en:IDS_INSTRUCT_LEVEL_FOREST_MF, global_en:IDS_INSTRUCT_NC_FOREST_MF, global_en:IDS_FOREST_MF_DESC, global_en:IDS_FOREST_MF_DESC_3, global_en:IDS_FOREST_MF_DESC_4, global_en:IDS_BAT_FOREST_MF_DESC, global_en:LOCK_LEVEL_2_MAIN, global_en:IDS_CHAMP_FOREST_MF_DESC

**global_en:IDS_INSTRUCT_LEVEL_FOREST_MF**

- EN: The princess has been kidnapped by the Flying Ninjas!\nRescue her from the treetop Ninja Fortress!\nFight on collapsing platforms! Avoid Flying Ninjas!
- FR: Les ninjas volants ont enlevé la princesse.\nDélivrez-la de son donjon arboricole.\nBattez-vous sur des plateformes croulantes !\nÉvitez les ninjas volants !
- DE: Prinzessin von fliegendem Ninja entführt!\nRetten Sie sie aus der Ninjafestung auf der Baumspitze!\nKampf auf einstürzenden Plattformen!\nAchtung fliegende Ninjas!
- KO 후보: 날아다니는 닌자들이 공주를 납치했다!\n나무 꼭대기의 닌자 요새에서 공주를 구해라!\n무너지는 발판 위에서 싸우며 공중 닌자들을 피해라!
- 판단: 날아다니는 닌자들이 납치한 공주를 나무 꼭대기 요새에서 구조한다. 무너지는 발판에서 싸우며 같은 Flying Ninjas를 피한다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: 명시된 아라비아 숫자 없음
- 권고: 공주는 구조 대상이며 닌자 푸 히야 개인명과 Flying Ninjas 적 집단을 구분한다. 두 한국어 표현은 같은 적 집단을 가리켜야 한다.
- 원문 행 SHA-256: a23b44cb57db4b96621a3b911b740aba51e4091cd409142f4bd4db62c059901b
- 선택 필요 후보: film_referee_command_voice, flying_ninja_reference, combat_terms_manual_candidates

**global_en:IDS_INSTRUCT_NC_FOREST_MF**

- EN: The princess has been kidnapped by the Flying Ninjas!\nRescue her from the treetop Ninja Fortress!\nFight on collapsing platforms! Avoid Flying Ninjas!\n\nTO PASS THIS LEVEL:\nScore at least 3 Stars and defeat Ninja Fu Hiya!\n\nHINT: Get double points by defeating\nenemies with Super Attacks \x, so \nremember to TAUNT\t to power up!
- FR: <0.9>Les ninjas volants ont enlevé la princesse.\nDélivrez-la de son donjon arboricole.\nBattez-vous sur des plateformes croulantes !\nÉvitez les ninjas volants !\n\nPOUR RÉUSSIR CE NIVEAU :\ngagnez au moins 3 étoiles et battez Ninja Fu Hiya !\n\nCONSEIL : les points sont doublés si vous battez\ndes ennemis avec des super attaques \x, alors \npensez à PERSIFLER\t pour augmenter votre puissance !
- DE: Prinzessin von Fliegenden Ninjas entführt!\nRetten Sie sie aus der Ninjafestung auf der Baumspitze.\nKampf auf einstürzenden Plattformen!\nAchtung fliegende Ninjas!\n\nFÜR NÄCHSTEN LEVEL: Mindestens 3 Sterne\nverdienen und Ninja Fu Hiya schlagen.\n\nTIPP: Doppelte Punktzahl, wenn Gegner mit\nSuper-Angriffen \xgeschlagen werden, also\nan VERHÖHNEN \t denken, um Power zu bekommen!
- KO 후보: 날아다니는 닌자들이 공주를 납치했다!\n나무 꼭대기의 닌자 요새에서 공주를 구해라!\n무너지는 발판 위에서 싸우며 공중 닌자들을 피해라!\n\n이 스테이지의 통과 조건:\n별 3개 이상을 받고 닌자 푸 히야를 물리쳐라!\n\n힌트: 적을 물리칠 때\n필살기 \x를 쓰면 점수가 두 배다! 그러니 \n조롱\t으로 힘을 모으는 걸 잊지 마라!
- 판단: 날아다니는 닌자들이 납치한 공주를 나무 꼭대기 요새에서 구조한다. 무너지는 발판에서 싸우며 같은 Flying Ninjas를 피한다.
- 모드 차이: 최소 3별 AND 닌자 푸 히야 격파다. 필살기로 적을 물리치면 두 배 점수이며 조롱으로 힘을 모은다는 관계를 보존한다. 원문의 break 앞 공백도 보존 대상이다.
- 숫자 역할: [["3", "통과 최소 별"]]
- 권고: 공주는 구조 대상이며 닌자 푸 히야 개인명과 Flying Ninjas 적 집단을 구분한다. 두 한국어 표현은 같은 적 집단을 가리켜야 한다.
- 원문 행 SHA-256: 356784b2db30508d71699db974d23bcd4118e68d9a7e09130f4025a533de1ae1
- 선택 필요 후보: film_referee_command_voice, cast_name_candidate_inheritance, flying_ninja_reference, combat_terms_manual_candidates

### level-unit:FOREST_CLOSING

- Asset: forest_closing_scene
- 관련 레코드: global_en:IDS_FOREST_CLOSING_TITLE, global_en:TIT_FOREST_CLOSING_TITLE, global_en:IDS_INSTRUCT_LEVEL_FOREST_CS, global_en:IDS_INSTRUCT_LEVEL_FOREST_CS, global_en:IDS_FOREST_CS_DESC, global_en:IDS_FOREST_CS_DESC_3, global_en:IDS_FOREST_CS_DESC_4, global_en:LOCK_LEVEL_2_CLOSING
- 클로징 숫자 대조: {"source_pairs": [{"stars": 3, "required": 16}, {"stars": 5, "required": 25}], "templates": [{"config": "ForestCSTemplate_Med", "StarThree": "9", "StarFive": "33", "matches_source_instruction_3_and_5": false}, {"config": "ForestCSTemplate_Easy", "StarThree": "7", "StarFive": "14", "matches_source_instruction_3_and_5": false}, {"config": "ForestCSTemplate_Hard", "StarThree": "16", "StarFive": "25", "matches_source_instruction_3_and_5": true}], "conclusion": "Exact text-to-config comparison only. All six source instruction pairs match Hard; this does not prove the runtime difficulty selector."}

**global_en:IDS_INSTRUCT_LEVEL_FOREST_CS**

- EN: Throw princess to knock Ninjas off the platform!\nPress \g to pick up princess and \g again to throw her!\nTry and catch the princess by pressing \g just before\nshe hits the ground if you can!!\n\nKnock 16 Ninjas off the platform for 3 Stars!\nKnock 25 Ninjas off the platform for 5 Stars!\n\nHINT: Use the same techniques to pick up and\nthrow knocked-down enemies in other levels too!
- FR: <0.9>Lancez la princesse sur les ninjas pour les faire tomber !\n\nAppuyez sur \g pour attraper la princesse et sur \g\npour la lancer. Si possible, essayez d'attraper la\nprincesse via \g juste avant qu'elle ne touche le sol.\n\nFaites tomber 16 ninjas pour gagner 3 étoiles.\nFaites tomber 25 ninjas pour gagner 5 étoiles.\n\nCONSEIL : utilisez les mêmes techniques pour attraper\net lancer des ennemis KO dans les autres niveaux.
- DE: <0.9>Werfen Sie die Prinzessin, um Ninjas von der Plattform zu\nschleudern! Drücken Sie \g, um die Prinzessin aufzuheben\nund nochmal \g, um die Prinzessin zu werfen! Versuchen Sie,\ndie Prinzessin zu fangen mit \g, bevor sie auftrifft auf\nden Boden, wenn Sie können!!\n\n16 Ninjas von Plattform werfen = 3 Sterne!\n25 Ninjas von Plattform werfen = 5 Sterne!\n\nTIPP: Nutzen Sie gleiche Techniken für Aufheben und Werfen\nvon geschlagenen Gegnern auch in anderen Levels!
- KO 후보: 공주를 던져 닌자들을 발판 밖으로 떨어뜨려라!\n\g로 공주를 집고 \g를 다시 눌러 던져라!\n공주가 바닥에 닿기 직전에 \g를 눌러\n받아낼 수 있다면 받아내 봐라!!\n\n닌자 16명을 발판 밖으로 떨어뜨리면 별 3개!\n닌자 25명을 발판 밖으로 떨어뜨리면 별 5개!\n\n힌트: 다른 스테이지에서도 같은 기술로\n쓰러진 적을 집어 던질 수 있다!
- 판단: 공주를 던져 닌자를 발판 밖으로 떨어뜨리고, 공주가 땅에 닿기 직전에 잡는다. 다른 스테이지의 쓰러진 적 집기/던지기로 이어지는 힌트와 16/25명→3/5별이 보존된다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: [["16", "발판 밖으로 떨어뜨린 닌자 수"], ["3", "별 평가"], ["25", "떨어뜨린 닌자 수"], ["5", "별 평가"]]
- 권고: 설명문의 공주 보호·무적 닌자는 배경 목표이며 지침은 피해를 줘 죽이기보다 떨어뜨리기를 말한다.
- 원문 행 SHA-256: a112f581899bd2e6ea266ba6e59808c40684ae7ab1b247da9137d77edee24765
- 선택 필요 후보: film_referee_command_voice

### level-unit:FOREST_DELETED

- Asset: forest_deleted_scene
- 관련 레코드: global_en:IDS_FOREST_DELETED_TITLE, global_en:TIT_FOREST_DELETED_TITLE, global_en:IDS_INSTRUCT_LEVEL_FOREST_DS, global_en:IDS_INSTRUCT_NC_FOREST_DS, global_en:IDS_FOREST_DS_DESC, global_en:IDS_FOREST_DS_DESC_3, global_en:IDS_FOREST_DS_DESC_4, global_en:IDS_BAT_FOREST_DS_DESC, global_en:LOCK_LEVEL_2_DELETED

**global_en:IDS_INSTRUCT_LEVEL_FOREST_DS**

- EN: Toss the princess before she tosses you!\nToss her at actors to knock them off their poles!\nWhen thrown at you, catch her or you will fall too!\n\nPress GRAB to catch and toss the princess!
- FR: <0.9>Poussez la princesse avant qu'elle ne vous pousse.\nJetez-la sur les acteurs pour qu'ils tombent de leurs\nperches ! Si on vous la jette, attrapez-la sinon vous\ntomberez !\nAppuyez sur \g pour attraper la princesse et la jeter.
- DE: <0.9>Werfen Sie die Prinzessin, sonst wirft sie Sie!\nSchleudern Sie die Prinzessin auf die Darsteller,\num sie von den Stangen zu holen. Wenn sie Ihnen\nzugeworfen wird, fangen Sie sie, oder Sie fallen auch!\nDrücken Sie \g,\num die Prinzessin zu fangen oder zu werfen!
- KO 후보: 공주가 너를 던지기 전에 공주를 던져라!\n공주를 배우들에게 던져 장대에서 떨어뜨려라!\n네게 날아오는 공주를 잡지 못하면 너도 떨어진다!\n\n잡기를 눌러 공주를 잡고 던져라!
- 판단: 공주를 상대 배우들에게 던져 각자의 장대에서 떨어뜨린다. 자신에게 날아온 공주를 받지 못하면 자신도 추락한다.
- 모드 차이: Ordinary source only; NC pass/boss/lives rules were not imported.
- 숫자 역할: 명시된 아라비아 숫자 없음
- 권고: 잡기 동작은 ordinary에서 철자 이름으로만 적혔으므로 행동 토큰을 새로 넣지 않는다. 공주를 죽이거나 구출하는 규칙으로 고치지 않는다.
- 원문 행 SHA-256: 10a14429960285333ce4a4da37227adf1a02a9d2e28b96b7a3d44c0582d44031
- 선택 필요 후보: film_referee_command_voice

**global_en:IDS_INSTRUCT_NC_FOREST_DS**

- EN: Toss the princess before she tosses you!\nToss her at actors to knock them off their poles!\nWhen thrown at you, catch her or you will fall too!\n\nPress \g to toss the princess!\nPress \g to catch the princess!\n\nHINT: Catch objects and enemies thrown at you\nin other levels with \g just before they hit you!
- FR: Poussez la princesse avant qu'elle ne vous pousse.\nJetez-la sur les acteurs pour les faire tomber de\nleurs perches ! Si on vous la jette, attrapez-la,\nou vous tomberez aussi !\n\nAppuyez sur \g pour attraper la princesse et la jeter.\n\nCONSEIL : attrapez les objets et les ennemis jetés sur\nvous dans les autres niveaux avec \g juste avant\nqu'ils ne vous atteignent !
- DE: Werfen Sie die Prinzessin, sonst wirft sie Sie!\nSchleudern Sie die Prinzessin auf die Darsteller,\num sie von ihren Stangen zu holen.\nWenn die Prinzessin auf Sie geworfen wird,\nfangen Sie sie, oder Sie fallen auch!\n\nDrücken Sie \g, um die Prinzessin zu werfen!\nDrücken Sie \g, um die Prinzessin zu fangen!\n\nTIPP: Gegenstände und Gegner in anderen Levels\nmit \g fangen, genau bevor sie auf Sie treffen!
- KO 후보: 공주가 너를 던지기 전에 공주를 던져라!\n공주를 배우들에게 던져 장대에서 떨어뜨려라!\n네게 날아오는 공주를 잡지 못하면 너도 떨어진다!\n\n\g를 눌러 공주를 던져라!\n\g를 눌러 공주를 받아라!\n\n힌트: 다른 스테이지에서 네게 던져진 물건이나 적도\n부딪히기 직전에 \g를 누르면 받을 수 있다!
- 판단: 공주를 상대 배우들에게 던져 각자의 장대에서 떨어뜨린다. 자신에게 날아온 공주를 받지 못하면 자신도 추락한다.
- 모드 차이: NC에도 actors가 적혀 있어 배우를 유지한다. 던지기와 받기의 두 grab 토큰, 타 스테이지에서 날아오는 물건/적이 부딪히기 직전 받는 힌트가 보존된다. 소스에 없는 별 통과 문구를 만들지 않는다.
- 숫자 역할: 명시된 아라비아 숫자 없음
- 권고: 잡기 동작은 ordinary에서 철자 이름으로만 적혔으므로 행동 토큰을 새로 넣지 않는다. 공주를 죽이거나 구출하는 규칙으로 고치지 않는다.
- 원문 행 SHA-256: 8d200b10b0ebc1ddef8abc49c221851439dd11c3732ff03c7ca0443f0b05646e
- 선택 필요 후보: film_referee_command_voice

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

### mouths_of_doom_name

Mouths of Doom은 바닥 버튼으로 닫는 입 모양 함정이다. 파멸의 입은 직역형 후보이며 FR/DE의 지옥/죽음의 구덩이 적응을 자동 우선하지 않는다.
- 파멸의 입 유지: 입 모양과 고유 호칭을 살린다.
- 죽음의 입 등 의미 적응 검토: 즉각적이지만 Doom의 어감을 바꾼다.
- 권고: 일반/NC와 NC 힌트에 같은 후보를 쓰는 현 일관성을 보존한다. 새 명칭 승인은 미완료다.

### flying_ninja_reference

같은 Flying Ninjas가 같은 지침에서 날아다니는 닌자와 공중 닌자로 표현된다. 다른 적 종류처럼 읽힐 작은 위험이 있지만 두 표현은 의미상 양립한다.
- 현재 변주 유지: 반복을 줄이되 동일 집단이라는 전제로 읽는다.
- 두 위치 명칭 통일: 적 집단 인지를 더 명확히 한다.
- 권고: 확정 오역이 아니다. 적 집단명으로 고정할지 설명 표현으로 둘지 인간이 선택한다.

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
