# Independent final ISO006 verification

**PASS_INDEPENDENT_FINAL_STATIC**. Runtime: **NOT_RUN**. No release, human art-approval or distribution claim.

Final: build/poc_integrated_1010_006/KungFuChaos_Integrated1010_Spacing2_Loading_Dev_006.iso

Size: 3,482,644,480 bytes. SHA256: a96bf80dd34d2c08b871c88513af5590d78145bdf605a903af7f4711375dc13b.

- Actual XDVDFS trees independently parsed: 400 files, 23 directories. All ISO005 filesystem metadata/allocation retained.
- Four files differ from the original: default.xbe, front_end_en.group, global_en.group, loader_en.group. Other 396 original files preserved.
- Every final image byte compared with ISO005 plus exact selected native archive. Only 29,748 bytes change, within 2,289 authorized native BC3 blocks. No unexplained prefix, padding, container, metadata, extension or tail change.
- Full inverse final-to-005 byte equality and SHA256 pass: 671a899a746aeb7471eec8987fd948b640193ee0d66e64049c2568989786779f.
- Complete original source SHA256 pass: 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2. Original-to-005 prior 62 changed prefix bytes and 4,321,280 appended bytes remain unchanged by this update.
- Exact final native archive/TXD/payload re-extraction matches selected codec002 assets. Independently reference-decoded pixels exactly equal selected native preview; all 1,807 protected blocks and 28,912 protected pixels preserved, alpha fully opaque.
- 13 in-memory negative controls rejected unexplained/missing writes, source mismatch, wrong final/native lengths and tails, JAM/native header changes, protected lower/TM blocks, padding mutation and wrong selected native bytes.
- Source, ISO005, candidate and final size/timestamps unchanged during full-image verification. All opened read-only. No GUI, emulator, user-input, focus, process-control or transfer action occurred.

Evidence: verification.json (whole image), native_preview_binding.json (actual final native pixels), verified_artifact_hashes.json (report/script identities). Preparation README/readiness files intentionally retain their earlier pending state; this final report supersedes that status.

Existing ISO005 development limitations remain. Native bitmap equivalence is not runtime loader/GPU acceptance, in-game readability, animation, save compatibility, gameplay or release approval.
