# 레벨 제목 독립 검토 001

훈련 제목을 제외한 23쌍, 46개 레코드에 대한 독립 검토입니다. 초안은 수정하지 않았으며 아래 판단은 사람의 문구 승인이나 글꼴·배치·실행 승인이 아닙니다.

## 결과

- 기계 검사: 통과. 원본 1,115개와 실제 EN INF를 전수 대조했고 EN/FR/DE INF 및 검토 입력의 해시를 확인했습니다.
- 46개 레코드의 원본 신원과 다국어 바이트, 23개 서식/일반 제목 대응, 보호 토큰 27개를 검사했습니다. 토큰별 수: {'\\n': 21, '<0.9>': 6}.
- 보호된 줄바꿈은 실제 LF가 아닌 U+005C U+006E입니다. 한국어 줄 위치는 후보일 뿐이며, 토큰 수가 같다는 이유로 배치를 승인하지 않습니다.
- 매뉴얼 두 페이지를 직접 확인하여 한국어 제목 5개를 대조했습니다. Cicantic Crack과 Gigantic Crack은 정확히 일치하지 않습니다.
- Seal은 원본 지침의 mischievous seal로 동물 해석이 강화됩니다. Fry Hard는 열기/위험 근거가 있으나 튀기기·죽도록·명령형의 선택이 남습니다. Big End는 촬영 종료 문맥이 있어도 농담의 의미가 확정되지 않습니다.
- Revengeance의 특이한 말맛, 매뉴얼 각색의 의미 변화, 스턴트맨 제목의 자연스러움도 사람 판단 대상으로 남깁니다.

## 재현

프로젝트 폴더에서 python workspace/scripts/review_level_titles_001.py 또는 --json을 실행하면 원본을 바꾸지 않고 다시 검사합니다. --write는 새 JSON/문서가 없을 때만 만들며 기존 파일 덮어쓰기를 거부합니다.

검토 기준 초안 SHA-256: 300030f79995c779fefa58ca1b268ce02e44be83439be9fb6cb6b88f9b2ad918
검토 기준 문맥 SHA-256: 84c69230a6e350c732a6eba7f679cf5a0a299d70d73cd6d536a9fbf3bcbb0d63

## 제목별 판단

### TITANIC_MAIN

- EN: Gigantic Crack
- FR: Naufrage titanesque
- DE: Der ganz große Graben
- 후보: 타이타닉
- 서식 후보(원시 토큰 표기): 타이타닉
- 판단: 매뉴얼 p.25에는 Cicantic Crack(타이타닉)이 보인다. 대상 EN은 Gigantic Crack이고 FR은 거대한 난파, DE는 큰 틈/골을 뜻한다. EN 지침은 침몰하는 대형 여객선을 명시한다. 매뉴얼 대응은 강하지만 영어 철자가 정확히 일치하지 않으며 타이타닉은 crack의 말장난을 직접 옮기지 않는다.
- 대안과 영향:
  - 타이타닉: 매뉴얼과 일관되지만 원문 crack 의미는 사라진다.
  - 거대한 균열: 원문 표면 의미를 보존하나 매뉴얼 제목과 달라지고 영화적 효과는 약해진다.
- 권고: 매뉴얼 명칭 우선 방침을 사람이 선택하면 현 후보를 유지할 수 있다. 정확한 영어 일치 또는 대상 ISO의 공식 한국어 제목이라고 승인하지 않는다.
- 원본 추가 근거: global_en:IDS_TITANIC_MF_DESC, global_en:IDS_INSTRUCT_LEVEL_TITANIC_MF

### TITANIC_CLOSING

- EN: Seal of Destiny
- FR: Phoque du destin
- DE: Robbe des Schicksals
- 후보: 운명의 물개
- 서식 후보(원시 토큰 표기): 운명의 물개
- 판단: EN 지침 IDS_INSTRUCT_LEVEL_TITANIC_CS가 Avoid the mischievous seal!이라고 명시한다. FR Phoque와 DE Robbe도 동물이다. 따라서 봉인보다는 동물 해석이 강하게 뒷받침된다. 물개의 정확한 종과 추가 중의성은 확인되지 않았다.
- 대안과 영향:
  - 운명의 물개: 현재 근거에 맞는 일반적인 제목 후보.
  - 운명의 바다표범: 더 구체적인 동물 명칭이므로 해당 외형/종 근거 없이 자동 대체하지 않는다.
