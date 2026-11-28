# 한 글리프 개발 PoC 001 · 2026-11-07

## 현재 상태와 주장 범위

**한 글리프 ISO 생성·정적 검증 완료. 부팅·메인 메뉴는 관찰했으나 한글 표시 검증은 보류 중입니다.**

이 PoC는 영어 경로의 시작 안내 문구에 U+AC00 ‘가’ 한 글자를 표시할 수 있는지 확인하기 위한 개발 실험입니다. 정식 번역·배포 빌드가 아니며 전체 한글 지원이나 게임 전체 실행 호환성을 주장하지 않습니다. 한글 타이틀 로고 시안은 이번 ISO에 삽입하지 않았습니다.

빌드 보고서의 `STATIC_PASS_RUNTIME_NOT_RUN`은 빌드 단계에서 에뮬레이터를 실행하지 않았다는 기록입니다. 이후 담당 작업자가 진행하는 런타임 검증과 구분하며, 해당 보고서를 실행 PASS로 변경하지 않습니다.

## 고정 입력과 산출물

- 입력 profile: `kung-fu-chaos-local-survey-001`.
- 원본 SHA-256: `3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2`.
- ISO: `build/poc_hangul_001/KungFuChaos_HangulGlyph_PoC_001.iso`.
- 출력 SHA-256: `193f7f926634850d9e846fde109d1dffbda670af15caf44bef114b5f4dc290cd`.
- 출력 크기: 3,478,323,200 bytes. 원본과 동일합니다.
- Expected Write: 16개, 실제 변경: 1,027 bytes.
- 검증 보고서: `build/poc_hangul_001/verification.json`.
- 변경 계획: `build/poc_hangul_001/expected_writes.json`.
- atlas 및 glyph 미리보기: 같은 폴더의 `font_system_poc_preview.png`, `glyph_ga_poc_preview.png`. 게임 캡처가 아닙니다.
- 빌더: `workspace/scripts/build_hangul_poc.py`.
- 입력 명세: `workspace/config/poc_hangul_001.json`.

## 변경 내용

1. `global_en.group/fe_font_system.abc`: 원본 225개 레코드 뒤에 U+AC00 레코드 하나를 추가했습니다. 5,428→5,452 bytes이며 다음 멤버까지의 6,144-byte allocation을 넘지 않습니다. last-code·count·JAM member size를 갱신했습니다. index0 fallback을 포함한 기존 레코드는 그대로입니다.
2. `global_en.group/global_en.txd`: 512×256 BC3 system atlas의 좌표 (0,224), 크기20×28 슬롯만 교체했습니다. 원본 glyph UV 사각형은 이 슬롯과 겹치지 않습니다. 슬롯 밖 모든 RGBA 채널은 디코딩 후에도 동일합니다.
3. `global_en.group/strings.inf`: IDS_ATTRACT_BUTTON 값을 `가 / START / ABC123456`으로 변경했습니다. 원문과 같은 21 UTF-16 code units를 사용합니다.
4. `front_end_en.group`의 `attracttitlemovie.fes`, `attracttitledemo.fes`: 시작 안내 STATIC에 `textstyle="STYLE_SYSTEM"`을 지정하고 각 멤버 길이를 갱신했습니다. 원본 영상 경로는 유지합니다.

원본 ISO, 추출 기준선, 기존 225개 glyph 레코드, 기존 atlas 슬롯 밖 픽셀, 영상·오디오 데이터, 정식 번역 원장은 변경하지 않았습니다. 기존 글리프 데이터를 보존했다는 뜻이며 시작 안내의 문구와 글꼴 스타일까지 원래 모습과 동일하다는 뜻은 아닙니다.

## 메트릭과 폰트 근거

레코드 +16/+18/+20은 각각 signed left bearing, sprite 폭, 그린 뒤 advance입니다. 이번 값은 [0,18,18]입니다. UV endpoint 차이19×27과 기존 sprite 폭18·고정 높이26 규칙을 따릅니다. 원본 코드32..255와 새 코드44032는 index1부터 정렬되어 있고 unsigned16 비교 이진 탐색으로 조회됩니다.

공용 `Galmuri11.ttf`의 U+AC00을 size16, draw position(2,5)로 래스터화했습니다. 압축 전 잉크 bbox는 [2,6,17,21]입니다. 로컬 폰트 버전은2.403이며 SHA-256은 `2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f`입니다. 폰트 cmap에서 U+AC00 존재와 name table의 OFL1.1 표기를 독립 확인했습니다.

공식 라이선스: [Galmuri OFL 1.1](https://github.com/quiple/galmuri/blob/main/ofl.md). Copyright © 2019–2025 Lee Minseo. 향후 재배포 조건 검토 시 저작권 고지와 라이선스 전문을 보존해야 합니다.

## 정적 검증 결과

- 원본 ISO·폰트 identity, 컨테이너 baseline과 ISO 추출 대응 확인.
- Expected Write 경계·비중첩·변경 전 바이트 확인.
- 원본225 ABC 레코드 byte-identical, 기존224 코드 조회 회귀 통과.
- 새 코드 정렬·유일성·조회와 미등록 코드 fallback 7건 통과.
- 신규 BC3 블록만 교체, 슬롯 밖 RGBA pixel identical, 압축 후 신규 glyph alpha 존재 확인.
- 시험문구의 모든 문자가 기존 또는 신규 glyph 코드에 매핑됨을 확인.
- ISO 전 구간 expected diff, 길이, 출력 전체 SHA readback 통과.

실행 환경: Python3.12.10, Pillow12.3.0, FreeType2.14.3. 재현 명령과 기존 출력 덮어쓰기 금지는 [build.md](build.md)를 참조합니다.

## 런타임에서 남은 확인

- 실행한 ISO가 위 SHA의 정확한 산출물인지 연결해 기록.
- 타이틀 도달, 실제 ‘가’ 표시, fallback 사각형이나 잘못된 glyph가 아닌지 확인.
- ASCII와 한글의 간격·baseline·색상·가독성·잘림 확인.
- START 조작 후 정상 메뉴 진입과 관련 화면 회귀 확인.
- 타이틀 영상·오디오의 정상 재생 확인. 데이터 동일성과 실제 재생 관찰을 구분.
- 두 FES 경로의 관찰 여부를 각각 기록. 한 화면 성공을 다른 경로 성공으로 확대하지 않음.

정적 PNG 미리보기·조회 시뮬레이션은 이 검증을 대신하지 않습니다. 현재 문서에는 런타임 PASS·전체 플레이 PASS·배포 적합 판정이 없습니다.


## 백그라운드 진행 조건 업데이트

사용자 요청에 따라 포그라운드 UI 조작을 중지했습니다. [백그라운드 실행 조사](background_runtime_2026-11-07.md)를 확인하세요. 런타임 관찰 기록은 `qa/logs/poc_hangul_001_runtime_2026-11-07.json`에 있으며 기존 캡처 5개의 SHA를 연결했습니다. 한글 글리프 표시 성공으로 판정하지 않습니다.
