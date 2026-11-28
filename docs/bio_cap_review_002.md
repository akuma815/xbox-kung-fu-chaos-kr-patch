# 캡틴 원톤 프로필 수정안 독립 검토 002

**001 보존. 본문 한 단위 수정만 확인. 독립 검토이며 승인·빌드 편입이 아니다.**

검토 초안: `workspace/text/translation/bio_cap_draft_002.json`
SHA-256: `d567b0eefc94d578ec0f12262a99777c083ce2c819fc1e6668f5978c26b5d9d5`

## 결과

- CAP-01: 본인 역을 직접 명시하여 배우와 배역의 동일성 문제가 해소되었다.
- CAP-02: 숙적을 경쟁자로 바꾸어 오랜 원한 관계의 추가가 제거되었다.
- CAP-03: 대표 홍보 모델이 광고의 대표 홍보 기능을 보완했다. 최종 표현과 문체 승인은 별도다.
- CAP-04(P2), CAP-05(P3): 상대 이름과 꼬집기 농담의 연결, TV·제품명 음역과 광고 문구의 판단 사항은 남는다.
- 새 의미 퇴행이나 보호 정보 불일치는 발견하지 않았다. 이 결과는 전체 번역의 사람 승인이나 배포 적격 판정이 아니다.

## 수정 범위와 버전 연결

- film_history_value만 본문과 검토 질문이 바뀌었다. 나머지 12개 단위의 본문과 질문은 001과 정확히 같다.
- 13개 모든 wording_id가 002로 변경되었으며 각 supersedes_wording_id는 같은 단위의 001을 정확히 가리킨다. 누락·중복·교차 연결이 없다.
- 모든 원문 단위 ID, 원문 행 ID 순서, source_raw_sha256, 대상 행 미작성 상태는 유지되었다.
- 이전 작성 입력은 previous_authored_input으로 보존되었으며 그 파일 해시도 일치했다. 수정 스크립트의 명시적 캡틴 문단을 실행 없이 읽고 AST로 추출하여 002 문단과 대조했다. 별도 chi 출력은 이번 검토 범위가 아니다.

### CAP-01 · addressed_in_draft_002_not_human_approval

- 원문: he starred as himself
- 001: 그는 자신의 이름을 내건 주인공으로 출연해
- 002: 그는 본인 역으로 주연을 맡았다. 영화 속 원톤은
본인 역은 배우와 배역의 동일성을 직접 드러낸다. 이어지는 영화 속 원톤은이라는 구절도 경쟁자를 이기지 못했을 때의 영원한 꼬집힘이 영화 속 위협임을 명확히 한다. 자전적 실화나 실제 경험이라는 사실은 추가하지 않았다. 기존 P1의 구체적 문제는 이 수정으로 해소된다.

### CAP-02 · addressed_in_draft_002_not_human_approval

- 원문: his rival
- 001: 숙적
- 002: 경쟁자
경쟁자는 오래된 원한이나 오랜 대립 이력을 덧붙이지 않는다. 무찌르지 못하면이라는 주변 문장이 영화 속 대결 상대임을 유지한다. 맞수나 상대와의 문체 비교는 가능하지만 기존의 추가 관계 정보 문제는 해소된다.

### CAP-03 · representative_promotional_function_addressed_final_wording_unapproved

- 원문: being the spokesman for Mosta-Costa Ultra Detergent
- 001: 모스타 코스타 울트라 세제 광고 모델로도 활동한다
- 002: 모스타 코스타 울트라 세제 광고에서 대표 홍보 모델로도 활동한다
대표와 홍보가 제품의 메시지를 대표해 전달하는 기능을 보완한다. 광고 맥락에서 spokesman을 전달하는 후보로서 이전보다 명확하다. 회사 소유자, 법적 대변인 또는 공식 임명직으로 바꾸지 않았다. 원문 기능의 누락 우려는 해소되며, 대표 홍보 모델이라는 표현의 최종 자연스러움과 문체는 여전히 사람의 판단 대상이다.

### CAP-04 · open_unchanged_human_adaptation_choice

랑고스타 옴브레와 꼬집힘의 연결은 음역 상태로 유지된다. 생물의 외형이나 집게를 추가하지 않았다. 이전 검토의 이름 말장난 해석과 의미 전달 방식에 관한 판단 사항은 그대로 남는다.

### CAP-05 · open_unchanged_human_wording_choice

TV 제목, Mortifo, 세제 제품명과 때에도 정의의 심판을!은 변경되지 않았다. 발음, 표기, 슬로건 어조와 원문 의미·소리 장난의 전달 방식은 여전히 미승인이다. 대표 홍보 모델의 자연스러운 문장 연결도 같은 최종 문체 검토 범위에 둔다.

## 전체 문단의 의미 재점검

