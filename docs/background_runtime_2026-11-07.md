# 백그라운드 실행 조사 · 2026-11-07

## 결론과 현재 작업 조건

사용자가 자신의 작업에 방해받지 않는 진행을 요청했습니다. 이후 사용자 PC의 창을 띄우거나 포커스·키보드·마우스를 조작하지 않았습니다. 기존 파일의 회귀검사 7건과 저장된 캡처의 해시·증거 정리는 화면 없이 완료했습니다.

설치된 xemu 0.8.136에서 창 없는 실행을 보장하는 검증된 명령은 찾지 못했습니다. 단순 숨김·최소화는 독립된 화면/입력 환경이 아니므로 대안으로 사용하지 않습니다. 추측한 옵션을 사용자 데스크톱에서 시험하지 않았습니다.

## 공식 소스 확인

정확한 tag v0.8.136 / commit fc24584ce88f0915ad7f04775bb7712c2e3f49ee를 읽었습니다. 소스를 컴파일하거나 실행하지 않았습니다.

- [메인 창 생성](https://github.com/xemu-project/xemu/blob/v0.8.136/ui/xemu.c#L1024-L1034): OpenGL 메인 창을 HIDDEN 플래그 없이 만듭니다. Vulkan 게임 렌더러도 이 UI 문맥을 사용합니다.
- [시작 순서](https://github.com/xemu-project/xemu/blob/v0.8.136/ui/xemu.c#L1342-L1348): QEMU 인자 처리 전에 메인 창이 만들어집니다. -display none은 창 생성을 방지하지 못하고 xemu display 초기화 완료 대기를 충족하지 못할 수 있습니다.
- [SDL 빌드 옵션](https://github.com/xemu-project/xemu/blob/v0.8.136/meson.build#L1676-L1695): bundled SDL의 dummy video는 비활성화됩니다.
- SDL offscreen은 원리상 Windows에서도 가능한 별도 경로이나 EGL의 device enumeration·platform-device와 desktop OpenGL4 제공자가 필요합니다. Windows WGL 지원만으로 충족되지 않으며 이 PC의 조합은 미검증입니다. 초기화 실패가 native 오류창을 띄울 수 있으므로 현재 데스크톱에서 시도하지 않았습니다. [SDL offscreen 구현](https://github.com/libsdl-org/SDL/blob/release-3.4.10/src/video/offscreen/SDL_offscreenopengles.c)
- [공식 xemu-test](https://github.com/xemu-project/xemu-test)는 Linux 컨테이너 안의 Xvfb 가상 화면을 사용합니다. 일반 Windows 데스크톱에서 옵션 하나로 숨기는 방식이 아니며, 이 게임·현재 버전의 실행 성공을 뜻하지 않습니다.

## 입력·캡처 경계

QMP screendump 명령은 소스에 있지만 xemu의 GPU 출력과 실제 결과를 이 PC에서 검증하지 않았습니다. 이번 실행의 검증된 캡처는 앱에 F12를 보내 저장한 것이므로 사용자 화면·입력을 건드리지 않는 방식으로 분류하지 않습니다. stock 태그에서 별도 Xbox 게임패드 입력용 QMP 명령도 확인하지 못했습니다. 일반 QEMU 키보드 명령이 SDL 컨트롤러 입력을 대신한다고 가정하지 않습니다.

## 재개 가능한 방향

1. 지금은 원본 분석·텍스트/폰트·패치 검증처럼 창이 필요 없는 작업을 수행합니다.
2. 실제 표시 검증은 사용자가 허용한 시간의 짧은 실행 또는 별도 PC/격리된 그래픽 세션에서 수행합니다.
3. 별도 환경으로 게임 ISO·BIOS·EEPROM을 옮기거나 도구를 설치한 적은 없습니다. 새 환경을 택하면 필요한 파일·보존·전송 허가와 그래픽 지원을 먼저 확인해야 합니다.

현재 PoC의 실행 상태는 `qa/logs/poc_hangul_001_runtime_2026-11-07.json`입니다. 부팅 영상·메인 메뉴는 관찰했으나 ‘가’ 표시·정확한 START 전환·전체 플레이는 미확인입니다. 정적 빌드 보고서와 구분합니다.
