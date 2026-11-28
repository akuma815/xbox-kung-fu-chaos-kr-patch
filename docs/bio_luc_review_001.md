# 루시 캐논 프로필 독립 검토 001

**독립 검토 완료. 수정·선택·승인·빌드 편입은 하지 않았다.**

검토 초안: `workspace/text/translation/bio_luc_draft_001.json`
SHA-256: `456344b35bfe44c3b31e3d6dadcd6f2259bca0e4c29121360626a8773bca5d2c`

전체 13개 논리 단위, 원문 47개 물리 행, 그중 번역과 연결된 31개 비어 있지 않은 행을 확인했다. 표제 정의 3행과 빈 표시 행 13행도 원본 바이트로 검증했다. P1 1건, P2 2건, P3 1건이다. 우선순위는 검토 순서를 제안할 뿐 번역 적격성 판정이나 사람의 승인을 대신하지 않는다.

## 우선 검토 사항

### LUC-01 · P1 · Stacked 계열의 몸매 중의성이 한국어 본문에 전달되지 않는다

- 원문: Stacked / Stacked 2: Double-Stacked / Lieutenant Anita Stack
- 초안: 스택드 / 스택드 2: 더블 스택드 / 애니타 스택 경위
- 판단: 스택이라는 음성적 연결과 속편 번호는 남지만, 스택드만으로는 원문의 풍만한 몸매를 암시하는 뜻이 한국어 독자에게 전달되기 어렵다. 프랑스어 Bien roulée / une sacrée paire / Anita Lapair는 이 연결의 몸매 농담을 뒷받침한다. 작가 질문에 손실을 밝혀 두었다고 해서 본문에서 손실이 해결된 것은 아니다. 특정 신체 부위를 원문 사실처럼 추가할 근거는 없다.
- 근거 단위: `luc_bio_context_002/film_history_value` / `bio-luc-draft-001:film_history_value`
- 비교할 선택지:
  - 현 음역 세트를 유지하되 몸매 중의성의 손실을 명시적으로 검토한다. 설명을 게임 본문에 자동 추가하지 않는다.
  - 두 영화 제목과 배역명을 하나의 세트로 재검토하여 반복 어근과 중의성을 함께 살리는 새 후보를 만든다. 제목만 개별 수정하여 연결을 끊지 않는다.
- 다음 검토: 연결된 세 항목의 의미 보존 목표를 먼저 결정한 뒤 한 세트로 재검토한다. 이 검토는 어떤 후보도 선택하지 않는다.

### LUC-02 · P2 · 경찰이라는 맥락과 한국 계급 경위의 대응은 별개다

- 원문: Lieutenant Anita Stack, an officer who must ... rewrite the law
- 초안: 경찰, 애니타 스택 경위 역
- 판단: 영어의 법과 정의 맥락에 프랑스어 un policier가 더해져 경찰 역할이라는 해석은 뒷받침된다. 하지만 관할 국가나 조직의 계급 체계는 제시되지 않았으므로 경위가 입증된 등가 계급이라는 결론은 나오지 않는다. 경위를 명백한 오역으로 판정하는 것도 과도하다. 한국식 대응을 채택하는 번역 선택으로 남겨야 한다. 독일어 Offizierin은 한국 계급을 결정하지 못한다.
- 근거 단위: `luc_bio_context_002/film_history_value` / `bio-luc-draft-001:film_history_value`
- 비교할 선택지:
  - 경위는 현지화상 대응 계급 후보라는 점과 적용 범위를 밝히고 사람의 판단을 받는다.
  - 계급을 보류하고 경찰 애니타 스택으로 표현하는 후보를 비교한다. 이 경우 Lieutenant 정보가 빠진다는 손실을 함께 기록한다.
  - Lieutenant를 원어 또는 음역으로 유지하는 후보를 비교하되 한국어 자연스러움과 경찰 맥락을 함께 평가한다.
- 다음 검토: 군인으로 재해석하지 말고, 경찰 역할과 계급 표현을 분리하여 결정한다.

### LUC-03 · P2 · Bustin' Outta Everything의 탈출 방향과 제목군의 중의성을 검토해야 한다

- 원문: This Town Ain't Big Enough for the Both of These / Bustin' Outta Everything
- 초안: 이 둘을 담기엔 너무 좁은 마을 / 뭐든 뚫고 나간다
- 판단: 첫 제목은 these를 우리 둘로 바꾸지 않고 이 둘로 남겨 지시 대상을 확정하지 않았다. 그 점은 보존된다. 둘째 제목은 감옥에서 빠져나온다는 줄거리와 연결되지만, outta의 벗어남보다 무엇이든 관통한다는 인상이 강해질 수 있다. 옷이나 몸매를 연상시키는 추가 층위는 가능성으로만 남는다. 정확한 현실 영화 패러디 대상을 확인하지 않은 채 실제 한국 영화 제목으로 치환해서는 안 된다.
- 근거 단위: `luc_bio_context_002/film_history_value` / `bio-luc-draft-001:film_history_value`
- 비교할 선택지:
  - 현 제목을 의역 후보로 유지하되 탈출 의미와 중의성의 손실을 검토한다.
  - 벗어남 또는 탈출을 더 직접적으로 드러내는 제목 후보를 비교하고, 같은 작품의 두 번 등장하는 제목을 반드시 함께 관리한다.
