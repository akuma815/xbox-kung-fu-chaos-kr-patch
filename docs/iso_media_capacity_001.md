# xemu의 ISO 용량 처리 정적 조사

## 결론과 적용 조건

xemu 0.8.136의 정확한 커밋 `fc24584ce88f0915ad7f04775bb7712c2e3f49ee`에서 일반 `.iso` 파일을 새로 넣는 경로는 호스트 파일의 실제 길이로 용량을 정합니다. 원래 ISO9660 PVD의 volume-space-size와 빈 ISO9660 루트는 이 호스트 raw 백엔드·ATAPI 경로의 크기 상한이 아닙니다.

완성된 ISO002를 기본 raw 옵션으로 새로 삽입한다는 조건에서, 실제 3,482,789,888바이트는 512바이트 백엔드 섹터 6,802,324개이며 2048바이트 미디어 섹터 1,700,581개입니다. ATAPI가 보고할 마지막 LBA는 1,700,580이고, 추가 리소스의 LBA 1,698,400~1,700,580은 호스트 측 읽기 범위 안입니다.

이는 실제 삽입·읽기·부팅 결과가 아닙니다. Xbox 커널의 XDVDFS 동작, 게임의 추가 영역 요청, JAM 로더와 렌더링은 여전히 미검증입니다. 이미 넣은 파일을 뒤에서 늘리거나 명시적인 raw size/offset 제한을 주는 경우는 이 결론의 조건과 다릅니다.

## 정확한 소스 경로

아래 줄 번호는 1부터 셉니다. 공개 공식 소스를 해당 커밋에서 확인했으며 실행하거나 게임 자산을 전송하지 않았습니다.

1. [`ui/xemu.c:1298–1314`](https://raw.githubusercontent.com/xemu-project/xemu/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/ui/xemu.c): `xemu_load_disc`가 `ide0-cd1`에 `qmp_blockdev_change_medium`을 호출하면서 형식을 `raw`로 지정합니다.
2. [`block/file-win32.c:518–547`](https://raw.githubusercontent.com/xemu-project/xemu/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/block/file-win32.c): `raw_co_getlength`의 일반 파일 분기는 `GetFileSize`를 사용합니다. 물리 CD 장치 분기와 구분했습니다.
3. [`block/raw-format.c:73–130,177–208,321–344`](https://raw.githubusercontent.com/xemu-project/xemu/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/block/raw-format.c): 기본 offset은 0이며 별도 size 제한이 없으면 하위 파일 길이에서 offset을 뺍니다. 읽기 전달 경로는 ISO9660 PVD를 해석하지 않습니다.
4. [`block.c:985–1014,5650–5686`](https://raw.githubusercontent.com/xemu-project/xemu/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/block.c) 및 [`block/block-backend.c:1563–1589`](https://raw.githubusercontent.com/xemu-project/xemu/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/block/block-backend.c): 바이트 길이로 512바이트 섹터 수를 계산하고 `blk_get_geometry`로 전달합니다.
5. [`hw/ide/core.c:1133–1135,2485–2497`](https://raw.githubusercontent.com/xemu-project/xemu/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/hw/ide/core.c): 미디어 변경과 초기 연결 때 해당 geometry로 `s->nb_sectors`를 갱신합니다.
6. [`hw/ide/atapi.c:1074–1081`](https://raw.githubusercontent.com/xemu-project/xemu/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/hw/ide/atapi.c): READ CAPACITY의 마지막 LBA는 `(s->nb_sectors >> 2) - 1`, 블록 크기는 2048입니다. 같은 파일 914–936은 READ(10)/(12)의 한계를 이 geometry로 검사하고, 95–97은 `LBA << 11`로 파일 오프셋을 정합니다.
7. [`block/block-backend.c:1186–1213,1241–1268`](https://raw.githubusercontent.com/xemu-project/xemu/fc24584ce88f0915ad7f04775bb7712c2e3f49ee/block/block-backend.c): 요청의 범위를 실제 백엔드 길이와 비교합니다.

## 기존 기록과의 관계

ISO002의 독립 검사에서 기록한 PVD 1,698,400섹터와 물리 1,700,581섹터의 차이는 실제 바이트 사실로 그대로 유지합니다. 이 조사는 그 차이가 곧 xemu 호스트 raw 드라이버의 추가 영역 차단을 뜻한다는 가설을 기각합니다. 정상 플레이나 게스트 파일시스템 수용이 입증되었다고 확대하지 않습니다.

원본·ISO·설정은 바꾸지 않았습니다. 기존 검사 문서는 당시 증거로 보존하고 다음 실행 검증의 미해결 조건을 더 좁혔습니다.
