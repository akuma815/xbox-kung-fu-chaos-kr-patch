# ISO016 development diagnostic build

Status: PASS_STATIC_DEVELOPMENT_ONLY. Native runtime NOT_RUN. Reported ISO015 movie corruption remains unresolved. Not a release candidate or distribution output.

## Exact artifact
build/poc_integrated_1014_016/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_016.iso
Bytes: 3486906368
SHA256: 9a53b84d54257b8c881588e3e85dcf6080e0665edb0758e85daea743021e7abf
Write-plan SHA256: b69ebb15183bb1b40366d354c34d71bb7ef6e8e0fe9059599f2b21a109477b75
Builder SHA256: e4ed327e256d6cedc3578b4eac6e73e0c3eb447faaef99ee32a4ab14da0ec107
Authorization SHA256: 2816f48e3bf658e3d47a8cde414f15b701cd76ae341018ca62807296338a47ab

## Construction and provenance
The immutable original plus identified source-derived assets and frozen final source write graph are the construction inputs. ISO015 was only hashed and read for comparison; no ISO015 bytes entered construction. The preparation package freeze is a4f556734e72d007e523973e6aaba3c92ed9b2c29e2d841092a7baffb01c8e28. Its sealed builder was copied with exactly one output-path line changed, verified by exact reverse substitution; ADAPTATION.diff and PREPARATION.json retain this evidence. RETENTION_POLICY.json and negative-control script are exact copies.

run_authorized.py adds pinned approval, independent-media evidence and adapted-builder identity checks without changing construction. All 5764 retained identities were rechecked after persisted verification. The 15 explicitly retired comparison images remain absent; eight historical graph references remain RETIRED_NOT_RERUN. None was reconstructed to disk.

The exact selected video is work/nc_intro_microsoft_tail_dummy_002/nc_intro_microsoft_wmv8_tail7.wmv, 4261025 bytes, SHA256 68dc6e83cf45b153542a999aaac4f7f2f5d10f81884364a4929adb5ef471d36d. Only its final filesystem reference and append payload/padding differ from the frozen015 composition. Original video allocation is retained unchanged. Final sector padding is 863 zero bytes.

## Completed checks
- Complete source-to015 graph reconstruction in memory exactly matched bfeed4ff4f7acf905463fdff8aed68e83199d6967f85980d86bdb1413564f16c. No reconstruction ISO was emitted.
- Candidate and reopened persisted ISO passed complete source forward, inverse, complement, exact EOF, append continuity/content, zero-padding, protected source allocation/descriptor and full filesystem reparse checks.
- All 423 filesystem nodes, including 23 directories and 400 logical files, passed. Exact video re-extraction matched the selected payload. Separate verify_persisted.py directly compared all 399 non-video files and metadata against current retained015, not merely cached hashes. All inherited 1014 strings, font, HUD, biography, exit, fallback and code bytes remain unchanged.
- Independent implementation in verify_persisted.py checked every source-prefix chunk and its inverse against immutable source; all append hashes and exact EOF passed.
- Thirteen corrupt graph/parser controls rejected duplicate/overlapping writers, protected old-video writes, wrong sector/size fields, append gaps, truncated EOF, changed payload, nonzero padding, bad source preimage, damaged signature, out-of-bounds/overlapping extents and directory cycles. Positive graph/parser controls passed.
- Rechecked all 15 retired paths absent after emission and persisted comparison. Original, retained015 and all pre-existing artifacts were preserved.

## Evidence limits and runtime handoff
Independent media review is sealed by manifest 0c70b8220b06ae86806ce37e726a17353c0dc39679091aa5f456fdd6b0e13845. Its TAIL_ADDENDUM authorizes the technical classification as offline-qualified controlled comparison diagnostic only; the separate parent selection authorizes this build.

There are 555 real decoded pictures and seven terminal all-skip packets, 562 total video packets. All 693 approved presentation positions retain the conditional sample-hold schedule; there is no claim of 693 physical frames. Native middle holds, terminal skip interpretation, exact end-of-video hold, audio drain, transition, skip/re-entry and corruption fix remain unverified. Original WMA/PCM preservation and all nine approved caption transitions rely on the pinned independent media evidence and byte-identical ISO re-extraction.

RUNTIME_CHECKLIST.json records all actual target checks as NOT_RUN. Separate final ISO reviewer is pending and may report independently without modifying this sealed package. No UI, xemu, playback, HDD, EEPROM, save, settings, installation or upload action occurred. The active user-save disk was never accessed. Writes were confined to this new work directory and the new ISO016 build directory.

## Reproduction
Python -B work/integrated_development_image_016/run_authorized.py --approval workspace/text/translation/nc_intro_iso016_development_selection_001.json --approval-sha256 2816f48e3bf658e3d47a8cde414f15b701cd76ae341018ca62807296338a47ab --emit --report build_result.json

All destinations are create-only. Existing final outputs must never be overwritten; rerunning at these existing names intentionally fails. The separate persisted comparison command is python -B work/integrated_development_image_016/verify_persisted.py, also create-only for its report.