- 권고: 운명의 물개를 후보로 유지한다. 동물이라는 판단과 정확한 종 판정은 구분한다.
- 원본 추가 근거: global_en:IDS_TITANIC_CS_DESC, global_en:IDS_INSTRUCT_LEVEL_TITANIC_CS

### TITANIC_DELETED

- EN: Big Trouble on Little Iceberg
- FR: Les aventures de Jack la poisse dans les griffes de l'iceberg
- DE: Immer Ärger mit den Eisbergen
- 후보: 작은 빙산의 큰 소동
- 서식 후보(원시 토큰 표기): 작은 빙산의\n큰 소동
- 판단: EN의 big/little 대비와 iceberg를 보존한다. 지침의 빙산 위에서 상대를 밀어내는 행동도 뒷받침한다. FR/DE는 별도의 희극적 표현을 쓰므로 특정 영화의 한국 개봉 제목을 강제할 근거가 아니다.
- 대안과 영향:
  - 작은 빙산의 큰 소동: 크기 대비를 자연스럽게 살린다.
  - 작은 빙산 위의 큰 소동: on의 장소 의미를 더 명시하지만 길어진다.
- 권고: 현 후보를 유지할 수 있다. 한국어 어순에 따라 원문 첫 행/둘째 행 의미 배치가 달라졌으므로 줄 수 보존을 배치 승인으로 보지 않는다.
- 원본 추가 근거: global_en:IDS_TITANIC_DS_DESC, global_en:IDS_INSTRUCT_LEVEL_TITANIC_DS

### DINOSAUR_MAIN

- EN: Enter the Dino
- FR: Opération dino
- DE: Der Saurier mit der Todeskralle
- 후보: 공룡의 습격
- 서식 후보(원시 토큰 표기): 공룡의 습격
- 판단: 매뉴얼 p.13의 ENTER THE DINO(공룡의 습격)를 직접 확인했다. EN 지침의 angry Tyrannosaurus Rex는 습격의 분위기와 어울리지만 Enter 자체가 습격이라는 뜻은 아니다. FR/DE 역시 다른 방식으로 각색한다.
- 대안과 영향:
  - 공룡의 습격: 매뉴얼 표기와 일치.
  - 공룡 등장: Enter 표면 의미는 가깝지만 제목의 극적 효과가 약해지고 매뉴얼과 달라진다.
- 권고: 매뉴얼 기반 후보로 유지하되, 대상 게임에서 승인된 명칭이라는 상태는 부여하지 않는다.
- 원본 추가 근거: global_en:IDS_DINOSAUR_MF_DESC, global_en:IDS_INSTRUCT_LEVEL_DINO_MF

### DINOSAUR_CLOSING

- EN: Climbing Fish, Falling Turtle
- FR: Poisson et tortue
- DE: Fisch & Schildkröte
- 후보: 기어오르는 물고기, 떨어지는 거북이
- 서식 후보(원시 토큰 표기): 기어오르는 물고기,\n떨어지는 거북이
- 판단: EN 지침은 거대한 climbing fish와 던지는 turtle을 명시한다. 원문의 두 동물과 방향 대비를 옮겼고 FR/DE의 축약 제목이 EN의 동작을 삭제할 이유는 아니다.
- 대안과 영향:
  - 기어오르는 물고기, 떨어지는 거북이: 동작 대비 보존.
  - 오르는 물고기, 떨어지는 거북이: 짧지만 climb의 구체성이 약해진다.
- 권고: 현 후보를 유지할 수 있다. 물고기가 날거나 거북이가 죽는다는 의미를 추가하지 않는다.
- 원본 추가 근거: global_en:IDS_DINOSAUR_CS_DESC, global_en:IDS_INSTRUCT_LEVEL_DINO_CS

### DINOSAUR_DELETED

- EN: Fish of Fury
- FR: La fureur du poisson
- DE: Todesfische aus Schanghai
- 후보: 분노의 물고기
- 서식 후보(원시 토큰 표기): 분노의 물고기
- 판단: Fish와 fury를 모두 보존한다. EN 지침에는 살을 먹는 크고 작은 물고기가 나오고 FR도 물고기의 분노를 쓴다. DE의 상하이 표현은 별도 각색이며 EN에 지명을 추가할 근거가 아니다.
- 대안과 영향:
  - 분노의 물고기: 원문 의미가 직접적이다.
