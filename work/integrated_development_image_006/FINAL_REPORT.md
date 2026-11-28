# Integrated loading-logo development ISO006

## Completed artifact

- Path: build/poc_integrated_1010_006/KungFuChaos_Integrated1010_Spacing2_Loading_Dev_006.iso
- SHA256: a96bf80dd34d2c08b871c88513af5590d78145bdf605a903af7f4711375dc13b
- Size: 3482644480 bytes
- Status: PASS_STATIC_DEVELOPMENT_ONLY. Non-distributable; not a release candidate.
- Runtime verification: NOT_RUN.

The parent authorized building after native appearance selection and independent actual-container verification. This is development implementation judgment, not human art approval. The originally rejected candidate_002 was not used. Selected candidate_002_codec002 loader_en.group SHA256 is 5aab5eae35c6bb34c8521b8ca6dafacd83bcd69d43623e4077161e0aaa6fed7f. selection.json pins the exact native payload, container, preview, visual selection, independent checks, independent block-write set, source artwork and converter records.

## Complete static checks

The build was composed from immutable original source SHA256 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2, not from a patched ISO. Frozen ISO005 constituent reconstruction and complete original-aware verification passed first. ISO005 remains SHA256 671a899a746aeb7471eec8987fd948b640193ee0d66e64049c2568989786779f.

The complete output is byte-for-byte equal to original plus its persisted source-first write plan and exact 4321280-byte append. It differs from original in 29810 prefix bytes: ISO005's existing 62 changes plus 29748 loading bytes. A separate complete stream comparison proves that ISO006 differs from ISO005 only by those 29748 loading-logo bytes in 2289 registered blocks. All 400 file identities, 23 directory identities and final filesystem metadata are identical to ISO005. Exactly four files differ from original: default.xbe, front_end_en.group, global_en.group and loader_en.group. The other 396 files are byte-for-byte unchanged.

The loader group remains 204800 bytes at the sector and offset resolved by the actual ISO005 directory parser. No new relocation, file growth, directory rewrite or tail is needed. The product gate reconstructs the complete loading archive from original source and compares every registered block with the independent verifier's write set. Protected 1807 blocks, TM guard, loading bar, lower canvas, other textures and headers remain original. The exact original three constituent outputs and append geometry remain intact.

Only English load_back loading logo changed; other HUD images and title video remain original. No LIVES or 195-byte alias change. All inherited ISO005 limitations remain applicable except its historical statement that no image was inserted. No GUI, emulator, focus/input, audio, process control, game upload or firmware transfer was used.

## Reviewable outputs and reproduction

The build directory contains expected_writes.json, frozen_pins.json, verification.json, manifest.json and NON_DISTRIBUTABLE.txt. The complete baseline filesystem entries and all file hashes are retained in these records. The create-only build refuses an existing output directory and may not be rerun by deleting outputs.

Read-only reproduction from the project root:

    python -B work/integrated_development_image_006/build.py --mode verify --selection work/integrated_development_image_006/selection.json

The separate test_faults.py exercises the production verifier with simulated read corruption and writes only its report corruption_tests.json; original and final media are never changed. Its report, when present, gives the exact tested cases and test-code identity. These are same-author tests. Independent final-product verification is a separate task and is not implied by the independent native-input review.

## Remaining acceptance boundaries

Actual loading-screen rendering, loading-bar behavior, locale routing, texture residency/upload, full parser allocation/lifetime, GPU size acceptance for inherited fonts, save compatibility, whole-screen layout and whole-game completion remain unverified. Native bitmap visual selection and full static byte proof do not establish those runtime or quality claims.

REPORT.md and preparation_checks.json are preserved as historical pre-build preparation records, not current artifact status.
