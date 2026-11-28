# 확인된 포맷과 적용 범위

모든 좌표는 현재 source_profile의 원본에만 적용합니다. 다른 리비전에 자동 적용하지 않습니다.

## XDVDFS

- little-endian, sector 2048바이트, volume descriptor 0x10000.
- descriptor +0x14 root sector, +0x18 root 길이.
- 디렉터리 엔트리: +0/+2 좌우 자식 u16(DWORD 단위), +4 sector u32, +8 length u32, +12 속성 u8, +13 이름 길이 u8, +14 이름. 0x10 속성은 디렉터리.
- 트리 범위·순환·중복 경로·파일 경계를 검사했습니다. root 길이가 sector 배수일 필요는 없다는 실측을 보존합니다.
- 근거: `work/analysis/disc_inventory.json`, [원문 구조 설명](https://multimedia.cx/xdvdfs.html), [XboxDev 구현](https://github.com/XboxDev/extract-xiso).

## JAM1: 조사한 12개 .group 한정

- +4 payload 시작, +8 payload 길이. 합계는 파일 전체 크기.
- +0x220 멤버 수. +0x22C부터 28-byte 디렉터리 레코드.
- 각 레코드 +4는 그 레코드 시작 기준 이름 상대 오프셋, +8은 파일 시작 기준 sector×2048, +12는 멤버 실제 길이입니다.
- 알 수 없는 헤더·레코드 필드와 패딩은 그대로 보존합니다. 모든 멤버와 사이 구간을 재결합한 무변경 결과가 입력 전체와 일치합니다.
- 확대·재배치·변경 파일을 게임이 읽는지는 미검증입니다.

## 문자열

`global_en/strings.inf`는 UTF-16LE BOM과 [strings] 헤더, `KEY = "value"` 행 구조입니다. 원시 행, prefix/suffix, offset, 길이와 값을 보존한 lexical roundtrip을 1,115개 전체에서 확인했습니다. 따옴표·제어 토큰의 게임 해석은 아직 확정하지 않았습니다.

## ABC와 TXD 폰트

ABC 크기는 28+count×24. +20/+22는 첫/마지막 코드 필드, +24 count, +28 레코드입니다. 레코드 +22의 u16 코드가 실행 코드의 이진 탐색 키입니다. UV와 메트릭은 별도 검증이 남아 있습니다.

XBE 정적 소비자 좌표: ctor VA 0x136150, 16-bit 문자 입력 경로 0x136240, 글리프 검색 0x136330. 정확 바이트·디스어셈블은 `work/analysis/jam_abc_consumer.json`에 있습니다. 전체 호출 그래프 완전성은 주장하지 않습니다.

영문 TXD의 폰트 4종은 Xbox native platform 5, format 0x0F(DXT5/BC3), mip1입니다. 이 압축 경로에는 unswizzle을 적용하지 않습니다. system/simple 512×256, ornate 512×512, numbers 256×128입니다.

근거는 원본 헤더·블록 길이·PNG readback과 [librw 고정 구현](https://github.com/aap/librw/blob/18532c2e13efbc1aa43f0b00b4459831f9414de0/src/d3d/xbox.cpp)입니다. 픽셀 디코딩은 확인했지만 수정 후 재압축의 보존 조건과 실제 소비는 미검증입니다.
