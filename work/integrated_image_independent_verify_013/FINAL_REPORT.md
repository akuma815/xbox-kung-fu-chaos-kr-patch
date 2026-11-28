# Independent integrated image013 verification

## Result
PASS_STATIC_DEVELOPMENT_ONLY. Final persisted ISO013 has been independently parsed, extracted, reconstructed and compared across the entire image. Runtime NOT_RUN; human art approval false; release_ready false. This is a non-distributable development artifact, not whole-game completion or approval.

- Artifact: build/poc_integrated_1010_013/KungFuChaos_Integrated1010_HUD64_BioNames9_Exit2_Dev_013.iso
- Bytes: 3482644480
- SHA256: 14006435e69fc6d7c171b49171d7665bae2b7feba50e2a302a31cde483518416
- Producer freeze: work/integrated_development_image_013/PACKAGE_FREEZE.json, SHA256 9d6ea9d3ef95e3610ab641a30749d8aed90a617763679fe2a388a35ae002c27c
- Immutable original SHA256: 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2
- Baseline012 and whole inverse SHA256: dd057f72c341a6f55a7c6aaffb0d0164eb2789caf004d1a165ddcff167b6d4d4

## Complete-image and cumulative boundary evidence
Original-prefix write replay plus pinned adopted cumulative append resources reconstruct012 byte-for-byte. Independently constructed013 container overlays then reconstruct every byte of finalized013. The whole inverse restores012 exactly; whole-image no-op and protected complement pass. No producer013 implementation was imported or executed. Existing independent generic parsers and source012 verification boundaries were reused explicitly, not treated as new independent discovery of older changes.

All 400 files and 23 directories were parsed. Every filesystem/directory entry, file extent, allocation and EOF remains exact012. Exactly 5,580 bytes change in global_en.group, scifi.level and scifi_closing_scene.level. All 397 other files are byte-identical012, including the XBE, all videos/signatures, SYSTEM content, fallback PNG and dojo bio-name group. Within global_en.group all members other than the two font ABCs, the two font natives inside the TXD, and strings.inf remain exact. All existing native headers, offsets and other texture payloads are preserved, including HUD 생명증가, 바보! and all earlier cumulative images. Cumulative differences from original comprise 8 files: default.xbe, dojo_deleted_scene_en.group, front_end_en.group, global_en.group, loader_en.group, loadfail/load_error_en.png, scifi.level, scifi_closing_scene.level. Original prefix differing bytes: 74984. This does not imply new runtime evidence for prior assets.

## New scope
- Two individually authored INF entries at offsets 50918 and 62268 replace 라이프 업 with 생명 증가. Complete extracted strings.inf equals the frozen120332-byte resource, SHA2561ed5b87b59763353371f8aa2f4742640e26c390e7be3ea122a3185d48e884a6a. Exactly20 bytes change; every other byte, including other translations and held entries, is unchanged012. No combat-lock text is added.
- SIMPLE997→998 and ORNATE611→612 records. Only U+C99D 증 is added, at allocation slots775 and387. Both ABCs grow24 bytes into independently checked existing zero-filled allocation space. Only their JAM size fields change; member offsets, group sizes, native atlas lengths and final file layout do not move. Every inherited24-byte glyph record including metrics/UV remains exact. All65536 lookup meanings except the newly supplied codepoint remain equal. Every inherited bilinear sample-support rectangle retains exactRGBA, and all pixels outside the new allocated cells remain exact.
- Both EXIT natives reproduce frozen 출구 assets exactly. All7 mips each are parsed and decoded independently through Pillow BC3. Every outside-mask RGBA pixel and every alpha sample matches the original; headers, inter-mip length fields and frame are preserved. Each native changes334 bytes. Mip5 encoding can differ while actual pixels remain identical; clean-reference pixels outside the edit mask are not a write authority. The2 native payloads are taken from distinct actual container members, not assumed interchangeable.

## Adversarial and visual checks
1475+32=1507 negative controls rejected missing overlays, overlapping ownership, stale source, old candidate, truncated/extended output, native/JAM/TXD/member headers, ABC/glyph edges, protected RGB, alpha, exact-mask violations, signature/filesystem/XBE/fallback and EOF mutations. 15 producer frozen resources were independently rehashed; all component/prior verifier pins remained unchanged before/after.

Inspected both actual-pixel door plaques and SIMPLE/ORNATE 증 crops. actual_persisted_phrase_STATIC_ONLY.png is rendered from ABC/native files extracted from final013 and visibly reads 생명 증가 in both fonts. The complete-door mip0 plaque reads 출구 at static native scale. Lower mips do not establish whole-syllable readability; these specimens do not prove game scaling, placement, route reachability or human typography approval.

## Runtime boundary and next authorized verification
No UI, emulator, input, disk mounting, live/original HDD, EEPROM, title-video changes or uploads were used. The six-name frozen cache context remains a conditional starting point only: global_en.group, loader_en.group, front_end_en.group, dojo_deleted_scene_en.group, scifi.level and scifi_closing_scene.level. work/exit_cache_baseline_check_001/REPORT.md SHA256c27368433e4931a1123d78130c75d243251661545dd9939461949335e6c5c89f was checked, not the disk. That baseline was never mounted here. A later authorized run must use a fresh isolated copy, establish actual source/cache identity and residency, and observe the affected INF/font and two EXIT consumer paths plus relevant transitions. Neither source-route identity nor scics_exit actual consumption is proved by this static pass.

## Reproduction
Run verify.py, then final_pass.py using the frozen producer_authorization.json, then supplement.py. Each only writes this verifier directory. verification.json records complete per-file hashes and all primary controls; preparation.json records independently checked components; supplemental.json records additional controls and producer pins. The producer package remains marked independent review pending because it is frozen; this external report supplies the independent result without modifying it.