- 권고: 현 후보를 유지할 수 있다. 특정 영화 패러디 및 그 한국 개봉 제목 대응은 확인된 사실로 쓰지 않는다.
- 원본 추가 근거: global_en:IDS_DINOSAUR_DS_DESC, global_en:IDS_INSTRUCT_LEVEL_DINO_DS

### SCIFI_MAIN

- EN: Revengeance Day
- FR: Vengeance Day
- DE: Revengeance Day
- 후보: 복수의 날
- 서식 후보(원시 토큰 표기): 복수의 날
- 판단: 복수의 날은 핵심 의미를 전하지만 Revengeance의 비일상적이고 과장된 형태를 평범하게 만든다. FR Vengeance Day와 DE 원문 유지도 한국어 각색 하나를 결정해 주지 않는다. EN의 외계인 도시 습격은 장르 근거이지 특정 영화 인용의 확증은 아니다.
- 대안과 영향:
  - 복수의 날: 이해하기 쉽지만 원문의 특이한 어감이 사라진다.
  - 리벤전스 데이: 이름의 낯선 소리를 유지하려는 후보이나 발음/표기 근거와 한국어 가독성이 약하다.
- 권고: 의미 중심 현 후보와 말장난 보존 목표 사이의 선택을 사람에게 남긴다. 조어의 정확한 어원이나 실재 영화 인용을 단정하지 않는다.
- 원본 추가 근거: global_en:IDS_SCIFI_MF_DESC, global_en:IDS_INSTRUCT_LEVEL_SCIFI_MF

### SCIFI_CLOSING

- EN: Invasion of the Brain Snatcher
- FR: L'invasion des pilleurs de cervelles
- DE: Invasion der Hirnfresser
- 후보: 뇌를 훔치는 자의 침공
- 서식 후보(원시 토큰 표기): <0.9>뇌를\n훔치는 자의\n침공
- 판단: EN 제목은 the Brain Snatcher 단수이며 현 후보의 자의는 그 구조를 유지한다. FR의 복수 및 DE Hirnfresser(뇌를 먹는 자)는 독립 각색이다. 해당 지침은 도망치는 외계 실험체 포획을 설명할 뿐 뇌를 먹는다고 하지 않는다.
- 대안과 영향:
  - 뇌를 훔치는 자의 침공: EN의 탈취 의미와 단수 유지.
  - 뇌 도둑의 침공: 더 간결하지만 별명처럼 들린다.
- 권고: 현 후보는 의미상 지지된다. 뇌를 먹는 자로 바꾸거나 복수로 통일할 근거는 부족하다.
- 원본 추가 근거: global_en:IDS_SCIFI_CS_DESC, global_en:IDS_INSTRUCT_LEVEL_SCIFI_CS

### SCIFI_DELETED

- EN: Close Encounter of the Worst Kind
- FR: Rencontres du pire type
- DE: Unheimliche Begegnung der übelsten Art
- 후보: 최악의 근접 조우
- 서식 후보(원시 토큰 표기): <0.9>최악의\n근접\n조우
- 판단: 최악의 근접 조우는 close encounter와 worst를 전달하지만 한국어로 기술적인 표현에 가깝다. FR/DE도 만남과 최악의 종류를 쓰며, 특정 영화의 확정 인용을 입증하지는 않는다. 관련 잠금 문구의 Encounters 복수와 제목의 Encounter 단수는 원문 차이로 보존한다.
- 대안과 영향:
  - 최악의 근접 조우: close를 명시하지만 다소 딱딱하다.
  - 최악의 조우: 간결하나 close의 뉘앙스가 약해진다.
  - 최악의 만남: 자연스럽지만 SF 제목 같은 어감이 줄어든다.
- 권고: 사람의 제목 어감 선택이 필요하다. 이 비교만으로 원문의 close 의미를 지워 수정하지 않는다.
- 원본 추가 근거: global_en:IDS_SCIFI_DS_DESC, global_en:IDS_INSTRUCT_LEVEL_SCIFI_DS

### ADVENTURE_MAIN

