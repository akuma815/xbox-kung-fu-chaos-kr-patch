# 매뉴얼 반영 이름 초안 002 독립 검토

## 결과

이름 18개가 기존 매뉴얼 후보와 정확히 일치합니다. 원문 ID·UTF-16LE 바이트·구조·참조를 실제 추출 파일과 대조했고, 기계적으로 확인 가능한 불일치는 발견하지 못했습니다. 개발 초안에 대한 독립 검토이며 최종 용어 승인이나 ISO 선택은 아닙니다.

- 초안: `workspace/text/translation/character_names_draft_002.json`
- 초안 SHA-256: `086a0d2027358fb0ff2b1b69e1fdb5f47db2e73059d01a4375574352f0489764`
- 맥락: `workspace/text/reports/character_names_002/context.json`
- 맥락 SHA-256: `74f771d43ed7dd4194555bd92f69eba46b73fdeca0f5a854f704da22f42b07b5`
- 검사: 3034개 통과. 코드·테스트 수정이나 제품 테스트 실행은 하지 않았습니다.

## 18개 이름과 실제 표시 참조

전체 이름은 소개 화면 FES의 title, 짧은 이름은 선택 화면 FES의 cursortext로 연결됩니다. 아래 참조는 정적 필드 증거이며 실행·렌더링 성공을 뜻하지 않습니다.

| ID | 원문 | 새 초안 | 근거 구분 | 표시 참조 수 |
|---|---|---|---|---:|
| global_en:PLAYER_LAM | Master Sho-Yu | 마스터 쇼-유 | 전체 이름 인쇄 | 1 |
| global_en:IDS_PLAYER_LAM_SHORT | Sho-Yu | 쇼-유 | 전체 이름에서 추론 | 20 |
| global_en:PLAYER_NINJA | Ninja Fu Hiya | 닌자 푸 히야 | 전체 이름 인쇄 | 1 |
| global_en:IDS_PLAYER_NINJA_SHORT | Ninja | 닌자 | 전체 이름에서 추론 | 20 |
| global_en:PLAYER_CHOP | Chop & Styx | 촙 & 스틱스 | 전체 이름 인쇄 | 1 |
| global_en:IDS_PLAYER_CHOP_SHORT | Chop | 촙 | 별도 인쇄 호칭 | 20 |
| global_en:PLAYER_SPANKY | Candi Roll | 캔디 롤 | 전체 이름 인쇄 | 1 |
| global_en:IDS_PLAYER_SPANKY_SHORT | Candi | 캔디 | 별도 인쇄 호칭 | 20 |
| global_en:PLAYER_LUCY | Lucy Cannon | 루시 캐논 | 전체 이름 인쇄 | 1 |
| global_en:IDS_PLAYER_LUCY_SHORT | Lucy | 루시 | 별도 인쇄 호칭 | 20 |
| global_en:PLAYER_CHIKI | Monkey | 손오공 | 전체 이름 인쇄 | 1 |
| global_en:IDS_PLAYER_CHIKI_SHORT | Monkey | 손오공 | 동일한 전체·짧은 원문과 인쇄 이름 | 20 |
| global_en:PLAYER_CAPTAIN | Captain Won Ton | 캡틴 원톤 | 전체 이름 인쇄 | 1 |
| global_en:IDS_PLAYER_CAPTAIN_SHORT | Captain | 캡틴 | 별도 인쇄 호칭 | 20 |
| global_en:PLAYER_XUITAN | Xui Tan Sour | 쉬탄 사우어 | 전체 이름 인쇄 | 1 |
| global_en:IDS_PLAYER_XUITAN_SHORT | Xui | 쉬 | 쉬탄에서 쉬를 분리한 추론 | 20 |
| global_en:PLAYER_ANG_WU | Shao Ting | 샤오 팅 | 전체 이름 인쇄 | 1 |
| global_en:IDS_PLAYER_ANG_WU_SHORT | Ting | 팅 | 전체 이름에서 추론 | 20 |

독립적으로 front_end_en의 FES 99개를 다시 검색했습니다. 해당 이름 참조는 총 369개로 맥락 자료와 완전히 일치합니다. 표시 필드 189개와 gamevalue 열거값·상태 선택자 180개를 구분했으며, 19개 파일의 실제 태그 바이트·오프셋·줄·키·해시를 대조했습니다. gamevalue 자체를 이름 표시 증거로 삼지 않았습니다.

## 매뉴얼 근거와 한계

