# level-kungfu-studio-survival-instructions-draft-001

12 exact authored instruction candidates across 8 complete functional units.

Independent review is pending. Human approval, build selection and release eligibility remain false.

Authored input: workspace/text/translation/level_kungfu_studio_survival_instructions_authored_002.json
Authored SHA-256: 8afcf6e1cc4add2d964228d4191f9bca17142d709c575f98390ab61dcded9bcf
Serializer SHA-256: 3a794c7dfcdbeace15b9ace11675fc0f9edb8756eb365f441f58eded549752c7
Context: workspace/text/reports/level_kungfu_studio_survival_instructions_001/context.json

## global_en:IDS_INSTRUCT_LEVEL_KUNGFU_MF

강변의 대난투다! 뭐든 던져라!\n닫히는 차양을 달려 올라가라! 정크선 위에서 싸워라!\n부두에서 주먹으로 승부를 내라!

- Authored note: 강변·차양·정크선·부두라는 각각의 공간과 투척·올라가기·주먹 싸움을 보존했다. junkboat는 쓰레기 배가 아니라 중국식 선박 정크선이라는 후보이다.

## global_en:IDS_INSTRUCT_LEVEL_KUNGFU_DS

회전하는 장대를 뛰어넘어라!\n장대를 때려 회전 방향을 바꿔라!\n점프로 뛰어넘고 스핀 어택으로 장대를 쳐라!

- Authored note: 점프와 스핀 어택은 원문의 행동명이며 새 입력 토큰이나 물리 버튼을 넣지 않았다. 장대를 때리는 목적은 방향 전환이다.

## global_en:IDS_INSTRUCT_LEVEL_KUNGFU_CS

창문에서 스턴트맨들이 떨어진다! 구해라!\n창문에서 큰 물건들도 떨어진다! 피해라!\n\n스턴트맨 40명을 튕겨 구하면 별 3개!\n스턴트맨 65명을 튕겨 구하면 별 5개!\n\n\j를 눌러 좌우로 빠르게 뛰어다녀라!

- Authored note: 떨어지는 사람은 구조하고 큰 물건은 피한다.40명/별3개와65명/별5개, 좌우로빠르게이동하는j입력을보존했다. 미니시리즈85명 조건과 구별한다.

## global_en:IDS_INSTRUCT_LEVEL_WAREHOUSE_MF

너를 질투하는 동료 배우들이 너를 제치고\n주연 자리를 빼앗으려 한다!\n모든 실력을 발휘해 한 번에 둘씩 상대해라!\n\n별 4개를 받아야 통과한다.\n

- Authored note: 일반 모드 원문에도 별4개 통과 조건이 있다. 별3개로 일반화하지 않는다. 한 번에 상대둘이라는 단위를 유지했고 마지막 빈 구간도 보존했다.

## global_en:IDS_INSTRUCT_LEVEL_WAREHOUSE_DS

촬영은 끝났지만 싸움은 이제 시작이다!\n카메라 밖 철창 대결에서 동료 배우들과 싸워라!\n네가 최고의 스타라는 걸 보여 줘라!

- Authored note: behind-the-scenes는 영화 제작의 무대 뒤 맥락으로 카메라 밖이라는 후보를 사용했다. 실제 카메라 장비 위치를 측정한 표현은 아니며 촬영종료와계속되는싸움의대비를살렸다.

## global_en:IDS_INSTRUCT_NC_KUNGFU_MF

강변의 대난투다! 뭐든 던져라!\n닫히는 차양을 달려 올라가라! 정크선 위에서 싸워라!\n부두에서 주먹으로 승부를 내라!\n\n이 스테이지의 통과 조건:\n닌자들을 물리쳐 별 3개 이상을 받아라!!\n보스 쉬탄 사우어를 물리쳐라!!\n쉬탄을 물리치지 못하면 별 2개를 잃는다!\n\n힌트: 목숨은 5개지만 황금 보상을\n모으면 목숨을 더 얻을 수 있다!

- Authored note: 별3개이상, 보스격퇴, 보스미격퇴시별2개손실이라는 세 정보를 모두 유지한다. 처음5목숨과황금보상의추가목숨도보존했다.
- Authored note: 전체보스명쉬탄사우어와같은인물을가리키는서술형쉬탄을사용한범위한정후보다. 짧은UI이름쉬후보를자동수정하지않았다.

