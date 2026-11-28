# 재현 절차와 빌드 경계

**한 글리프 개발 PoC의 ISO 생성과 정적 검증을 완료했습니다. 부팅·메인 메뉴는 관찰했지만 한글 표시 검증은 보류되어 PASS가 아닙니다. 정식 번역 제품 빌드·배포 패치는 없습니다.**

프로젝트 루트에서 Python 3.12와 PowerShell을 사용합니다. 폰트 디코딩에는 기존 Pillow 12.3.0, 소비자 디스어셈블에는 기존 Capstone이 사용됐습니다. 새 도구는 설치하지 않았습니다.

```powershell
& .\workspace\scripts\verify_source.ps1
python -B workspace/scripts/survey_disc.py --output work/analysis/disc_inventory_new.json
python -B workspace/scripts/extract_members.py default.xbe front_end_common.group front_end_en.group front_end_fr.group front_end_de.group front_end_ja.group global_common.group global_en.group global_fr.group global_de.group loader_en.group loader_fr.group loader_de.group
python -B workspace/scripts/analyze_jam.py
python -B workspace/scripts/extract_strings.py
python -B workspace/scripts/decode_font_previews.py
python -B workspace/scripts/analyze_abc_consumer.py
```

survey_disc는 기존 출력 파일을 덮어쓰지 않으므로 재실행에는 새 보고서명을 전달합니다. extract_members는 원본 전체 해시와 추출물 readback을 확인하고 다른 기존 파일을 덮어쓰지 않습니다. extract_strings는 사람의 번역 원장을 재생성해 덮지 않습니다.

로고 영상과 텍스트 분석 입력도 필요하면 extract_members에 `menus.txt levels.txt types.txt video/kfc_logo_en.wmv video/kfc_logo_fr.wmv video/kfc_logo_de.wmv`를 전달합니다.

12개 JAM1의 무변경 재조립과 UTF-16 원문 왕복은 통과했습니다. 이것은 변경 재패킹이나 제품 빌드, Xbox 실행 호환성의 증거가 아닙니다.

향후 제품 빌드는 한 진입점에서 원본 해시→채택 입력→Expected Write 전체 계획→컨테이너/ISO 출력→모든 변경 설명과 보호 범위 검증→배포 차분 패치를 수행해야 합니다. 원본 ISO는 쓰기 대상으로 열지 않습니다.

## 한 글리프 개발 PoC

빌더: `workspace/scripts/build_hangul_poc.py`, 입력: `workspace/config/poc_hangul_001.json`. 공용 폰트와 원본 위치는 `paths.local.json`을 참조합니다.

```powershell
python -B workspace/scripts/build_hangul_poc.py --output-dir build/poc_hangul_001_rebuild
```

출력은 존재하지 않는 build/ 하위 폴더여야 하며 기존 산출물을 덮어쓰지 않습니다. 위 명령은 재현 방법이고 별도 재현 빌드의 실행 완료를 뜻하지 않습니다. Python 3.12.10, Pillow 12.3.0, FreeType 2.14.3으로 생성한 최초 산출물은 `build/poc_hangul_001/`에 있습니다.

원본 해시와 폰트 해시를 고정하고 16개 Expected Write의 경계·중첩·변경 전 바이트를 검사합니다. ABC에 U+AC00 레코드 하나를 추가하고 기존 225개 레코드를 보존하며, TXD의 비어 있는 20×28 슬롯에 해당하는 BC3 블록만 교체합니다. 두 타이틀 FES의 시작 문구에 STYLE_SYSTEM을 지정하고 같은 길이의 시험 문자열을 넣습니다. 마지막으로 ISO 전 구간을 계획과 비교하고 출력 해시를 다시 읽어 검증했습니다.

최초 결과는 3,478,323,200 bytes, 변경 1,027 bytes, SHA-256 `193f7f926634850d9e846fde109d1dffbda670af15caf44bef114b5f4dc290cd`입니다. 이는 변경 ISO의 정적 검증이며 실제 Xbox/xemu 호환성이나 한글 표시 성공의 증거는 아닙니다. 상세 범위와 런타임 확인 항목은 [poc_hangul_001.md](poc_hangul_001.md)를 참조합니다.


## 백그라운드 진행 조건 업데이트

사용자 요청에 따라 포그라운드 UI 조작을 중지했습니다. [백그라운드 실행 조사](background_runtime_2026-11-07.md)를 확인하세요. 런타임 관찰 기록은 `qa/logs/poc_hangul_001_runtime_2026-11-07.json`에 있으며 기존 캡처 5개의 SHA를 연결했습니다. 한글 글리프 표시 성공으로 판정하지 않습니다.