- EN: Night of the Living Fog
- FR: La nuit du brouillard vivant
- DE: Nacht des lebenden Nebels
- 후보: 안개 짙은 밤의 결투
- 서식 후보(원시 토큰 표기): 안개 짙은\n밤의 결투
- 판단: 매뉴얼 p.25는 안개 짙은 밤의 결투를 직접 뒷받침한다. EN/FR/DE는 모두 살아 있는 안개라는 뜻이다. 현 후보는 living을 짙은으로 바꾸고 결투를 추가한다. EN 지침의 deadly fog와 haunted tomb는 공포 분위기를 지지하지만 living의 삭제를 강제하지 않는다.
- 대안과 영향:
  - 안개 짙은 밤의 결투: 매뉴얼 우선 각색.
  - 살아 있는 안개의 밤: 원문 의인화가 살아 있지만 매뉴얼 명칭과 달라진다.
- 권고: 매뉴얼 일관성과 원문 의인화 중 무엇을 우선할지 사람이 선택해야 한다. 차이를 숨기지 않는다.
- 원본 추가 근거: global_en:IDS_ADVENTURE_MF_DESC, global_en:IDS_INSTRUCT_LEVEL_ADVENTURE_MF

### ADVENTURE_CLOSING

- EN: Tomb Robber
- FR: Tombe pilleur
- DE: Grabräuber
- 후보: 도굴꾼
- 서식 후보(원시 토큰 표기): 도굴꾼
- 판단: 도굴꾼은 Tomb Robber의 역할을 정확하게 전한다. EN 지침의 무덤에서 황금 고리를 훔치는 행동, FR/DE의 도굴 의미와도 맞는다.
- 대안과 영향:
  - 도굴꾼: 간결하고 직접적인 후보.
- 권고: 현 후보를 유지할 수 있다. 다른 작품의 고유명칭이나 인물명으로 바꾸지 않는다.
- 원본 추가 근거: global_en:IDS_ADVENTURE_CS_DESC, global_en:IDS_INSTRUCT_LEVEL_ADVENTURE_CS

### ADVENTURE_DELETED

- EN: Fry Hard
- FR: Une minute en enfer
- DE: Schmor in der Hölle
- 후보: 죽도록 튀겨라
- 서식 후보(원시 토큰 표기): 죽도록 튀겨라
- 판단: EN 지침은 burning pots와 Mouths of Doom, 설명은 human sacrifice를 언급한다. 열기와 위험은 실제 원문 근거가 있으나 기름에 튀기는 행위는 명시되지 않는다. 죽도록 튀겨라는 죽도록의 관용적 과장과 타동사 명령형을 추가한다. FR의 지옥에서 1분과 DE의 지옥에서 타라/익어라는 대안 각색이며 EN의 주체·대상을 확정하지 않는다.
- 대안과 영향:
  - 죽도록 튀겨라: 강렬하고 장난스럽지만 죽음의 과장, 조리 방식, 명령형 선택이 더해진다.
  - 화끈한 한판: 열기와 싸움을 살리지만 fry의 단어 장난을 잃는 별도 각색.
  - 프라이 하드: 소리를 남기는 별도 후보이나 한국어만으로 뜻이 드러나지 않는다.
- 권고: 현 후보를 자동 승인하지 말고 열기 중심/직역적 조리 농담/음역 중 방향을 선택받는다. 죽음을 무조건 원문과 무관하다고 판단하지도 않는다.
- 원본 추가 근거: global_en:IDS_ADVENTURE_DS_DESC, global_en:IDS_INSTRUCT_LEVEL_ADVENTURE_DS

### FOREST_MAIN

- EN: The Good, The Bad, and the Ugly Princess
- FR: Le bon, la brute et l'horrible princesse
- DE: Das Gute, das Böse und die hässliche Prinzessin
- 후보: 좋은 것과 나쁜 것, 그리고 못생긴 공주
- 서식 후보(원시 토큰 표기): <0.9>좋은 것과 나쁜 것,\n그리고\n못생긴 공주
- 판단: 매뉴얼 p.25의 한국어 문구와 일치한다. EN의 the good/the bad가 사람인지 추상적 성질인지 제목만으로 확정되지 않으며 FR은 인물에 가까운 표현, DE는 추상적 중성 표현을 사용한다. 따라서 좋은 것/나쁜 것은 매뉴얼 근거가 있는 선택이지 유일한 직역은 아니다.
- 대안과 영향:
  - 좋은 것과 나쁜 것, 그리고 못생긴 공주: 매뉴얼 일관성.
  - 좋은 놈, 나쁜 놈, 그리고 못생긴 공주: 인물 해석과 거친 말투를 새로 도입하므로 승인 없이 대체하지 않는다.
