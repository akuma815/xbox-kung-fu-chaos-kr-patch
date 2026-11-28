# Kung Fu Chaos 한국어화 프로젝트

**중요: 후속 로더 분석에서 UI63 ISO001/002의 JAM 멤버 배치 비호환이 확인되어 실행 후보에서 제외했습니다. 원본은 보존되며 별도 연속 배치003의 독립 정적 검증을 완료했습니다.003의 실제 한글 표시·진행 검증은 아직 완료되지 않았습니다. 아래 정적 검사 결과와 현재 게임 로더 호환성을 구분하고 [현재 상태](docs/STATUS.md)를 먼저 확인하세요.**

Xbox용 **쿵푸 카오스**의 한국어화 작업 공간입니다. 현재 주 문자열 초안 1,017개를 진행표015에 통합하고 독립 검토·277개 회귀 검사를 마쳤습니다. 새 글꼴 3종의 최종 텍스처 사전, 995개 문구의 1,298개 표시 조건 계량, 인물 소개9명·119개 의미 단위와 제작진80행 시험 파일의 독립 검사를 완료했습니다. 제작진 줄 간격은 +1/+2픽셀 두 시험안으로 분리했습니다. 확인된995개 문구와 장문을 별도 자산 묶음으로 구성하며 미확인 경로22개·저장 촬영명14개를 계속 조사합니다. 투명 한국어 타이틀 PNG도 별도 시안입니다. 고정된667개 시험 ISO004는 독립 정적 검증만 통과했고 이후 문구·소개문·제작진·한국어 타이틀 동영상은 들어 있지 않습니다. ISO004의 현재 문구 일치는666개, ISO003은63개 중60개입니다. 사람 승인·실제 한글 표시·전체 화면 적합성·배포 적격은 아직 아닙니다. 원본과 모든 기존 후보를 보존하고 화면·입력을 건드리지 않는 파일 작업만 계속합니다. [최신 파일 작업과 남은 검증](docs/progress_checkpoint_018.md)을 확인하세요. 초안 수를 게임 전체 완성률로 간주하지 않습니다.

- 한 글리프 PoC: [poc_hangul_001.md](docs/poc_hangul_001.md)
- 현재 진행 상태: [STATUS.md](docs/STATUS.md)
- 초안 모음: [translation_progress_015.md](docs/translation_progress_015.md)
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


## 백그라운드 진행 조건 업데이트

사용자 요청에 따라 포그라운드 UI 조작을 중지했습니다. [백그라운드 실행 조사](docs/background_runtime_2026-11-07.md)를 확인하세요. 런타임 관찰 기록은 `qa/logs/poc_hangul_001_runtime_2026-11-07.json`에 있으며 기존 캡처 5개의 SHA를 연결했습니다. 한글 글리프 표시 성공으로 판정하지 않습니다.


## 백그라운드 번역 준비 001 완료

176개 컨테이너·6,777멤버 조사, 장문10개 보호 추출,1,115개 문자열 맥락 색인, 제어 토큰 감사, UI8개 평가 시안과39음절 정적 공간 계산을 완료했습니다.47개 테스트를 통과했습니다. 사용자 화면·입력·에뮬레이터는 조작하지 않았고 한글 실표시는 여전히 미확인입니다. 상세 결과와 다음 경계는 [번역 준비 보고서](docs/translation_preparation_001.md)를 참조하세요.
