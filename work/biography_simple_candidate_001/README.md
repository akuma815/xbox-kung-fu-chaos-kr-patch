# SIMPLE 전기 폰트 개발 후보 001

상태: **정적 검증 통과, 미승인 개발용 후보. 게임에 통합하지 않음.**

9개 전기 초안에 필요한 267개 한글을 실제 SIMPLE ABC/TXD 자산으로 추가했다. 기존 font002의 261개 추가 글리프는 위치·레코드·압축 블록을 그대로 유지한다. 원본 225개 레코드(대체 글리프 포함)의 코드·메트릭·픽셀과 정확한 H×V 샘플링 불변식도 보존한다.

## 고정 입력과 범위

- 계획: `work/analysis/biography_font_layout_plan_005.json`
- 계획 SHA-256: `e3173a1c40f829a5d2f25747eea48f1620b874dfb6a0b8067902cb606b998592`
- 초안: shao002, candi002, cap002, chi002, luc001, lam001, nin001, cho001, xui001.
- 9개 프로필, 119개 문구 단위, 485개 코드포인트(한글 462개).
- 이번 범위는 위 전기 초안과 상속한 SIMPLE font002 공급뿐이다. 전체 primary244 또는 primary318의 폰트 커버리지를 주장하지 않는다.
- Galmuri11 SHA-256: `2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f`.
- Galmuri 버전: `2.403;hotconv 1.1.1;makeotfexe 2.6.0 DEVELOPMENT`, SIL OFL 1.1.
- 모든 입력·도구 의존성 해시와 라이선스 메타데이터는 `assets/manifest.json`에 있다.

모든 초안은 계속 미승인이다. 폰트 개발 입력으로 읽는 것은 번역 승인, 배치 승인, 게임 빌드 선택 또는 배포 자격을 부여하지 않는다. 계획의 원문 줄 구조나 문구도 변경하지 않았다.

## 실제 산출물

| 파일 | 크기 | 역할 |
|---|---:|---|
| `assets/fe_font_simple.abc` | 18,100바이트 | 총 753레코드, 대체 레코드를 제외한 752코드 |
| `assets/fe_font_simple.txd` | 524,456바이트 | SIMPLE 텍스처 하나만 들어 있는 독립 RenderWare TXD |
| `assets/fe_font_simple.native_texture.bin` | 524,416바이트 | Xbox 네이티브 텍스처 청크 |
| `assets/atlas.bc3` | 524,288바이트 | 512×1024 BC3 압축 아틀라스 |
| `assets/glyph_map.json` | 가변 | 기존 261개와 신규 267개 셀의 명시적 코드·위치 대응 |
| `assets/atlas_decoded.png` | 가변 | 직렬화된 BC3를 다시 해독한 아틀라스 |

**독립 TXD를 기존 `global_en.txd` 대신 사용하면 안 된다.** 원본 전체 사전의 대체물이 아니라 폰트 한 개를 담은 개발 산출물이다. INF, JAM, ISO, 설치 파일이나 게임의 자산 참조는 전혀 바꾸지 않았다. 원본 게임에서 유래한 자산이 포함되므로 배포용 파일이 아니다.

## 배치와 보존

- 아틀라스 512×1024 유지. 원본 영역은 상단 256행이다.
- 추가 영역은 20×28 셀, 샘플 20×25, 25열, 총 675셀이다.
- 기존 261셀은 고정한다. 새로 필요한 267코드를 정렬해 셀 261~527에 넣는다.
- 총 528/675셀 사용, 147셀 여유. 텍스처 높이를 늘리지 않았다.
- 갈무리 16px, 그리기 원점 (2,5), bearing/quad width/advance = (0,18,18), SIMPLE 메트릭 높이 23이다.
- ABC 검색 레코드는 Unicode 순서를 유지한다. 레코드 인덱스가 이동한 기존 한글도 코드별 레코드 바이트와 UV/셀 위치는 변하지 않는다.
- 267셀의 9,345개 허용 BC3 블록 중 5,007개만 실제로 달라졌다. 원본과 기존 글리프의 블록은 재압축하지 않았다.
- 원본 225레코드의 `oldH * oldV == newH * newV`를 실제 값과 binary32 양쪽에서 확인했다. U·코드·메트릭은 그대로다.
- 상속한 486레코드 전체의 선형 샘플링에 필요한 픽셀 영역도 바이트 단위로 같다.

## 검증 결과

