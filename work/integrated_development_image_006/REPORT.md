# Loading-logo cumulative development integration 006: prepared, not built

This directory contains a new create-only integration entry point. No ISO006 build or final build directory has been created. Candidate selection, native visual review, independent native verification and explicit parent build authorization are pending. Existing originals, ISO005, scripts and reports are untouched.

## Construction and evidence

The product is composed from the immutable original ISO, the exact three pinned ISO005 constituent assets and registered English loading-logo BC3 blocks. ISO005 is a comparison baseline, never the build source. Frozen ISO005 modules and their 1502-input pins are reused read-only; their fresh constituent check and full original-aware byte/file verifier run before selection integration. The original ISO identity is checked across all bytes.

The actual ISO005 XDVDFS tree resolves loader_en.group. Its identity, extent and metadata must match the original tree; its complete 204800-byte archive must match SHA256 64f9b0297bd53f3aaf6403e4eb9c2d7fe0fefc1775284e413fc6c1c0d574c1ca. No original absolute loader offset is applied without this baseline lookup and equality check. Candidate archives are reconstructed exclusively from the authoritative native validator's allowed 16-byte block writes. All headers, non-target textures, protected native blocks, decoded protected pixels, TM guard, bar and bottom remain exact. No resizing, relocation or metadata changes are allowed for loading.

Before image creation the complete combined source-first plan, append ownership, protected ranges, selection/evidence hashes and all input/tool pins are persisted. Overlap, source mismatch, protection violation, no-op, missing authorization, drift and output collision fail closed. The final verifier compares every byte to original plus registered writes and exact append data, reparses all 400 file and 23 directory identities, proves exactly four changed game files and 396 preserved files, and compares the complete result against ISO005 plus only the loading blocks. The complete original retained archive extents, 4321280-byte append and output size 3482644480 remain unchanged from ISO005.

No title video, HUD, LIVES, save-alias or 195-byte hook changes. All prior ISO005 limitations remain, except its historical statement that no image was inserted. No emulator, UI, focus, input, audio, process control, firmware transfer or game upload is used. Static integration does not establish loader acceptance, actual Hangul rendering, loading-bar runtime, locale routing, texture residency, full parser lifecycle, save compatibility, whole-screen layout or release readiness. This remains non-distributable development work.

## Commands and authorization

Run from the project root:

    python -B work/integrated_development_image_006/build.py --mode baseline

This performs read-only complete ISO005/source verification. No output is created.

Only after the parent supplies actual selected paths and accepted evidence, create a NEW selection JSON under this work directory. Required schema fields:

- schema: kungfu_iso006_selection_v1
- authorized_build: true, only after explicit authorization
- native_visual_review: accepted_for_development
- independent_native_review: PASS
- candidate_group and candidate_payload: actual project-relative native artifact paths
- visual_evidence and independent_evidence: project-relative actual review records
- pins: project-relative path to SHA256 mapping for every candidate/review file, build.py, work/loading_logo_patch_001/validate_native_candidate.py and source_and_roundtrip.json. Pin native converter, codec record and other supporting artifacts too.

Do not fabricate these values from pending status. JSON records gate execution but do not themselves grant permission. The parent must confirm the evidence and exact selection first.

    python -B work/integrated_development_image_006/build.py --mode prepare --selection work/integrated_development_image_006/selection.json
    python -B work/integrated_development_image_006/build.py --mode build --selection work/integrated_development_image_006/selection.json
    python -B work/integrated_development_image_006/build.py --mode verify --selection work/integrated_development_image_006/selection.json

Prepare and verify are read-only. Build refuses an existing build/poc_integrated_1010_006 directory. Failed builds retain their partial artifact for diagnosis and never publish a successful manifest. Do not delete existing outputs to force a rerun.

The intended artifact name is KungFuChaos_Integrated1010_Spacing2_Loading_Dev_006.iso. Its hash does not exist until a permitted build passes. Independent final-product verification is still required; reusing the previous verifier does not make the new producer independently verified.
