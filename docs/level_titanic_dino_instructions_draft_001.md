# level-titanic-dino-instructions-draft-001

10 exact authored instruction candidates across 6 complete functional units.

Independent review is pending. Human approval, build selection and release eligibility remain false.

Authored input: workspace/text/translation/level_titanic_dino_instructions_authored_001.json
Authored SHA-256: 4793e3966411dcf3cc180c139cd9bc2a3dd8cae1bc01b2e3c4bce487757a1e38
Serializer SHA-256: 3a794c7dfcdbeace15b9ace11675fc0f9edb8756eb365f441f58eded549752c7
Context: workspace/text/reports/level_titanic_dino_instructions_001/context.json

## global_en:IDS_INSTRUCT_LEVEL_TITANIC_MF

가라앉는 여객선의 갑판을 올라가며 싸워라!\n미끄러져 오는 물건을 피하고 물에 빠지지 마라!\n적에게 물건을 던져라! 마지막 구명보트에서 싸워라!

- Authored note: 싸우며 갑판을 올라가는 진행과 마지막 구명보트에서의 싸움을 모두 보존했다. 원문에 없는 별이나 보스 조건을 일반 모드 안내에 넣지 않았다.

## global_en:IDS_INSTRUCT_LEVEL_TITANIC_DS

미끄러운 빙산에서 동료 배우들을 밀어 떨어뜨려라!\n잘못 들이받으면 너도 빙산에서 미끄러져 떨어진다!\n공격 \a를 누르면 더 세게 들이받을 수 있다!

- Authored note: 일반 모드의 상대는 동료 배우들이다. NC의 닌자들과 임의로 통일하지 않았다. 충돌 동작과 공격 입력 a, 자신도 떨어질 위험을 보존했다.

## global_en:IDS_INSTRUCT_LEVEL_TITANIC_CS

물에 빠진 배우들을 구해라!\n구명튜브를 던져 줘라!\n장난꾸러기 물개를 피해라!\n\n\g를 눌러 물에 빠진 배우들에게 구명튜브를 던져라!\n\n물에 빠진 배우 35명을 구하면 별 3개!\n물에 빠진 배우 50명을 구하면 별 5개!

- Authored note: 배우는 구조 대상이고 물개는 피할 대상이다. life rings는 구명튜브라는 후보이며 실제 물체의 형태와 공식 용어 선택은 미승인이다.
- Authored note: 35명/별3개와50명/별5개를 각각 보존했다. 이 원문이 NC에도 재사용된다는 정적 테이블 근거와 난이도별 설정 차이는 문맥 조사에서 별도 연결할 예정이다.

## global_en:IDS_INSTRUCT_LEVEL_DINO_MF

폭주하는 뗏목 위에서 싸우며 물에 빠지지 마라!\n강은 위험하다! 피라냐가 네 살을 뜯어 먹는다!\n분노한 특별 출연자 티라노사우루스 렉스를 조심해라!

- Authored note: 통제되지 않는 뗏목, 강과 피라냐의 위험, 특별 출연 공룡이라는 영화 어조를 보존했다. 공룡을 여기서 반드시 격퇴해야 한다는 조건을 추가하지 않았다.

## global_en:IDS_INSTRUCT_LEVEL_DINO_DS

가라앉는 수련 잎 위에서 싸우며 물에 빠지지 마라!\n작은 식인 물고기는 순식간에 네 살을 뜯어 먹는다!\n큰 식인 물고기는 너를 통째로 삼킨다!

- Authored note: lily pads는 수련 잎으로 옮긴 후보다. 작은 물고기의 빠른 물어뜯기와 큰 물고기의 통째로 삼키기를 구별했다.

## global_en:IDS_INSTRUCT_LEVEL_DINO_CS

기어오르는 거대 물고기에게 잡아먹히지 마라!\n거북이를 던져 물고기의 머리를 맞혀라!\n\n\g를 눌러 거북이를 집어라!\n\g를 다시 눌러 거북이를 던져라!\n\j를 눌러 덤벼드는 거북이를 뛰어넘어라!\n\n거북이로 물고기를 7번 맞히면 별 3개!\n거북이로 물고기를 14번 맞히면 별 5개!

