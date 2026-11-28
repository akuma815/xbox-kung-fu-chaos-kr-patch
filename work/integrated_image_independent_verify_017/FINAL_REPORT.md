# ISO017 independent artifact review

Status: PASS_STATIC_DEVELOPMENT_ONLY. Runtime NOT_RUN. Not a release candidate. Native corruption repair is not established.

## Exact reviewed output
- Path: build/poc_integrated_1014_017/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_017.iso
- SHA-256: 36322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4
- Bytes: 3486926848
- Actual comparison: ISO016 SHA-256 9a53b84d54257b8c881588e3e85dcf6080e0665edb0758e85daea743021e7abf, 3,486,906,368 bytes.
- Plan SHA-256: 80d64efec47ad4a1935938cf3bb88c80c80098e6516c9f2d9bab8a1e16858c3f
- Producer final seal SHA-256: d306c210943cac1b8d122f37fdd1f165b71caa8a2eb938ce017100f09029f59c
- Scoped selection SHA-256: 28562710f26a9bbb9aa45c23bc1c0363b38a37b85b8457a3b22d15033af8484d

## Independent evidence
The verifier does not import or run the producer artifact-validation implementation. It reuses the independently authored iterative XDVDFS parser from review016, derives the replacement directory writer and append graph directly from frozen015 evidence, and separately streams original source spans and frozen writes to reconstruct the full015 historical hash without creating015.

- Original source SHA-256 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2 was checked before and after.
- Full historical015 reconstruction exactly bfeed4ff4f7acf905463fdff8aed68e83199d6967f85980d86bdb1413564f16c, 3,494,893,568 bytes. This is reconstructed evidence, not a rerun against a present015 image.
- All 5781 original-region writers match independently derived planned preimages/postimages, remain ordered/nonoverlapping, and avoid original movie allocation and descriptors.
- Every untouched original span equals source. Full forward composition equals target hash; full inverse equals original-source hash. Appends are continuous, exact and end at exact EOF.
- Every byte before the new movie append equals actual016 except its eight-byte directory sector/size field. The sector remains unchanged; only movie size changes in that field.
- Complete source, actual016 and target trees independently parsed. Target has 423 entries: 400 files and 23 directories. All metadata other than the selected video's size matches actual016.
- All 399 other files match actual016 SHA-256. Thus fonts, code, assets and other videos are preserved. Global string member bytes are identical to016: 1,115 keys, 1,014 translated versus original, 101 held.
- Original movie allocation/slack bytes 3472615424..3478065152 and descriptor bytes 32768..67584 remain exact. Ancillary ISO PVD and its original volume count are preserved.
- Corrected movie is appended at 3482644480, length 4281505, with 863 zero pad bytes and EOF 3486926848. All rounded filesystem extents fit EOF and do not overlap.
- Reextracted movie SHA-256: 04a0962b2f8f3140b26b32fb86de6f195a070863fcdcc5324a7e17511689e4fc. It equals the sealed independently reviewed media byte-for-byte.
- All 5,993 retained input pins, including historical evidence, media source and audit packages, producer preparation/final seals, actual016 and target, matched before/after.

## Media binding and scope
The reextracted payload is bound to independent media PACKAGE_FREEZE SHA-256 50579fd23e74e95162345e7bc1fb023c60dc8e12351306d23206bea48ffd91ea and FINAL_AUDIT.txt SHA-256 313c8f500cbbaa0b29a8861691e3c95f451b684794ae65de19ceeeea634a1db5. That review established 209 explicit-padding ASF packets, all 627 compressed media objects unchanged, all 555 decoded video frames and 65 decoded audio frames identical, and 28 preserved/remapped index choices. No redundant decode was run here.

The bounded native-state model predicts zero stale-padding losses versus eight in unchanged 016. No runtime callback trace or native test establishes that this is the sole cause or that the reported corruption is repaired.

## Controls and history
Nine malformed filesystem controls rejected: both descriptor signatures, root directory EOF, zero-length name, overflowing file extent, overlapping allocation, directory node cycle, truncated movie extent, and malformed/overflowing name. The valid target parses successfully.

An isolated execution of only the producer historical-pin gate confirms the exact missing015/path/hash exception. Wrong015 hash, near015 name and any other missing file reject; present015 invokes strict hashing. This gate test does not substitute for independent full reconstruction and actual016 comparison above.

The 15 explicitly authorized retired ISO paths remain absent and are NOT_RERUN. Missing015 is not among those 15: its absence has unknown cause and is UNAVAILABLE_PREVIOUS_OUTPUT_NOT_RERUN, not authorized retirement. Neither015 nor any retired image was recreated.

All 11 files in original producer PREPARATION_v2_FREEZE match. Core Windows bytes SHA-256 a540603f5c28f828727cade66db5b964bf8b43c9baecc9260bfd4f1e9dd20ec6 match the original seal; earlier906824dd7be3c2b00ac7df4a50bb946b41f5156c393ece266a00bf8345510ca9 is exactly the LF-normalized text hash. Recorded adaptation diff exactly matches a freshly generated normalized diff from frozen016 core and reconstructs the identical AST. No unexplained post-seal core change.

The reviewer's first read-only run stopped on name/path manifest-schema variance before output reports; the correction and subsequent complete successful run are recorded. No source/artifact modification was involved.

## Limits and next verification
No UI, xemu, HDD, EEPROM, save, settings, installation, upload or old-file changes were performed. Writes are confined to this review directory. Native testing of card 2/frame 179, surrounding motion, every caption transition, final speech and normal skip/re-entry remains necessary under separately applicable authorization. Static success is not runtime quality approval.