- 권고: 매뉴얼 기반 후보로 유지한다. 특정 한국 영화 제목을 역으로 적용하거나 인물 지시를 확정하지 않는다.
- 원본 추가 근거: global_en:IDS_FOREST_MF_DESC, global_en:IDS_INSTRUCT_LEVEL_FOREST_MF

### FOREST_CLOSING

- EN: To Catch a Princess
- FR: Capturer une princesse
- DE: Eine Prinzessin fangen
- 후보: 공주를 잡아라
- 서식 후보(원시 토큰 표기): 공주를\n잡아라
- 판단: EN 지침은 떨어지기 직전의 공주를 catch하고 다시 던지는 행동을 실제로 포함한다. 따라서 잡아라는 구출하라보다 제목에 충실하다. FR/DE의 잡다/붙잡다도 이를 지지하지만 공주를 납치하라는 의미는 아니다.
- 대안과 영향:
  - 공주를 잡아라: 동작과 제목 어감 유지.
  - 공주를 받아라: 날아오거나 떨어지는 공주를 받는 행동에 더 좁게 맞추지만 제목 범위를 한정한다.
- 권고: 현 후보를 유지할 수 있다. 다른 FOREST_MAIN의 구출 목표와 섞지 않는다.
- 원본 추가 근거: global_en:IDS_FOREST_CS_DESC, global_en:IDS_INSTRUCT_LEVEL_FOREST_CS

### FOREST_DELETED

- EN: Four Poles and a Princess
- FR: Quatre mâts et une princesse
- DE: Vier Stangen und eine Prinzessin
- 후보: 장대 넷과 공주 하나
- 서식 후보(원시 토큰 표기): <0.9>장대 넷과\n공주\n하나
- 판단: EN 지침은 배우들이 서 있는 poles를 명시한다. FR mâts와 DE Stangen도 장대/기둥이며 폴란드인을 뜻하는 해석은 배제된다. 넷과 하나라는 수량을 보존했다. 공주 하나는 물건처럼 세는 장난스러운 말투이며 필수 오역은 아니다.
- 대안과 영향:
  - 장대 넷과 공주 하나: 수량과 짧은 병렬 구조 유지.
  - 장대 넷과 공주 한 명: 사람 단위가 자연스럽지만 딱 떨어지는 병렬 농담이 약해진다.
- 권고: 현 후보를 유지할 수 있다. 공주 하나의 희극적 말투는 사람 검토에서 선택한다.
- 원본 추가 근거: global_en:IDS_FOREST_DS_DESC, global_en:IDS_INSTRUCT_LEVEL_FOREST_DS

### KUNGFU_MAIN

- EN: Legend of the Drunken Bastards
- FR: La légende des maîtres ivrognes
- DE: Legende der Trunkenbolde
- 후보: 어느 주정뱅이의 전설
- 서식 후보(원시 토큰 표기): <0.9>어느\n주정뱅이의\n전설
- 판단: 매뉴얼 p.25의 어느 주정뱅이의 전설과 일치한다. EN Bastards는 복수에 모욕적 어감이 있고 FR/DE도 복수 술꾼을 가리킨다. 어느 ...의는 한 사람 쪽으로 좁히며 bastards의 모욕을 순화한다. 매뉴얼을 따른 의도적 각색 후보이지 완전한 수/어조 보존이 아니다.
- 대안과 영향:
  - 어느 주정뱅이의 전설: 매뉴얼 일관성과 완곡한 단수.
  - 주정뱅이들의 전설: 복수를 되살리지만 모욕은 여전히 순화하고 매뉴얼과 달라진다.
  - 술 취한 망나니들의 전설: 복수와 거친 어감을 더 살리는 새로운 각색.
- 권고: 매뉴얼 우선 여부와 수/어조 손실 수용을 사람에게 명시적으로 선택받는다.
- 원본 추가 근거: global_en:IDS_KUNGFU_MF_DESC, global_en:IDS_INSTRUCT_LEVEL_KUNGFU_MF

### KUNGFU_CLOSING