- Authored note: 집기와 던지기는 같은 g를 순서대로 두 번 쓰는 행동이며, j는 공격해 오는 거북이를 뛰어넘는 별도 동작이다. 물리 버튼을 추가하지 않았다.
- Authored note: 7회/별3개와14회/별5개의 물고기 명중 횟수를 보존했다. 거북이 수나 처치 수로 바꾸지 않았다.

## global_en:IDS_INSTRUCT_NC_TITANIC_MF

가라앉는 여객선의 갑판을 올라가며 싸워라!\n미끄러져 오는 물건을 피하고 물에 빠지지 마라!\n적에게 물건을 던져라! 마지막 구명보트에서 싸워라!\n\n이 스테이지의 통과 조건:\n별 3개 이상을 받고 촙 & 스틱스를 물리쳐라!\n\n힌트: 보스가 점점 강해질수록\n필살기를 아껴 뒀다가 보스를 상대해라!

- Authored note: 일반 모드 안내와 같은 도입을 보존하고 NC 고유의 별3개이상과 촙&스틱스 격퇴를 AND 조건으로 유지했다.
- Authored note: 힌트는 필살기를 아껴 강한 보스전에 쓰라는 뜻이다. 게임 실행에서 실제 소비 정책을 검증한 것은 아니며 매뉴얼 문맥의 필살기 후보를 사용했다.

## global_en:IDS_INSTRUCT_NC_TITANIC_DS

미끄러운 빙산에서 닌자들을 밀어 떨어뜨려라!\n잘못 들이받으면 너도 빙산에서 미끄러져 떨어진다!\n공격 \a를 누르면 더 세게 들이받을 수 있다!\n\n별 3개 이상을 받아야 이 스테이지를 통과한다!\n\n힌트: \a로 적을 피해\n빙산 위에 계속 버틸 수도 있다!

- Authored note: NC의 상대는 닌자이고 일반 모드의 동료 배우와 구별한다. 별3개이상 조건과 a의 강한 충돌·회피 두 용도를 모두 보존했다.

## global_en:IDS_INSTRUCT_NC_DINO_MF

폭주하는 뗏목 위에서 싸우며 물에 빠지지 마라!\n강은 위험하다! 피라냐가 네 살을 뜯어 먹는다!\n분노한 특별 출연자 티라노사우루스 렉스를 조심해라!\n\n이 스테이지의 통과 조건:\n별 3개 이상을 받고 손오공을 물리쳐라!\n\n힌트: 강에 빠지면 최대한 빨리\n뗏목 위로 다시 뛰어올라라!\n

- Authored note: 별3개이상과 보스 Monkey 격퇴를 함께 유지했다. 이 인물은 문맥의 보스 이름이므로 공식 이름 손오공 후보에 연결하고 일반 원숭이 적과 구별한다.
- Authored note: 강에 빠진 뒤의 복귀 동작과 원문 마지막 빈 구간을 보존했다.

## global_en:IDS_INSTRUCT_NC_DINO_DS

가라앉는 수련 잎 위에서 싸우며 물에 빠지지 마라!\n작은 식인 물고기는 순식간에 네 살을 뜯어 먹는다!\n큰 식인 물고기는 너를 통째로 삼킨다!\n\n별 3개 이상을 받아야 이 스테이지를 통과한다!!\n\n힌트: 물에 빠지면 모든 버튼을 마구 누르고\n왼쪽 스틱을 최대한 빨리 흔들어라!

- Authored note: 물속에서의 빠른 버튼 입력과 왼쪽 스틱 움직임은 원문이 직접 명시한 물리 입력이다. action 토큰을 특정 버튼으로 추측해 바꾼 것이 아니다.
- Authored note: 같은 두 행 안에서 한국어 어순에 맞춰 문장을 나눴다. 제어 토큰 수·빈 구간은 유지하지만 행 배치는 아직 승인·실행 검증 전이다.

Exact source bytes, control tokens, integers, quotes, blank segments, trailing spaces, full functional units, configurations and current wording candidates are bound in the context JSON.
37 unique source instruction IDs across all three batches; shared NC closing roles are counted once. No checkpoint or game resource was published.
