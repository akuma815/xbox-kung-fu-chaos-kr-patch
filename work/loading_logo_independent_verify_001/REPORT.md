# Independent loading-logo verification 001

Source and checker preflight PASS. Final modified candidate not yet tested.

Files: verify.py (read-only; prints JSON only), source_checks.json, component_checks.json.

The checker rereads source configuration, recomputes the full original ISO SHA-256, traverses the actual XDVDFS root directory, parses the JAM member record and walks bounded RenderWare chunks without importing any project producer or validator. Source TXD and native payload hashes are pinned. Derived offsets agree with the existing plan. All source files and ISO005 remain untouched.

Adopted envelope is y<144 excluding [224,80,244,92). Derived index set has 2289 editable blocks and 1807 protected blocks. The protected-pixel denominator is 28912. Independent connected components match the original plan; the guard contains 105 TM pixels plus exactly the two source logo-edge pixels (224,90) and (224,91).

No-op covers every one of 4096 BC3 blocks, complete 201128-byte TXD and 204800-byte JAM, and decoded RGBA identity. It is pass-through, not PNG decode/re-encode. Nine negative controls reject protected lower-block change, protected TM block change, unrelated texture change, native header change, JAM header change, archive padding change, truncation, appended byte, and allowed-block nonopaque output. An allowed opaque color mutation is accepted as a positive control.

Final invocation from project root:
python work/loading_logo_independent_verify_001/verify.py --jam CANDIDATE_GROUP --txd CANDIDATE_TXD --payload CANDIDATE_BC3 --require-change

--jam is mandatory for final verification. Optional TXD/payload arguments are compared against the actual submitted JAM's re-extracted members. Output checks full container differences, all headers/other textures/padding, protected native blocks, every decoded protected pixel, whole-image opacity, dimensions, format and lengths. No source/build/game files are written. Redirect JSON only into this verification directory.

## Weaknesses and limits

- The existing verify_source_roundtrip.py overwrites source_and_roundtrip.json using stale guards (y<148, TM ending y96) and without the final block_plan. The finalized JSON uses the adopted y<144 / TM ending y92. Therefore running that documented script alone is not a reproducible final-policy check. A later finalize_plan.py stage is required; do not silently treat intermediate JSON as adopted policy.
- The prior validate_native_candidate.py checks a hypothetical archive it constructs from a payload. It does not establish that producer-written TXD/JAM files match it. This independent checker requires the final JAM and reconciles companion files.
- Decoding uses installed Pillow, as the plan does. Parser, region logic, diff validation and negative controls are independent of producer code; this is not an independent BC3 decoder implementation or hardware decoder validation.
- Static file validation cannot approve Hangul appearance, lossy encoding quality, the retained logo-edge fragment, actual renderer selection, TM appearance in context, or loading-bar behavior. Consumer-chain/runtime gaps remain. No UI, focus/input, emulator or desktop interaction occurred.
- Source ISO integrity was recomputed in full. ISO005 was neither read nor modified; no claim of full final-product ISO validation, source-to-ISO merge coverage or release readiness follows.

## Follow-up pipeline review

The raw evidence / adopted-policy overwrite issue is now fixed: verify_source_roundtrip.py writes source_roundtrip_raw.json only, and finalize_plan.py creates the adopted policy with ID loading_logo_en_envelope_v1. The earlier finding above describes the superseded version.

Read-only review of work/loading_logo_native_001/build_native_candidate.py finds its fixed-size original block preservation, exact composite no-op bypass, pinned codec binaries and versions, repeat-encoding determinism test, and second BC3 decoder comparison appropriate for isolated development. No candidate was built or selected in this review.

Remaining checks: revision02 must already place all desired lettering above y144 after square full-canvas downsampling, since restoration replaces lower pixels instead of relocating the logo. Review protected composite and decoded native appearance for clipping, lossy ringing/edge changes and the retained source fragment. No explicit encoder-quality threshold is enforced. Producer source discovery still uses first ISO glob and plan offsets, with hardcoded TXD span; final independent actual-output check resolves source via config and directory and validates actual structure. Existing authoritative validator uses assert for several policy/source/full-diff checks, so optimized Python is not a supported invocation. Independent checker uses explicit ValueError guards. Full actual-output no-op pipeline execution has not been observed by this reviewer.

## Actual emitted no-op verification

PASS: independently checked all three emitted files in work/loading_logo_native_001/no_op_source_001, not an in-memory surrogate. Evidence: actual_noop_checks.json. Original whole ISO hash was freshly recomputed again as 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2. Directory and structures were independently traversed. Actual output JAM has ZERO changed bytes and ZERO changed BC3 blocks. Companion TXD and BC3 files exactly match its re-extracted contents. Decoded RGBA is source-identical, 256x256, all alpha 255.

Exact identities:
- JAM: 64f9b0297bd53f3aaf6403e4eb9c2d7fe0fefc1775284e413fc6c1c0d574c1ca
- TXD: ba72eb6b125b6218353e18a9a5d86639e91b235f4e78dd86fbbda1638a20d999
- BC3: 796a1c32f9af78d166a867fc7069a1faab9902076fb09fee069c48a2afa6b0c1
- Decoded RGBA: 601cb2568fcc9f3a39b45233e42b66add836cb5a5272163d98923dd0419cd58e

Producer pipeline now explicitly rejects optimized Python, uses the exact expected source filename and size instead of first glob, and parses the JAM member boundaries. These supersede the corresponding previous concerns. It still inherits full-source hash and archive position from the source plan rather than independently walking XDVDFS; the independent check above supplies the fresh whole-source and directory evidence. Descriptive RGB error statistics are now present, correctly not called a quality threshold. No modified image candidate has yet been checked, so lossy appearance/fit and runtime limitations remain open. No producer outputs were changed.

