# 캡틴 원톤 프로필 독립 검토 001

**독립 검토 완료. 수정·선택·승인·빌드 편입은 하지 않았다.**

검토 초안: `workspace/text/translation/bio_cap_draft_001.json`
SHA-256: `d8c37260f8e3c530b51773474fe25a368458c8151230ec729cb1421d1f15bd8a`

전체 13개 논리 단위, 원문 47개 물리 행, 그중 번역과 연결된 31개 비어 있지 않은 행을 확인했다. 표제 정의 3행과 빈 표시 행 13행도 원본 바이트로 검증했다. P1 1건, P2 3건, P3 1건이다. 우선순위는 검토 순서를 제안할 뿐 번역 적격성 판정이나 사람의 승인을 대신하지 않는다.

## 우선 검토 사항

### CAP-01 · P1 · 자신의 이름을 내건 주인공은 본인 역과 같지 않다

- 원문: he starred as himself
- 초안: 그는 자신의 이름을 내건 주인공으로 출연해
- 판단: 원문은 캡틴 원톤 본인이 본인 역으로 주연을 맡았다고 명시한다. 자기 이름을 내건 주인공은 이름만 같은 가상의 인물이나 이름을 내세운 작품에도 적용되므로, 배우와 배역의 동일성을 충분히 보장하지 않는다. 초안이 다른 배우를 도입하지 않았다는 설명만으로 이 차이가 해소되지는 않는다.
- 근거 단위: `cap_bio_context_002/film_history_value` / `bio-cap-draft-001:film_history_value`
- 비교할 선택지:
  - 본인 역으로 주연을 맡아와 같은 표현으로 배우와 배역의 동일성을 직접 드러낸다.
  - 자기 자신을 연기하는 주인공으로와 같은 표현을 비교하되, 원문에 없는 자전적 실화라는 뜻은 덧붙이지 않는다.
- 다음 검토: 본인 역의 명시성을 우선적으로 재검토한다. 뒤의 꼬집힘은 영화 속 위협으로 유지한다.

### CAP-02 · P2 · rival을 숙적으로 옮기면 오랜 원한 관계가 추가될 수 있다

- 원문: Ton must defeat his rival or be pinched mercilessly for eternity
- 초안: 숙적을 무찌르지 못하면 영원토록 가차 없이 꼬집혀야 한다
- 판단: rival은 맞수 또는 경쟁 상대를 뜻하며 이 문맥에서는 적대적인 상대다. 숙적은 오랜 대립이나 원한의 뉘앙스를 더한다. 원문에는 그 이력이나 기간이 없다. 다만 무찌르지 못하면 영원히 가차 없이 꼬집힌다는 조건과 우스운 처벌은 유지되었다.
- 근거 단위: `cap_bio_context_002/film_history_value` / `bio-cap-draft-001:film_history_value`
- 비교할 선택지:
  - 맞수 또는 상대처럼 장기간의 원한을 확정하지 않는 표현을 비교한다.
  - 숙적을 액션 영화식 과장으로 유지하려면 사실상 추가되는 관계 뉘앙스를 번역 선택으로 검토한다.
- 다음 검토: CAP-01을 정밀화할 때 같은 문장의 관계 표현도 함께 검토한다.

### CAP-03 · P2 · spokesman의 대표 홍보 역할은 광고 모델보다 구체적이다

- 원문: being the spokesman for Mosta-Costa Ultra Detergent
- 초안: 모스타 코스타 울트라 세제 광고 모델로도 활동한다
- 판단: 광고 맥락에서 광고 모델은 자연스러운 선택이며 회사 운영자나 제조업자로 바꾸는 오류는 없다. 그러나 spokesman은 제품을 대표하여 홍보 메시지를 전하는 역할을 지시하므로, 단순 출연 모델로만 읽히면 그 기능이 약해진다. 공식 임명직 홍보대사나 기업 대변인이라는 별도 지위까지 원문이 보장하지는 않는다.
- 근거 단위: `cap_bio_context_002/film_history_value` / `bio-cap-draft-001:film_history_value`
- 비교할 선택지:
  - 제품을 대표해 홍보하는 역할이 드러나는 표현을 비교한다. 대표 광고 모델 등의 후보도 과도한 제도적 직함을 추가하지 않는지 점검한다.
  - 광고 모델을 유지하되 뒤의 광고 문구와 연결하여 메시지를 전하는 역할이 충분히 전달되는지 판단한다.
- 다음 검토: 단순 출연과 대표 홍보 역할의 차이를 검토하고, 공식 임명이나 회사 소유 관계를 추가하지 않는다.

### CAP-04 · P2 · 랑고스타 옴브레와 영원한 꼬집힘의 농담 연결은 불투명하다

- 원문: Captain Won Ton Versus Langosta-Hombre ... be pinched mercilessly for eternity
- 초안: 캡틴 원톤 대 랑고스타 옴브레 ... 영원토록 가차 없이 꼬집혀야 한다
- 판단: 스페인어풍 이름을 음역하여 고유명과 촬영 국가를 보존했으나, 독자가 이름과 꼬집기 사이의 언어적 연결을 알아차리기 어렵다. langosta에는 바닷가재와 메뚜기 등의 뜻이 있어 꼬집기는 바닷가재 해석을 지지하는 문맥이지 외형을 확정한 시각 증거는 아니다. 초안이 집게나 괴물 종을 추가하지 않은 것은 적절한 보류다.
- 근거 단위: `cap_bio_context_002/film_history_value` / `bio-cap-draft-001:film_history_value`
- 비교할 선택지:
  - 음역을 유지하고 농담의 언어적 연결이 약해지는 점을 검토한다.
  - 의미 중심 이름 후보를 비교하되 바닷가재 인간 같은 해석은 이름의 말장난 해석임을 밝히고 외형이나 종에 대한 새 사실을 추가하지 않는다.
