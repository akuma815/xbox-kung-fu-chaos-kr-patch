# 초기 조사 현황 · 2026-11-07

## 현재 결론

원본 파일시스템, JAM1 자산 경계, 주 영어 문자열, 폰트 원본과 한 가지 글리프 조회 소비자를 정적으로 확인했습니다. **한글 표시와 수정본 실행은 아직 검증하지 않았습니다.**

원본 기준은 `workspace/config/source_profile.json`입니다. 원본 ISO의 SHA-256은 조사 전후 유지합니다. main XBE 인증서는 Kung Fu Chaos, Title ID 4D530031, version 5, region mask 3입니다. 인증서의 version 5를 별도 상용 리비전명으로 해석하지 않습니다.

## 확인한 구조

- XDVDFS volume descriptor: 0x10000. sector 크기 2048, root sector 264, root 크기 10308바이트. ISO9660 primary descriptor도 0x8000에 존재합니다.
- 연결된 디렉터리 트리 기준 파일 400개, 디렉터리 23개. root 파일 258개, cdx 63개, cdxmedia 5개, effects 31개, loadfail 3개, music 25개, video 15개입니다.
- cdx에는 MechAssault/NFL Fever 데모가 있으므로 400개를 쿵푸 카오스 번역 분모로 취급하지 않습니다.
- 선택 조사한 JAM1 12개에서 멤버 802개를 추출했습니다. 전 멤버 경계·비중첩을 검사하고 헤더·패딩을 보존한 무변경 재조립이 원본과 전 바이트 일치했습니다. 변경된 크기의 재패킹은 아직 검증하지 않았습니다.
- `.fes`는 ASCII 레이아웃과 IDS 참조, 일부 `.inf`는 UTF-16LE BOM 구조 텍스트입니다.
- global_en의 strings.inf에는 고유 키 1,115개가 있습니다. en/fr/de 각 1,115개이며 영어 원문 전체의 무변경 lexical 왕복이 통과했습니다. 이 수치는 주 문자열 표 한 개의 정확한 분모일 뿐 전체 대사·영상·이미지 번역 분모가 아닙니다.
- 시스템·단순·장식·숫자 폰트는 ABC 매핑과 TXD 텍스처로 분리되어 있습니다. 원본 4종 PNG를 복원했습니다.

## 한글 가능성에 관련된 소비자 증거

현재 XBE의 확인한 경로는 문자를 16-bit로 읽고 정렬된 ABC 레코드를 이진 탐색합니다. record+0x16이 문자 코드, stride 24이며 레코드 0은 미발견 fallback입니다. 따라서 ‘Latin 32..255를 직접 인덱싱한다’는 가설은 기각했습니다.

이 증거는 한글 코드 매핑을 시험할 근거입니다. 실제 한글 표시, 메트릭·줄바꿈·제어문자, 전체 폰트/렌더러, 확장 atlas의 자원 예산을 증명하지는 않습니다.

## 타이틀

`attracttitlemovie.fes`와 `attracttitledemo.fes`는 VIDEO `video\kfc_logo`와 별도 STATIC `IDS_ATTRACT_BUTTON`을 선언합니다. 영어 VIDEO 파일은 ASF/WMV2 640×480, 약 29.97fps, WMAv2 stereo입니다. 저장된 container duration은 12.97초입니다.

원본 프레임에서 은색 Kung Fu, 노랑→빨강 CHAOS와 불타는 전환을 확인했습니다. 이는 파일에서 디코딩한 프레임이며 실제 게임 캡처가 아닙니다. 타이틀 시안과 적용 조건은 `title_plan.md`에 있습니다.

## 현재 런타임 근거

기존 xemu 0.8.136을 별도 config·EEPROM과 HDD snapshot으로 실행했습니다. 사용자는 ‘지금 동영상 재생 중’이라고 관찰했습니다. 창 접근은 승인됐지만 자동 화면 캡처는 timeout이므로, 특정 타이틀/메뉴 화면 도달 및 한글 출력 PASS로 승격하지 않습니다.

## 남은 조건과 다음 증거

| ID | 미해결 조건 | 다음 확인 |
| --- | --- | --- |
| RUNTIME-001 | 정확한 원본 타이틀/메뉴 화면 증거 | xemu 내장 screenshot 또는 사용자 관찰로 해당 화면을 식별 |
| FONT-001 | 한글 매핑과 실제 표시 | 최소 글리프·한 문구를 고정 범위로 바꾼 PoC와 실제 화면 확인 |
| BUILD-001 | 수정본·배포 경로 | Expected Write를 적용한 단일 빌드와 원본 대비 전 차이 검사 |
| TITLE-001 | 한글 로고 시안과 애니메이션 보존 | 시안 검토 후 WMV2 재인코딩·실소비·전환·오디오 동기 검증 |
| TEXT-001 | 전체 번역 분모·토큰 의미 | 문자열 소비 경로와 나머지 .inf·영상·픽셀 문구를 연결 |

기술 판정은 **조건부 진행 가능**입니다. 가장 먼저 뒤집힐 수 있는 조건은 실제 한글 글리프 소비 및 수정 영상의 Xbox 디코더 호환성입니다.

## 영상 시계 추가 실측

원본 전체 decode-to-null 검사에서 video 224프레임, 마지막 출력 시각 9.776433초, audio 마지막 출력 시각 10.098526초가 관찰됐습니다. ASF 헤더의 12.97초와 다르므로 단순히 헤더 길이로 새 영상을 늘리지 않습니다. preroll·PTS와 디코더 종료 동작은 후속 검증 대상입니다. 근거: work/analysis/title_video_decode.json. 원본 변환본은 생성하지 않았습니다.
