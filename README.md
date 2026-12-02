# Kung Fu Chaos 한국어화 프로젝트

> **Kung Fu Chaos (Xbox) 한국어 패치 v1.0 배포 (2026-12-02)**
>
> Xbox용 *Kung Fu Chaos*(USA, Asia)의 비공식 한국어화 패치입니다.
>
> - **받기:** [Releases의 v1.0](https://github.com/akuma815/xbox-kung-fu-chaos-kr-patch/releases/tag/v1.0)에서 `KungFuChaos_KR_v1.0_Windows.zip`을 받습니다. 원본 ISO에 xdelta 패치를 적용해 한글 ISO를 만듭니다. 적용 방법은 zip 안의 `사용 안내.txt`에 있습니다.
> - **한국어화 범위:** 메뉴·화면 문구·HUD·캐릭터 소개, 그리고 음성으로만 나오던 대사 1,240줄(감독 750줄, 캐릭터·스님 490줄)의 한국어 자막입니다. 자막은 말하는 사람 이름과 함께 최대 두 줄까지 겹쳐 나오고, 메뉴 화면과 파이널 컷에도 나옵니다.
> - **지원 원본:** `Kung Fu Chaos (USA, Asia) (En,Fr,De).iso`, 3,478,323,200바이트, SHA-256 `3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2`
> - **확인 환경:** xemu(Windows). 실제 Xbox 본체에서는 확인하지 않았습니다.
> - **이 저장소에 있는 것:** 직접 작성한 분석·빌드 스크립트, 작업 문서, 번역 원장(`workspace/text/translation/`), 음성 대사 전사·청취 검수 기록, 검수 페이지 코드.
> - **이 저장소에 없는 것:** 게임 ISO·XBE, 음성, 텍스처·이미지, 게임 데이터 파일, 원본 바이트를 담은 분석 파일, 빌드 산출물. 원본은 각자 소유한 디스크에서 준비해야 합니다.
> - **작업 기록:** [docs/HANDOFF_2026-11-11.md](docs/HANDOFF_2026-11-11.md) · 버그 제보는 이 저장소의 Issues로 받습니다.
>
> 아래는 작업 중에 쌓인 내부 기록입니다.

## 2026-11-10 STOPPED_FOR_HANDOFF

사용자 요청으로 작업을 중단하고 [최신 인수인계 문서](docs/HANDOFF_2026-11-10.md)를 작성했습니다. 새 실행·분석·빌드·테스트를 자동 재개하지 않습니다. 선택 기준은 ISO017이고 ISO018은 미승인·미선택·미실행입니다.

최신 EN 시험002는 실제 실행 후 RUN_CONSUMED_UNRESOLVED이며 총 17.922초에 원래 소유 프로세스 종료와 handle close를 마쳤습니다. 16번째 reader에서 step 후 EIP 0x1F5592와 ESP가 그대로였고 EN·dictionary 성공은 확인하지 못했습니다. 001·002와 재시도 래퍼는 모두 소비 상태입니다. 아래073의 PREPARED_NOT_RUN은 실행 전 이력이므로 현재 실행 준비 상태로 읽지 마세요.

## 이전 현재 상태 안내 보존


**진단 기록을 보강한 EN 시험 준비본002의 통합·독립 검토가 완료됐습니다. 현재 PREPARED_NOT_RUN / NOT_AUTHORIZED이며 추가 실행은 없습니다. 사용자 동의 후 짧은 1회 재관찰이 다음 단계입니다. 이전 실패 원인과 EN 생성·자막 표시는 미확인입니다. [현재 상태](docs/STATUS.md)를 먼저 확인하세요.**

[진행 기록073](docs/progress_checkpoint_073.md), [진행 기록072](docs/progress_checkpoint_072.md), [진행 기록071](docs/progress_checkpoint_071.md), [진행 기록070](docs/progress_checkpoint_070.md), [진행 기록069](docs/progress_checkpoint_069.md), [진행 기록068](docs/progress_checkpoint_068.md), [진행 기록067](docs/progress_checkpoint_067.md), [listener 분석 후속](docs/progress_checkpoint_066_listener_analysis_addendum_001.md), [진행 기록066](docs/progress_checkpoint_066.md), [065 실행 준비 후속](docs/progress_checkpoint_065_launch_preparation_addendum_001.md), [기록065](docs/progress_checkpoint_065.md), [기록064](docs/progress_checkpoint_064.md), [064 보충](docs/progress_checkpoint_064_cloud_availability_addendum_001.md), [중지 기록063](docs/progress_checkpoint_063.md), [기록062](docs/progress_checkpoint_062.md), [기록061](docs/progress_checkpoint_061.md), [기록060](docs/progress_checkpoint_060.md), [ISO017 사용자 관찰](docs/iso017_runtime_user_confirmation_001.json), [시험본 선택](docs/development_selection_017.json)을 참고하세요.017 선택과018 미승인·미선택·미실행 상태는 그대로이며 진단 연결 성공은 게임 부팅·자막 성공을 뜻하지 않습니다.

**저장 보존 주의:** 마지막으로 확인한 실사용 HDD는 work/current_cache_cleanup_001/xbox_hdd_cache_excluded.qcow2입니다. 임시 파일이 아니므로 삭제하지 마세요. 승인된 이전15ISO는 삭제했고, ISO015도 별도로 부재하나 이유는 미확인입니다. 원본·ISO016·ISO017·소스·기록을 보존합니다. [현재 HDD 기록](docs/current_runtime_hdd.json)

- 한 글리프 PoC: [poc_hangul_001.md](docs/poc_hangul_001.md)
- 현재 진행 상태: [STATUS.md](docs/STATUS.md)
- 초안 모음: [translation_progress_017.md](docs/translation_progress_017.md)
- 최근 파일 작업: [백그라운드 번역 준비 002](docs/translation_preparation_002.md)
- 최근 인수인계: [2026-11-07](docs/HANDOFF_2026-11-07.md)
- 입력 식별의 단일 기준: [source_profile.json](workspace/config/source_profile.json)
- 현재 조사 상태와 다음 확인: [survey.md](docs/survey.md)
- 내부 XBE에서 Title ID 4D530031, certificate version 5, region mask 3을 확인했습니다. 영문 주 문자열 1,115개와 폰트 4종을 추출했습니다. 전체 번역 분모와 지원 리비전의 제품 빌드 채택은 미확정입니다.

## 폴더 구성

```text
Kung Fu Chaos/
├─ README.md
├─ docs/                         현재 조사·형식·빌드·QA·결정·인수인계 문서
├─ original/                     수정 금지 원본 ISO
├─ extracted/                    원본에서 재생성하는 추출 기준선
├─ workspace/
│  ├─ scripts/                  추출·변환·삽입·검증 구현
│  ├─ config/                   입력 식별과 향후 확정 명세
│  ├─ tests/                    합성 데이터 기반 경계·왕복 테스트
│  ├─ text/
│  │  ├─ source/                추출기가 관리하는 원문·보호 필드
│  │  ├─ translation/           사람이 관리하는 번역 원장
│  │  └─ reports/               재생성 가능한 검사 보고서
│  ├─ font/
│  │  ├─ source/                사용 폰트 안내 및 라이선스 확인 자료
│  │  ├─ mapping/               확정 문자·코드·글리프 대응
│  │  └─ generated/             재생성 가능한 게임용 폰트
│  └─ graphics/
│     ├─ source/               원본에서 추출한 그래픽 기준선
│     └─ translated/           번역 그래픽 작업본
├─ work/                         재생성 가능한 임시·분석 결과
├─ build/                        재생성 가능한 게임 이미지·컨테이너
├─ dist/                         배포 허가가 확인된 차분 패치와 설명서만
└─ qa/
   ├─ screenshots/              정확한 빌드에 연결된 실제 화면
   ├─ logs/                     정적·런타임 검증 로그
   └─ saves/                    재현용 세이브와 상태 자료
```

공용 Font와 Tools는 필요할 때 참조하고 복제하지 않습니다. 이번 개발 PoC는 공용 Galmuri11을 사용합니다. 정식 제품의 전체 글리프 전략과 배포 도구는 미정입니다. `backups/`는 실제 수동 백업이 필요해질 때만 만듭니다.

## 원본 확인 명령

프로젝트 폴더에서 PowerShell로 실행합니다.

```powershell
& .\workspace\scripts\verify_source.ps1
# 다른 원본 위치를 사용할 때
& .\workspace\scripts\verify_source.ps1 -SourceImage 'D:\owned-media\game.iso'
```

기본 위치는 Git 제외 파일 `workspace/config/paths.local.json`에 있습니다. `KFC_SOURCE_IMAGE` 환경 변수 또는 `-SourceImage`로 바꿀 수 있습니다. `paths.local.example.json`은 설정 예시입니다. 게임별 입력 식별값은 source_profile 한 곳에서만 관리합니다.

해시 확인은 조사 입력이 같은 파일이라는 뜻입니다. 지원 리비전 확정이나 한글 패치 빌드·실행 성공을 뜻하지 않습니다. 개발 전용 PoC 빌더는 구현했지만 정식 번역·배포 빌드 명령은 아직 없습니다.

## 보존 원칙

1. 원본은 내용 변경 없이 보존합니다. 수정본은 build에만 생성합니다.
2. 원문·제어 코드·추출 좌표와 번역문을 분리하며 번역 원장은 한 곳에서 관리합니다.
3. 추측한 인코딩·폰트·포인터·Xbox 형식을 확정값으로 쓰지 않습니다.
4. 제품 빌드는 추후 하나의 진입점으로 구성하고 원본 해시, 모든 변경 계획, 겹침·보호 범위, 최종 차이를 검증합니다.
5. 원본 ISO, 추출 게임 데이터, 전체 수정 이미지는 Git·배포물에 넣지 않습니다. `.gitignore`는 예방 설정이며 Git 초기화·커밋·업로드는 하지 않았습니다.
6. 정적 검사, 빌드·패치 검사, 실제 실행 QA, 전체 플레이 검증은 별도로 기록합니다.

## 현재 진입점

- [타이틀 시안과 적용 계획](docs/title_plan.md)
- 원문 보호 기준: workspace/text/source/global_en_strings.json
- 번역 원장: workspace/text/translation/ko_strings.json (1,115건 미번역, 아직 제품 빌드 입력 아님)
- 원본 폰트 미리보기: extracted/font_previews/
- 정적 조사와 재현 명령: docs/survey.md 및 docs/build.md


## 초기 조사 기록: 백그라운드 진행 조건

아래 두 항목은 초기 조사 당시 기록입니다. 이후 실행 증거는 맨 위의 현재 상태를 따릅니다. 당시 사용자 요청에 따라 포그라운드 UI 조작을 중지했습니다. [백그라운드 실행 조사](docs/background_runtime_2026-11-07.md)를 확인하세요. 런타임 관찰 기록은 `qa/logs/poc_hangul_001_runtime_2026-11-07.json`에 있으며 기존 캡처 5개의 SHA를 연결했습니다. 한글 글리프 표시 성공으로 판정하지 않습니다.


## 초기 조사 기록: 백그라운드 번역 준비 001

176개 컨테이너·6,777멤버 조사, 장문10개 보호 추출,1,115개 문자열 맥락 색인, 제어 토큰 감사, UI8개 평가 시안과39음절 정적 공간 계산을 완료했습니다.47개 테스트를 통과했습니다. 사용자 화면·입력·에뮬레이터는 조작하지 않았고 한글 실표시는 여전히 미확인입니다. 상세 결과와 다음 경계는 [번역 준비 보고서](docs/translation_preparation_001.md)를 참조하세요.