- 다음 검토: 제목과 상대 이름을 함께 관리하고, 이름만으로 미확인 괴물 디자인을 단정하지 않는다.

### CAP-05 · P3 · TV 제목·상표의 음역과 광고 문구는 별도 어조 검토가 남는다

- 원문: The Euphoria Emporium Bambino Hour / Mortifo / Mosta-Costa Ultra Detergent (Bringing dirt to justice!)
- 초안: 유포리아 엠포리엄 밤비노 아워 / 모티포 / 모스타 코스타 울트라 세제 / 때에도 정의의 심판을!
- 판단: 프로그램과 제품을 서로 바꾸지 않았고, 시체 역을 실제 사망으로 오독하지 않았다. 때와 정의를 결합한 광고 문구도 세제 광고와 영웅의 응징을 겹치는 농담을 보존하는 후보다. 긴 음역 제목은 원문의 의미와 소리 장난을 전달하기 어렵고, Mortifo 등은 발음 근거가 제공되지 않아 한국어 표기를 확정하기 어렵다. 실제 방송명이나 상표로 바꾸거나 어원 추정을 확정해서는 안 된다. 때에도의 도는 원문에 없는 첨가이나 광고식 강조로 판단할 여지가 있다.
- 근거 단위: `cap_bio_context_002/film_history_value` / `bio-cap-draft-001:film_history_value`
- 비교할 선택지:
  - 현재 음역과 문구를 후보로 유지하고 발음·표기·프로필 어조를 함께 검토한다.
  - 광고 문구는 때를 정의의 심판대에! 등 사법 비유가 직접 드러나는 짧은 후보와 비교한다. 어떤 문구도 이 검토로 채택하지 않는다.
  - 방송 제목이나 상표를 의미 중심으로 바꾸려면 각각의 연결과 농담을 설명하는 새 후보를 별도 검토한다.
- 다음 검토: 정확한 현실 패러디나 발음을 확인한 것처럼 주장하지 않고 후보 상태로 유지한다.

## 전체 프로필에서 보존된 의미

- 13개 단위의 표시명, 나이 35, 소띠, 게자리, 여섯 표제와 대응 값이 누락 없이 존재한다. 캡틴 원톤은 현재 매뉴얼 근거 이름 초안과 일치한다.
- 먹기, 아이 돌보기, TV 보기, 레슬링의 네 취미와 망토를 유지했다. Cape를 지리적 곶으로 오독하지 않았다.
- 지금까지 유일한 장편영화라는 범위를 보존했다. 이후 TV 출연과 광고 경력을 한 편뿐인 전체 활동 경력으로 축소하지 않았다.
- 스페인의 눈 덮인 산은 촬영 장소로 명시되어 있다. 출생지, 국적, 영화 속 배경으로 확정하지 않았다.
- 상대를 이기지 못하면 영원히 가차 없이 꼬집힌다는 영화 속 조건을 유지했다. 원문에 없는 집게 장치나 생물의 외형을 추가하지 않았다.
- TV 특별 손님과 Mortifo의 시체 역을 구분했다. 인기 실화 범죄 프로그램이라는 장르도 남겼다. 시체 역을 배우의 실제 사망으로 바꾸지 않았다.
- TV 광고에서 익숙하고 인기 있는 얼굴이라는 평판을 보존했다. 장편 경력은 작지만 TV와 광고에서는 활발한 인물이라는 대비가 남는다.
- 때와 정의의 심판을 연결해 세제와 영웅의 광고 농담을 유지했다. TV 활동들 사이에 원문에 없는 연도나 선후 관계를 만들지 않았다.

## 원본·보호 정보 검증

- 초안, 원문 추출 JSON, 문맥 JSON, 이름 초안, 작성 입력의 SHA-256이 명시된 기준과 일치했다.
- 문맥의 보호된 원문 자산 사본이 추출 JSON과 정확히 같았다. 모든 원문 행의 바이트·오프셋·CRLF와 전체 INF, 영어 group의 자산 구간도 대조했다.
- 13개 단위의 원문 행 ID 순서와 연결 원시 바이트 SHA-256이 모두 일치했다. 누락·중복 단위는 없었다.
- 모든 target_physical_rows는 null이며 source_reflow_performed는 false다. 번역문에 중괄호 제어, 백슬래시, CR/LF, NUL, 서로게이트가 추가되지 않았다.
- 표시명은 현재 공식 한국어 매뉴얼 근거 이름 초안과 일치한다. 이번 검토가 새로운 이름 승인을 부여하지 않는다.

## 적용하지 않은 것과 남은 경계

- All translations, role names, title adaptations and narrator register remain proposals. Manual-backed display-name evidence is not new human approval.
- No Korean physical row layout exists in these drafts. Source BOM, controls, CRLF, blank rows, row order and style associations are preserved in their original artifacts.
- Consumer evidence records SIMPLE f2, no soft wrap, 79 UTF-16 payload units plus terminator per display row, 512 display rows including blanks and nominal width 425. Those constraints are not Korean glyph/width/runtime proof. No paragraph was evaluated as a single target row or automatically shortened.
- No canonical translation, original INF, JAM, font, ISO, build artifact or earlier review is changed. Only this review JSON and its companion Markdown are created.
- UI·에뮬레이터·게임 실행·입력·포커스·프로세스/창 조작 없이 파일만 읽고 새 검토 문서만 작성했다.

## 상세 근거

전체 단위별 원문·초안·행 ID·해시와 증거 파일 해시는 `work/analysis/bio_cap_review_001.json`에 있다. 원문은 영어가 기준이며, 읽기용 문단 합치기는 실제 행 재배치나 삽입용 문자열이 아니다.
