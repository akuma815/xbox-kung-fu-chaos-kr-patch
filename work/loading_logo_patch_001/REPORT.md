# Korean loading-logo technical plan 001

## Outcome and claim
Technical source plan and unchanged roundtrip PASS. No edited image, native replacement, build, ISO, video, emulator action or runtime proof was produced. English replacement only. Original ISO005 and all prior files are untouched.

## Reference
original_loading_logo.png is an exact 31,531-byte copy of work/graphics_text_population_002/decoded/080_002_load_back.png.
PNG SHA-256: ab7eaccaa8e642951afd942d29082746b2ebd68b0875f5d969b976b30712f35e.
RGBA SHA-256: 601cb2568fcc9f3a39b45233e42b66add836cb5a5272163d98923dd0419cd58e.
256x256 RGBA, every alpha=255. Visually inspected original.
Library upload succeeded; file_00000000447881f5937f0a1f1e72944f and libfile_fde3_f-c9af4ec071c481919abc73dd065cbf39_e1904f4550408191bf522d7d372537a9. Complete official response in library_reference_identity.json. Official apply-xattrs helper failed because Windows Python has no os.setxattr. No claim that xattrs were applied. Sidecar retains identity; do not repeat upload. This is an intermediate image reference, not a final edited result.

## Candidate canvas and protection
Use original as imagegen reference. Produce a 256x256 opaque image; do not resize, crop, reinterpret alpha or add margins. All coordinates are half-open, origin top left.
Editable development envelope: [0,0,256,144), excluding TM guard [224,80,244,92).
Protect every pixel y>=144, including complete loading frame and lower black area. Protect TM guard verbatim.
Source has exactly three 4-connected nonblack components:
- Logo lettering/shading: 18,939 pixels; [0,0,256,144).
- TM: 105 pixels; [225,82,241,90).
- Bar: 4,290 pixels; [11,156,244,180).
The inspected envelope contains only original logo, its shading, black canvas and separately guarded TM; no other protected artwork was identified. Black canvas is an explicit candidate comparison reference, not a recovered background hidden behind lettering. The entire English ink support is NOT a stencil for new Hangul; surrounding black canvas within envelope may change for layout.
TM guard contains 107 nonblack pixels: TM plus TWO neighboring original logo-edge pixels at x224/y90..91. Those two pixels also remain exact. A creative candidate must accommodate the retained fragment, not erase it. This can affect quality; review before selecting.
Do not use an imagegen result as final native pixels without deterministic protection/comparison. Generation may drift outside its prompt; restore source protection at composition stage and independently verify it.

## Native/storage boundaries
Original source ISO identity inherited: 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2. Full ISO hash not recomputed. Relevant archive bytes and headers were reread from original ISO.
EN loader_en.group: ISO [339582976,339787776), 204800 bytes.
Archive SHA-256: 64f9b0297bd53f3aaf6403e4eb9c2d7fe0fefc1775284e413fc6c1c0d574c1ca.
One JAM member loader_en.txd: archive offset 2048, size201128, ISO339585024.
TXD SHA-256: ba72eb6b125b6218353e18a9a5d86639e91b235f4e78dd86fbbda1638a20d999.
Texture ordinal2 load_back: native chunk [135452,201116), struct [135476,201104), struct size65628.
Struct SHA-256: 71b1d17bdf233b648c05b8218bb7ee7f4ec5130addfd2548566dd216de6d62cc.
Payload: TXD [135568,201104), archive [137616,203152), original ISO [339720592,339786128), length65536.
Payload SHA-256: 796a1c32f9af78d166a867fc7069a1faab9902076fb09fee069c48a2afa6b0c1.
Platform5 Xbox format15 BC3/DXT5, one mip, 256x256, row-major64x64 blocks. Preserve all headers, names, native chunk extension bytes, sizes, fields, ordering, other textures and archive padding. No relocation/growth is necessary or permitted by this plan.
JAM declared member position equals sequential-loader position; all three loader locale archives are204800 bytes with one201128-byte TXD at2048. Directory/payload tail alignment retained.

