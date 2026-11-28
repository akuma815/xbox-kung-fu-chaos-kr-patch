# Trial 006 preparation binding review

2026-11-11 · 독립 검토입니다. 검토자는 이 패키지를 작성하지 않았고 수정하지도 않았습니다. 검토자가 `.md` 파일을 직접 쓸 수 없어서 이 문서는 검토자의 보고서를 상위 세션이 저장한 것입니다. 기계 판독 결과는 `REVIEW_BINDING.json`입니다.

## 판정

**PASS_EN_PREPARATION_BINDING**. 정확한 `PACKAGE_FREEZE.json` sha256 `243c40148c7ba3bfa3ebde48eef454c2131a63dfb02d098d542072862453440e`에만 바인딩됩니다.

패키지 상태는 PREPARED_NOT_RUN / NOT_AUTHORIZED입니다. 이 바인딩은 실행 권한을 주지 않으며, 실행하려면 정확한 006 scope에 대한 새 사용자 허가가 필요합니다.

검토는 모두 오프라인으로 했습니다. 검토 전후 tree 파일 365개가 바뀌지 않았습니다.

## 점검 결과

1. **패키지 고정:** 33개 파일이 모두 고정 해시와 일치합니다. 실행 기록 파일과 출력 파일은 없습니다.
2. **코드 고정:**
   - `CODE_FREEZE.json`은 `770d2bb3…e7ce`이고 28개 항목이 모두 일치합니다. 코드 리뷰 REVIEW_RESULT_002는 PASS_WITH_NOTES입니다.
   - 추가 항목 5개는 준비 기록뿐입니다.
   - 005 대비 차이는 phase C에 한정됩니다.
   - `finalize_readiness.py`는 READINESS를 바이트 단위로 재현합니다.
3. **하네스 `harness_006.py`: 155/155 통과.**
   - pin 157개가 모두 일치합니다.
   - 리뷰 게이트가 잘못된 검토 결과를 거부합니다.
   - check_scope는 정확한 10항목 006 scope만 받습니다. 1220KST, 1357KST, 1442KST 승인과 Sentinel 승인은 모두 거부합니다.
   - 실행 전 파일 검사가 부정 사례를 모두 거부합니다.
4. **준비된 입력:**
   - 입력 6개는 005와 바이트 단위로 같고, file ID 7개는 모두 새것입니다.
   - QCOW2 헤더는 정상입니다.
   - `xemu.toml`은 폴더 이름만 다르고 005·004와 같습니다.
5. **READINESS:** 예산 90/65/10초, port 43217입니다. 키 집합은 005와 같고, diagnostic_delta는 probe 상수와 일치합니다.
6. **Windows 로그:** 134/134 통과, TEST_EXIT=0.
7. **Linux 테스트 모음:** 133/134 통과. 오류 1건은 Windows 전용 테스트입니다.
8. **러너:** `run_authorized_once.py`는 변경이 없고 `--run-once` 형식만 받습니다.

## 메모 (결함 아님)

- **N1** README가 아직 CODE_PREPARED_ASSETS_PENDING이라고 적혀 있습니다.
- **N2** prepare_config 템플릿은 pin되지 않았습니다. 출력은 모두 검증했습니다.
- **N3** pin된 005 기록 파일은 쓰기가 가능합니다. 수정되면 실행이 안전하게 멈춥니다.
- **N4** phase C의 실행 시간은 입증되지 않았습니다. 실패해도 안전하게 멈추고 dictionary 결과는 유지됩니다.
- **N5** 로그 날짜가 CP949 때문에 깨져 있습니다.
- **N6** games/, screenshots/, temp/ 폴더는 넘어오지 않았습니다. Windows 속성은 실행 시점에 검사됩니다.
- **N7** xemu 창이 보이거나 포커스를 가져가거나 소리가 날 수 있습니다.
- **N8** Linux Python 3.13에서 DeprecationWarning이 납니다.
