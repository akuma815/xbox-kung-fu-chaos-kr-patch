# Front-end 영어 장문 원문 조사 001

## 결론

**크레딧 1개와 캐릭터 소개 9개, 총 10개 파일의 원문 보호 추출·바이트 왕복을 완료했습니다. 소비자 제어 의미와 논리 번역 단위는 미확정입니다.**
주 global_en/strings.inf의 1,115개 ID와는 별도 경로입니다. 이 결과를 807개 추가 번역 문장으로 합산하면 안 됩니다. 이번 작업은 창·화면·입력·에뮬레이터 조작 없이 파일 처리만 수행했습니다.

## 고정 범위와 독립 근거

- source profile: kung-fu-chaos-local-survey-001.
- 입력 ISO 식별 SHA-256: 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2.
- 조사 컨테이너: front_end_en.group, SHA-256 7f96ff60d2eec7fcc91e7670f89aebba61e648b819a2ec89577b9c52d8cc9e64.
- container bytes를 기존 extraction manifest와 JAM report의 해시로 검증하고, 각 추출 파일을 container의 해당 범위와 직접 비교했습니다. 이번 추출 단계는 ISO 전체를 새로 해시하지 않습니다.
- 10개 파일 모두 FES의 명시적 textfile 속성에 연결됩니다. 참조 FES의 원문 해시·속성 byte offset·raw bytes를 보호 원문 JSON에 기록했습니다. 따라서 파일명이나 문자열처럼 보이는 내용만으로 채택한 후보가 아닙니다.
- credits.inf는 specialcredits.fes의 SCROLLY가 참조합니다. 해당 FES의 scrollpos=-380, timeout=185.0은 정적 값이며 변경하지 않았습니다. 이것만으로 실제 재생 속도·줄 배치·완주 시간을 확정하지 않습니다.
- specialcasttextang/cap/chi/cho/lam/luc/nin/spa/xui.inf 각각은 전용 specialcasttext*.fes에서 참조됩니다. FES와 INF의 이름이 완전히 같지 않은 경우가 있으므로 basename 추정 대신 실제 속성을 사용했습니다.
- 이 범위 밖 컨테이너·직접 문자열·다른 화면은 미조사이며 번역 제외로 처리하지 않았습니다.

## 분모

물리 파일 10개, 파일 참조10개, 총33,204 bytes. BOM을 제외한 모든 원문·CRLF·빈 줄·공백·제어 후보를 보존했습니다. 물리행807개 중 텍스트가 있는 행565개이며, 텍스트 후보 부분의 UTF-16 code units는12,324개입니다. 중괄호 제어 후보는432회입니다.
파일 보존 분모: resolved10 / excluded0 / 물리 추출 unresolved0. 소비자 의미 분모: unresolved10. 논리 번역 단위 수는 null입니다. 따라서 원문 보존 완료와 완전한 소비자/번역 추출 완료를 구분합니다.

| 파일 | bytes | 물리행 | 내용행 | 텍스트 후보 UTF-16 units | 제어 후보 |
|---|---:|---:|---:|---:|---:|
| credits.inf | 15406 | 373 | 278 | 5588 | 286 |
| specialcasttextang.inf | 1988 | 48 | 32 | 755 | 16 |
| specialcasttextcap.inf | 1900 | 47 | 31 | 713 | 16 |
| specialcasttextchi.inf | 2466 | 56 | 38 | 970 | 18 |
| specialcasttextcho.inf | 1752 | 44 | 28 | 645 | 16 |
| specialcasttextlam.inf | 1930 | 47 | 31 | 728 | 16 |
| specialcasttextluc.inf | 1916 | 47 | 31 | 721 | 16 |
| specialcasttextnin.inf | 1896 | 47 | 31 | 711 | 16 |
| specialcasttextspa.inf | 1948 | 49 | 33 | 733 | 16 |
| specialcasttextxui.inf | 2002 | 49 | 32 | 760 | 16 |

내용행은 제어 후보를 제외하고 non-whitespace 텍스트가 존재하는 물리행입니다. 텍스트 후보 code-unit 수에는 남아 있는 공백도 포함합니다. 줄 단위 중복 문구는 삭제하거나 하나로 합치지 않았습니다. 공유되는 번역 단위의 수는 아직 정하지 않았습니다.

## 보존 모델과 제어 후보