- EN: A Few Good Stuntmen
- FR: Les super cascadeurs
- DE: Eine Frage der Stuntman-Ehre
- 후보: 소수의 훌륭한 스턴트맨들
- 서식 후보(원시 토큰 표기): 소수의 훌륭한\n스턴트맨들
- 판단: 소수의 훌륭한 스턴트맨들은 few/good/stuntmen을 지키지만 한국어 제목으로는 번역투가 강하다. EN 지침과 설명은 스턴트맨 구조를 확인하며 구조 목표가 40/65명이라는 사실은 제목의 A Few를 규칙 숫자로 바꾸는 근거가 아니다. FR/DE는 제목을 따로 각색한다.
- 대안과 영향:
  - 소수의 훌륭한 스턴트맨들: 의미 요소가 명시적이지만 다소 딱딱하다.
  - 몇 명의 멋진 스턴트맨: 더 자연스럽지만 good의 평가 어감이 바뀐다.
- 권고: 두 표현을 사람에게 비교 제시한다. 원작 인용이 확정되었다고 하거나 구조 인원 숫자에 맞춰 제목을 고치지 않는다.
- 원본 추가 근거: global_en:IDS_KUNGFU_CS_DESC, global_en:IDS_INSTRUCT_LEVEL_KUNGFU_CS

### KUNGFU_DELETED

- EN: Waterwhirl
- FR: Tourbillon aquatique
- DE: Wasserwirbel
- 후보: 물소용돌이
- 서식 후보(원시 토큰 표기): 물소용돌이
- 판단: Waterwhirl, FR의 수중 소용돌이, DE Wasserwirbel은 물과 회전을 결합한다. 지침은 회전하는 장대를 말하므로 제목을 반드시 자연 지형의 거대한 소용돌이로 해석할 필요는 없다.
- 대안과 영향:
  - 물소용돌이: 짧은 합성어 후보.
  - 물의 소용돌이: 일반적인 명사구로 읽히지만 길어진다.
- 권고: 현 후보를 유지할 수 있다. 합성어 형태는 자동 맞춤법 오류로 판정하지 않는다.
- 원본 추가 근거: global_en:IDS_KUNGFU_DS_DESC, global_en:IDS_INSTRUCT_LEVEL_KUNGFU_DS

### WAREHOUSE_MAIN

- EN: Everybody's a Critic
- FR: Tout le monde est un critique
- DE: Filmkritik für Jedermann
- 후보: 누구나 평론가
- 서식 후보(원시 토큰 표기): 누구나\n평론가
- 판단: EN 관용적 제목은 누구나 비평가 노릇을 한다는 냉소를 담을 수 있다. FR은 직역, DE는 영화 비평을 명시한다. EN 지침은 질투하는 동료 배우들과 싸우는 장면이므로 실제 직업이 평론가인 등장인물이 있다는 뜻은 아니다.
- 대안과 영향:
  - 누구나 평론가: 간결하고 영화 문맥에 맞는다.
  - 다들 평론가 납셨네: 냉소가 강해지는 신규 어조 각색이므로 별도 승인 필요.
- 권고: 현 후보를 유지할 수 있다. WAREHOUSE를 화면 이름 창고로 바꾸거나 실제 평론가 직업을 추정하지 않는다.
- 원본 추가 근거: global_en:IDS_WAREHOUSE_MF_DESC, global_en:IDS_INSTRUCT_LEVEL_WAREHOUSE_MF

### WAREHOUSE_DELETED

- EN: Shao Ting's Big End
- FR: La main de fer de Shao
- DE: Das dicke Ende von Shao Ting
- 후보: 샤오 팅의 대단원
- 서식 후보(원시 토큰 표기): 샤오 팅의\n대단원
- 판단: EN 지침의 The filming is over는 종결/피날레 해석을 지지한다. 하지만 Big End의 정확한 농담은 미해결이다. DE dicke Ende는 나쁜 결말 등 관용적 여지가 있으며 FR main de fer는 철권/강한 지배로 각색되어 최종 의미를 결정하지 못한다. 대단원은 결말 해석을 이미 선택하는 문구다.
- 대안과 영향:
  - 샤오 팅의 대단원: 영화 제작의 마지막이라는 문맥과 맞지만 end의 다른 농담은 지운다.
  - 샤오 팅의 빅 엔드: 모호성을 소리로 남기지만 한국어 뜻 전달이 약하다.
