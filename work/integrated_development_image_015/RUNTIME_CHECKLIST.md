# Future ISO015 runtime checklist

ISO015: KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_015.iso
Bytes: 3494893568
SHA256: bfeed4ff4f7acf905463fdff8aed68e83199d6967f85980d86bdb1413564f16c

Status: NOT_RUN. This document is a checklist, not permission to launch xemu, operate a UI, or touch HDD/EEPROM. Runtime must wait for separate user authorization. Use the exact ISO hash from build/poc_integrated_1014_015/manifest.json; never substitute an earlier build. Record emulator version/settings, image hash and copied-cache/save provenance before observations. Do not touch the frozen HDD baseline to perform these checks.

Native video identity: video/nc_intro_en.wmv, SHA256 0f33ed6c4d44a794e13cf6d83c3f217c6b950ee5fd85b3aec91dfbfaed400b39,12248429 bytes,640x368 WMV2/WMA. Approval record SHA256 38be9723f39eb6fcb74c142a1847ae22d782e815c27939897546feeb895f72b0. This is the first non-title intro only.

1. Boot the bound ISO through the intended XDVDFS consumer and enter the first intro via normal authorized play. Record actual loaded media/language and ensure it is the English-suffixed selected file, not cached content or another language fallback.
2. Play without skip. Observe all nine cards against the exact approved lines/times below. Check missing Hangul, clipping, line wrapping, placement, stale cards and readability. Time origin is media PTS; ASF timestamps round to1ms and are not necessarily identical to emulator wall-clock time.
3. Specifically observe the production declaration, ninja-clan wording, and final turn-lights-on line. Approval is contextual Korean wording, not proof of verbatim English transcription.
4. Continue through the held-black tail, the final caption and all original audio to at least23.0799546485 media seconds. Confirm no audio truncation, repeated ending, unexpected silence, decoder hang, loss of the final card or premature transition. The693-picture schedule includes546 source pictures and147 black-held frames. Source WMA/PCM equality is static media evidence, not observed runtime audio success.
5. Let playback finish naturally and observe the following game state, picture, audio and input responsiveness. Record completion time and any stall/error. Larger file/peak-throughput/decoder buffer behavior is untested until this run.
6. On subsequent authorized visits, skip early, during a caption, and near the black tail. Each must reach the expected next state without freeze, lingering subtitle/audio, corrupted menu or loss of input. Leave and re-enter/replay naturally and check all cards/audio reset correctly. Record any unreachable route as NOT_OBSERVED.
7. Exercise representative inherited paths: boot/menu/system warning, frontend/global fonts, loading text, HUD64/feedback and movie grades, character biographies/nine name images, dojo LifeUp/Donkey, both scifi exit images, and four combat-lock descriptions. Preserve existing unresolved dojo source/cache and lock-writer/normal-reachability limitations. See ISO014 independent RUNTIME_RECIPE.md for exact four combat-lock conditions and precedence checks. No inherited static result proves runtime015.
8. Record screenshots/video/logs bound to exact ISO015 and state. Separate PASS, FAIL, BLOCKED and NOT_OBSERVED per check. A single successful playback is not full-game or release approval. Any missing/degraded caption or broken completion reopens this media integration; do not silently reduce quality or overwrite the current image.

## Exact approved display cards

- NCINTRO-M-001: 0.092993 to 3.700000 seconds; 세계 최고의 감독이 / 오늘 너희를 왜 불렀는지 궁금하겠지?
- NCINTRO-M-002: 3.806000 to 8.046000 seconds; 멍청한 연기자들아! / 오늘은 쿵푸 카오스를 찍을 거다!
- NCINTRO-M-003a: 8.080000 to 11.000000 seconds; 주인공은 수수께끼의 / 닌자 일족과 싸우고,
- NCINTRO-M-003b: 11.000000 to 13.900000 seconds; 수많은 이들이 고통 속에 / 그림 같은 최후를 맞을 거다!
- NCINTRO-M-004: 14.506009 to 17.000000 seconds; 멍하니 서 있지 말고 / 연기를 시작해!
- NCINTRO-M-005: 17.066122 to 17.767664 seconds; 라이트!
- NCINTRO-M-006: 17.807664 to 19.300000 seconds; 카메라!
- NCINTRO-M-007: 19.463764 to 20.800000 seconds; 아니, 아니, 아니, 아니!
- NCINTRO-M-008: 20.846000 to 22.846000 seconds; 불을 켜라는 말이야, 멍청아!
