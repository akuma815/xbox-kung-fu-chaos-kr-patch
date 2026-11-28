# Independent final development image verification

Result: PASS_INDEPENDENT_FINAL_ARTIFACT_STATIC_ONLY.

Verified final image: build/poc_integrated_1010_005/KungFuChaos_Integrated1010_Spacing2_Dev_005.iso
SHA-256: 671a899a746aeb7471eec8987fd948b640193ee0d66e64049c2568989786779f
Size: 3,482,644,480 bytes.
Immutable source SHA-256: 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2

The standalone verifier imports only Python standard-library modules. It does not import, execute, or reuse the producer or its checker. Format specifications and declared input selection were inspected as evidence; implementation and actual final-product reconstruction are independent.

- Parsed both complete XDVDFS trees, including exact identities, metadata, bounds, tree nodes, directory references, and sector ownership. 400 files and 23 named directories (root additional), exactly three changed game files, 397 byte-identical files.
- Read actual final archive bytes from ISO filesystem extents, not just external files or manifest claims. Reconstructed global 58-member archive from original plus five declared replacements, preserving 53 members raw. Reconstructed frontend 109-member archive from original plus 11 declared spacing2 replacements, preserving 98 raw. All final archive bytes, member order, relocation fields, internal padding and inverse reconstruction match.
- Actual final strings.inf has 1115 unique grammar-valid records: 1010 exact current drafts and 105 raw source records (22 unknown-route and 83 source-only). Source lines, selected wording IDs, draft file hashes/content, and non-approved development state were checked.
- Actual final XBE has 53 changed bytes confined to the fixed 37-byte instruction interval (33 changed bytes) and one 20-byte section digest. All 15 original and final section digests pass. Signature bytes are unchanged, but this does not validate the signed-header relationship or loader acceptance.
- Independently derived all directory and executable write runs, compared the entire persisted plan, and streamed every original-prefix byte against its expected final value. Exactly 62 prefix bytes changed. Verified all 4,321,280 appended bytes, order, alignment, final geometry, and absence of unexplained tail. Original ISO was fully hashed once, outside fixture loops.
- Seven negative controls reject overlapping JAM placement, nonzero archive padding, sector collisions, invalid INF grammar, source-condition mismatch, unregistered prefix mutation, and missing planned writes. They use small in-memory buffers, never modified images.

Only new files under this verification directory were written. No image rebuild, installation, upload, game execution, GUI/input/focus/audio/process control, or save activity occurred.

Limits: Static integrity is not runtime acceptance, a release candidate, full parser/allocation/lifetime proof, GPU 2048 support, residency, visual/layout approval, gameplay or save compatibility. Spacing +2 remains an explicit development alternative, not a human quality selection. The ancillary ISO9660 PVD remains unchanged with its original volume size; appended XDVDFS consumption needs target evidence. No Korean title/image insertion was performed.

Reproduce: python work/integrated_image_independent_verify_005/verify.py
The verifier uses exclusive report creation; rerunning after completion will refuse to overwrite verification.json. Preserve or separately archive this evidence before any intentional rerun.
