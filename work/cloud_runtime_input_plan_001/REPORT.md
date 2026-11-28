# Cloud runtime input plan 001

Date: 2026-11-08 UTC. Status: NO_TRANSFER / NOT_RUN.

This is a read-only input inventory and approval plan, not permission to transfer files or start a game. The only local write was this new report. No emulator, UI, controller, process, save data, driver, or user setting was touched. No game/firmware/HDD/EEPROM payload was transferred, copied or downloaded. No binary contents or EEPROM keys were printed. Original images and builds were preserved.

## Recommended next approval

클라우드에서 ISO006의 실제 게임 화면을 확인하려면, 현재 PC에 있는 시험용 ISO006과 MCPX·BIOS 파일 3개를 별도 클라우드 시험 환경으로 복사해야 합니다. 개인 세이브가 들어 있을 수 있는 기존 HDD와 EEPROM은 보내지 않고, 공식 xemu 문서에서 제공하는 새 시험용 HDD와 클라우드에서 새로 생성한 EEPROM을 사용하겠습니다. 이 파일 전송과 새 HDD 준비, 클라우드 시험 실행까지 진행해도 될까요? PC의 화면·키보드·컨트롤러는 조작하지 않으며, 게임이 정상 실행되거나 한글이 표시될지는 아직 확인되지 않았습니다.

This wording assumes the user is entitled to use the existing firmware and game. Local presence, filenames and hashes establish identity, not provenance or legal ownership. Do not acquire replacement firmware from third-party sources. Permission is pending, not granted by the earlier install/graphics-diagnosis approval.

## Exact minimum transfer candidates

Project root: G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos

1. Game candidate: build\poc_integrated_1010_006\KungFuChaos_Integrated1010_Spacing2_Loading_Dev_006.iso
   - Exists; observed size 3,482,644,480 bytes.
   - SHA-256 from supplied verified build evidence, not rehashed in this inventory: a96bf80dd34d2c08b871c88513af5590d78145bdf605a903af7f4711375dc13b.
2. Configured MCPX: H:\xemu-win-release\mcpx_1.0.bin
   - Exists; 512 bytes.
   - Newly read SHA-256: e99e3a772bf5f5d262786aee895664eb96136196e37732fe66e14ae062f20335.
   - Newly read MD5: d49c52a4102f6df7bcf8d0617ac475ed, matching the official documented MCPX identity.
3. Configured BIOS: H:\xemu-win-release\bios_retail_4627.bin
   - Exists; 1,048,576 bytes.
   - Newly read SHA-256: 3d5fae186cb31b5a6331155e532ef63e493afd85d7af8576fb52c95d0ce0362c.
   - Compatibility is not established by its filename. Official xemu documentation requires a debug or appropriately modified retail BIOS, because unmodified retail BIOS cannot boot games. Earlier local project logs record boot video/main menu with the configured path, but that is not a cloud-version compatibility test. The patched XBE no longer retains the original signature relation, so accepting the translated XBE is a separate kernel/BIOS risk even if the original game booted. No authoritative mapping of this SHA-256 to a debug or modified-retail identity was established. No BIOS modification, firmware download, or firmware-byte transmission was performed.

Combined proposed local transfer payload: 3,483,693,568 bytes. Transfer only these individually selected files after approval, not their parent directories or full settings. Original ISO is NOT part of this minimal scope. A later original-versus-patch control would need the original ISO included explicitly in its transfer scope.

## Existing inputs to exclude

- H:\xemu-win-release\xbox_hdd.qcow2: exists, observed file size 1,542,979,584 bytes. Treat as potentially containing user saves/settings. No filesystem content inspection or hash was performed. It is not proven clean, immutable, or safe to share concurrently. Do not transfer it by default.
- H:\xemu-win-release\eeprom.bin: exists, 256 bytes. Do not transfer, display or parse its contents. An existing EEPROM can contain console identity/key material; a fresh generated EEPROM avoids this transfer.
- H:\xemu-win-release\bios_debug_4627.bin: exists, 1,048,576 bytes, but is not the currently configured BIOS. Not hashed, not inspected, and not included as an automatic fallback transfer.
- User configuration, save states, screenshots, controller settings, credentials and other files are excluded.

## Existing profiles

- H:\xemu-win-release\xemu.toml: exists, 1,390 bytes. Only required file-path settings were extracted. Its current paths select the MCPX, retail-named BIOS, HDD and primary EEPROM above. Current configuration hash differs from a historical project log; this inventory makes no allegation about why or when it changed and did not change it.
- work\runtime_original\xemu_original.toml: exists, 917 bytes; points to the same H: MCPX/BIOS/HDD and a project-local work\runtime_original\eeprom.local.bin (exists, 256 bytes).
- work\runtime_poc_001\xemu_poc.toml: exists, 1,082 bytes; also points to the same H: MCPX/BIOS/HDD and work\runtime_poc_001\eeprom.local.bin (exists, 256 bytes).
- work\runtime_poc_001\xemu_poc_physical_backup.toml: exists, 1,029 bytes; historical backup, not proposed as a launch profile.
- These profiles do not provide a separate clean HDD. Prior use of -snapshot does not certify isolation of EEPROM, logs, settings, or concurrent writes to an underlying HDD. Do not reuse the local profiles wholesale in cloud.
- C:\Users\akuma\AppData\Roaming\xemu and C:\Users\akuma\AppData\Local\xemu do not exist at the checked paths. The configured installation was found through the project profiles, without a disk-wide search.

## Fresh storage option and remaining prerequisites

The official required-files page links a preformatted 8G HDD containing a basic unsigned dashboard and no official Microsoft dashboard. A fresh copy is preferable to transferring the user's HDD. No clean template/archive was identified in the targeted installation top level or project runtime profiles; this is not a disk-wide absence claim.

Official documentation page: https://xemu.app/docs/required-files/
Documented HDD link: https://github.com/xemu-project/xemu-dashboard/releases/latest/download/xbox_hdd.qcow2

The web reader could read the documentation, but following its HDD link returned "Failed to fetch restricted URL". No artifact was obtained. Do not equate this web-reader limitation with a successful download, actual cloud filesystem denial, or permission to bypass a restriction. Any later authorized download must respect applicable restrictions and verify its source/artifact. No alternate retrieval was attempted here.

Official EEPROM documentation says xemu generates a valid EEPROM if none is supplied: https://xemu.app/docs/eeprom/
The parent reports that the cloud graphics test already created a fresh 256-byte EEPROM. This was not independently inspected in this local inventory. No local EEPROM is needed for the proposed fresh-start test.

A future approved run still requires: a verified fresh HDD, reviewed cloud-only settings with separate writable paths, cloud input/capture without forwarding the user's devices, and game boot/performance/rendering tests. Region/language and clean-save behavior must be checked without importing old EEPROM or saves. Offscreen OpenGL initialization alone proves none of these. Keep all game runtime claims NOT_RUN until tested.

## Evidence and scope

Read project docs/qa/config metadata, targeted runtime profile directories and H:\xemu-win-release top-level relevant files. Primary records: qa\logs\poc_hangul_001_runtime_2026-11-07.json, docs\cloud_runtime_feasibility_001.md, docs\isolated_runtime_feasibility_001.md, docs\progress_checkpoint_026.md, and the profiles named above. Only small firmware and configuration files were hashed; no large disk/ISO read or save parsing was needed. The parent supplied cloud diagnostic findings. No access denial occurred for the listed local files; the only retrieval limitation was the web reader's HDD-link refusal. All transfer and game execution remain pending explicit approval.