## BC3 and expected writes
Each 4x4 block uses16 bytes. Selected envelope and guard are block-aligned: 2289 editable blocks, 1807 protected blocks. Exact index lists in source_and_roundtrip.json. Whole-image recompression is forbidden because it can change protected bytes/pixels.
Future native conversion must encode the selected image with a pinned encoder/version/options, take ONLY permitted block payloads, and preserve all other original blocks verbatim. Alpha must decode to255 throughout. Codec quality and source-to-native appearance need separate review. An unchanged image request must bypass recompression and return original native bytes.
The native payload validator checks length, protected bytes, protected decoded pixels, opaque output, exact source archive, single-writer per changed block, unchanged container extents, and full-diff explanation. It constructs the hypothetical derived archive in memory only; it writes no game data.
Before any final product merge, register the entire logical block write set against immutable expected source. Fail atomically on source mismatch, overlaps, unknown fields, out-of-range or protected writes, unregistered differences, overflow, changed length, appended tail or truncation. Preserve ISO005 as baseline input; resolve the EN archive through that exact artifact's directory rather than assuming original ISO placement. Re-extract final output and compare the member/headers/protected bytes; verify entire final diff including filesystem metadata under the project's existing product-build rules. Do not silently apply original-ISO offsets to a later ISO.
No modified compressor/native output was created here.

## Roundtrip evidence and denominator
verify_source_roundtrip.py rereads all EN/DE/FR loader source archives, validates TXD/struct hashes, decodes native payload and matches original RGBA; splits/reassembles every one of4096 original blocks, reinserts into preserved TXD then JAM, and asserts exact bytes and decoded pixels. All three locales PASS.
This establishes the lossless pass-through and fixed-size replacement-container route, NOT a PNG-to-BC3 encode roundtrip or general TXD support. All non-target bytes are preserved, not independently interpreted.
validate_native_candidate.py --self-test: unchanged payload accepted, protected native-byte mutation rejected, truncation rejected, appended tail rejected. Tests do not constitute a product build or runtime verification.

## Sharing, selection and consumer limits
EN/DE/FR load_back structs and decoded pixels are identical but separately stored. Only EN is selected for Korean development. Do not replace DE/FR or infer that all locales and loader screens should change. Other textures within the EN TXD are protected.
Original XBE hash rechecked: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
Native range0x1a11ae..0x1a127a is recorded with raw bytes, hash, complete disassembly coverage. load_back name atVA0x2dbcf0 is put in a descriptor; object construction call0x387c0 yields object stored at+0x34; nested geometry receives256x256. Existing normal JAM loading trace shows sequential member reads and type4 TXD dispatch. Source archive satisfies those constraints.
This does NOT complete the exact locale-selection, deserialization/residency, GPU upload, final draw or every reuse path. No all-consumers or runtime claim. Paused title-video work is unrelated and untouched; main-menu heading uses localized text, not this image.
Pending after selected candidate: finish needed static consumer links, adopt pinned BC3 conversion, native visual review, protected-byte and final product verification, then separately authorized runtime evidence of actual loading screen/bar behavior and unchanged routes. Without those, development-only, not release eligible.

## Reproduce
From project root:
python work/loading_logo_patch_001/verify_source_roundtrip.py
python work/loading_logo_patch_001/finalize_plan.py
python work/loading_logo_patch_001/validate_native_candidate.py --self-test
The second command applies the explicit candidate-envelope policy and records additional source evidence after the first creates the no-op report.


## Workflow revision 002
The source verifier now writes source_roundtrip_raw.json ONLY, with no candidate policy. finalize_plan.py is the sole adopted policy producer, writing source_and_roundtrip.json with policy ID loading_logo_en_envelope_v1 and raw-source-evidence hash. Native verifier rejects missing/stale policy, guard bounds or block membership. Prior scripts/report/manifest are preserved under superseded_workflow_001; workflow_revision_002.json binds their hashes. Run raw verification then policy finalization then native validation. There is no alternative y<148 policy.