[한국어 Xbox 매뉴얼 보관본](https://archive.org/details/Kung_Fu_Chaos_2003_Microsoft_KR)의 기존 PDF·렌더링 해시를 확인하고, 인쇄 1쪽 및 4–11쪽을 다시 보았습니다. 마스터 쇼-유의 하이픈, 촙 & 스틱스의 받침·기호·공백, 루시 캐논의 논, 붙여 쓴 쉬탄, Monkey와 손오공의 명시적 대응이 유지되었습니다. 샤오 팅은 포스터의 감독 표기로 확인됩니다.

- 쇼-유·닌자·팅은 전체 이름의 일부를 대응시킨 후보입니다. 독립적인 짧은 UI 표기의 인쇄 증거는 아닙니다.
- 쉬는 쉬탄을 분리한 편집상 후보입니다. 쉬가 단독 공식 이름으로 인쇄되었다고 주장하지 않습니다.
- 촙은 9쪽 별도 표기, 캔디·루시·캡틴은 각각 10·7·11쪽 인용문에 근거합니다. 손오공은 6쪽 이름과 두 영어 필드가 모두 Monkey라는 점에 근거합니다.
- 위 다섯 표기도 게임 내 한국어 짧은 UI 필드를 검증한 것은 아닙니다. 목차 1쪽은 전체 이름 근거이며 독립 단축형 근거로 세지 않습니다.
- 한국어 Microsoft 매뉴얼의 제3자 보관본입니다. 이 ISO와의 바이트 단위 리비전 일치나 발음·레이아웃·실행을 입증하지는 않습니다.

## 이전 초안과 대체 관계

기존 14개 ID는 이전 문구 ID와 새 문구 ID 사이의 명시적 대체 관계를 가집니다. 이 가운데 실제 철자 변경은 8개이고, 6개는 같은 표기를 새 근거에 연결한 것입니다. 캡틴 원톤·캡틴·쉬탄 사우어·쉬의 4개 ID는 이전에 보류된 항목입니다. 기존 이름을 전역 문자열 치환하거나 원문 식별자로 대체하지 않았습니다.

새 진행표를 만들 때 기존 14개를 명시적으로 교체하고 신규 ID 4개만 추가해야 합니다. 이름 작업만의 순증은 4개이며, 18개를 모두 신규 번역으로 더하면 중복입니다. 기존 240개 진행표는 그대로 보존했습니다.

## 보존과 승인 경계

이전 체크포인트의 번역 폴더 파일과 진행표 15개를 다시 해시 대조해 모두 일치를 확인했습니다.
- 기존 이름 초안: `cb5ce7509544b37a43326ddfd3dec32659bc79750dfe267aaab69d9a00315c61`
- 원장: `d6086bbbfb8faa237c444ddcff95614c8f287e06523537d1f231b1f1e7045c24`
- 기존 진행표 006: `e8815a76393f19f5ab6fd92db566b792487551dc8638f1a9a78df3aef4d117d7`

원본 ISO와 ISO003은 바로 앞 체크포인트의 전체 해시 전후 대조 증거를 참조합니다. 이번 검토에서 대용량 ISO 해시를 다시 계산하지 않았습니다.
- 원본 ISO: `3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2`
- ISO003: `e25feef6fb937cdfb460866197cf0ae94079c4f313190060edd7f38889fe9bcf`
- 보존 증거: `qa/logs/draft_checkpoint_006.json`

기존 초안·맥락·원장·원문·게임 자산·빌드 선택을 수정하지 않았습니다. 화면·창·입력·에뮬레이터를 사용하지 않았고, 이 JSON과 문서만 새로 만들었습니다. 병행하는 새 소개문 작업은 이번 보존 검토의 범위 밖입니다.

사람의 이름 선택, 특히 네 추론 단축형에 대한 판단은 아직 필요합니다. 글리프 공급·배치·표시 승인·실제 실행도 별도 미확인 상태입니다. 초안의 pending 표시는 그대로 두고 이 검토 보고서를 정확한 해시에 연결했으므로, 초안이나 맥락이 바뀌면 해당 부분을 다시 검토해야 합니다.

이전 이름 검토의 “공식 한국어 표기 미확인” 설명은 매뉴얼 발견 이전의 기록입니다. 새 근거가 생긴 뒤에도 그 설명을 현재 판단으로 되살리지 않습니다.

## 상세 자료

- 기계 판독 결과 및 18개 ID별 원문 바이트·근거·참조: `work/analysis/character_names_review_002.json`
- 기존 후보 검토: `work/analysis/character_manual_candidates_001_review.json`
- 매뉴얼 조사: `work/analysis/deferred_character_names_001.json`
