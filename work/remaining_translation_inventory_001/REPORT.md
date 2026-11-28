# ISO008 기준 잔여 한글화 목록, ISO009 정적 비교

2026-11-08. 새 문서만 작성했다. UI, 실행 중인 프로세스, HDD, EEPROM을 읽거나 변경하지 않았다. 새 게임 빌드도 만들지 않았다.

## 바로 확인되는 항목

- PASS는 `global_en.group/global_en.txd`의 `fe_pass`, asset 58 / ordinal 46, 256×64 이미지다. 원본·008·009 native STRUCT SHA256은 모두 `8a4606c9e095644a040f203b335c4075b6a97ded7eba6a56c69b8fab74ab02a0`로 동일하다. **009에도 영어 PASS가 남아 있다.** 이벤트 12와 13이 같은 그림을 공유하므로 한 이미지 수정이 두 표시 경로에 영향을 준다.
- BREAK-EVEN은 별도 `hud_breakeven`이다. 008은 원본, 009는 **본전** 이미지다. 009 실행 화면을 검증한 것은 아니다. 사용자 관찰 출처: Sentinel_58a38bf97db881918a6179cb3949f9c9.
- 008에 이미 들어간 그림: 로딩 로고, 잠김(fe_locked), 촬영 신호 5개(LIGHTS/CAMERA/ACTION/CUT/THAT'S A WRAP), 순위 4개, 시간 벌칙 2개.
- 009는 위 내용을 유지하고 영화 등급 5개를 추가했다: COLOSSAL HIT→초대박, SLEEPER HIT→뜻밖의 흥행작, BREAK-EVEN→본전, TURKEY→망작, STRAIGHT-TO-VIDEO→비디오 직행. 문구·그림의 최종 사용자 승인 및 실제 플레이 검증과는 별개다.

## 추가 사용자 관찰: DONKEY 추정

사용자 원문: “짧게 지나갔는데 1 목숨 다 할 때 donkey 같은 글자가 나왔었어” (Sentinel_b3bd73c4fb308191ba024c2bb112fd69). 짧은 관찰에 따른 불확실한 인식이다. `hud_donkey` 원본 이미지는 실제 존재하며 008/009 모두 원본 바이트를 유지하지만, 이 관찰만으로 화면의 정확한 에셋이나 목숨 1개 조건/목숨 소진 발동을 확정하지 않는다. 표시 조건은 별도 정적 조사 대상이다.

## 실제로 남은 주요 이미지

영문 global HUD의 단어/숫자 그림 66개 중 008은 12개, 009는 17개가 수정됐다. 따라서 원본을 유지한 그림은 각각 54개와 49개다. 이 숫자에는 PTS./KO 등의 약어도 포함되므로 모두 긴 번역 문장은 아니다. 폰트 4개, 별 이미지 2개, 컨트롤러 글리프 1개는 이 66개와 분리했다.

- 통과·실패·결과: PASS, FAIL, 별 부족, 목숨 소진, 보스 처치 요구/실패/완료, 문 파괴 요구, BOSS WINS, SUDDEN DEATH, THE END.
- 전투 동작·평가: ATTACK, HEAVY, FAST, THROW, TRIP, COUNTER, SPIN ATTACK, RUNNING, JUMP KICK, KICK, TAUNT, TOO SLOW, YOU COOL, SO BORING, DONKEY, DOUBLE/TRIPLE, PTS.
- 콤보·목숨: COMBO, LAST COMBO, WRONG BUTTON, LIVES, LAST LIFE, LIFE UP, 추가 목숨 1~5, 추가 목숨 없음, 목숨 1/2 감소, BONUS.
- KO/KILL: KO, KILL, SUPER KILL, GOOD KILL, AMAZING KILL. 서로 다른 이벤트이므로 같은 뜻으로 일괄 변경하면 안 된다.
- 캐릭터 이름 그림 9개와 사인 그림 9개. 텍스트로 된 소개문/크레딧이 삽입된 것과는 별개다. 사인은 보호할 원화인지 판단해야 한다.
- 배경·소품: EXIT, 영화 광고판/포스터 문구, FRAGILE/HANDLE WITH CARE, CREW, SUN CREAM/FACTOR 15, GIGANTIC 선체 이름, RIP, 별도의 섬 THE END(isl_theend), LOCKED FOR E3! 2종, 신문·옷·무기·카메라·슬레이트의 작은 글자 등. 읽지 못한 미세 문구, 한자/상징, 진단용처럼 보이는 BUMP/Black/White도 자동 제외하지 않았다.
- 디스크 오류: loader_en.txd의 load_error와 별도 loadfail/load_error_en.png는 둘 다 미완료다. 로딩 로고 한글화와 오류 그림 한글화는 다르다.

각 항목의 정확한 파일·멤버·텍스처 번호·원본 해시·008/009 실물 해시는 JSON에 있다. 초안이 있다는 사실과 실제 게임 이미지 교체 여부를 구분했다.

## 문자열 1,115개: 1,010개 삽입, 105개 원문 유지

**105개를 전부 화면에 보이는 미번역 문장이라고 세면 안 된다.**

- 22개: 한글 초안은 있지만 실제 소비 경로/폰트 연결이 미확인이다. 잠금 안내 일부, 전체 팀명, 플레이/온라인/은퇴 메뉴 일부, 훈련 일반 안내, Actions/Get Ready/Stars Mean Lives 제목 등이 포함된다. 미사용이라고 확정한 것이 아니다.
- 14개: 저장한 촬영본의 영문 스테이지 별칭. 저장 이름을 다시 인식하는 호환성 때문에 유지했다. 게임 진행 자동저장/불러오기 메뉴와 혼동하지 않는다.
- 1개: `IDS_FC_SAVE_NAME`의 `Final Cut ` 접두사. 뒤 공백도 의미가 있으며, 위 14개 별칭과 별도 경로가 미확인이다.
- 1개: `TBD Combat Ninja Team`. 원작부터 미완성인 자리표시자로, 완성된 규칙을 임의로 만들어 번역하지 않는다.
- 33개: 빈 원문.
- 10개: 버튼 아이콘 제어문자.
- 10개: 숫자·구분자·기호.
- 10개: P1~P4/CPU 식별자와 크기 제어문자.
- 4개: 컨트롤러 설정 A/B/C/D.

전체 105개 ID, 원문, 위치, 보류 이유, 22개의 초안과 개별 경로 제한은 `text_held_105.json`에 있다. `text_selected_1010.json`은 실제 삽입 선택 집합이다. 예전 작업목록의 selected:false를 미삽입 근거로 사용하지 않았다.

## 영상·대사·엔딩은 별도 미완료 범위

- 영상 속 문구와 대사 자막은 문자열/텍스처 번역만으로 해결되지 않는다. 디스크 WMV 15개, 오디오 streams 70개/메타데이터 항목 3,775개는 자막 완성 개수가 아니다. 전체 대사 전사·자막 연결·시간 검증은 미완료다.
- 타이틀 영상 한글화는 미완료다. 로딩 로고 변경이나 타이틀 콘셉트 파일을 타이틀 영상 완성으로 계산하지 않는다.
- 엔딩의 대사·영상, HUD `hud_the_end`, 섬 배경 `isl_theend`는 별개다. HUD THE END의 정적 소비 경로는 실패 상태에도 연결되므로 전체 게임 클리어 의미로 단정하지 않는다.
- `warning_en.wmv`는 실제로 일본어 경고가 담긴 영상이며 일본어 프런트엔드 경로/폴백은 미확인이다. 파일명만 보고 영어 영상이라고 세지 않는다.
- 사용자가 영상/엔딩 외 영역에 만족했다고 한 것은 영상/엔딩 범위를 포기했다는 승인이 아니다.
- AI/테스트 FES 직접 문구 11개, CDX 실행기/동봉 데모, XBE 내 미확인 문구도 따로 남아 있다. 접근 불가/개발용처럼 보인다는 이유로 완료나 제외로 처리하지 않는다.

## 증거와 한계

- 008/009 최종 ISO에서 global_en.group을 직접 읽어 빌드에 기록된 해시와 일치시켰다. 실제 strings.inf와 TXD 바이트가 해당 그룹에 존재함을 확인했다.
- 전체 TXD native 1,737개의 실제 008/009 바이트를 원본 STRUCT 해시와 비교했다. global_en의 수정과 loader_en/load_back 외의 모든 native는 원본과 동일했다. global_en의 바뀐 폰트 크기는 구조 헤더 길이로 처리했다.
- 픽셀 전사/판독은 기존 원본 검토를 인용한다. 1,599개 직접 판독 + 138개 정확한 mip0 동등 이미지 연결이며, 이번에 새로 1,737개를 눈으로 판독한 것이 아니다. 낮은 mip·작은 글자·실제 화면 가독성 완성 주장이 아니다.
- 이번 작업은 전체 ISO 해시 재계산이나 실행 검증이 아니다. 이미 알려진 ISO008/009 SHA256과 직접 읽은 해당 구간 해시를 구분해 기록했다.
- 원본 유지 이미지는 반드시 번역해야 하는 일반 문장, 보호할 로고/기호, 미세 문구, 소비 경로 미확인 등으로 나뉜다. '원본과 동일'은 범위 제외나 미사용 증명이 아니다.

## 산출물

- baseline_proof.json: 실제 ISO/그룹/문자열/TXD 증거.
- text_held_105.json, text_selected_1010.json: 정확한 문자열 집합.
- global_en_graphics_comparison_73.json: PASS와 BREAK-EVEN을 포함한 영문 global 전체 비교.
- graphics_physical_inventory_1737.json: 모든 물리 TXD native와 판독/동등성/실물 비교.
- remaining_graphics_candidates.json: 원본 유지 텍스트·기호·미확인 그림 후보.
- graphics_wording_reference_67.json: 기존 초안 근거, 빌드 선택과 분리.
- media_and_other_populations.json: 영상/오디오/직접 FES/부가 내용의 원본 식별자.
- audit.py → verify_other_textures.py → classify.py: 정적 목록 재현 순서. 출력은 이 새 디렉터리만 사용한다.