## Rejected candidate002 codec investigation

Candidate002 remains rejected and unselected. Independent palette analysis of its 2289 editable blocks finds 2286 of 36624 pixels using a stored RGB index that is not the nearest palette color under squared RGB distance. Reassigning indices while holding endpoints fixed would reduce calculated RGB SSE from 20914347 to 11246721, approximately 46 percent. At (112,88), input RGB(30,47,34) maps to emitted palette index0 RGB(255,199,0), whereas index1 is RGB(0,4,8). See codec_index_diagnosis.json. This establishes observed non-nearest selection / quality loss, not a confirmed encoder-library defect: heuristic or dithering choices have not been excluded. No artwork, payload or producer output was modified.

Independent handcrafted format tests: test_bc3_layout.py and bc3_layout_tests.json. All 22 cases pass Pillow expected pixels, covering RGB565 endpoint packing, both endpoint orders, equal endpoints, every row-major 2-bit color index slot, opaque alpha including alpha-index7, alpha explicit zero/255 mode, and a 2x2 block traversal. Tests expose a concrete limitation in texture2ddecoder 1.0.6: with c0<c1, it decodes color index2 as half-interpolation and index3 as black, instead of BC3's mandatory four-color interpolation. For opaque c0=0,c1=65535, indices 0,1,2,3 yield grayscale 0,255,127,0 in that decoder versus expected 0,255,85,170 and Pillow. Equal red endpoints also misdecode index3 as black. Thus agreement on the current candidate is not proof of general BC3 decoder correctness. Corrected encoder should canonicalize unequal endpoints to c0>c1 and remap indices 0<->1,2<->3; equal endpoints should use index0/1 only if relying on this second decoder. Full standards validity is separate from that decoder's compatibility.

Official format references: https://learn.microsoft.com/en-us/windows/win32/direct3d10/d3d10-graphics-programming-guide-resources-block-compression and Khronos Data Format specification BC2/BC3 sections https://registry.khronos.org/DataFormat/specs/1.4/dataformat.1.4.pdf . BC3 color always uses the four-color mode irrespective of endpoint ordering; alpha has independent interpolation rules. These are format references, not evidence that the specific Xbox GPU rendering path has been observed.

Additional corrected-encoder tests recommended: black/bright two-color checkerboard, one-pixel bright contour on black, input colors exactly matching all four RGB565 palette entries, equal-endpoint constant blocks, deterministic repeated runs, endpoint-swap/index-remap identity, opaque alpha throughout, protected-source block identity and full independent actual-container diff. Verify nearest assignment with the quantized emitted endpoints, not ideal unquantized endpoints. Rank quality within each block and review worst-error locations as well as global means.

## Final isolated development candidate: PASS

Verified actual files in work/loading_logo_native_001/candidate_002_codec002 using current independent verify.py plus bc3_reference.py. Evidence: final_candidate_checks.json and final_write_set.json. All 2289 allowed BC3 blocks changed; 29748 actual bytes differ, fully explained by 2289 nonoverlapping source-bound 16-byte writes (36624 registered bytes). Producer expected-write records exactly match independently derived source/final bytes. All 1807 protected blocks, 28912 protected pixels, other textures, all metadata and padding remain exact. Complete actual TXD/JAM and companion payload agree. Dimensions remain 256x256; alpha is 255 everywhere. All nine mutation controls reject; positive control and full no-op pass.

The fresh pure-Python standards-based BC3 decoder implements RGB565 unpacking, unconditional four-color interpolation and independent alpha interpolation/indexing. It passes the 22 handcrafted layout cases and matches final Pillow output EXACTLY (maximum channel delta zero). Final native preview PNG decodes to those same pixels. The flawed texture2ddecoder is not relied upon by this checker. Protected originals contain 1442 reversed-endpoint blocks, zero equal blocks and 365 greater-endpoint blocks, with no reversed blocks using interpolated indices. All original source pixels retain hash 601cb2568fcc9f3a39b45233e42b66add836cb5a5272163d98923dd0419cd58e; prior source hashes are unaffected. Final full payload has 1442 reversed, 883 equal, 1771 greater blocks, with no reversed/interpolated or equal/index3 use.

Pinned candidate identities suitable for downstream development-build input:
- loader_en.group: 5aab5eae35c6bb34c8521b8ca6dafacd83bcd69d43623e4077161e0aaa6fed7f
- loader_en.txd: 2bf3592980d4615e505fa6b56ec4a522d0caf87241b4c0bfd8ffd2080c0258a5
- load_back.bc3: bab50803e837b1ead7cd37aa23734c849435b964b8f34b83b76ac20cbbc29693
- native_decoded_256.png: d71133e814c4109be488a95369c2d446acb7a3dcfeaf25d353551341626b8cb4
- decoded RGBA: 5ef3a6b4fed752249c698f6b9afdd967bca3a25bc02f02ceac6d9afc0f5bc756
- producer verification.json: beccf4e921b24c41a3323f2f2c84f9c05d9a5cf03d73c9f53d5bf7e02640c175

Parent reports selecting appearance for development; this report establishes static integrity, not creative approval or gameplay. Runtime NOT_RUN. No ISO006 was produced or validated here, and ISO005 was untouched. A downstream ISO build must resolve its own directory/member placement, enforce these source-bound writes, preserve all unrelated differences, and independently re-extract/check final output. No release eligibility is implied.
