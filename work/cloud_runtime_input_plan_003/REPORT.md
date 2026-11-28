# Cloud runtime input plan 003

Status: NO_TRANSFER / NOT_RUN / APPROVAL_PENDING.

This narrow update selects ISO008 instead of ISO007. Plans 001 and 002 and all earlier builds remain preserved. Parent reports that producer full checks and read-only recheck passed; final independent review by verify_final_iso008 is still pending. No final independent PASS is asserted here. Root must ask the user about this exact candidate and scope before any transfer, fresh HDD download, or game execution.

## Exact minimum scope proposed for approval

Copy only these three files to the separate cloud test environment:

1. G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\build\poc_integrated_1010_008\KungFuChaos_Integrated1010_Loading_Locked_HUD11_Dev_008.iso
   - Parent-supplied size: 3,482,644,480 bytes.
   - Parent-supplied SHA-256: 91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56.
   - Includes the new user wording “라이트!” and five filming / six rank-penalty items reported by the parent. These are build-scope facts, not runtime observations.
2. H:\xemu-win-release\mcpx_1.0.bin
   - Pinned inventory: 512 bytes; SHA-256 e99e3a772bf5f5d262786aee895664eb96136196e37732fe66e14ae062f20335.
   - Pinned MD5 d49c52a4102f6df7bcf8d0617ac475ed matches the official documented MCPX identity.
3. H:\xemu-win-release\bios_retail_4627.bin
   - Pinned inventory: 1,048,576 bytes; SHA-256 3d5fae186cb31b5a6331155e532ef63e493afd85d7af8576fb52c95d0ce0362c.
   - Filename does not establish modified/debug status or compatibility. Original-game boot evidence is not proof that the kernel accepts the patched XBE, whose original signature relation is invalidated. Do not modify the BIOS or obtain alternative firmware under this proposal.

Total proposed local transfer: 3,483,693,568 bytes. Local presence and hashes identify inputs, not legal provenance. Use only firmware/game files the user is entitled to use. No original ISO, prior candidate, settings directory, existing HDD, existing EEPROM, personal saves, save states or unrelated files are included.

Separately request preparation of a fresh official xemu preformatted HDD in cloud and use of a fresh cloud-generated EEPROM. Do not copy the user's HDD or EEPROM. Documentation: https://xemu.app/docs/required-files/ and https://xemu.app/docs/eeprom/.

Pinned official HDD link: https://github.com/xemu-project/xemu-dashboard/releases/latest/download/xbox_hdd.qcow2. The earlier web reader returned “Failed to fetch restricted URL”. No retry, alternate download, bypass or new access test was made in this update. Its later availability remains uncertain. Approval to prepare the HDD does not authorize bypassing an access restriction. If blocked, stop that action and report the precise blocker.

## Smallest one-shot validation scope

Conditional on final independent review PASS and explicit user approval, attempt one bounded cloud-only smoke test of the exact ISO008 above. Check boot and basic Hangul menu/title first; inspect loading art and the locked-character label only when reachable by ordinary navigation. Additionally observe the new HUD callouts, filming prompts and rank/penalty text only if their normal paths are reachable in that same limited test. Record any unreachable item as NOT_REACHED, not PASS. No full-playthrough promise, save-compatibility claim, save import, unlock manipulation, hidden-route bypass or silent candidate substitution.

Do not operate the user's PC screen, keyboard or controller. Cloud installation and offscreen OpenGL initialization have been reported successful, but do not prove game boot, sustained rendering, performance, input/capture or text correctness. All ISO008 runtime claims remain NOT_RUN. Firmware compatibility and fresh-HDD access remain separate uncertainties.

## User-readable approval question for root

ISO008의 최종 독립 검토가 통과하면, 시험용 ISO008과 MCPX·BIOS 파일 3개만 별도 클라우드 시험 환경으로 복사하고 공식 xemu의 새 시험용 HDD를 준비해 한 차례 짧게 실행해도 될까요? 기존 HDD·EEPROM·개인 세이브는 보내지 않고 PC 화면·입력도 조작하지 않겠습니다. 부팅·기본 한글 메뉴·로딩 이미지·잠금 표시를 확인하고, 정상 진행으로 도달할 수 있으면 새 HUD 구호와 촬영·순위/벌칙 문구도 관찰하겠습니다. 전체 플레이 검증은 아니며, 실제 게임 호환성과 속도, 공식 HDD 다운로드 가능 여부는 아직 확인되지 않았습니다.

## Update provenance

ISO008 identity and review status come from the parent handoff. Firmware metadata and URL restriction are reused from plan 001 without rereading firmware, HDD, EEPROM or configuration. This update only writes this new report. No transfer, upload, download, search, emulator, GUI, input or existing-file modification was performed. Earlier installation/graphics approval does not approve this proposed scope; user approval remains pending with root.