- 권고: 추가 장면/대사/제작 자료 또는 사람이 모호성 손실을 수용하는 명시적 선택 전까지 판단을 보류한다. 샤오 팅의 죽음이나 특정 신체 부위를 뜻한다고 확정하지 않는다.
- 원본 추가 근거: global_en:IDS_WAREHOUSE_DS_DESC, global_en:IDS_INSTRUCT_LEVEL_WAREHOUSE_DS

### NC_SURVIVAL_1

- EN: Riot on the Set!
- FR: Émeute sur le plateau !
- DE: Krawall am Drehort!
- 후보: 촬영장 대소동!
- 서식 후보(원시 토큰 표기): 촬영장\n대소동!
- 판단: Riot, FR émeute, DE Krawall은 소란 또는 폭동에 가까운 강도를 가진다. 촬영장 대소동은 자연스러운 희극 제목이지만 폭력적 뉘앙스가 줄 수 있다. Set은 촬영장으로 옮기는 것이 영화 문맥에 맞는다.
- 대안과 영향:
  - 촬영장 대소동!: 희극적이고 자연스럽다.
  - 촬영장 폭동!: riot의 강도를 더 살리지만 정치적 집단 행동처럼 읽힐 수 있다.
- 권고: 현 후보는 타당한 희극적 각색 후보이다. 강도 완화를 사람이 선택하게 한다.
- 원본 추가 근거: 해당 EN/FR/DE 제목 레코드

### NC_SURVIVAL_2

- EN: Lights! Camera! Attack!
- FR: Lumières ! Caméra ! À l'attaque !
- DE: Licht! Kamera! Angriff!
- 후보: 조명! 카메라! 공격!
- 서식 후보(원시 토큰 표기): <0.9>조명!\n카메라!\n공격!
- 판단: 세 언어가 모두 촬영 구호에서 action 대신 attack/공격을 쓴다. 현 후보는 순서, 세 번의 느낌표, 공격이라는 반전을 지킨다.
- 대안과 영향:
  - 조명! 카메라! 공격!: 의미와 구호 구조를 보존한다.
- 권고: 현 후보를 유지할 수 있다. 익숙한 촬영 구호라는 이유로 공격을 액션으로 자동 교정하지 않는다.
- 원본 추가 근거: 해당 EN/FR/DE 제목 레코드

### NC_SURVIVAL_3

- EN: Behind-The-Scenes Brawl
- FR: Bagarre en coulisses
- DE: Keilerei hinter den Kulissen
- 후보: 촬영 막후의 난투극
- 서식 후보(원시 토큰 표기): 촬영 막후의\n난투극
- 판단: Behind-The-Scenes, FR en coulisses, DE hinter den Kulissen은 촬영/공연의 막후를 뜻하고 brawl은 난투극에 맞는다. 촬영 막후의는 다소 문어적이며 구체적인 촬영 종료 시간이나 공간을 단정할 필요는 없다.
- 대안과 영향:
  - 촬영 막후의 난투극: 영화 문맥이 명시되지만 문어적이다.
  - 막후의 난투극: 더 간결하나 제목 단독으로는 영화 문맥이 약해진다.
- 권고: 사람의 제목 어감 검토에 넘긴다. 촬영이 끝난 뒤라고 시간을 새로 확정하지 않는다.
- 원본 추가 근거: 해당 EN/FR/DE 제목 레코드

## 남은 한계

- Human wording choices and approval for all 23 pairs
- Big End ambiguity and intended wordplay remain unresolved
- Approved interpretation/adaptation policy for five manual-derived titles
- Exhaustive consumer mapping, actual font/encoding coverage, verified geometry and explicit line placement
- Exact artifact runtime verification and release input eligibility

ISO 전체는 이번 검토에서 다시 해시하지 않았습니다. 추출된 EN/FR/DE INF는 직접 확인했습니다. 매뉴얼 PDF/렌더 해시는 JSON에 포함되며 제3자 보관본이 대상 ISO와 같은 리비전이라는 증거는 아닙니다.

모든 문구는 미승인입니다. 반복된 잠금 안내·세이브 별칭 등 전체 게임 용어 일관성 검토, 글꼴/폭/줄 배치, 소비 경로와 실행 검증은 별도로 남아 있습니다.