## global_en:IDS_INSTRUCT_NC_KUNGFU_DS

회전하는 장대를 뛰어넘어라!\n장대를 때려 회전 방향을 바꿔라!\n\n\j를 눌러 뛰어넘어라!\n\s를 눌러 장대를 반대쪽으로 쳐내라!\n\n힌트: 본편 스테이지에서 적에게 둘러싸이면\n스핀 어택 \s로 싸울 공간을 확보해라!

- Authored note: 점프j와장대치기s, 본편스테이지의포위상황에서스핀어택s라는세용도를보존했다. 원문에없는별통과조건을추가하지않았다.

## global_en:IDS_INSTRUCT_NC_WAREHOUSE_MF

너를 질투하는 동료 배우들이 너를 제치고\n주연 자리를 빼앗으려 한다!\n모든 실력을 발휘해 한 번에 둘씩 상대해라!\n\n이 스테이지의 통과 조건:\n별 4개 이상을 받아라!\n\n힌트: 별 5개 평가를 원한다면\n동료 배우에게 필살기를 써서 두 배 점수를 받아라!\n

- Authored note: 통과4개이상과 최고평가5개를 구별한다. 동료 배우에게 필살기를 써서 두 배 점수를 받으라는 힌트와 마지막 빈 구간을 보존했다.
- Authored note: 독립 검토에 따라 원문에 명시되지 않은 격퇴라는 조건을 추가하지 않았다. FOREST의 명시적인 defeating 조건과 같은 점수 처리인지는 여기서 단정하지 않는다.
- Authored note: 이 원문은4개 통과이며 후속 최종 장면 해제5개와 동일 조건이라고 주장하지 않는다.

## global_en:IDS_INSTRUCT_NC_WAREHOUSE_DS

샤오 팅이 네 연기에 불만을 품었다!\n너를 죽이고 네 배역을 직접 연기하려 한다!\n그가 벌인 싸움에서 이겨 영화를 구해라!\n\n별 5개를 받아 닌자 챌린지를 완료해라!

- Authored note: 샤오팅은플레이어를죽이고직접그역을맡으려한다. 영화구하기와최종닌자챌린지완료별5개를보존했다. 마지막목표를일반별3개또는4개통과로바꾸지않았다.

## global_en:IDS_INSTRUCT_NC_SURVIVAL1

연기는 별 1개부터 5개까지 평가받는다!\n닌자를 많이 죽여 더 좋은 평가를 받아라!!\n\n별 3개 이상을 받아야 통과한다!!!\n\n힌트: 기본 동작은 다음과 같다.\n\b - 방어\n\a - 공격\n\j - 점프\n\g - 넘어뜨리기/집기/던지기

- Authored note: 1부터5까지평가와3개이상통과를구별한다. b/a/j/g는원문행동토큰이며물리B/A버튼으로해석하지않는다. g의세행동을모두보존했다.

## global_en:IDS_INSTRUCT_NC_SURVIVAL2

제한 시간이 다 되기 전에\n최대한 많은 닌자를 죽여라!\n\n별 3개 이상을 받아야 통과한다!\n\n힌트: 강한 적에게는 방어 \b와\n반격 \f를 쓰는 걸 잊지 마라!

- Authored note: 시간이끝나기전최대격퇴와별3개이상,강한적에게방어b및반격f라는두대응을보존했다. 정확한타이머숫자는원문에없어추가하지않았다.

## global_en:IDS_INSTRUCT_NC_SURVIVAL3

제한 시간이 다 되기 전에\n최대한 많은 닌자를 죽여라!\n\n별 3개 이상을 받아야 통과한다!\n\n힌트: 적이 강할수록 물리쳤을 때\n더 많은 점수를 받는다!

- Authored note: 강한적격퇴시더높은점수라는비교조건을보존했다. 원문에없는구체적점수나고정배율을추가하지않았다.

Exact source bytes, control tokens, integers, quotes, blank segments, trailing spaces, full functional units, configurations and current wording candidates are bound in the context JSON.
37 unique source instruction IDs across all three batches; shared NC closing roles are counted once. No checkpoint or game resource was published.