- only feature role to date: 지금까지 유일한 장편영화라는 한정이 유지되며 전체 매체 출연 횟수로 확대하지 않았다.
- filming location: 스페인의 눈 덮인 산은 여전히 촬영 장소이며 국적·출생지·영화 속 배경으로 변경하지 않았다.
- actor and role: 본인 역으로 주연은 원문의 명시적 동일성을 보존한다. 실제 전기영화나 자전적 사건이라는 정보는 추가하지 않았다.
- rival and conditional threat: 경쟁자를 이기지 못하면 영원토록 가차 없이 꼬집힌다는 영화 속 조건과 희극적 처벌이 남는다. 오래된 원한을 암시하던 숙적은 제거되었다.
- TV credits: Bambino 프로그램의 특별 손님과 Mortifo의 시체 역을 구분한다. 실화 범죄 프로그램의 인기라는 정보가 남고, 배우가 실제 사망했다는 의미는 없다.
- commercial reputation and spokesman: TV 광고에서 익숙하고 인기 있는 얼굴이라는 설명을 유지하며 대표 홍보 기능을 보완했다. 소유권이나 법적 대변 권한을 추가하지 않았다.
- slogan and wordplay: 때와 정의의 심판을 결합한 광고 농담은 유지된다. 이름과 TV·제품명 및 슬로건의 창작적 번역 선택은 여전히 미승인이다.
- chronology: 장편 한 편의 경력과 별도의 TV·광고 활동을 보존한다. TV 활동들 사이에 원문에 없는 연도나 선후 관계를 만들지 않았다.
- other 12 units: 표시명, 35세·소띠·게자리, 네 취미, 망토 및 여섯 표제는 원문과 대조했으며 001의 문자열과 정확히 같다.

## 13개 버전 연결

- display_name: `bio-cap-draft-001:display_name` → `bio-cap-draft-002:display_name`; 본문 동일; 원문 연결 검증 통과.
- age_label: `bio-cap-draft-001:age_label` → `bio-cap-draft-002:age_label`; 본문 동일; 원문 연결 검증 통과.
- age_value: `bio-cap-draft-001:age_value` → `bio-cap-draft-002:age_value`; 본문 동일; 원문 연결 검증 통과.
- born_label: `bio-cap-draft-001:born_label` → `bio-cap-draft-002:born_label`; 본문 동일; 원문 연결 검증 통과.
- born_value: `bio-cap-draft-001:born_value` → `bio-cap-draft-002:born_value`; 본문 동일; 원문 연결 검증 통과.
- sign_label: `bio-cap-draft-001:sign_label` → `bio-cap-draft-002:sign_label`; 본문 동일; 원문 연결 검증 통과.
- sign_value: `bio-cap-draft-001:sign_value` → `bio-cap-draft-002:sign_value`; 본문 동일; 원문 연결 검증 통과.
- hobbies_label: `bio-cap-draft-001:hobbies_label` → `bio-cap-draft-002:hobbies_label`; 본문 동일; 원문 연결 검증 통과.
- hobbies_value: `bio-cap-draft-001:hobbies_value` → `bio-cap-draft-002:hobbies_value`; 본문 동일; 원문 연결 검증 통과.
- possession_label: `bio-cap-draft-001:possession_label` → `bio-cap-draft-002:possession_label`; 본문 동일; 원문 연결 검증 통과.
- possession_value: `bio-cap-draft-001:possession_value` → `bio-cap-draft-002:possession_value`; 본문 동일; 원문 연결 검증 통과.
- film_history_label: `bio-cap-draft-001:film_history_label` → `bio-cap-draft-002:film_history_label`; 본문 동일; 원문 연결 검증 통과.
- film_history_value: `bio-cap-draft-001:film_history_value` → `bio-cap-draft-002:film_history_value`; 본문 변경; 원문 연결 검증 통과.

## 원본과 해시 검증

- 지정된 002 SHA-256과 001·이전 검토·원문 JSON·문맥 JSON·이름 초안·수정 스크립트·이전 작성 입력의 해시가 일치했다.
- 전체 47물리 행의 원시 바이트, 오프셋, CRLF와 원본 INF의 BOM·크기·해시를 확인했다. 영어 group 해시와 정확한 자산 구간도 대조했다.
- 13논리 단위가 연결하는 31개 비어 있지 않은 원문 행과 각 단위의 원시 바이트 해시를 모두 재검증했다. 표제 정의 3행과 빈 표시 행 13행도 보존되었다.
- 모든 target_physical_rows는 null이다. 중괄호 제어, 백슬래시, CR/LF, NUL 또는 서로게이트를 번역문에 추가하지 않았다.
- 새 두 파일을 제외한 기존 보호 파일은 작성 전후 SHA-256을 비교하고, 새 출력은 읽기·JSON 파싱으로 검증한다. 상세 보호 목록과 최종 실행의 출력 해시는 JSON 및 완료 보고로 추적된다.

## 루시 범위

루시001 초안과 검토001의 기존 해시가 그대로다. Stacked 계열의 중의성 손실과 경위 계급 대응의 미확정 지적을 유지한다. 루시를 수정하거나 재승인하지 않았다.

## 남은 경계

- This is an independent review, not human approval of any translation, title, role name, slogan or voice. Specific previous concerns being addressed does not select wording for a product build.
- All target_physical_rows remain null; no controls, CRLF, blank rows, original row order or style association were changed. No reflow was authored.
- The known SIMPLE f2 consumer has no soft wrap, 79 UTF-16 payload units plus NUL per physical display row, at most 512 display rows including blanks and nominal width 425. These are not Korean glyph coverage, visual fit or runtime proof.
- No translation, source asset, canonical file, font, JAM, ISO, build, prior report or revision script is modified. Only this new review JSON and Markdown are written.
- File-only review: no UI, input, focus, window, emulator or process-state manipulation.

전체 원문·001·002 문단, 13개 행 연결, 문자열 및 원시 바이트 해시는 `work/analysis/bio_cap_review_002.json`에 있다.