- stable ID는 front_end_en/파일명@원본 byte offset이며 baseline ID와 source SHA에 적용 범위를 묶었습니다. 번역문이나 화면 표시 순서를 ID로 사용하지 않습니다.
- 각 물리행의 order·offset·size·raw_hex·source_text·line_ending을 기록하고, 내부를 text_candidate / brace_control_candidate / line_delimiter로 분해했습니다. 모든 segment도 원시 바이트와 위치를 보존합니다.
- BOM ff fe를 별도 보존합니다. CRLF는 파일에서 확인된 물리 경계일 뿐 게임의 논리 문장·페이지 경계를 뜻하지 않습니다. lone CR/LF, 누락 BOM, 홀수 byte 길이는 거절합니다.
- {hc ... Tn}, {hl ... Tn}, {tn}의 대소문자와 수치·공백은 원문 그대로입니다. 정렬·font·scale·color·style 선택으로 보이는 부분은 가설이며 XBE의 인자 소비 및 상태 효과를 아직 확정하지 않았습니다.
- 소비자가 정한 제어 인자 폭·경계가 미확정이므로 token_policy를 임의로 preserve/movable-layout로 지정하지 않았습니다. 원문 전체는 보호하며 모든 항목 translation_eligible=false / distribution_eligible=false입니다.
- credits.inf 마지막의 텍스트 없는 {t1} 행, 본문 없는 행, 스타일 선언과 마지막 개행도 삭제하지 않았습니다.
- 본문 줄바꿈이 하드 래핑인지 layout 제어인지, 스타일 상태가 줄을 넘어 유지되는지는 런타임/소비자 조사 대상입니다. 문단 단위로 합치거나 재래핑하지 않았습니다.

## 크레딧·저작권 처리

크레딧에는 역할명, 인명·회사명, 저작권 고지와 음악 관련 표기가 함께 있습니다. 번역/원문 유지/제외는 추출과 별도의 제품 판단이며 이번 작업에서 결정하지 않았습니다. JSON의 scope_decision은 needs_human_review 후보이고 excluded=false입니다. 캐릭터 소개도 번역 후보일 뿐 번역문은 작성하지 않았습니다. ko_strings.json과 global_en 원문은 수정하지 않았습니다.

## 검증

- 10개 파일 모두 BOM+행+segment에서 재구성한 bytes가 원본과 동일합니다.
- JSON serialize→parse 후에도 모든 원본 bytes와 해시가 동일합니다.
- 파일간 ID 중복 없음, 물리 범위 연속성, 원문과 raw 일치, segment 위치·길이·코드의 일치를 검사합니다.
- 11개 unittest PASS: 실제10파일 왕복, 빈행·내용 없는 제어행·EOF, BOM-only, surrogate 보존, 잘못된 BOM·홀수길이·lone LF 거절, text/order/offset/segment 변조 거절.
- 원본 바이트 보존은 누락된 다른 텍스트가 없다는 증거가 아닙니다. False-positive 위험은 실제 FES textfile 참조로 줄였지만 실제 도달과 소비 효과는 미검증입니다. False-negative 검사는 이9개 specialcasttext*.inf의 파일 분모와 credits.inf에 한정되며 다른 파일 종류를 포괄하지 않습니다.

## 산출물과 재현

- workspace/scripts/extract_frontend_longtext.py
- workspace/text/source/frontend_en_longtext_001.json
- work/analysis/frontend_longtext_extraction_001.json
- tests/test_frontend_longtext.py
- docs/frontend_longtext_survey_001.md

```powershell
python -B tests/test_frontend_longtext.py
python -B workspace/scripts/extract_frontend_longtext.py
```

추출기는 두 JSON 출력이 하나라도 이미 존재하면 쓰기 전에 거절합니다. 원본·기존 산출물을 덮어쓰지 않습니다. 테스트는 읽기 전용으로 재실행 가능하고 -B로 pycache를 생성하지 않습니다.
보호 원문 JSON SHA-256: d69e1fe98619208069358ccc2ac28f4526df8332c21780d7bade09e70d77478f.

다음 독립 단계는 FES textfile 로더와 중괄호 제어 dispatch의 정적 분석입니다. 각 제어의 인자 폭·적용 범위·줄바꿈 효과가 확정되기 전에는 번역이나 재삽입 적격으로 승격하지 않습니다.