1. 생성기가 입력 해시를 앞뒤로 확인하고 모든 파일을 직렬화 후 원시 바이트로 다시 읽었다.
2. 메모리에서 재생성한 **19개 산출물이 모두 기존 결과와 바이트 단위로 일치**했다. `reproducibility.log` 참조.
3. `test_contracts.py`의 제어된 고정 자료 테스트 **25개 통과**. 중복 코드, 누락 글리프, 빈 래스터, 잘림, 손상 헤더, 크기 초과, 쓰기 겹침, 보호 영역 변경, 입력 해시 불일치, 출력 충돌 등을 거부한다. `test_contracts.log` 참조.
4. 생성기를 가져오지 않는 `verify_independent.py`의 현재 자산 검사 통과. `independent_verification.json` 참조.
   - 65,536개 uint16 조회를 독립 이진 검색/명시적 대응과 비교.
   - 267/267 신규 글리프의 실제 CMAP, 초과 크기 캔버스 래스터, 해독된 잉크 경계·메트릭·셀 위치 확인.
   - 267/267의 비영(非零) 잉크 마스크와 경계가 원본 래스터와 일치.
   - 독립 BC3 알파 해독기가 Pillow 해독 결과와 일치.
   - 모든 TXD/네이티브 청크 범위, ABC 크기, 매니페스트 해시·파일 목록 확인.

### BC3 손실의 한계

BC3는 손실 압축이다. 신규 267셀에서 알파가 달라진 픽셀은 18,642개, 최대 절대 알파 오차는 51/255였다. 이 후보에서는 잉크 마스크와 경계가 모두 보존됐지만, 이는 원본 래스터의 픽셀 값이 같거나 실제 GPU에서 같은 모양이라는 뜻이 아니다. 개별 측정은 `assets/raster_decode_checks.json`에 있다.

### 정적 미리보기

`assets/previews/`에 9개 전기의 전체 제안 행과 신규 267글리프 표본표가 있다. PNG 자체에 **STATIC / NOT RUNTIME / UNAPPROVED**가 표시된다.

전기 미리보기는 실제 ABC와 해독한 BC3의 H×UV를 쓰는 CPU bilinear 진단 모형이다. 중립 배경, 반올림한 화면 좌표와 그림자를 사용한다. 게임 배경·GPU 필터링·실제 클리핑·스크롤을 재현하는 오라클이 아니다. 손오공·쉬탄의 연속 문장과 전체 신규 글리프 표본표는 파일로 열어 육안 확인했다. 전체 전기 9개는 생성 및 누락 없는 코드 조회 검사를 통과했지만, 이 정적 작업은 런타임 검증이 아니다.

다음 사항은 미검증이다: 실제 로더의 아틀라스 수용, 메모리/VRAM 상주, 새 글리프 UV 프로필의 GPU 샘플링, 배경 대비·가독성·행간, 화면 경계와 스크롤, 마지막 행 도달 가능성. UI·에뮬레이터·입력·포커스·창 또는 애플리케이션 프로세스 조작은 하지 않았다.

## 재현 명령

프로젝트 루트에서 Python 3.12.10, Pillow 12.3.0, FreeType 2.14.3, fontTools 4.63.0과 매니페스트의 고정 입력을 사용한다. 갈무리 위치가 다르면 `--font`로 지정하되 해시는 같아야 한다.

```powershell
python -B work/biography_simple_candidate_001/build_candidate.py --check-existing
python -B work/biography_simple_candidate_001/test_contracts.py
python -B work/biography_simple_candidate_001/verify_independent.py
```

검증 첫 명령은 쓰기 없이 19개 산출물을 재생성해 비교한다. 독립 검증 명령은 이 새 폴더 안의 `independent_verification.json`만 갱신한다.

새 복제본이 필요한 경우, 존재하지 않는 이 후보 폴더 아래 하위 경로를 지정한다. 기존 출력은 덮어쓰지 않는다.

```powershell
python -B work/biography_simple_candidate_001/build_candidate.py --output-dir work/biography_simple_candidate_001/rebuild_001
```

기본 출력은 `assets/`다. 고정 입력이 바뀌면 해당 후보의 입력 계약과 영향을 다시 검토해야 하며, 기존 결과에 조용히 섞지 않는다.

## 대표 파일 SHA-256

- ABC: `19199725d124713b2f3db3c59b4ea169c1b6430fa473e35ebd7c7b72ccc4e994`
- TXD: `379f2d8ea938dc618386863590acc328a356201ca3f79293ba3ee8db791ce07f`
- 네이티브 청크: `2145d3c6542de4e077bd4add19ad9c67e2490a1b50e1e5dc4d56f6b6fb3f059e`
- BC3: `daa491ecbb739f246f49bd6b496186d40b3c11b7c87de9e3f02776592e1284d2`
