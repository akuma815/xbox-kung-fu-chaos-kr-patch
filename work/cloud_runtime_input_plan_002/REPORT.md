# Cloud runtime input plan 002

Date: 2026-11-08 UTC. Status: NO_TRANSFER / NOT_RUN.

This is a read-only input inventory and approval plan, not permission to transfer files or start a game. The only local write was this new report. No emulator, UI, controller, process, save data, driver, or user setting was touched. No game/firmware/HDD/EEPROM payload was transferred, copied or downloaded. No binary contents or EEPROM keys were printed. Original images and builds were preserved.

## Update boundary

This supersedes plan 001 only for the proposed candidate. Plan 001 remains unchanged. The selected candidate is now ISO007, conditional on successful final independent review; it is not implicitly ISO006. Do not transfer or launch either candidate while approval remains absent. Firmware paths, hashes, profile facts and official-source findings below are pinned findings from plan 001, not new checks. This update performed no existing HDD/EEPROM reads, firmware hashing, web search, downloads, transfers, emulator actions or GUI interaction.

## Recommended next approval

ISO007의 최종 독립 검토가 통과하면, 시험용 ISO007·MCPX·BIOS 파일 3개만 별도 클라우드 시험 환경으로 복사하고 공식 xemu의 새 시험용 HDD를 준비해 한 차례 짧게 실행해도 될까요? 기존 HDD·EEPROM·개인 세이브는 보내지 않고, PC 화면·입력도 조작하지 않겠습니다. 부팅과 메뉴 제목·한글 글꼴을 확인하고, 접근 가능한 경우에만 로딩 이미지와 잠긴 캐릭터 표시까지 확인하겠습니다. 실제 게임 호환성·속도와 공식 HDD 다운로드 가능 여부는 아직 확인되지 않았습니다.

This wording assumes the user is entitled to use the existing firmware and game. Local presence, filenames and hashes establish identity, not provenance or legal ownership. Do not acquire replacement firmware from third-party sources. Permission is pending, not granted by the earlier install/graphics-diagnosis approval.

## Exact minimum transfer candidates

Project root: G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos

1. Game candidate: build\poc_integrated_1010_007\KungFuChaos_Integrated1010_Spacing2_Loading_Locked_Dev_007.iso
   - Parent-reported build size: 3,482,644,480 bytes; no new file inspection or rehash in this update. Final independent review is pending.
   - SHA-256 from the parent-provided ISO007 build record, not rehashed in this update: 3b2942477e26db1e823bb66c27ae03c5323de7ab7bce6eaf38c1ec3b341d547f.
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

## Smallest one-shot gameplay validation goal

After independent review PASS and explicit transfer/HDD-preparation/runtime approval, run one bounded cloud-only smoke test of the exact ISO007 hash above. First establish whether it boots. If it reaches the menu, inspect the menu title and Hangul font rendering. Inspect the loading image and locked-character label only if reachable through ordinary test navigation. Do not promise full gameplay, completion, broad route coverage or save compatibility. Do not import saves, unlock content, bypass route requirements, alter BIOS, or silently substitute another ISO to reach a screen. If any target is inaccessible, record NOT_REACHED or BLOCKED rather than PASS. Preserve the candidate identity and distinguish observed frames from untested routes.

Installation success and the reported SDL3 offscreen OpenGL context/normal exit demonstrate environment initialization only. Game boot, sustained rendering, performance, input, screenshots and all four visual targets remain NOT_RUN in this plan. A failed or unavailable HDD download is a preparation blocker, not a game result. Stop on restriction rather than bypassing it; stop or report a new risk/scope requirement rather than expanding the test.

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

## Update evidence note

ISO007 path, bytes and SHA-256 were supplied by the parent on this continuation; final independent review was running at handoff. All earlier references to observed or newly read firmware/config metadata describe plan 001's historical inventory. This update only read that prior report and wrote this new report; it did not repeat those reads. The prior report remains the source for the unchanged input inventory and HDD-link access limitation.