- 다음 검토: LUC-01과 같은 프로필의 제목 어조로 함께 검토하되, 추정 신체 묘사나 실제 작품명을 사실처럼 추가하지 않는다.

### LUC-04 · P3 · 혼쭐내기의 강도는 어조 선택으로 남는다

- 원문: Kicking butt, taking names, sorting names for future butt-kicking made easy.
- 초안: 혼쭐내기, 이름 적어 두기, 다음에 혼쭐내기 쉽도록 이름 목록 정리하기.
- 판단: 위협적인 관용구가 다음번 응징을 위한 명단 정리로 발전하는 구조는 보존된다. 혼쭐내기는 신체적 제압보다 말로 꾸짖는 행위도 포함하므로 원문의 거친 강도가 약해질 수 있지만, 이를 확정적인 의미 오류로 판정할 근거는 없다.
- 근거 단위: `luc_bio_context_002/hobbies_value` / `bio-luc-draft-001:hobbies_value`
- 비교할 선택지:
  - 현재 표현을 비교적 순화된 거친 어조 후보로 유지한다.
  - 더 물리적인 응징 표현과 비교하되 첫 항목과 마지막 항목의 반복을 함께 유지한다.
- 다음 검토: 프로필 전체의 희극적 액션 어조와 함께 사람의 판단을 받는다.

## 전체 프로필에서 보존된 의미

- 13개 단위의 표시명, 나이 28, 말띠, 천칭자리, 여섯 표제와 대응 값이 누락 없이 존재한다. 루시 캐논은 현재 매뉴얼 근거 이름 초안과 일치한다.
- 베이비돌을 자신의 산탄총으로 명시하여 인형이나 별도 인물로 바꾸지 않았다.
- 앞선 세 액션 영화, 여성 교도소 영화 안의 연극, 그 공연 중 탈옥, 최근 Stacked 두 작품으로 성공하는 순서를 유지했다.
- 다 함께 2막에 탈출하라는 영화 안에서 공연하는 연극 제목이며 교도소 영화 제목과 혼동하지 않았다. 실제 배우의 수감 이력으로 바꾸지 않았다.
- Lucy Cannon과 Anita Stack을 분리하고 두 최근 영화에서 같은 배역을 연기한다는 관계를 보존했다.
- 글을 모르는 이들, 정의를 읽음, 법을 다시 씀의 부조리한 문해력 비유를 유지했다. 진지한 정책 설명이나 실제 법 개정으로 바꾸지 않았다.
- 이 둘은 these의 지시 대상 불확실성을 남긴다. 원문에 없는 우리 둘이나 구체적인 신체 부위를 확정하지 않았다.

## 원본·보호 정보 검증

- 초안, 원문 추출 JSON, 문맥 JSON, 이름 초안, 작성 입력의 SHA-256이 명시된 기준과 일치했다.
- 문맥의 보호된 원문 자산 사본이 추출 JSON과 정확히 같았다. 모든 원문 행의 바이트·오프셋·CRLF와 전체 INF, 영어 group의 자산 구간도 대조했다.
- 13개 단위의 원문 행 ID 순서와 연결 원시 바이트 SHA-256이 모두 일치했다. 누락·중복 단위는 없었다.
- 모든 target_physical_rows는 null이며 source_reflow_performed는 false다. 번역문에 중괄호 제어, 백슬래시, CR/LF, NUL, 서로게이트가 추가되지 않았다.
- 표시명은 현재 공식 한국어 매뉴얼 근거 이름 초안과 일치한다. 이번 검토가 새로운 이름 승인을 부여하지 않는다.
- FR/DE의 해당 루시 발췌는 실제 원본 파일의 해시와 지정 바이트 구간으로 재검증했다. 프랑스어는 경찰과 몸매 농담을 보조하지만 한국 계급을 확정하지 못한다. 독일어 발췌는 Offizierin을 보여 주는 범위만 사용했으며, 해당 발췌 밖의 내용을 확인했다고 주장하지 않는다.

## 적용하지 않은 것과 남은 경계

- All translations, role names, title adaptations and narrator register remain proposals. Manual-backed display-name evidence is not new human approval.
- No Korean physical row layout exists in these drafts. Source BOM, controls, CRLF, blank rows, row order and style associations are preserved in their original artifacts.
- Consumer evidence records SIMPLE f2, no soft wrap, 79 UTF-16 payload units plus terminator per display row, 512 display rows including blanks and nominal width 425. Those constraints are not Korean glyph/width/runtime proof. No paragraph was evaluated as a single target row or automatically shortened.
- No canonical translation, original INF, JAM, font, ISO, build artifact or earlier review is changed. Only this review JSON and its companion Markdown are created.
- UI·에뮬레이터·게임 실행·입력·포커스·프로세스/창 조작 없이 파일만 읽고 새 검토 문서만 작성했다.

## 상세 근거

전체 단위별 원문·초안·행 ID·해시와 증거 파일 해시는 `work/analysis/bio_luc_review_001.json`에 있다. 원문은 영어가 기준이며, 읽기용 문단 합치기는 실제 행 재배치나 삽입용 문자열이 아니다.
