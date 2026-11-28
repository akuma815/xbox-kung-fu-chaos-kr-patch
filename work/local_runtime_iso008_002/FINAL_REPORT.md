# ISO008 local runtime retry002: Korean menu observed

## Result and limits

Actual native F12 screenshots directly show Korean main-menu labels and a Korean controller-disconnection warning after the user reported entering the title. This establishes real Hangul rendering on the exact ISO008 test path, not complete gameplay/localization verification. The warning blocks menu interaction. No missing-glyph squares or obvious clipping are visible in its two complete Korean lines. Dimmed/partly occluded menu labels do not support a blanket layout or font-quality PASS.

User report, received through the parent: “방금 타이틀 진입했고 한글 정상 출력되네”. This is distinct from direct observation below. The specific title text 쿵푸 카오스, title-state layout, 9% indicator and all menu items were not directly verified in our final obstructed native captures.

## Decisive native images

Both files are original xemu F12 game-framebuffer captures, not static previews:

- screenshots/xemu-2026-11-08-13-14-19.png
- screenshots/xemu-2026-11-08-13-14-47.png

Visible menu labels include 닌자 챌린지, 대전, 미니시리즈, 프리스타일, 리허설; lower labels appear as 특별 수록 and 게임 설정 but are dim and small. Some middle labels are obstructed by the warning and are not independently graded. The warning reads:

연결된 컨트롤러가 없습니다.
아무 포트에나 컨트롤러를 연결하세요.

The warning is legible, fits within the image and has complete Hangul glyphs. Pixelated strokes at the rendered scale are visible; a detailed style/spacing review remains outstanding. No Korean loading-logo capture was obtained. No rank/penalty/HUD/gameplay evidence is claimed.

## Artifact/environment identity

- Target: build/poc_integrated_1010_008/KungFuChaos_Integrated1010_Loading_Locked_HUD11_Dev_008.iso.
- Size: 3,482,644,480 bytes; whole-image SHA256 rechecked immediately before launch: 91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56.
- xemu0.8.136, commit fc24584ce88f0915ad7f04775bb7712c2e3f49ee; existing H:\xemu-win-release\xemu.exe; DESKTOP-43R97KL; Vulkan/AMD Radeon RX9070XT.
- Requested original MCPX and retail4627 BIOS used without substitution. No downloads/installations/firmware changes.
- Candidate baseline: work/cache_excluded_hdd_001/xbox_hdd_cache_excluded.qcow2, 1,542,979,584 bytes, SHA256 5d560c07ca2edcb6aa0614e7ffa51232ec425eccc0ec1f68d15e05552180ffbd. Parent supplied independent PASS before launch.
- Only002/hdd.runtime.qcow2 was mounted writable. It was a full separately hashed copy of that candidate. New EEPROM copy and isolated config/output/temp directories were used. Candidate, original HDD/EEPROM/settings and001 files were not modified by this worker.
- launch_identity_check.json, prepared_inputs.json, launch.json, process_binding.json and stdout.log bind exact files, arguments and PID15160. The same PID/config/ISO paths were rechecked after Korean observation.
- No independent mounted-CD monitor query or runtime asset-read tracing was performed. Korean output strongly supports the cache-exclusion retry, but exact live resource-read provenance and regenerated-cache byte identity require separate read-only verification.

## Progression and input boundary

OBSERVATIONS.md and the earlier screenshots preserve actual changing intro/attract frames. A Golden Marvellous Productions card appeared at13-07-55 and13-11-36 after intervening animation/montage. The parent subsequently supplied the source-sequence distinction: intro71seconds, title, attract134seconds, title; passive waiting is not proof of entering the menu. These movie frames are not gameplay evidence or a menu-localization failure.

Only one ordinary Return and one A were attempted before the user-assisted transition. Neither established a visible guest-input response. The documented Windows CUA API rejects durationMs, so no held-key workaround, low-level injection or repeated game-key loop was used. F12 reliably captured frames. A local user-input notification was received, refreshed as instructed, with no claim about which physical action occurred. The user then reported entering the title; subsequent native captures showed the Korean menu with controller warning.

Initial002 config explicitly used input.auto_bind=false, keyboard port1, blank ports2-4 and surface_scale1. An early running-file read confirmed those values. Final captures are2560x1920 versus earlier640x480. Immediately before shutdown the disk file still held initial settings; after normal exit, xemu saved surface_scale4, larger window dimensions and a physical-controller binding on port1, with input.auto_bind no longer written. This is a recorded configuration change, not proof of its actor/timing or an authorization to edit original settings. This worker did not change those controls after launch. Controller connection and interaction remain unresolved.

## Closure and preservation

After retaining the repeated warning capture, this worker announced and performed one normal CUA Alt+F4 on its identified instance, under the then-current instruction to close after evidence. The parent's later instruction to defer closing arrived after this action and after window disappearance had been observed. No restart followed. No forced termination was used. The exact close-key timestamp was not separately recorded; closure followed the13-14-47 screenshot. closure.json confirms no xemu processes at2026-11-08T04:15:42.9969965Z. Screen/input control is released.

protected_after.json confirms all six protected originals plus candidate baseline match their complete pre-run SHA256 values, with stable size/mtime during hashing. runtime_hdd_after.json records a complete post-close runtime-copy hash and stable size/mtime during that read. Parent was notified that the runtime copy is now available for separate read-only examination of the three specified resource caches. No cache/partition/EEPROM-secret parsing was done in this observation task.

## Coverage

- Exact ISO008 boot and original movie sequence: OBSERVED.
- Korean menu labels and Korean two-line controller warning: DIRECTLY OBSERVED.
- User title/Hangul confirmation: USER_REPORTED separately.
- Title string 쿵푸 카오스, Korean loading logo, unobstructed complete menu/layout, all glyphs and all nine-percent/numeric/English residues: NOT_VERIFIED.
- Keyboard/physical input reliability and successful normal menu selection: UNRESOLVED.
- 잠김 route, normal gameplay, 라이트!/카메라!/액션!/컷!/촬영 끝!,1위-4위 and+3/+6 penalties: NOT_TESTED.
- Audio, save/reload, full playthrough, release readiness: NOT_TESTED.
- Runtime regenerated-cache comparison: not performed here; separate parent-coordinated task.

See evidence_hashes.json for report/evidence hashes. No whole-project completion claim is made.
