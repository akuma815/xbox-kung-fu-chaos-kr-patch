# Independent ISO015 final static verification

PASS_STATIC_DEVELOPMENT_ONLY. Runtime NOT_RUN. Release candidate false; release eligibility false. This is a non-distributable development artifact.

## Exact artifact

build/poc_integrated_1014_015/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_015.iso
Size: 3,494,893,568 bytes.
SHA256: bfeed4ff4f7acf905463fdff8aed68e83199d6967f85980d86bdb1413564f16c
Producer package freeze: 3e21fd6ee10be5d2e77edb0594b90a1b4fbf80f859a4dbebee4114f7270f0ea2
Producer builder: d7ac077702cecfd504d39db18fd1c82ea6671187f77ac11f6a2103f097742885

## Independent method and coverage

No producer or previous verifier code was imported or executed. verify_v2.py independently parses XDVDFS, sector-rounded ownership, JAM members and UTF16LE INF records. It streams every byte of the original, ISO014 and ISO015 through separately implemented forward and inverse transformations. It reuses the previously independently verified, frozen ISO012 source write plan and adopted appended assets, independent ISO013 delta and independent ISO014 delta within their established applicability, then independently derives the ISO015 relocation from the approved native payload and source directory entry. This establishes current graph identity and complete source reconstruction, not fresh rediscovery of all inherited artistic or reverse-engineering decisions.

All 5,752 frozen input identities match before and after verification. Source identity and full inverse: 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2, 3,478,323,200 bytes. ISO014 reconstructed identity and full inverse: 0be0e23a3783a11c7baa636680d16bee37fe45bca0017ab57d5f5892b18be307, 3,482,644,480 bytes. Source-first ISO015 reconstruction equals the final artifact hash above. Complete source prefix, inherited appends, new payload, padding, no-op and EOF checks pass. The ISO015 producer source-write plan is additionally checked against the complete original-prefix result, and its inherited writes/appends are equal to ISO014's plan.

All three complete XDVDFS trees contain 400 logical files and 23 directories. Every file is hashed from its parsed extent in all three images; tree links, names, entry locations, bounds, and unique rounded extent ownership are checked. ISO014 to ISO015 changes exactly video/nc_intro_en.wmv. Original to ISO015 changes nine files and preserves 391 logical files. Every other file's entire contents and metadata remain identical to ISO014. Full per-file hashes, trees and extents are in verification.json.

The complete final global_en.group and strings.inf equal the independent ISO014 expected outputs. Fresh parsing finds 1,115 original and final keys, exactly 1,014 changed values and 101 source-exact held values. No new strings, fonts, HUD, biography, exit, fallback graphic, title movie or other media changes occur in ISO015.

## Relocation and protected bytes

Original nc_intro_en.wmv node: 3,292,424,584. Only its combined eight-byte little-endian sector and logical-size fields at node +4 and +8 change. New sector 1,700,510; offset 3,482,644,480; logical size 12,248,429. The exact payload SHA256 is 0f33ed6c4d44a794e13cf6d83c3f217c6b950ee5fd85b3aec91dfbfaed400b39. All 659 appended alignment bytes are zero, ending at the exact ISO015 EOF.

The complete original video allocation [3,472,615,424, 3,478,065,152), including logical 5,448,871-byte video and slack within the 5,449,728-byte allocation, remains original-exact. All unrelated bytes are covered by the full source and baseline comparisons, rather than sample checks.

The original 32KiB ancillary descriptor region remains byte-identical. Its empty ISO9660 root/path fields and original volume-space geometry are preserved. This supports the bounded XDVDFS consumer claim only; it does not assert universal ISO9660 navigation, tool/device compatibility or Xbox playback.

## Exact final consumer evidence and human approval boundary

All ten code ranges in work/nc_intro_runtime_route_002/evidence.json match original and actual final XBE bytes and their recorded hashes. The five recorded FES files (mainmenu, storydemo, storycharacter, storydetails, gameoptions) are re-extracted from original and final JAM archives and match their recorded source hashes. All eleven previously recorded file-handle/dynamic-size loader ranges also match original and final XBE bytes.

The source-supported route is Main menu -> Ninja Challenge -> storydemo.fes -> video/nc_intro -> storycharacter.fes. The actual final IDS_MAIN_MENU_BUTTON_STORY value is “닌자 챌린지”. This is not the startup title movie. Seen/save gating, re-entry, actual B/back behavior, natural EOF, skip/input transitions and decoder/buffer/throughput behavior remain unverified runtime conditions. Prior six-file cache checks do not establish WMV cache selection or absence. No HDD was read.

Approval record SHA256: 38be9723f39eb6fcb74c142a1847ae22d782e815c27939897546feeb895f72b0. Approval covers the exact MP4 version2 Korean wording, timing and presentation of eight groups/nine displayed cards. It does not establish a verified English transcript, human approval of native WMV lossy quality, target playback, blanket deployment or release. Historical evidence remains unchanged.

## Negative controls and write boundary

Fourteen in-memory corrupt-input controls reject: changed sector, changed logical size, changed protected directory name, old video mutation, ancillary descriptor mutation, unrelated source-prefix mutation, duplicate writer, truncated payload, nonzero padding, truncated EOF, overlapping extent, out-of-image extent, directory cycle/bad node pointer, and damaged XDVDFS signature. The last four use the real independent parser on read-only overlays of the actual final image. No source or product image was mutated to run these controls.

Only this new independent verification directory was written. No UI, xemu, input events, HDD/EEPROM access, original or previous-build writes, installation, upload or distribution occurred. verify.py is a retained initial checker draft that stopped on its overly narrow local path guard before creating result files; verify_v2.py is the completed check. This package is create-only: do not rerun into this sealed directory. To repeat, create a new authorized verification directory with the same project-relative depth and copy the verifier there; it creates new evidence exclusively.

The completed package is a static development baseline only. Exact-image runtime, native quality/presentation review, lifecycle/cache/input behavior, broader localization closure and distribution/application gates remain open. This PASS does not authorize runtime or release.
